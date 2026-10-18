"""Parametric exam-item pipeline (plan phase 5.6, part 1).

A level exam must not repeat the same sentences on every attempt: the learner
would memorise the answers instead of being measured. Items are therefore
*generated* from data at request time:

    frame : "L'année prochaine, je ____ ({verb}) {place}."
    slots : verb = [partir, visiter, ...]   place = [en France, ...]

The answer is never invented by a model: it is looked up in a paradigm table
(``verbs.yaml``), in adjective/noun data (``vocab.yaml``) or in a parallel
sentence (``translations.yaml``). A template that cannot be answered from the
data is rejected before it can reach an exam.

Pipeline:

1. ``load_definition()``  - ``curriculum/exams/Level_A21.yaml``: sections, quotas,
   points and the path of the data folder.
2. ``build_exam()``       - deterministic paper from a seed ``"{level}:{attempt}"``;
   families are sampled to the quota, the last used fingerprints are excluded.
3. ``validate_item()``    - the gate every generated item must pass.
4. ``fingerprint()``      - ``sha256(normalize(prompt) + "|" + answer)``.

There is no LLM call here: generation is offline, deterministic and auditable.
The LLM factory that fills the curated pools is phase 5.6 part 3; reading
passages in ``passages.yaml`` are the first curated pool.
"""

from __future__ import annotations

import hashlib
import itertools
import logging
import random
import threading
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Mapping, Optional, Set

import yaml

from services import answer_check

logger = logging.getLogger(__name__)

#: the blank a fill_blank prompt must contain
PROMPT_BLANK = "____"
MAX_PROMPT = 420
MAX_ANSWER = 200
MIN_OPTIONS, MAX_OPTIONS = 3, 4
MIN_MATCH_PAIRS = 3
MAX_REUSE_ATTEMPTS = 3

VOWELS = set("aeiouyàâäéèêëîïôöùûüœæ")


class ExamPipelineError(Exception):
    """Base class for a definition, data or generation problem."""


class DefinitionInvalid(ExamPipelineError):
    pass


class QuotaNotMet(ExamPipelineError):
    def __init__(self, family: str, item_type: str, needed: int, found: int):
        super().__init__(f"{family}/{item_type}: {found} item(s) for a quota of {needed}")
        self.family = family
        self.item_type = item_type
        self.needed = needed
        self.found = found


class UnresolvedSlot(ExamPipelineError):
    """A template asks for a value the data does not provide."""


class SkipCandidate(Exception):
    """A single combination cannot be turned into a sound item (elision, ...)."""


# ---------------------------------------------------------------------------
# Loading definitions and data (cached by mtime, like the week loader)
# ---------------------------------------------------------------------------

_cache: Dict[str, Any] = {"key": None, "definition": None, "data": {}}
_cache_lock = threading.Lock()


def _stat_key(path: Path) -> tuple:
    stat = path.stat()
    return (str(path), int(stat.st_mtime_ns), stat.st_size)


def data_dir(definition: Mapping[str, Any], exam_path: Path) -> Path:
    """``data:`` of the definition, absolute or relative to the exam file."""
    entry = Path(str(definition.get("data") or ""))
    return entry if entry.is_absolute() else exam_path.parent / entry


def load_definition(exam_path: Path) -> Dict[str, Any]:
    """Read and structurally check a level-exam definition."""
    exam_path = Path(exam_path)
    if not exam_path.exists():
        raise DefinitionInvalid(f"{exam_path.name} does not exist")

    key = _stat_key(exam_path)
    with _cache_lock:
        if _cache["key"] == key and _cache["definition"] is not None:
            return _cache["definition"]

    raw = yaml.safe_load(exam_path.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise DefinitionInvalid(f"{exam_path.name} must be a mapping")
    definition = dict(raw)
    definition["path"] = str(exam_path)
    _check_definition(definition, exam_path)

    with _cache_lock:
        _cache.update(key=key, definition=definition)
    return definition


def _points(entry: Mapping[str, Any]) -> float:
    try:
        return float(entry.get("points") or 0)
    except (TypeError, ValueError):
        return 0.0


def _check_definition(definition: Mapping[str, Any], exam_path: Path) -> None:
    """Fail loudly on a definition whose quotas and points do not add up."""
    sections = definition.get("sections")
    if not isinstance(sections, list) or not sections:
        raise DefinitionInvalid(f"{exam_path.name} has no sections")
    codes: Set[str] = set()
    section_total = 0.0
    for section in sections:
        if not isinstance(section, dict) or not section.get("code"):
            raise DefinitionInvalid(f"{exam_path.name}: every section needs a code")
        code = str(section["code"])
        if code in codes:
            raise DefinitionInvalid(f"{exam_path.name}: duplicate section {code}")
        codes.add(code)
        section_points = _points(section)
        if section_points <= 0:
            raise DefinitionInvalid(f"{exam_path.name}: section {code} has no points")
        item_points = 0.0
        for quota in section.get("pools") or []:
            item_points += _points(quota) * int(quota.get("count") or 0)
            if not quota.get("family"):
                raise DefinitionInvalid(f"{exam_path.name}: a pool of {code} has no family")
            if int(quota.get("count") or 0) <= 0:
                raise DefinitionInvalid(f"{exam_path.name}: a pool of {code} has no count")
        for item in section.get("items") or []:
            item_points += _points(item)
            if not item.get("type"):
                raise DefinitionInvalid(f"{exam_path.name}: an authored item has no type")
        if abs(item_points - section_points) > 0.001:
            raise DefinitionInvalid(
                f"{exam_path.name}: section {code} promises {section_points} points "
                f"but its items add up to {item_points}"
            )
        section_total += section_points
    total = _points(definition)
    if total and abs(section_total - total) > 0.001:
        raise DefinitionInvalid(
            f"{exam_path.name}: total_points is {total} but the sections add up to {section_total}"
        )


def load_data(definition: Mapping[str, Any], exam_path: Path) -> Dict[str, Any]:
    """Verbs, vocabulary, frames, translations and passages of one level."""
    folder = data_dir(definition, Path(exam_path))
    files = {
        "verbs": folder / "verbs.yaml",
        "vocab": folder / "vocab.yaml",
        "frames": folder / "frames.yaml",
        "translations": folder / "translations.yaml",
        "passages": folder / "passages.yaml",
    }
    keys = tuple((name, _stat_key(path)) for name, path in files.items() if path.exists())
    with _cache_lock:
        if _cache.get("data_key") == keys and _cache.get("data"):
            return _cache["data"]

    data: Dict[str, Any] = {"verbs": {}, "nouns": {}, "adjectives": {}, "frames": {},
                            "translations": [], "passages": {}}
    if files["verbs"].exists():
        data["verbs"] = (yaml.safe_load(files["verbs"].read_text(encoding="utf-8")) or {}).get("verbs", {})
    if files["vocab"].exists():
        vocab = yaml.safe_load(files["vocab"].read_text(encoding="utf-8")) or {}
        data["nouns"] = vocab.get("nouns", {})
        data["adjectives"] = vocab.get("adjectives", {})
    if files["frames"].exists():
        data["frames"] = (yaml.safe_load(files["frames"].read_text(encoding="utf-8")) or {}).get("families", {})
    if files["translations"].exists():
        data["translations"] = (yaml.safe_load(files["translations"].read_text(encoding="utf-8")) or {}).get("pairs", [])
    if files["passages"].exists():
        data["passages"] = (yaml.safe_load(files["passages"].read_text(encoding="utf-8")) or {}).get("families", {})

    with _cache_lock:
        _cache.update(data=data, data_key=keys)
    return data


def clear_cache() -> None:
    """Drop definitions and data (tests and long-running edits)."""
    with _cache_lock:
        _cache.update(key=None, definition=None, data={}, data_key=None)


# ---------------------------------------------------------------------------
# Slots, forms and single items
# ---------------------------------------------------------------------------

def seed_int(text: str) -> int:
    """Stable integer seed for ``random.Random`` (independent of PYTHONHASHSEED)."""
    return int.from_bytes(hashlib.sha256(str(text).encode("utf-8")).digest()[:8], "big")


def item_rng(seed: str, *parts: str) -> random.Random:
    """A private generator per (attempt, family, template, combo) - order-proof."""
    return random.Random(seed_int("|".join((seed,) + tuple(str(p) for p in parts))))


def resolve(template: Any, values: Mapping[str, Any]) -> str:
    """Fill ``{slot}`` placeholders; raise when the data cannot."""
    text = "" if template is None else str(template)
    out: List[str] = []
    index = 0
    while True:
        start = text.find("{", index)
        if start < 0:
            out.append(text[index:])
            break
        end = text.find("}", start)
        if end < 0:
            raise UnresolvedSlot(f"unclosed placeholder in {text!r}")
        name = text[start + 1:end].strip()
        if name not in values:
            raise UnresolvedSlot(f"no value for {{{name}}} in {text!r}")
        out.append(text[index:start])
        out.append(str(values[name]))
        index = end + 1
    return " ".join("".join(out).split())


def _resolve_answer(answer: Any, values: Mapping[str, Any]) -> Any:
    if isinstance(answer, (list, tuple)):
        return [resolve(entry, values) for entry in answer]
    return resolve(answer, values)


def _verb_form(data: Mapping[str, Any], verb: Any, form: Mapping[str, Any]) -> str:
    try:
        return str(data["verbs"][str(verb)]["tenses"][str(form["tense"])][str(form["person"])])
    except KeyError as exc:
        raise UnresolvedSlot(f"no {form.get('tense')}/{form.get('person')} form for {verb!r}") from exc


def _adjective_form(data: Mapping[str, Any], adjective: Any, form: Mapping[str, Any]) -> str:
    key = f"{form.get('gender', 'm')}{form.get('number', 's')}"
    try:
        return str(data["adjectives"][str(adjective)]["forms"][key])
    except KeyError as exc:
        raise UnresolvedSlot(f"no {key} form for {adjective!r}") from exc


def _article_form(word: Any, entry: Mapping[str, Any], kind: str) -> str:
    """Article from the noun's gender/number - the French rule, not a guess.

    Elision (``de l'``, ``l'``) needs a frame without a space before the noun;
    such combinations are dropped instead of producing "de l' pain".
    """
    noun = str(word or "")
    if not noun:
        raise UnresolvedSlot("article item without a noun")
    if noun[:1].lower() in VOWELS:
        raise SkipCandidate(f"{noun} needs an elided frame")
    plural = str(entry.get("number") or "s").lower().startswith("p")
    masculine = str(entry.get("gender") or "m").lower().startswith("m")
    if kind == "partitive":
        return "des" if plural else ("du" if masculine else "de la")
    if kind == "definite":
        return "les" if plural else ("le" if masculine else "la")
    if kind == "indefinite":
        return "des" if plural else ("un" if masculine else "une")
    raise UnresolvedSlot(f"unknown article kind {kind!r}")


def _options(data: Mapping[str, Any], template: Mapping[str, Any], values: Mapping[str, Any],
             rng: random.Random) -> List[str]:
    """Options for an item: other values of the same slot, or the verb's tenses."""
    slot = template.get("options_slot")
    if slot:
        chosen = str(values.get(slot, ""))
        pool = [str(value) for value in (template.get("slots") or {}).get(slot, [])]
        pool = [value for value in pool if value != chosen]
        rng.shuffle(pool)
        options = [chosen] + pool[: MAX_OPTIONS - 1]
        if len(options) < MIN_OPTIONS:
            raise SkipCandidate(f"slot {slot} has too few values for options")
        rng.shuffle(options)
        return options

    choices = template.get("choices") or {}
    if choices and choices.get("tense"):
        verb = values.get("verb")
        person = choices.get("person")
        return [
            _verb_form(data, verb, {"tense": tense, "person": person})
            for tense in choices["tense"]
        ]
    return []


def _frame_item(template: Mapping[str, Any], combo: Mapping[str, Any],
                data: Mapping[str, Any], seed: str) -> Dict[str, Any]:
    """One concrete item from a frame + one slot combination."""
    values = {str(key): value for key, value in combo.items()}
    form = template.get("form") or {}
    answer_template = template.get("answer")

    if form.get("tense"):
        values["verb_form"] = _verb_form(data, values.get("verb"), form)
        answer_template = answer_template or "{verb_form}"
    elif form.get("gender"):
        values["adjective_form"] = _adjective_form(data, values.get("adjective"), form)
        answer_template = answer_template or "{adjective_form}"
    elif form.get("article"):
        noun = values.get("noun")
        entry = (data.get("nouns") or {}).get(str(noun), {})
        values["article"] = _article_form(noun, entry, str(form["article"]))
        answer_template = answer_template or "{article}"
    if template.get("options_slot") and not template.get("answer"):
        # The answer is the slot value the options are built around.
        answer_template = "{" + str(template["options_slot"]) + "}"
    if not answer_template:
        raise UnresolvedSlot(f"{template.get('id')} has no answer rule")

    item: Dict[str, Any] = {
        "type": str(template["type"]),
        "skill": str(template.get("skill") or ""),
        "tags": [str(tag) for tag in (template.get("tags") or [])],
        "prompt": resolve(template.get("prompt"), values),
        "answer": _resolve_answer(answer_template, values),
    }
    if template.get("explanation"):
        item["explanation"] = resolve(template["explanation"], values)
    if template.get("audio"):
        item["audio"] = resolve(template["audio"], values)
    if template.get("text"):
        item["text"] = resolve(template["text"], values)

    tokens = template.get("tokens")
    if tokens:
        ordered = [resolve(token, values) for token in tokens]
        if len(ordered) < 3:
            raise SkipCandidate("a reorder item needs at least three tokens")
        shown = list(ordered)
        item_rng(seed, str(template.get("id", "")), str(values)).shuffle(shown)
        if shown == ordered:
            shown = shown[1:] + shown[:1]
        item["tokens"] = shown
        item["answer"] = " ".join(ordered)

    options = _options(
        data, template, values,
        item_rng(seed, str(template.get("id", "")), str(values), "options"),
    )
    if options:
        item["options"] = options
        if str(template.get("type")) in {"mcq", "listen_mcq"}:
            if template.get("choices"):
                item["answer"] = values.get("verb_form", "")
            else:
                item["answer"] = values.get(str(template.get("options_slot")), "")
    return item


def _translation_item(pair: Mapping[str, Any], source_lang: str) -> Dict[str, Any]:
    """One translate item: source sentence -> French, both from the data file."""
    source = pair.get(source_lang)
    target = pair.get("fr")
    if not source or not target:
        raise UnresolvedSlot(f"translation {pair.get('id')} lacks {source_lang}/fr")
    variants = [str(target)] + [str(extra) for extra in (pair.get("variants") or [])]
    return {
        "type": "translate",
        "skill": "vocabulary",
        "tags": [str(tag) for tag in (pair.get("tags") or [])],
        "source_lang": source_lang,
        "prompt": f'Translate into French: "{source}"',
        "answer": variants,
    }


def _reading_item(passage: Mapping[str, Any], combo: Mapping[str, Any],
                  question: Mapping[str, Any]) -> Dict[str, Any]:
    """One question about one generated passage (curated pool, first slice)."""
    values = {str(key): value for key, value in combo.items()}
    answer = _resolve_answer(question.get("answer"), values)
    item: Dict[str, Any] = {
        "type": str(question.get("type") or "read_answer"),
        "skill": "reading",
        "tags": [str(tag) for tag in (passage.get("tags") or [])],
        "text": resolve(passage.get("text"), values),
        "prompt": resolve(question.get("prompt"), values),
        "answer": answer,
    }
    if question.get("options"):
        options = [resolve(option, values) for option in question["options"]]
        if str(answer) not in options:
            raise UnresolvedSlot(f"answer {answer!r} is not among the passage options")
        item["options"] = options
    if question.get("explanation"):
        item["explanation"] = resolve(question["explanation"], values)
    return item


def _vocab_match_item(words: List[Mapping[str, Any]]) -> Dict[str, Any]:
    """A match item: four French words and their Turkish translations."""
    pairs = []
    for word, entry in words:
        translation = entry.get("tr")
        if not translation:
            raise UnresolvedSlot(f"{word!r} has no Turkish translation")
        pairs.append([str(word), str(translation)])
    return {
        "type": "match",
        "skill": "vocabulary",
        "tags": ["vocabulaire"],
        "prompt": "Associez le mot français à sa traduction turque.",
        "pairs": pairs,
        "answer": pairs,
    }


def candidates(family: str, wanted_type: Optional[str], data: Mapping[str, Any],
               seed: str) -> Iterator[Dict[str, Any]]:
    """Every item a family can produce, in a stable order (validation comes later).

    Combinations that cannot be answered from the data are dropped, never
    guessed: ``skip`` beats a wrong model answer.
    """
    templates = (data.get("frames") or {}).get(family)
    if templates:
        for template in templates:
            if wanted_type and str(template.get("type")) != wanted_type:
                continue
            slots = template.get("slots") or {}
            keys = list(slots)
            for combo_values in itertools.product(*(slots[key] for key in keys)):
                combo = dict(zip(keys, combo_values))
                try:
                    yield _frame_item(template, combo, data, seed)
                except (SkipCandidate, UnresolvedSlot) as exc:
                    logger.debug("Skipped %s: %s", template.get("id"), exc)
        return

    if family == "translations":
        for pair in data.get("translations") or []:
            for source_lang in pair.get("sources") or ["en"]:
                try:
                    item = _translation_item(pair, str(source_lang))
                except UnresolvedSlot as exc:
                    logger.debug("Skipped translation: %s", exc)
                    continue
                if not wanted_type or item["type"] == wanted_type:
                    yield item
        return

    if family == "reading":
        for group in (data.get("passages") or {}).values():
            for passage in group:
                slots = passage.get("slots") or {}
                keys = list(slots)
                for combo_values in itertools.product(*(slots[key] for key in keys)):
                    combo = dict(zip(keys, combo_values))
                    for question in passage.get("questions") or []:
                        item_type = str(question.get("type") or "read_answer")
                        if wanted_type and item_type != wanted_type:
                            continue
                        try:
                            yield _reading_item(passage, combo, question)
                        except UnresolvedSlot as exc:
                            logger.debug("Skipped reading question: %s", exc)
        return

    if family == "vocabulary":
        nouns = list((data.get("nouns") or {}).items())
        for words in itertools.combinations(nouns, 4):
            try:
                item = _vocab_match_item(list(words))
            except UnresolvedSlot:
                continue
            if not wanted_type or item["type"] == wanted_type:
                yield item
        return

    raise DefinitionInvalid(f"unknown item family {family!r}")


# ---------------------------------------------------------------------------
# Validation and fingerprint (no item reaches an exam without this)
# ---------------------------------------------------------------------------

_TF_WORDS = {"vrai", "v", "true", "dogru", "doğru", "faux", "f", "false", "yanlis", "yanlış"}


def _answer_text(answer: Any) -> str:
    if isinstance(answer, dict):
        return "|".join(
            f"{answer_check.normalize(key)}={answer_check.normalize(value)}"
            for key, value in answer.items()
        )
    if isinstance(answer, (list, tuple)):
        parts = []
        for entry in answer:
            if isinstance(entry, (list, tuple)):
                parts.append("=".join(answer_check.normalize(value) for value in entry))
            else:
                parts.append(answer_check.normalize(entry))
        return "|".join(parts)
    return answer_check.normalize(answer)


def fingerprint(item: Mapping[str, Any]) -> str:
    """``sha256(normalize(prompt) + "|" + answer)`` - the anti-repeat key."""
    base = f"{answer_check.normalize(item.get('prompt'))}|{_answer_text(item.get('answer'))}"
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def validate_item(item: Mapping[str, Any], *, level: str = "") -> List[str]:
    """Return every reason this item must not enter an exam (empty = accepted).

    The rules are the phase 5.6 acceptance criteria: one correct answer, distinct
    options of the same kind, the answer not visible in the prompt, the frame
    answerable from the data, sensible lengths.
    """
    problems: List[str] = []
    item_type = str(item.get("type") or "")
    known = answer_check.AUTO_GRADED | answer_check.PENDING_TYPES
    if item_type not in known:
        problems.append(f"unknown type {item_type!r}")
        return problems

    prompt = str(item.get("prompt") or "").strip()
    if len(prompt) < 3:
        problems.append("prompt is empty")
    if len(prompt) > MAX_PROMPT:
        problems.append(f"prompt is longer than {MAX_PROMPT} characters")
    if level and item.get("level") and str(item["level"]) != level:
        problems.append(f"item belongs to {item['level']}, not {level}")
    if "{" in prompt or "}" in prompt:
        problems.append("unresolved placeholder in prompt")

    if item_type in answer_check.PENDING_TYPES:
        if not str(item.get("model_answer") or "").strip():
            problems.append("open item needs a model_answer")
        if not item.get("rubric"):
            problems.append("open item needs a rubric")
        return problems

    answer = item.get("answer")
    values = answer_check.accepted_values(answer)
    if not values or not any(str(value).strip() for value in values):
        problems.append("missing answer")
    for value in values:
        if len(str(value)) > MAX_ANSWER:
            problems.append(f"answer is longer than {MAX_ANSWER} characters")
            break
        if "{" in str(value) or "}" in str(value):
            problems.append("unresolved placeholder in answer")
            break

    normalized = {answer_check.normalize(value) for value in values if answer_check.normalize(value)}
    prompt_norm = answer_check.normalize(prompt)
    if item_type != "match" and prompt_norm:
        for value in normalized:
            if value and value in prompt_norm:
                problems.append(f"answer {value!r} is visible in the prompt")
                break

    options = item.get("options")
    if item_type in {"mcq", "listen_mcq"}:
        if not isinstance(options, list) or not (MIN_OPTIONS <= len(options) <= MAX_OPTIONS):
            problems.append(f"{item_type} needs {MIN_OPTIONS}-{MAX_OPTIONS} options")
        else:
            shown = [answer_check.normalize(option) for option in options]
            if len(set(shown)) != len(shown):
                problems.append("options repeat")
            if len([option for option in shown if option in normalized]) != 1:
                problems.append("exactly one option must be the answer")
            if any(not option for option in shown):
                problems.append("empty option")

    if item_type == "true_false" and normalized - _TF_WORDS:
        problems.append("true_false answer must be vrai/faux")
    if item_type == "fill_blank" and PROMPT_BLANK not in prompt:
        problems.append("fill_blank prompt has no ____")
    if item_type in {"listen_mcq", "listen_write", "dictation"}:
        audio = str(item.get("audio") or "").strip()
        if len(audio) < 5:
            problems.append("listening item has no audio text")
        if "{" in audio or "}" in audio:
            problems.append("unresolved placeholder in audio")
    if item_type == "read_answer" and len(str(item.get("text") or "").strip()) < 10:
        problems.append("read_answer item needs a text")

    if item_type == "reorder":
        tokens = [str(token) for token in (item.get("tokens") or [])]
        if len(tokens) < 3:
            problems.append("reorder item needs at least three tokens")
        else:
            answer_text = str(answer if not isinstance(answer, (list, tuple)) else values[0])
            if " ".join(tokens) == answer_text:
                problems.append("tokens are already in the correct order")
            remaining = answer_check.normalize(answer_text)
            for piece in sorted((answer_check.normalize(token) for token in tokens),
                                key=len, reverse=True):
                if not piece or piece not in remaining:
                    problems.append("tokens do not match the answer")
                    break
                remaining = remaining.replace(piece, " ", 1)
            else:
                if remaining.strip():
                    problems.append("tokens do not match the answer")

    if item_type == "match":
        pairs = [
            pair for pair in (item.get("pairs") or [])
            if isinstance(pair, (list, tuple)) and len(pair) == 2
        ]
        if len(pairs) < MIN_MATCH_PAIRS:
            problems.append(f"match needs at least {MIN_MATCH_PAIRS} pairs")
        lefts = [answer_check.normalize(left) for left, _ in pairs]
        rights = [answer_check.normalize(right) for _, right in pairs]
        if len(set(lefts)) != len(lefts) or len(set(rights)) != len(rights):
            problems.append("match pairs repeat a side")

    return problems


# ---------------------------------------------------------------------------
# Building a paper
# ---------------------------------------------------------------------------

def _context_key(item: Mapping[str, Any]) -> str:
    """What must be unique within one paper: the prompt of its own context.

    The same question about a different passage (or a different audio) is a new
    item; the same question about the same text is a duplicate.
    """
    return "|".join(
        answer_check.normalize(item.get(field))
        for field in ("prompt", "text", "audio")
    )


def _placed(item: Mapping[str, Any], level_code: str, attempt_no: int, code: str,
            index: int, points: float) -> Dict[str, Any]:
    placed = dict(item)
    placed["id"] = f"{level_code}-a{attempt_no}-{code}-{index:02d}"
    placed["level"] = level_code
    placed["points"] = points
    placed["section"] = f"EXAM:{code}"
    return placed


def build_exam(level_code: str, attempt_no: int, *, exam_path: Path,
               exclude: Iterable[str] = ()) -> Dict[str, Any]:
    """Generate one exam paper, deterministically, from ``"{level}:{attempt}"``.

    ``exclude`` holds the fingerprints of the last attempts; they are skipped
    while fresh items last. If a quota cannot be filled without them the oldest
    ones are reused (``reused`` counts them) - a broken exam would be worse than
    a repeated item, and the count makes it visible.
    """
    exam_path = Path(exam_path)
    definition = load_definition(exam_path)
    data = load_data(definition, exam_path)
    seed = f"{level_code}:{attempt_no}"
    rng = random.Random(seed_int(seed))
    banned = {str(value) for value in exclude}

    sections: List[Dict[str, Any]] = []
    fingerprints: Dict[str, str] = {}
    used_ids: Set[str] = set()
    used_contexts: Set[str] = set()
    used_prompts: Set[str] = set()
    reused = 0

    for section in definition["sections"]:
        code = str(section["code"])
        items: List[Dict[str, Any]] = []

        for quota in section.get("pools") or []:
            family = str(quota["family"])
            wanted = str(quota["type"]) if quota.get("type") else None
            points = _points(quota)
            needed = int(quota.get("count") or 0)

            fresh: List[tuple] = []
            old: List[tuple] = []
            for item in candidates(family, wanted, data, seed):
                key = fingerprint(item)
                context_key = _context_key(item)
                if key in used_ids or context_key in used_contexts:
                    continue
                problems = validate_item(item, level=level_code)
                if problems:
                    logger.info("Rejected %s item %r: %s", family, item.get("prompt"), problems)
                    continue
                entry = (item, key, context_key, answer_check.normalize(item.get("prompt")))
                (old if key in banned else fresh).append(entry)

            rng.shuffle(fresh)
            rng.shuffle(old)

            # Prefer a fresh item with a prompt this paper has not used yet, then
            # a fresh item, and only then an item from a previous attempt.
            selected: List[tuple] = []
            taken: Set[str] = set()
            chosen_prompts: Set[str] = set()
            for bucket in (fresh, old):
                for allow_used_prompt in (False, True):
                    for allow_repeated_prompt in (False, True):
                        for entry in bucket:
                            if len(selected) >= needed:
                                break
                            _item, key, _context, prompt_text = entry
                            if key in taken:
                                continue
                            if not allow_used_prompt and prompt_text in used_prompts:
                                continue
                            if not allow_repeated_prompt and prompt_text in chosen_prompts:
                                continue
                            selected.append(entry)
                            taken.add(key)
                            chosen_prompts.add(prompt_text)

            if len(selected) < needed:
                raise QuotaNotMet(family, wanted or "*", needed, len(selected))
            reused += sum(1 for entry in selected if entry[1] in banned)

            for item, key, context_key, prompt_text in selected:
                placed = _placed(item, level_code, attempt_no, code, len(items) + 1, points)
                used_ids.add(key)
                used_contexts.add(context_key)
                used_prompts.add(prompt_text)
                fingerprints[placed["id"]] = key
                items.append(placed)

        for authored in section.get("items") or []:
            problems = validate_item(authored, level=level_code)
            if problems:
                raise DefinitionInvalid(
                    f"authored item of {code} is invalid: {'; '.join(problems)}"
                )
            items.append(
                _placed(authored, level_code, attempt_no, code, len(items) + 1, _points(authored))
            )

        sections.append({"code": code, "points": _points(section), "items": items})

    return {
        "level": level_code,
        "attempt": int(attempt_no),
        "seed": seed,
        "format": str(definition.get("format") or ""),
        "total_points": _points(definition) or sum(section["points"] for section in sections),
        "pass": dict(definition.get("pass") or {"overall": 50, "per_section_min": 5}),
        "sections": sections,
        "fingerprints": fingerprints,
        "reused": reused,
    }


#: fields the learner must never receive together with the paper
HIDDEN_FIELDS = ("answer", "model_answer", "explanation", "rubric")


def public_paper(paper: Mapping[str, Any]) -> Dict[str, Any]:
    """The paper as the client may see it: no answer keys, no fingerprints."""
    visible = {
        key: value for key, value in paper.items() if key not in {"fingerprints", "reused"}
    }
    visible["sections"] = [
        {
            **section,
            "items": [
                {key: value for key, value in item.items() if key not in HIDDEN_FIELDS}
                for item in section.get("items") or []
            ],
        }
        for section in paper.get("sections") or []
    ]
    return visible


def paper_answers(paper: Mapping[str, Any]) -> Dict[str, Any]:
    """Correct answers of a paper (tools and tests; never sent to the client)."""
    return {
        str(item.get("id")): item.get("answer")
        for section in paper.get("sections") or []
        for item in section.get("items") or []
        if item.get("type") not in answer_check.PENDING_TYPES
    }

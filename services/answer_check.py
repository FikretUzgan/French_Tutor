"""Server-side answer checking for the v3 curriculum items.

Rules (IS_PLANI.md §4.0 step 2):

* whitespace, case, typographic apostrophes, punctuation spacing and the final
  full stop are ignored;
* **accents are not dropped** - ``acheterai`` is reported as "almost correct"
  with the missing accent spelled out instead of being accepted;
* ``answer`` may be a list: any accepted variant wins;
* ``match`` needs every pair, ``reorder`` is compared as a sentence;
* ``write_free`` / ``speak_read`` stay pending until the LLM layer (phase 3) and
  return the model answer instead.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List, Optional, Sequence

#: item types the server can grade without an LLM
AUTO_GRADED = {
    "mcq",
    "true_false",
    "fill_blank",
    "translate",
    "reorder",
    "match",
    "listen_mcq",
    "listen_write",
    "dictation",
    "read_answer",
    "rule",
}

#: types where a short accepted answer may sit inside a longer sentence
CONTAINMENT_TYPES = {"read_answer", "listen_write", "dictation", "rule"}

#: types written by the learner (open production)
PENDING_TYPES = {"write_free", "speak_read"}

TRUE_WORDS = {"vrai", "v", "true", "dogru", "doğru"}
FALSE_WORDS = {"faux", "f", "false", "yanlis", "yanlış"}

_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "‛": "'", "´": "'", "`": "'"})
_QUOTES = str.maketrans({"«": " ", "»": " ", "“": " ", "”": " ", '"': " "})
_DROP_PUNCT = str.maketrans({",": " ", ".": " ", "!": " ", "?": " ", ";": " ", ":": " ",
                             "…": " ", "(": " ", ")": " ", "[": " ", "]": " ",
                             "–": " ", "—": " "})


class InvalidAnswer(ValueError):
    """The learner submitted nothing that can be graded."""


def _base(text: Any) -> str:
    if text is None:
        return ""
    value = str(text)
    value = unicodedata.normalize("NFC", value)
    value = value.translate(_APOSTROPHES).translate(_QUOTES)
    value = value.replace("\u00a0", " ").replace("\u202f", " ")
    value = re.sub(r"\s+", " ", value).strip().lower()
    return value


def normalize(text: Any) -> str:
    """Comparison form: case, spacing, punctuation and apostrophes ignored."""
    value = _base(text).translate(_DROP_PUNCT)
    value = value.replace("'", "")          # s'il -> sil (keeps "si il" distinct)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def fold_accents(text: str) -> str:
    """Accent-insensitive form, used only to detect a "nearly correct" answer."""
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def _accepted_values(answer: Any) -> List[str]:
    if answer is None:
        return []
    if isinstance(answer, (list, tuple, set)):
        return [str(value) for value in answer]
    return [str(answer)]


def accepted_values(answer: Any) -> List[str]:
    """Public helper: the answer variants as displayable strings."""
    return _accepted_values(answer)


def _normalized_variants(answer: Any) -> List[str]:
    variants: List[str] = []
    for value in _accepted_values(answer):
        normalized = normalize(value)
        if normalized and normalized not in variants:
            variants.append(normalized)
    return variants


def _contains_phrase(haystack: str, needle: str) -> bool:
    if not needle:
        return False
    pattern = r"(?<!\w)" + re.escape(needle) + r"(?!\w)"
    return re.search(pattern, haystack) is not None


def _missing_accent_target(given: str, variants: Sequence[str]) -> Optional[str]:
    """Return the accepted variant the learner almost wrote, if accents differ."""
    folded = fold_accents(given)
    for variant in variants:
        if fold_accents(variant) == folded:
            return variant
    return None


def _word_diff_hint(given: str, expected: Sequence[str]) -> Optional[str]:
    """Point at the first differing word of the closest accepted variant."""
    if not expected:
        return None
    best = min(expected, key=lambda value: _edit_distance(given, value))
    given_words = given.split()
    best_words = best.split()
    for index, word in enumerate(given_words):
        if index >= len(best_words):
            return f"extra word: “{word}”"
        if word != best_words[index]:
            return f"“{word}” → “{best_words[index]}”"
    if len(best_words) > len(given_words):
        return f"missing: “{' '.join(best_words[len(given_words):])}”"
    return None


def _edit_distance(left: str, right: str) -> int:
    """Levenshtein distance on words (cheap and enough for a hint)."""
    a, b = left.split(), right.split()
    previous = list(range(len(b) + 1))
    for i, word_a in enumerate(a, 1):
        current = [i]
        for j, word_b in enumerate(b, 1):
            cost = 0 if word_a == word_b else 1
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost))
        previous = current
    return previous[-1]


def _result(**kwargs: Any) -> Dict[str, Any]:
    base: Dict[str, Any] = {
        "correct": False,
        "almost_correct": False,
        "empty": False,
        "lenient": False,
        "expected": [],
        "explanation": "",
        "feedback": "",
        "pending": False,
        "model_answer": None,
        "rubric": None,
        "details": {},
    }
    base.update(kwargs)
    return base


def check_answer(item: Dict[str, Any], answer: Any = None) -> Dict[str, Any]:
    """Grade ``answer`` against ``item`` (a parsed YAML item from a v3 week).

    Always returns a dict; ``correct`` is the only field the UI needs to render
    green/red, the rest is feedback.
    """
    item_type = str(item.get("type") or "")
    accepted_raw = item.get("answer")
    variants = _normalized_variants(accepted_raw)
    explanation = str(item.get("explanation") or "").strip()
    expected_display = _accepted_values(accepted_raw)

    if item_type in PENDING_TYPES:
        return _result(
            pending=True,
            expected=[],
            explanation=explanation,
            feedback="This task is graded by the tutor once the AI layer is connected. "
                     "Compare your text with the model answer below.",
            model_answer=item.get("model_answer"),
            rubric=item.get("rubric"),
        )

    if item_type not in AUTO_GRADED:
        return _result(
            pending=True,
            explanation=explanation,
            feedback=f"Item type “{item_type}” cannot be graded automatically.",
            model_answer=item.get("model_answer"),
            rubric=item.get("rubric"),
        )

    given_raw = "" if answer is None else str(answer)
    if not given_raw.strip() and item_type != "match":
        return _result(
            empty=True,
            expected=expected_display,
            explanation=explanation,
            feedback="No answer given.",
        )

    # -- match: every pair has to be right ---------------------------------
    if item_type == "match":
        return _check_match(item, answer, explanation)

    given = normalize(given_raw)
    if item_type == "true_false":
        if given in TRUE_WORDS:
            given = "vrai"
        elif given in FALSE_WORDS:
            given = "faux"

    correct = given in variants
    lenient = False
    if not correct:
        for variant in variants:
            if _lenient_match(item_type, given, variant):
                correct = True
                lenient = True
                break

    almost = False
    missing_accent_of = None
    if not correct:
        missing_accent_of = _missing_accent_target(given, variants)
        almost = missing_accent_of is not None

    feedback = ""
    if correct:
        feedback = "Correct."
    elif almost:
        expected_word = _pick_by_fold(missing_accent_of, expected_display)
        feedback = (f"Almost — an accent is missing: “{expected_word}”. "
                    "Accents change the word in French, so it does not count as correct.")
    else:
        hint = _word_diff_hint(given, variants)
        feedback = "Not quite." + (f" {hint.capitalize()}." if hint else "")

    return _result(
        correct=correct,
        almost_correct=almost,
        lenient=lenient,
        expected=expected_display,
        explanation=explanation,
        feedback=feedback,
        details={"normalized_answer": given, "normalized_expected": variants},
    )


def _pick_by_fold(target: Optional[str], display: Sequence[str]) -> str:
    if target is None:
        return display[0] if display else ""
    for value in display:
        if fold_accents(normalize(value)) == target:
            return value
    return display[0] if display else target


def _lenient_match(item_type: str, given: str, variant: str) -> bool:
    """Accept a short accepted answer inside a longer full-sentence answer.

    ``read_answer`` items often accept "30 ans" while the learner writes
    "Elle aura 30 ans."; ``translate`` and ``fill_blank`` stay exact.
    """
    if item_type not in CONTAINMENT_TYPES:
        return False
    if len(variant.split()) > 6:
        return False
    return _contains_phrase(given, variant)


def _check_match(item: Dict[str, Any], answer: Any, explanation: str) -> Dict[str, Any]:
    pairs = [pair for pair in (item.get("pairs") or []) if isinstance(pair, (list, tuple)) and len(pair) == 2]
    expected = {normalize(left): normalize(right) for left, right in pairs}
    display = [[left, right] for left, right in pairs]

    if isinstance(answer, dict):
        submitted = {normalize(key): normalize(value) for key, value in answer.items()}
    elif isinstance(answer, (list, tuple)):
        submitted = {}
        for entry in answer:
            if isinstance(entry, (list, tuple)) and len(entry) == 2:
                submitted[normalize(entry[0])] = normalize(entry[1])
    else:
        raise InvalidAnswer("match answers must be a mapping or a list of pairs")

    if not submitted:
        raise InvalidAnswer("answer is required")

    wrong = [
        [left, right]
        for left, right in pairs
        if submitted.get(normalize(left)) != normalize(right)
    ]
    complete = sum(1 for left, _right in pairs if normalize(left) in submitted)
    correct = not wrong and complete == len(pairs)

    return _result(
        correct=correct,
        expected=[f"{left} → {right}" for left, right in pairs],
        explanation=explanation,
        feedback="All pairs match." if correct else f"{len(wrong)} pair(s) still wrong or missing.",
        details={
            "total_pairs": len(pairs),
            "wrong_pairs": wrong,
            "expected_pairs": display,
        },
    )

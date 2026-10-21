"""
Curriculum validator for the v3 week format (see Curriculum_Framework.md, sections 7-9).

Usage:
    python tools/validate_curriculum.py                      # all files in curriculum/weeks
    python tools/validate_curriculum.py curriculum/weeks/Week_09.md
    python tools/validate_curriculum.py --strict             # warnings also fail
    python tools/validate_curriculum.py --vocab-index vocab.csv
    python tools/validate_curriculum.py --dump-json Week_09.md

parse_week_file() is the reference parser for the format; the app loader should reuse it.
Requires PyYAML.
"""

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIR = ROOT / "curriculum" / "weeks"

DAY_HEADING = re.compile(r"^## Day (\d{3}) — (.+?)\s*$", re.MULTILINE)
DAY_HEADING_LOOSE = re.compile(r"^##\s+DAY\b.*$", re.MULTILINE | re.IGNORECASE)
SECTION_HEADING = re.compile(r"^### (.+?)\s*$", re.MULTILINE)
YAML_BLOCK = re.compile(r"```yaml[ \t]*\n(.*?)\n```", re.DOTALL)
FENCED_BLOCK = re.compile(r"```.*?```", re.DOTALL)

YAML_SECTIONS = {"DIALOGUE", "VOCABULARY", "PRACTICE", "SPEAKING", "QUIZ", "HOMEWORK", "EXAM"}
PROSE_SECTIONS = {"GRAMMAR", "TR NOTE", "CULTURE", "REVIEW"}
ALL_SECTIONS = YAML_SECTIONS | PROSE_SECTIONS

SECTION_ORDER = ["DIALOGUE", "REVIEW", "GRAMMAR", "TR NOTE", "EXAM", "VOCABULARY",
                 "PRACTICE", "SPEAKING", "QUIZ", "HOMEWORK", "CULTURE"]

REQUIRED_SECTIONS = {
    "lesson": ["DIALOGUE", "GRAMMAR", "TR NOTE", "VOCABULARY", "PRACTICE", "SPEAKING", "QUIZ"],
    "review": ["REVIEW", "VOCABULARY", "PRACTICE", "SPEAKING", "QUIZ"],
    "exam": ["EXAM", "VOCABULARY"],
}

ITEM_TYPES = {"mcq", "true_false", "fill_blank", "translate", "reorder", "match", "listen_mcq",
              "listen_write", "dictation", "read_answer", "write_free", "speak_read", "rule"}
PRODUCTION_TYPES = {"fill_blank", "translate", "reorder", "write_free", "listen_write", "dictation"}
SKILLS = {"grammar", "vocabulary", "listening", "reading", "writing", "speaking"}
POS = {"noun", "verb", "adj", "adv", "prep", "pron", "conj", "det", "num", "interjection", "phrase"}
GENDERS = {"m", "f", "m/f"}
SPEAKING_MODES = {"read_aloud", "repeat", "guided_roleplay", "free_talk", "monologue"}
EXAM_SECTIONS = ["CO", "CE", "PE", "PO"]

PLACEHOLDER = re.compile(
    r"(more (examples|questions) in (the )?database|in (the )?database|\bTBD\b|\bTODO\b|"
    r"to be added|lorem ipsum|\{\{|\}\}|\(\s*\d+\s+more\s+(examples|questions))",
    re.IGNORECASE,
)
LEGACY_MARKERS = re.compile(r"(Part of learned_vocabulary|Content Identifiers:|50-Question Bank)",
                            re.IGNORECASE)
ARTICLE_PREFIX = re.compile(r"^(le |la |les |l'|l’|un |une |des |du |de la |se |s')", re.IGNORECASE)
WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿœŒ]+(?:['’-][0-9A-Za-zÀ-ÖØ-öø-ÿœŒ]+)*")
# "❌ X → ✅ Y" with the two sides captured (quotes and bold stripped later)
MISTAKE_PAIR = re.compile(r"❌\s*(.+?)\s*(?:→|->)\s*✅\s*(.+?)\s*(?:$|[—(]|\.\s)")
# a ❌ in front of a sentence the same line then calls correct: look at the text between
# each ❌ and the next → / ✅
MISTAKE_SEGMENT = re.compile(r"❌([^✅→]*)")
CALLED_CORRECT = re.compile(r"\b(is fine|is correct|is not wrong|not wrong|est correct|"
                            r"(correct|fine|possible),? but)\b", re.IGNORECASE)


def count_words(text: str) -> int:
    """Count words the DELF way: j'ai, c'est-à-dire and numbers are one word each."""
    return len(WORD.findall(text or ""))


def _bare(text: str) -> str:
    return re.sub(r"[«»\"“”*_\s.!?]+", " ", text).strip().lower()


@dataclass
class Issue:
    level: str          # "E" or "W"
    where: str
    message: str

    def __str__(self) -> str:
        return f"  {self.level}  {self.where}: {self.message}"


@dataclass
class Report:
    path: Path
    issues: List[Issue] = field(default_factory=list)
    doc: Optional[Dict[str, Any]] = None

    def err(self, where: str, msg: str) -> None:
        self.issues.append(Issue("E", where, msg))

    def warn(self, where: str, msg: str) -> None:
        self.issues.append(Issue("W", where, msg))

    @property
    def errors(self) -> int:
        return sum(1 for i in self.issues if i.level == "E")

    @property
    def warnings(self) -> int:
        return sum(1 for i in self.issues if i.level == "W")


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _load_yaml(text: str, report: Report, where: str) -> Any:
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        report.err(where, f"YAML does not parse: {str(exc).splitlines()[0]}")
        return None


def parse_week_file(path: Path, report: Optional[Report] = None) -> Dict[str, Any]:
    """Parse a v3 week file into a dict: {front, days: [{day, title, meta, sections, raw}]}."""
    report = report or Report(path)
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")

    front: Dict[str, Any] = {}
    body = text
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if match:
        front = _load_yaml(match.group(1), report, "front matter") or {}
        body = text[match.end():]
    else:
        report.err("front matter", "missing YAML front matter (--- ... --- at the top of the file)")

    headings = list(DAY_HEADING.finditer(body))
    good_lines = {m.group(0).strip() for m in headings}
    for loose in DAY_HEADING_LOOSE.finditer(body):
        if loose.group(0).strip() not in good_lines:
            report.err("day heading", f"bad format '{loose.group(0).strip()}' "
                                      "(expected '## Day NNN — Title' with an em dash)")

    days = []
    for idx, head in enumerate(headings):
        end = headings[idx + 1].start() if idx + 1 < len(headings) else len(body)
        chunk = body[head.end():end]
        day_no = int(head.group(1))
        where = f"day {day_no:03d}"

        first_section = SECTION_HEADING.search(chunk)
        preamble = chunk[: first_section.start()] if first_section else chunk
        meta_block = YAML_BLOCK.search(preamble)
        meta = _load_yaml(meta_block.group(1), report, f"{where} meta") if meta_block else None
        if meta_block is None:
            report.err(where, "missing ```yaml metadata block right after the day heading")

        sections: Dict[str, Any] = {}
        sec_heads = list(SECTION_HEADING.finditer(chunk))
        order: List[str] = []
        for s_idx, sec in enumerate(sec_heads):
            s_end = sec_heads[s_idx + 1].start() if s_idx + 1 < len(sec_heads) else len(chunk)
            name = sec.group(1).strip()
            content = chunk[sec.end():s_end].strip()
            if content.endswith("---"):
                content = content[:-3].rstrip()
            if name not in ALL_SECTIONS:
                report.err(where, f"unknown section heading '### {name}'")
                continue
            if name in sections:
                report.err(where, f"section '### {name}' appears twice")
                continue
            order.append(name)
            if name in YAML_SECTIONS:
                blocks = YAML_BLOCK.findall(content)
                if len(blocks) != 1:
                    report.err(f"{where} {name}", f"expected exactly one ```yaml block, found {len(blocks)}")
                    sections[name] = None
                else:
                    sections[name] = _load_yaml(blocks[0], report, f"{where} {name}")
            else:
                sections[name] = content
        days.append({"day": day_no, "title": head.group(2).strip(), "meta": meta or {},
                     "sections": sections, "order": order, "raw": chunk})

    doc = {"path": str(path), "front": front, "days": days}
    report.doc = doc
    return doc


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def _nonempty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def _strings(value: Any):
    """Yield every string inside a YAML value."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)


def _as_list(answer: Any) -> List[str]:
    if isinstance(answer, list):
        return [str(a) for a in answer]
    return [str(answer)] if answer is not None else []


def expected_day_types(week: int) -> List[str]:
    if week % 4 == 0:
        return ["lesson", "lesson", "lesson", "review", "exam"]
    return ["lesson", "lesson", "lesson", "lesson", "review"]


def _check_text(report: Report, where: str, text: str) -> None:
    if PLACEHOLDER.search(text):
        report.err(where, f"placeholder text found: '{PLACEHOLDER.search(text).group(0)}'")
    if "<" in text or ">" in text:
        report.err(where, "contains '<' or '>' (not allowed; use → or words)")
    if LEGACY_MARKERS.search(text):
        report.warn(where, f"legacy marker found: '{LEGACY_MARKERS.search(text).group(0)}'")


def _check_items(report: Report, where: str, items: Any, day: int, prefix: str,
                 min_n: int, max_n: int, soft_range: Optional[tuple] = None) -> List[dict]:
    if not isinstance(items, list):
        report.err(where, "must be a YAML list of items")
        return []
    n = len(items)
    if n < min_n or n > max_n:
        report.err(where, f"{n} items (allowed {min_n}–{max_n})")
    elif soft_range and not (soft_range[0] <= n <= soft_range[1]):
        report.warn(where, f"{n} items (recommended {soft_range[0]}–{soft_range[1]})")

    id_pattern = re.compile(rf"^d{day:03d}-{prefix}\d{{2}}$")
    seen = set()
    good = []
    for i, item in enumerate(items, 1):
        loc = f"{where} #{i}"
        if not isinstance(item, dict):
            report.err(loc, "item must be a mapping")
            continue
        iid = str(item.get("id", ""))
        loc = f"{where} {iid or '#' + str(i)}"
        if not id_pattern.match(iid):
            report.err(loc, f"id must look like d{day:03d}-{prefix}01")
        if iid in seen:
            report.err(loc, "duplicate id")
        seen.add(iid)
        itype = item.get("type")
        if itype not in ITEM_TYPES:
            report.err(loc, f"unknown type '{itype}'")
            continue
        if item.get("skill") not in SKILLS:
            report.err(loc, f"skill must be one of {sorted(SKILLS)}")
        if itype != "match" and not _nonempty(item.get("prompt")):
            report.err(loc, "prompt is empty")
        answers = _as_list(item.get("answer"))

        if itype in {"mcq", "listen_mcq"}:
            options = item.get("options")
            if not isinstance(options, list) or not 3 <= len(options) <= 4:
                report.err(loc, "mcq needs 3–4 options")
            elif not answers or any(a not in [str(o) for o in options] for a in answers):
                report.err(loc, "answer must be one of the options")
        if itype == "true_false" and (len(answers) != 1 or answers[0] not in {"vrai", "faux"}):
            report.err(loc, "true_false answer must be 'vrai' or 'faux'")
        if itype == "fill_blank":
            if "____" not in str(item.get("prompt", "")):
                report.err(loc, "fill_blank prompt must contain ____")
            if not answers:
                report.err(loc, "answer missing")
        if itype in {"translate", "listen_write", "dictation", "rule", "read_answer", "speak_read"} and not answers:
            report.err(loc, "answer missing")
        if itype in {"listen_mcq", "listen_write", "dictation", "speak_read"} and not _nonempty(item.get("audio")):
            report.err(loc, "audio text missing")
        if itype == "reorder" and (not isinstance(item.get("tokens"), list) or not answers):
            report.err(loc, "reorder needs tokens (list) and answer")
        if itype == "match":
            pairs = item.get("pairs")
            if not isinstance(pairs, list) or not pairs or not all(isinstance(p, list) and len(p) == 2 for p in pairs):
                report.err(loc, "match needs pairs: [[left, right], ...]")
        if itype == "read_answer" and not _nonempty(item.get("text")):
            report.err(loc, "read_answer needs a text")
        if itype == "write_free":
            if not _nonempty(item.get("rubric")):
                report.err(loc, "write_free needs a rubric")
            if not _nonempty(item.get("model_answer")):
                report.err(loc, "write_free needs a model_answer")
        for s in _strings(item):
            _check_text(report, loc, s)
        good.append(item)
    return good


# ---------------------------------------------------------------------------
# Week validation
# ---------------------------------------------------------------------------

def validate_week(report: Report) -> None:
    doc = report.doc or {}
    front = doc.get("front", {})
    path = report.path

    week = front.get("week")
    if not isinstance(week, int) or not 1 <= week <= 156:
        report.err("front matter", "week must be an integer 1–156")
        return
    name_match = re.match(r"^Week_(\d{2,3})\.md$", path.name)
    if not name_match or int(name_match.group(1)) != week:
        report.err("file name", f"must be Week_{week:02d}.md")
    block = front.get("block")
    if block != (week - 1) // 4 + 1:
        report.err("front matter", f"block must be {(week - 1) // 4 + 1} for week {week}")
    for key in ("title", "target_proficiency"):
        if not _nonempty(front.get(key)):
            report.err("front matter", f"'{key}' is required")
    if not re.match(r"^(A1|A2|B1|B2)", str(front.get("syllabus_level", ""))):
        report.err("front matter", "syllabus_level must start with A1, A2, B1 or B2")
    if front.get("speaking_tier") not in (1, 2, 3):
        report.err("front matter", "speaking_tier must be 1, 2 or 3")
    if front.get("status") not in ("draft", "ready"):
        report.err("front matter", "status must be 'draft' or 'ready'")
    expected_days = list(range((week - 1) * 5 + 1, week * 5 + 1))
    if front.get("days") != expected_days:
        report.err("front matter", f"days must be {expected_days}")

    days = doc.get("days", [])
    found = [d["day"] for d in days]
    if found != expected_days:
        report.err("days", f"day headings found {found}, expected {expected_days}")

    types = expected_day_types(week)
    for pos, d in enumerate(days):
        validate_day(report, d, types[pos] if pos < len(types) else None)


def validate_day(report: Report, d: Dict[str, Any], expected_type: Optional[str]) -> None:
    day = d["day"]
    where = f"day {day:03d}"
    meta = d["meta"]
    sections = d["sections"]

    if meta.get("day") != day:
        report.err(where, "meta.day does not match the heading")
    dtype = meta.get("type")
    if dtype not in REQUIRED_SECTIONS:
        report.err(where, "meta.type must be lesson, review or exam")
        return
    if expected_type and dtype != expected_type:
        report.warn(where, f"type '{dtype}' but the week pattern expects '{expected_type}'")
    if not _nonempty(meta.get("title")):
        report.err(where, "meta.title is required")
    if dtype == "lesson":
        for key in ("grammar_topic", "can_do"):
            if not _nonempty(meta.get(key)):
                report.err(where, f"meta.{key} is required for lessons")
    for key in ("tags", "recycles"):
        for tag in meta.get(key) or []:
            if not isinstance(tag, str):
                report.err(where, f"meta.{key} entry {tag!r} is not a string "
                                  "(quote it: YAML reads on/off/yes/no as booleans)")

    for name in REQUIRED_SECTIONS[dtype]:
        if name not in sections:
            report.err(where, f"missing section '### {name}'")
    ranks = [SECTION_ORDER.index(n) for n in d["order"] if n in SECTION_ORDER]
    if ranks != sorted(ranks):
        report.warn(where, f"section order {d['order']} differs from the template")

    # prose checks outside fenced blocks
    prose = FENCED_BLOCK.sub("", d["raw"])
    _check_text(report, where, prose)
    for line in prose.splitlines():
        if line.count('"') % 2 == 1:
            report.warn(where, f"unbalanced double quote: {line.strip()[:70]}")
        if "❌" not in line:
            continue
        pair = MISTAKE_PAIR.search(line)
        if pair and _bare(pair.group(1)) == _bare(pair.group(2)):
            report.warn(where, f"❌ and ✅ show the same sentence: {line.strip()[:70]}")
        if any(CALLED_CORRECT.search(seg) for seg in MISTAKE_SEGMENT.findall(line)):
            report.warn(where, f"❌ marks a sentence the line calls correct: {line.strip()[:70]}")

    if "GRAMMAR" in sections:
        grammar = sections["GRAMMAR"] or ""
        for n in range(1, 6):
            if not re.search(rf"^#### {n}\.", grammar, re.MULTILINE):
                report.err(f"{where} GRAMMAR", f"missing part '#### {n}.'")
    if "TR NOTE" in sections:
        note = sections["TR NOTE"] or ""
        if not note.strip():
            report.err(f"{where} TR NOTE", "empty")
        elif len(note) > 700:
            report.warn(f"{where} TR NOTE", "longer than ~4 sentences")

    if "DIALOGUE" in sections and sections["DIALOGUE"] is not None:
        dlg = sections["DIALOGUE"]
        if not isinstance(dlg, dict) or not _nonempty(dlg.get("scene")) or not isinstance(dlg.get("lines"), list):
            report.err(f"{where} DIALOGUE", "needs 'scene' and a list of 'lines'")
        else:
            if dtype == "lesson" and len(dlg["lines"]) < 4:
                report.warn(f"{where} DIALOGUE", "fewer than 4 lines")
            for i, line in enumerate(dlg["lines"], 1):
                if not isinstance(line, dict) or line.get("voice") not in ("f", "m") or \
                        not _nonempty(line.get("fr")) or not _nonempty(line.get("en")) or \
                        not _nonempty(line.get("speaker")):
                    report.err(f"{where} DIALOGUE line {i}", "needs speaker, voice (f|m), fr, en")
            for s in _strings(dlg):
                _check_text(report, f"{where} DIALOGUE", s)

    if "VOCABULARY" in sections and sections["VOCABULARY"] is not None:
        validate_vocabulary(report, where, day, sections["VOCABULARY"])

    if "PRACTICE" in sections and sections["PRACTICE"] is not None:
        _check_items(report, f"{where} PRACTICE", sections["PRACTICE"], day, "p", 6, 15, (8, 12))

    if "QUIZ" in sections and sections["QUIZ"] is not None:
        items = _check_items(report, f"{where} QUIZ", sections["QUIZ"], day, "q", 5, 10, (6, 8))
        if items:
            skills = {i.get("skill") for i in items}
            if len(skills) < 3:
                report.warn(f"{where} QUIZ", f"only {len(skills)} skill(s); use at least 3")
            if sum(1 for i in items if i.get("type") in PRODUCTION_TYPES) < 2:
                report.warn(f"{where} QUIZ", "fewer than 2 production items")
            if sum(1 for i in items if i.get("type") == "rule") > 1:
                report.warn(f"{where} QUIZ", "more than 1 'rule' (metalinguistic) item")

    if "SPEAKING" in sections and sections["SPEAKING"] is not None:
        spk = sections["SPEAKING"]
        if not isinstance(spk, dict):
            report.err(f"{where} SPEAKING", "must be a YAML mapping")
        else:
            tier = spk.get("tier")
            if tier not in (1, 2, 3):
                report.err(f"{where} SPEAKING", "tier must be 1, 2 or 3")
            if spk.get("mode") not in SPEAKING_MODES:
                report.err(f"{where} SPEAKING", f"mode must be one of {sorted(SPEAKING_MODES)}")
            if not _nonempty(spk.get("scenario")):
                report.err(f"{where} SPEAKING", "scenario is required")
            if tier == 1 and not (isinstance(spk.get("reference"), list) and spk["reference"]):
                report.err(f"{where} SPEAKING", "tier 1 needs 'reference' sentences")
            if tier in (2, 3) and (not _nonempty(spk.get("goals")) or not _nonempty(spk.get("ai_role"))):
                report.err(f"{where} SPEAKING", "tier 2/3 needs 'goals' and 'ai_role'")
            for s in _strings(spk):
                _check_text(report, f"{where} SPEAKING", s)

    if "HOMEWORK" in sections and sections["HOMEWORK"] is not None:
        hw = sections["HOMEWORK"]
        if not isinstance(hw, dict) or hw.get("type") not in ("writing", "speaking") or not _nonempty(hw.get("prompt")):
            report.err(f"{where} HOMEWORK", "needs type (writing|speaking) and prompt")
        elif not _nonempty(hw.get("model_answer")):
            report.warn(f"{where} HOMEWORK", "no model_answer")
        else:
            n = count_words(str(hw["model_answer"]))
            lo, hi = hw.get("min_words"), hw.get("max_words")
            if (isinstance(lo, int) and n < lo) or (isinstance(hi, int) and n > hi):
                report.warn(f"{where} HOMEWORK", f"model_answer has {n} words, outside {lo}–{hi}")

    if "EXAM" in sections and sections["EXAM"] is not None:
        validate_exam(report, where, day, sections["EXAM"])


def validate_vocabulary(report: Report, where: str, day: int, vocab: Any) -> None:
    loc = f"{where} VOCABULARY"
    if not isinstance(vocab, list):
        report.err(loc, "must be a YAML list")
        return
    active = [v for v in vocab if isinstance(v, dict) and v.get("role", "active") == "active"]
    if len(active) != 5:
        report.err(loc, f"{len(active)} active words (need exactly 5)")
    expected_ids = [f"v{n:04d}" for n in range(5 * day - 4, 5 * day + 1)]
    ids = [str(v.get("id")) for v in active]
    if ids != expected_ids[: len(ids)] or len(ids) != 5:
        report.err(loc, f"active ids {ids} — expected {expected_ids}")
    for v in vocab:
        if not isinstance(v, dict):
            report.err(loc, "each word must be a mapping")
            continue
        wl = f"{loc} {v.get('id', v.get('fr', '?'))}"
        role = v.get("role", "active")
        if role not in ("active", "receptive"):
            report.err(wl, "role must be active or receptive")
        required = ["fr", "en"] + (["ipa", "pos", "example", "example_en"] if role == "active" else [])
        for key in required:
            if not _nonempty(v.get(key)):
                report.err(wl, f"'{key}' is required")
        if v.get("pos") is not None and v.get("pos") not in POS:
            report.err(wl, f"pos must be one of {sorted(POS)}")
        if v.get("pos") == "noun" and v.get("gender") not in GENDERS:
            report.err(wl, "nouns need gender m, f or m/f")
        ipa = str(v.get("ipa", ""))
        if role == "active" and ipa and re.search(r"[A-Z]|zh|oo|ah\b", ipa):
            report.warn(wl, f"IPA looks like an English respelling: '{ipa}'")
        for s in _strings(v):
            _check_text(report, wl, s)


def validate_exam(report: Report, where: str, day: int, exam: Any) -> None:
    loc = f"{where} EXAM"
    if not isinstance(exam, dict):
        report.err(loc, "must be a YAML mapping")
        return
    if exam.get("total_points") != 100:
        report.err(loc, "total_points must be 100")
    pass_rule = exam.get("pass") or {}
    if pass_rule.get("overall") != 50 or pass_rule.get("per_section_min") != 5:
        report.warn(loc, "pass rule should be overall 50 and per_section_min 5 (DELF rule)")
    sections = exam.get("sections")
    if not isinstance(sections, list):
        report.err(loc, "needs a list of sections")
        return
    codes = [s.get("code") for s in sections if isinstance(s, dict)]
    if codes != EXAM_SECTIONS:
        report.err(loc, f"sections must be {EXAM_SECTIONS} in that order, found {codes}")
    total = 0
    for s in sections:
        if not isinstance(s, dict):
            continue
        points = s.get("points", 0)
        total += points if isinstance(points, (int, float)) else 0
        items = s.get("items")
        sl = f"{loc} {s.get('code')}"
        if not isinstance(items, list) or not items:
            report.err(sl, "needs items")
            continue
        good = _check_items(report, sl, items, day, "q", 1, 40)
        item_points = sum(i.get("points", 0) for i in good if isinstance(i.get("points", 0), (int, float)))
        if any("points" not in i for i in good):
            report.err(sl, "every exam item needs 'points'")
        elif item_points != points:
            report.warn(sl, f"item points add up to {item_points}, section is worth {points}")
        if s.get("code") == "PO":
            for item in good:
                answers = _as_list(item.get("answer"))
                read_aloud = bool(answers) and _bare(str(item.get("audio") or "")) == _bare(answers[0])
                if not _nonempty(item.get("rubric")) or read_aloud:
                    report.warn(f"{sl} {item.get('id')}",
                                "PO must be graded as a speaking task: give a rubric, put the "
                                "examiner's words in 'audio' and the model answer in 'answer'")
    if total != 100:
        report.err(loc, f"section points add up to {total}, must be 100")


# ---------------------------------------------------------------------------
# Corpus checks and CLI
# ---------------------------------------------------------------------------

def _norm_word(fr: str) -> str:
    word = fr.strip().lower().replace("’", "'")
    return ARTICLE_PREFIX.sub("", word).strip()


def validate_corpus(reports: List[Report]) -> List[Issue]:
    issues: List[Issue] = []
    seen_ids: Dict[str, str] = {}
    seen_words: Dict[str, str] = {}
    for rep in reports:
        for d in (rep.doc or {}).get("days", []):
            vocab = d["sections"].get("VOCABULARY")
            if not isinstance(vocab, list):
                continue
            for v in vocab:
                if not isinstance(v, dict) or v.get("role", "active") != "active":
                    continue
                vid = str(v.get("id"))
                here = f"{rep.path.name} day {d['day']:03d}"
                if vid in seen_ids:
                    issues.append(Issue("E", here, f"vocabulary id {vid} already used in {seen_ids[vid]}"))
                seen_ids[vid] = here
                key = _norm_word(str(v.get("fr", "")))
                if key and key in seen_words:
                    issues.append(Issue("W", here, f"active word '{v.get('fr')}' already taught in {seen_words[key]}"))
                elif key:
                    seen_words[key] = here

    # one voice per character across the course (the audio pipeline maps voice → TTS voice)
    voices: Dict[str, Dict[str, List[str]]] = {}
    for rep in reports:
        for d in (rep.doc or {}).get("days", []):
            dlg = d["sections"].get("DIALOGUE")
            if not isinstance(dlg, dict):
                continue
            for line in dlg.get("lines") or []:
                if isinstance(line, dict) and line.get("speaker") and line.get("voice") in ("f", "m"):
                    voices.setdefault(str(line["speaker"]), {}).setdefault(line["voice"], []).append(
                        f"{rep.path.name} day {d['day']:03d}")
    for speaker, by_voice in voices.items():
        if len(by_voice) > 1:
            minority = min(by_voice, key=lambda v: len(by_voice[v]))
            majority = max(by_voice, key=lambda v: len(by_voice[v]))
            for here in sorted(set(by_voice[minority])):
                issues.append(Issue("W", here, f"{speaker} speaks with voice '{minority}' here "
                                               f"but '{majority}' everywhere else"))
    return issues


def write_vocab_index(reports: List[Report], out: Path) -> int:
    rows = []
    for rep in reports:
        for d in (rep.doc or {}).get("days", []):
            vocab = d["sections"].get("VOCABULARY")
            if isinstance(vocab, list):
                for v in vocab:
                    if isinstance(v, dict):
                        rows.append([v.get("id", ""), v.get("role", "active"), v.get("fr", ""), v.get("pos", ""),
                                     v.get("gender", "") or "", v.get("ipa", ""), v.get("en", ""), v.get("tr", ""),
                                     d["day"], rep.doc["front"].get("week", "")])
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "role", "fr", "pos", "gender", "ipa", "en", "tr", "day", "week"])
        writer.writerows(rows)
    return len(rows)


def collect_paths(args_paths: List[str]) -> List[Path]:
    targets = [Path(p) for p in args_paths] or [DEFAULT_DIR]
    files: List[Path] = []
    for t in targets:
        if t.is_dir():
            files.extend(sorted(p for p in t.glob("Week_*.md") if not p.name.startswith("_")))
        elif t.is_file():
            files.append(t)
        else:
            print(f"not found: {t}", file=sys.stderr)
    return files


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Validate v3 curriculum week files.")
    parser.add_argument("paths", nargs="*", help="files or directories (default: curriculum/weeks)")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument("--quiet", action="store_true", help="only print files with issues")
    parser.add_argument("--vocab-index", metavar="CSV", help="write a vocabulary index CSV")
    parser.add_argument("--dump-json", action="store_true", help="print the parsed structure as JSON")
    args = parser.parse_args(argv)

    files = collect_paths(args.paths)
    if not files:
        print("no week files found")
        return 1

    reports = []
    for path in files:
        rep = Report(path)
        parse_week_file(path, rep)
        validate_week(rep)
        reports.append(rep)

    corpus_issues = validate_corpus(reports) if len(reports) > 1 else []
    total_e = sum(r.errors for r in reports) + sum(1 for i in corpus_issues if i.level == "E")
    total_w = sum(r.warnings for r in reports) + sum(1 for i in corpus_issues if i.level == "W")

    for rep in reports:
        if args.quiet and not rep.issues:
            continue
        print(f"{rep.path.name}: {rep.errors} errors, {rep.warnings} warnings")
        for issue in rep.issues:
            print(issue)
    if corpus_issues:
        print("corpus:")
        for issue in corpus_issues:
            print(issue)

    if args.dump_json:
        dump = [{k: v for k, v in r.doc.items()} for r in reports]
        for d in dump:
            for day in d["days"]:
                day.pop("raw", None)
        print(json.dumps(dump, ensure_ascii=False, indent=2, default=str))

    if args.vocab_index:
        n = write_vocab_index(reports, Path(args.vocab_index))
        print(f"vocabulary index: {n} rows → {args.vocab_index}")

    print(f"TOTAL: {len(reports)} files, {total_e} errors, {total_w} warnings")
    return 1 if total_e or (args.strict and total_w) else 0


if __name__ == "__main__":
    sys.exit(main())

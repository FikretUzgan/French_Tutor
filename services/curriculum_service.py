"""v3 curriculum loader.

The single source of truth for the week format is ``tools/validate_curriculum.py``
(its ``parse_week_file`` is the reference parser).  This module only reuses it and
adds the lookups the API needs:

* ``available_weeks()``  -> front matter of every ``curriculum/weeks/Week_NN.md``
* ``week_detail(n)``     -> week + its days (titles only)
* ``day_payload(day)``   -> the JSON the lesson screen renders
* ``find_item(item_id)`` -> locate a PRACTICE / QUIZ / EXAM item
* ``exam_payload(day)``  -> the EXAM section with its sections flattened

Parsed weeks are cached by ``(path, mtime, size)`` so editing a file during a
session is picked up without a restart.
"""

from __future__ import annotations

import logging
import sys
import threading
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = ROOT / "tools"
WEEKS_DIR = ROOT / "curriculum" / "weeks"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import validate_curriculum as vc  # noqa: E402  (reference parser)

logger = logging.getLogger(__name__)

#: Canonical section order for display (framework section 7).
SECTION_ORDER: List[str] = list(vc.SECTION_ORDER)


class CurriculumNotFound(LookupError):
    """Raised when a week or day does not exist in the v3 curriculum."""


_cache: Dict[Tuple[str, int, int], Dict[str, Any]] = {}
_cache_lock = threading.Lock()


# ---------------------------------------------------------------------------
# Locating and parsing files
# ---------------------------------------------------------------------------

def week_path(week: int) -> Path:
    """Return the file path for a week number (may not exist)."""
    return WEEKS_DIR / f"Week_{week:02d}.md"


def day_to_week(day: int) -> int:
    """Day 141 -> week 29 (five study days per week)."""
    if day < 1:
        raise CurriculumNotFound(f"invalid day {day}")
    return (day - 1) // 5 + 1


def _cache_key(path: Path) -> Tuple[str, int, int]:
    stat = path.stat()
    return (str(path), int(stat.st_mtime_ns), stat.st_size)


def load_week_file(week: int) -> Dict[str, Any]:
    """Parse (and cache) ``Week_NN.md``.

    The returned document has the shape of ``parse_week_file`` plus
    ``report`` with the issues the validator would print, so the API can expose
    ``status`` honestly (a ``ready`` flag in front matter is not trusted blindly).
    """
    path = week_path(week)
    if not path.exists():
        raise CurriculumNotFound(f"week {week} is not written yet ({path.name})")

    key = _cache_key(path)
    with _cache_lock:
        cached = _cache.get(key)
    if cached is not None:
        return cached

    report = vc.Report(path)
    doc = vc.parse_week_file(path, report)
    vc.validate_week(report)
    doc["errors"] = [str(issue) for issue in report.issues if issue.level == "E"]
    doc["warnings"] = [str(issue) for issue in report.issues if issue.level == "W"]
    doc["week"] = week

    with _cache_lock:
        # drop stale entries for the same file
        for old_key in [k for k in _cache if k[0] == key[0] and k != key]:
            _cache.pop(old_key, None)
        _cache[key] = doc
    return doc


def _front_summary(doc: Dict[str, Any]) -> Dict[str, Any]:
    front = doc.get("front") or {}
    week = int(doc.get("week") or front.get("week") or 0)
    return {
        "week": week,
        "block": front.get("block"),
        "title": front.get("title", ""),
        "syllabus_level": front.get("syllabus_level", ""),
        "target_proficiency": front.get("target_proficiency", ""),
        "speaking_tier": front.get("speaking_tier"),
        "days": front.get("days") or [],
        "status": front.get("status", "draft"),
        "valid": not doc.get("errors"),
        "path": Path(doc.get("path", "")).name,
    }


# ---------------------------------------------------------------------------
# Week / day lookups
# ---------------------------------------------------------------------------

def available_week_numbers() -> List[int]:
    """Week numbers that actually have a ``curriculum/weeks/Week_NN.md`` file."""
    numbers: List[int] = []
    if not WEEKS_DIR.exists():
        return numbers
    for path in WEEKS_DIR.glob("Week_*.md"):
        if path.name.startswith("_"):
            continue
        part = path.stem.split("_")[-1]
        if part.isdigit():
            numbers.append(int(part))
    return sorted(set(numbers))


def available_weeks(include_invalid: bool = True) -> List[Dict[str, Any]]:
    """Front matter for every written week, in order."""
    weeks: List[Dict[str, Any]] = []
    for number in available_week_numbers():
        try:
            doc = load_week_file(number)
        except CurriculumNotFound:  # pragma: no cover - race with a delete
            continue
        summary = _front_summary(doc)
        if not include_invalid and not summary["valid"]:
            continue
        weeks.append(summary)
    return weeks


def week_detail(week: int) -> Dict[str, Any]:
    """Week front matter plus a light day list (for the week/day picker)."""
    doc = load_week_file(week)
    days = [
        {
            "day": d["day"],
            "title": d["title"],
            "type": (d.get("meta") or {}).get("type", "lesson"),
            "grammar_topic": (d.get("meta") or {}).get("grammar_topic"),
            "can_do": (d.get("meta") or {}).get("can_do"),
            "sections": [name for name in d["order"]],
            "tags": (d.get("meta") or {}).get("tags") or [],
        }
        for d in doc["days"]
    ]
    payload = _front_summary(doc)
    payload["days_detail"] = days
    payload["errors"] = doc.get("errors", [])
    payload["warnings"] = doc.get("warnings", [])
    return payload


def day_tags(day: int) -> List[str]:
    """The day's ``tags`` from its metadata (first one = main topic); ``[]`` if none."""
    try:
        _, day_doc = find_day(day)
    except CurriculumNotFound:
        return []
    return [str(tag) for tag in ((day_doc.get("meta") or {}).get("tags") or [])]


def vocab_id_to_day(card_id: str) -> int:
    """``v0701`` -> day 141 (day *d* owns ``v(5d-4)`` .. ``v(5d)``)."""
    text = str(card_id or "")
    if len(text) < 2 or text[0] != "v" or not text[1:].isdigit() or int(text[1:]) < 1:
        raise CurriculumNotFound(f"invalid vocabulary id {card_id!r}")
    return (int(text[1:]) + 4) // 5


def vocabulary_for_day(day: int) -> List[Dict[str, Any]]:
    """The active ``VOCABULARY`` entries (the ones with an ``id``) of one day.

    Receptive extras have no id and never become SRS cards. An unwritten day
    gives ``[]``.
    """
    try:
        _, day_doc = find_day(day)
    except CurriculumNotFound:
        return []
    entries = day_doc["sections"].get("VOCABULARY") or []
    return [
        dict(entry)
        for entry in entries
        if isinstance(entry, dict) and entry.get("id") and entry.get("role", "active") == "active"
    ]


def vocab_entry(card_id: str) -> Optional[Dict[str, Any]]:
    """The curriculum entry behind a card id, or ``None`` if it is gone."""
    try:
        day = vocab_id_to_day(card_id)
    except CurriculumNotFound:
        return None
    for entry in vocabulary_for_day(day):
        if entry["id"] == card_id:
            return {**entry, "day": day, "week": day_to_week(day)}
    return None


def homework_days() -> List[Dict[str, Any]]:
    """Every written day that has a ``HOMEWORK`` section, in day order.

    ``lesson_id`` is the key homework submissions are stored under (``v3-d141``).
    """
    days: List[Dict[str, Any]] = []
    for number in available_week_numbers():
        try:
            doc = load_week_file(number)
        except CurriculumNotFound:  # pragma: no cover - race with a delete
            continue
        for entry in doc["days"]:
            if "HOMEWORK" in (entry.get("order") or []):
                days.append(
                    {
                        "lesson_id": f"v3-d{entry['day']}",
                        "day": entry["day"],
                        "week": number,
                        "title": entry.get("title", ""),
                    }
                )
    return sorted(days, key=lambda item: item["day"])


def find_day(day: int) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Return ``(week_document, day_document)`` for a global day number."""
    week = day_to_week(day)
    doc = load_week_file(week)
    for entry in doc["days"]:
        if entry["day"] == day:
            return doc, entry
    raise CurriculumNotFound(f"day {day} is not in week {week}")


def _ordered_sections(day_doc: Dict[str, Any]) -> List[str]:
    names = list(day_doc.get("order") or [])
    known = [name for name in SECTION_ORDER if name in names]
    known += [name for name in names if name not in SECTION_ORDER]
    return known


def day_payload(day: int) -> Dict[str, Any]:
    """Structured JSON for the lesson screen (no ``raw`` markdown)."""
    try:
        from core.config import settings
    except Exception:  # pragma: no cover - settings always importable in the app
        settings = None

    doc, day_doc = find_day(day)
    front = doc.get("front") or {}
    meta = day_doc.get("meta") or {}

    sections = []
    for name in _ordered_sections(day_doc):
        data = day_doc["sections"].get(name)
        if data is None:
            continue
        sections.append(
            {
                "name": name,
                "kind": "yaml" if name in vc.YAML_SECTIONS else "prose",
                "data": data,
            }
        )

    items = collect_items(day_doc)
    return {
        "week": int(front.get("week") or doc.get("week") or 0),
        "block": front.get("block"),
        "week_title": front.get("title", ""),
        "syllabus_level": front.get("syllabus_level", ""),
        "target_proficiency": front.get("target_proficiency", ""),
        "speaking_tier": front.get("speaking_tier"),
        "status": front.get("status", "draft"),
        "day": day,
        "title": day_doc.get("title", meta.get("title", "")),
        "type": meta.get("type", "lesson"),
        "meta": meta,
        "sections": sections,
        "item_count": len(items),
        "item_ids": [item["id"] for item in items],
        "voices": {
            "f": getattr(settings, "TTS_VOICE_F", "fr-FR-DeniseNeural"),
            "m": getattr(settings, "TTS_VOICE_M", "fr-FR-HenriNeural"),
            "default": getattr(settings, "TTS_VOICE", "fr-FR-DeniseNeural"),
            "slow_rate": getattr(settings, "TTS_SLOW_RATE", "-15%"),
        },
        "exam": _exam_of(day_doc),
        "validation": {
            "path": Path(doc.get("path", "")).name,
            "errors": doc.get("errors", []),
            "warnings": doc.get("warnings", []),
        },
    }


def _exam_of(day_doc: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    exam = day_doc["sections"].get("EXAM")
    if not isinstance(exam, dict):
        return None
    flat_count = sum(
        len(section.get("items") or [])
        for section in (exam.get("sections") or [])
        if isinstance(section, dict)
    )
    return {
        "format": exam.get("format", ""),
        "total_points": exam.get("total_points"),
        "pass": exam.get("pass") or {},
        "sections": [
            {
                "code": section.get("code"),
                "points": section.get("points"),
                "item_ids": [item.get("id") for item in (section.get("items") or [])],
            }
            for section in (exam.get("sections") or [])
            if isinstance(section, dict)
        ],
        "item_count": flat_count,
    }


# ---------------------------------------------------------------------------
# Items
# ---------------------------------------------------------------------------

def _iter_items(day_doc: Dict[str, Any]) -> Iterable[Tuple[str, Dict[str, Any]]]:
    """Yield ``(section_label, item)`` for every graded item of a day."""
    sections = day_doc.get("sections") or {}

    for section_name in ("PRACTICE", "QUIZ"):
        block = sections.get(section_name)
        if isinstance(block, list):
            for item in block:
                if isinstance(item, dict):
                    yield section_name, item

    exam = sections.get("EXAM")
    if isinstance(exam, dict):
        for exam_section in exam.get("sections") or []:
            if not isinstance(exam_section, dict):
                continue
            code = exam_section.get("code") or "EXAM"
            for item in exam_section.get("items") or []:
                if isinstance(item, dict):
                    yield f"EXAM:{code}", item


def collect_items(day_doc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Every graded item of a day, flattened, with its section label."""
    items: List[Dict[str, Any]] = []
    for section_label, item in _iter_items(day_doc):
        enriched = dict(item)
        enriched["section"] = section_label
        enriched.setdefault("points", 1)
        items.append(enriched)
    return items


def find_item(item_id: str) -> Dict[str, Any]:
    """Locate an item by id across all written weeks.

    Item ids embed the day (``d141-p03``) so the day can be derived without a
    full scan; the helper falls back to scanning when the id is unexpected.
    """
    item_id = (item_id or "").strip()
    if not item_id:
        raise CurriculumNotFound("item_id is required")

    day = _day_from_item_id(item_id)
    if day is not None:
        try:
            _doc, day_doc = find_day(day)
        except CurriculumNotFound:
            day_doc = None
        if day_doc is not None:
            for section_label, item in _iter_items(day_doc):
                if str(item.get("id")) == item_id:
                    enriched = dict(item)
                    enriched["section"] = section_label
                    enriched["day"] = day
                    enriched.setdefault("points", 1)
                    return enriched

    # Fallback: scan every written week (only for hand-written / unexpected ids).
    for week in available_week_numbers():
        try:
            doc = load_week_file(week)
        except CurriculumNotFound:  # pragma: no cover
            continue
        for day_doc in doc["days"]:
            for section_label, item in _iter_items(day_doc):
                if str(item.get("id")) == item_id:
                    enriched = dict(item)
                    enriched["section"] = section_label
                    enriched["day"] = day_doc["day"]
                    enriched.setdefault("points", 1)
                    return enriched
    raise CurriculumNotFound(f"item {item_id!r} not found")


def _day_from_item_id(item_id: str) -> Optional[int]:
    if len(item_id) > 1 and item_id[0] in "dD" and item_id[1:4].isdigit():
        return int(item_id[1:4])
    return None


def exam_payload(day: int) -> Dict[str, Any]:
    """The EXAM block of a day, flattened with concrete item objects."""
    _doc, day_doc = find_day(day)
    exam = day_doc["sections"].get("EXAM")
    if not isinstance(exam, dict):
        raise CurriculumNotFound(f"day {day} has no EXAM section")

    sections = []
    for section in exam.get("sections") or []:
        if not isinstance(section, dict):
            continue
        code = section.get("code")
        items = []
        for item in section.get("items") or []:
            if not isinstance(item, dict):
                continue
            enriched = dict(item)
            enriched["section"] = f"EXAM:{code}"
            items.append(enriched)
        sections.append(
            {
                "code": code,
                "points": section.get("points"),
                "items": items,
            }
        )
    return {
        "day": day,
        "format": exam.get("format", ""),
        "total_points": exam.get("total_points", 100),
        "pass": exam.get("pass") or {},
        "sections": sections,
    }


def clear_cache() -> None:
    """Drop the parsed-week cache (used by tests)."""
    with _cache_lock:
        _cache.clear()

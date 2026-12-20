"""Levels, lesson-day completion and the gate between levels (plan phase 5.5).

Everything here follows the lesson *sequence*, never the calendar:

* inside an unlocked level any lesson day can be opened in any order, so a
  learner may skip ahead, do several days in one sitting or go back to repeat;
* a day, once complete, stays complete - repeating only adds attempts;
* progress is computed from stored attempts (the client cannot set it).

A lesson day is complete when (K13)
  1. every auto-graded PRACTICE and QUIZ item was attempted at least once,
  2. at least 70 % of the QUIZ items were answered correctly at some point,
  3. a SPEAKING section, if there is one, has a scored recording - or was
     skipped because there is no microphone (a skip does not block progress).
An exam day is complete once its exam was submitted.

Gate: a level is locked while a *fully written* earlier level (from the chosen
starting level on) that has an **authored exam** has not been passed. A level
whose lessons are not all written yet cannot be examined, and a level without an
exam file cannot be passed at all; neither of them blocks the next level, so the
course never dead-ends while it is being built. As the content is written and the
exams are authored, the gates start to bind on their own.
"""

from __future__ import annotations

import logging
import sqlite3
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import yaml

import db_core
import db_curriculum
import db_levels
from services import answer_check, curriculum_service

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
LEVELS_FILE = ROOT / "curriculum" / "levels.yaml"
EXAMS_DIR = ROOT / "curriculum" / "exams"

QUIZ_PASS_RATIO = 0.7
DAYS_PER_WEEK = 5

#: ``level status`` values
SKIPPED = "skipped"        # below the level the learner started at
PASSED = "passed"
LOCKED = "locked"
IN_PROGRESS = "in_progress"
AVAILABLE = "available"


class LevelError(Exception):
    """Base class for level problems the API turns into HTTP errors."""


class UnknownLevel(LevelError):
    pass


class LevelLocked(LevelError):
    """The level (or the day in it) is behind a level exam that was not passed."""

    def __init__(self, level: str, required: str):
        super().__init__(f"{level} is locked until {required} is passed")
        self.level = level
        self.required = required


class DaysIncomplete(LevelError):
    def __init__(self, remaining: int, total: int):
        super().__init__(f"{remaining} of {total} lesson days are not complete")
        self.remaining = remaining
        self.total = total


class ExamUnavailable(LevelError):
    """The level exam has not been authored yet."""


@dataclass(frozen=True)
class Level:
    code: str
    title: str
    first_week: int
    last_week: int
    exam: str
    note: str = ""

    @property
    def first_day(self) -> int:
        return (self.first_week - 1) * DAYS_PER_WEEK + 1

    @property
    def last_day(self) -> int:
        return self.last_week * DAYS_PER_WEEK

    @property
    def total_days(self) -> int:
        return self.last_day - self.first_day + 1

    def contains_day(self, day: int) -> bool:
        return self.first_day <= day <= self.last_day


# ---------------------------------------------------------------------------
# Level map
# ---------------------------------------------------------------------------

_cache: Dict[str, Any] = {"key": None, "levels": []}
_lock = threading.Lock()


def load_levels() -> List[Level]:
    """The levels of ``curriculum/levels.yaml`` in course order (cached by mtime)."""
    stat = LEVELS_FILE.stat()
    key = (int(stat.st_mtime_ns), stat.st_size)
    with _lock:
        if _cache["key"] == key:
            return _cache["levels"]
        data = yaml.safe_load(LEVELS_FILE.read_text(encoding="utf-8")) or {}
        levels = [
            Level(
                code=str(entry["code"]),
                title=str(entry.get("title", entry["code"])),
                first_week=int(entry["weeks"][0]),
                last_week=int(entry["weeks"][1]),
                exam=str(entry.get("exam", "")),
                note=str(entry.get("note", "")),
            )
            for entry in data.get("levels", [])
        ]
        _cache.update(key=key, levels=levels)
        return levels


def get_level(code: str) -> Level:
    for level in load_levels():
        if level.code == code:
            return level
    raise UnknownLevel(code)


def level_index(code: str) -> int:
    return [level.code for level in load_levels()].index(get_level(code).code)


def level_of_day(day: int) -> Optional[Level]:
    return next((level for level in load_levels() if level.contains_day(day)), None)


def level_of_week(week: int) -> Optional[Level]:
    return level_of_day((week - 1) * DAYS_PER_WEEK + 1)


def valid_weeks() -> List[Dict[str, Any]]:
    """Front matter of every written week that passes validation."""
    return [week for week in curriculum_service.available_weeks() if week.get("valid")]


def written_days(level: Level, weeks: Optional[List[Dict[str, Any]]] = None) -> Set[int]:
    """Days of the level that exist in a valid week file."""
    days: Set[int] = set()
    for week in valid_weeks() if weeks is None else weeks:
        if level.first_week <= week["week"] <= level.last_week:
            days.update(d for d in week.get("days") or [] if level.contains_day(d))
    return days


def is_fully_written(level: Level, weeks: Optional[List[Dict[str, Any]]] = None) -> bool:
    return len(written_days(level, weeks)) >= level.total_days


def exam_file(level: Level) -> Path:
    return EXAMS_DIR / f"{level.exam}.yaml"


# ---------------------------------------------------------------------------
# Learner settings
# ---------------------------------------------------------------------------

def _setting(key: str) -> str:
    """An app setting, or ``""`` before the settings table exists (fresh database)."""
    try:
        return db_core.get_app_setting(key)
    except sqlite3.OperationalError:
        return ""


def starting_level() -> str:
    """The level the learner chose at first launch (A1.1 when never chosen)."""
    code = _setting("starting_level")
    try:
        return get_level(code).code if code else load_levels()[0].code
    except UnknownLevel:
        return load_levels()[0].code


def current_level() -> str:
    code = _setting("current_level")
    try:
        return get_level(code).code if code else starting_level()
    except UnknownLevel:
        return starting_level()


def set_current_level(code: str) -> None:
    db_core.set_app_setting("current_level", get_level(code).code)


def next_level(code: str) -> Optional[Level]:
    """The level that follows ``code`` in the course, if there is one."""
    ordered = load_levels()
    index = level_index(code)
    return ordered[index + 1] if index + 1 < len(ordered) else None


def advance_after_pass(code: str, *, transaction: sqlite3.Connection | None = None) -> Optional[str]:
    """Open the next level after a passed exam and return its code.

    The active level only moves forward: passing an exam of a level the learner
    has already left (review) never pulls them back down. The last level has no
    successor, so nothing changes there.
    """
    following = next_level(code)
    if following is None:
        return None
    if level_index(code) < level_index(current_level()):
        return None
    db_core.set_app_setting("current_level", following.code, transaction=transaction)
    return following.code


# ---------------------------------------------------------------------------
# Day completion (K13)
# ---------------------------------------------------------------------------

@dataclass
class Snapshot:
    """The learner's stored evidence, read once and reused for many days."""

    items: Dict[int, Dict[str, Dict[str, int]]]
    marks: Dict[int, Set[str]]
    exams: Set[int]

    @classmethod
    def load(cls, user_id: int = 1) -> "Snapshot":
        return cls(
            items=db_curriculum.item_progress(user_id),
            marks=db_curriculum.day_marks(user_id),
            exams=db_curriculum.exam_days(user_id),
        )


def day_state(day: int, snap: Snapshot) -> Dict[str, Any]:
    """Completion details of one lesson day."""
    try:
        _doc, day_doc = curriculum_service.find_day(day)
    except curriculum_service.CurriculumNotFound:
        return {"day": day, "written": False, "completed": False}

    meta = day_doc.get("meta") or {}
    day_type = meta.get("type", "lesson")
    state: Dict[str, Any] = {"day": day, "written": True, "type": day_type}

    if day_type == "exam" or "EXAM" in (day_doc.get("sections") or {}):
        submitted = day in snap.exams
        state.update(exam_submitted=submitted, completed=submitted)
        return state

    item_ids: Dict[str, List[str]] = {"PRACTICE": [], "QUIZ": []}
    for item in curriculum_service.collect_items(day_doc):
        if item["section"] in item_ids and item.get("type") in answer_check.AUTO_GRADED:
            item_ids[item["section"]].append(str(item.get("id")))
    progress = snap.items.get(day, {})
    practice = item_ids["PRACTICE"]
    quiz = item_ids["QUIZ"]
    practice_remaining = [item_id for item_id in practice if not progress.get(item_id, {}).get("attempts")]
    quiz_remaining = [item_id for item_id in quiz if not progress.get(item_id, {}).get("attempts")]
    quiz_retry = [item_id for item_id in quiz if not progress.get(item_id, {}).get("ever_correct")]
    practice_attempted = len(practice) - len(practice_remaining)
    quiz_attempted = len(quiz) - len(quiz_remaining)
    quiz_correct = len(quiz) - len(quiz_retry)
    quiz_score = round(quiz_correct / len(quiz), 3) if quiz else None
    quiz_ok = quiz_score is None or quiz_score >= QUIZ_PASS_RATIO

    marks = snap.marks.get(day, set())
    if "SPEAKING" not in (day_doc.get("sections") or {}):
        speaking = "not_required"
    elif db_curriculum.MARK_SPEAKING_DONE in marks:
        speaking = "done"
    elif db_curriculum.MARK_SPEAKING_SKIPPED in marks:
        speaking = "skipped"
    else:
        speaking = "missing"

    state.update(
        items_total=len(practice) + len(quiz),
        items_attempted=practice_attempted + quiz_attempted,
        missing_item_ids=practice_remaining + quiz_remaining,
        practice_total=len(practice),
        practice_attempted=practice_attempted,
        next_practice_item=next(iter(practice_remaining), None),
        quiz_total=len(quiz),
        quiz_attempted=quiz_attempted,
        next_quiz_item=next(iter(quiz_remaining), None),
        next_quiz_retry=next(iter(quiz_retry), None),
        quiz_correct=quiz_correct,
        quiz_score=quiz_score,
        quiz_pass_ratio=QUIZ_PASS_RATIO,
        quiz_ok=quiz_ok,
        speaking=speaking,
        completed=not practice_remaining and not quiz_remaining and quiz_ok and speaking != "missing",
    )
    return state


def level_days(level: Level, snap: Snapshot) -> List[Dict[str, Any]]:
    """State of every day of the level (unwritten days included)."""
    return [day_state(day, snap) for day in range(level.first_day, level.last_day + 1)]


def level_progress(level: Level, snap: Snapshot) -> Dict[str, Any]:
    days = level_days(level, snap)
    completed = sum(1 for d in days if d["completed"])
    written = sum(1 for d in days if d["written"])
    return {
        "completed_days": completed,
        "total_days": level.total_days,
        "written_days": written,
        "remaining_days": level.total_days - completed,
        "percent": round(100 * completed / level.total_days, 1),
    }


# ---------------------------------------------------------------------------
# Status and the gate
# ---------------------------------------------------------------------------

def blocking_level(code: str, passed: Dict[str, Dict[str, Any]]) -> Optional[str]:
    """The earliest level, from the starting level on, that stands in front of
    ``code`` (``None`` when the way is clear).

    A level blocks only when both conditions hold: every one of its lesson days
    is written, and its exam is authored. A level without an exam file cannot be
    passed, so locking the next level behind it would be a dead end (this is the
    situation while a level is still being written or its exam is still to be
    built).
    """
    levels = load_levels()
    target = level_index(code)
    weeks: Optional[List[Dict[str, Any]]] = None
    for index in range(level_index(starting_level()), target):
        level = levels[index]
        if passed.get(level.code, {}).get("passed"):
            continue
        if not exam_file(level).exists():
            # No paper can be taken, so this level must not hold the next one.
            continue
        if weeks is None:  # only read the week files when a gate could bind
            weeks = valid_weeks()
        if is_fully_written(level, weeks):
            return level.code
    return None


def level_status(code: str, passed: Dict[str, Dict[str, Any]], progress: Optional[Dict[str, Any]] = None,
                 attempted: bool = False) -> Tuple[str, Optional[str]]:
    """``(status, blocked_by)`` for one level."""
    if passed.get(code, {}).get("passed"):
        return PASSED, None
    blocker = blocking_level(code, passed)
    if blocker:
        return LOCKED, blocker
    if level_index(code) < level_index(starting_level()):
        return SKIPPED, None
    if attempted or (progress and progress["completed_days"]):
        return IN_PROGRESS, None
    return AVAILABLE, None


def require_day_allowed(day: int, user_id: int = 1) -> None:
    """Server-side lock: raise ``LevelLocked`` for a day behind an unpassed level exam."""
    level = level_of_day(day)
    if level is None:
        return
    blocker = blocking_level(level.code, db_levels.get_all(user_id))
    if blocker:
        raise LevelLocked(level.code, blocker)


@dataclass(frozen=True)
class Focus:
    """Where the learner is: the first written-but-unfinished day of their level.

    The Speaking and Vocabulary tabs used to work on their own (a random
    role-play, a deck seeded from whatever day had been touched), which is why
    an A1 learner was offered a bank scene and week-29 words.
    """

    level: str
    level_title: str
    week: int
    day: int
    week_title: str

    def as_dict(self) -> Dict[str, Any]:
        return {
            "level": self.level,
            "level_title": self.level_title,
            "week": self.week,
            "day": self.day,
            "week_title": self.week_title,
        }


def current_focus(user_id: int = 1) -> Focus:
    """The lesson the learner is working on.

    The *level* decides (that is the choice made in the Levels tab), and inside
    that level the first day that is written but not finished. Stray attempts
    from older exploration (week 29, week 32 in the deck of an A1 learner) must
    not move the focus.
    """
    snap = Snapshot.load(user_id)
    level = get_level(current_level())
    day = level.first_day
    for candidate in range(level.first_day, level.last_day + 1):
        state = day_state(candidate, snap)
        if not state.get("written"):
            continue
        if not state.get("completed"):
            day = candidate
            break

    week = (day - 1) // DAYS_PER_WEEK + 1
    try:
        week_title = str(curriculum_service.week_detail(week).get("title") or "")
    except curriculum_service.CurriculumNotFound:
        week_title = ""
    return Focus(
        level=level.code,
        level_title=level.title,
        week=week,
        day=day,
        week_title=week_title,
    )


def _first_written_day(level: Level, snap: Snapshot) -> int:
    for day in range(level.first_day, level.last_day + 1):
        if day_state(day, snap).get("written"):
            return day
    return level.first_day


def current_week(user_id: int = 1) -> int:
    """Shorthand for the week of :func:`current_focus`."""
    return current_focus(user_id).week


def require_week_allowed(week: int, user_id: int = 1) -> None:
    require_day_allowed((week - 1) * DAYS_PER_WEEK + 1, user_id)


def overview(user_id: int = 1) -> Dict[str, Any]:
    """Everything the level screen shows."""
    snap = Snapshot.load(user_id)
    passed = db_levels.get_all(user_id)
    started = starting_level()
    current = current_level()

    cards = []
    for level in load_levels():
        progress = level_progress(level, snap)
        attempted = any(
            snap.items.get(day) for day in range(level.first_day, level.last_day + 1)
        )
        status, blocked_by = level_status(level.code, passed, progress, attempted)
        result = passed.get(level.code, {})
        cards.append(
            {
                "code": level.code,
                "title": level.title,
                "note": level.note,
                "weeks": [level.first_week, level.last_week],
                "days": [level.first_day, level.last_day],
                "status": status,
                "blocked_by": blocked_by,
                "fully_written": progress["written_days"] >= level.total_days,
                "progress": progress,
                "exam": {
                    "eligible": progress["completed_days"] >= level.total_days,
                    "remaining_days": progress["remaining_days"],
                    "available": exam_file(level).exists(),
                    "attempts": result.get("attempts", 0),
                    "best_score": result.get("best_score"),
                    "passed_at": result.get("passed_at"),
                },
            }
        )
    return {"starting_level": started, "current_level": current, "levels": cards}


def exam_gate(code: str, user_id: int = 1) -> Level:
    """Raise unless the level exam may be taken now; returns the level otherwise.

    Order of checks: level lock, then "every lesson day complete" (K8), then
    "the exam exists".
    """
    level = get_level(code)
    passed = db_levels.get_all(user_id)
    blocker = blocking_level(level.code, passed)
    if blocker:
        raise LevelLocked(level.code, blocker)

    progress = level_progress(level, Snapshot.load(user_id))
    if progress["completed_days"] < level.total_days:
        raise DaysIncomplete(progress["remaining_days"], level.total_days)
    if not exam_file(level).exists():
        raise ExamUnavailable(level.code)
    return level

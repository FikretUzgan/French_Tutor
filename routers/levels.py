"""Level routes: the level screen, starting a level and the level exam.

* ``GET  /api/levels``                    - every level with status, progress and exam state
* ``GET  /api/levels/{code}/days``        - completion state of each lesson day of a level
* ``POST /api/levels/{code}/start``       - make an open level the active one
* ``GET  /api/levels/{code}/exam``        - the generated level exam (gated, see below)
* ``POST /api/levels/{code}/exam/submit`` - grade it; a pass opens the next level

The paper is built by ``services.exam_items`` from the level definition
(``curriculum/exams/Level_A21.yaml`` + ``curriculum/exams/data/<level>/``). The
same seed is rebuilt for grading, so no paper state is stored between GET and
POST; the answers never reach the client.

Errors carry a machine-readable ``detail.code``:

* ``level_locked``    (403) - an earlier, fully written level exam is not passed (``required``)
* ``days_incomplete`` (403) - the exam opens only when every lesson day is complete
* ``exam_unavailable``(404) - the level exam is not authored yet
* ``exam_incomplete`` (409) - the definition exists but its data cannot fill a quota
* ``exam_empty``      (409) - the paper has no items, so there is nothing to grade

Day, week and exam endpoints of the curriculum use ``guard_day`` / ``guard_week``
so the lock holds on the server, not only in the UI.
"""

from __future__ import annotations

import logging
import sqlite3
from typing import Any, Dict, List, NoReturn

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.database import write_connection
import db_curriculum
import db_exam_items
import db_levels
from services import exam_grading, exam_items, levels, progress_sync, weakness

router = APIRouter()
logger = logging.getLogger(__name__)


def _raise(exc: levels.LevelError) -> NoReturn:
    if isinstance(exc, levels.LevelLocked):
        raise HTTPException(
            status_code=403,
            detail={"code": "level_locked", "level": exc.level, "required": exc.required,
                    "message": f"Pass the {exc.required} level exam first."},
        ) from exc
    if isinstance(exc, levels.DaysIncomplete):
        raise HTTPException(
            status_code=403,
            detail={"code": "days_incomplete", "remaining": exc.remaining, "total": exc.total,
                    "message": f"{exc.remaining} of {exc.total} lesson days are still open."},
        ) from exc
    if isinstance(exc, levels.ExamUnavailable):
        raise HTTPException(
            status_code=404,
            detail={"code": "exam_unavailable", "message": "This level exam is not available yet."},
        ) from exc
    raise HTTPException(status_code=404, detail={"code": "unknown_level", "message": str(exc)}) from exc


def guard_day(day: int, user_id: int = 1) -> None:
    """403 ``level_locked`` for a lesson day behind an unpassed level exam."""
    try:
        levels.require_day_allowed(day, user_id)
    except levels.LevelError as exc:
        _raise(exc)


def guard_week(week: int, user_id: int = 1) -> None:
    try:
        levels.require_week_allowed(week, user_id)
    except levels.LevelError as exc:
        _raise(exc)


# ---------------------------------------------------------------------------
# Exam paper
# ---------------------------------------------------------------------------

def _grade_open_item(item: Dict[str, Any], answer: Any, *, level: str = ""):
    """Module-level hook so tests can replace LLM grading for a level exam."""
    return exam_grading.grade_open_item(item, answer, level=level)


class LevelExamSubmitRequest(BaseModel):
    attempt: int = Field(ge=1)
    answers: Dict[str, Any] = Field(default_factory=dict)
    user_id: int = 1
    record: bool = True


def _attempt_number(level_code: str, user_id: int) -> int:
    """The attempt being served: finished attempts + 1 (the seed's second half)."""
    row = db_levels.get_all(user_id).get(level_code, {})
    return int(row.get("attempts") or 0) + 1


def _build_paper(level: levels.Level, user_id: int) -> Dict[str, Any]:
    """Rebuild the paper of the current attempt; the seed is the only state."""
    try:
        return exam_items.build_exam(
            level.code,
            _attempt_number(level.code, user_id),
            exam_path=levels.exam_file(level),
            exclude=db_exam_items.recent_fingerprints(
                level.code, user_id, exam_items.MAX_REUSE_ATTEMPTS
            ),
        )
    except exam_items.QuotaNotMet as exc:
        logger.error("Level exam %s cannot fill its quotas: %s", level.code, exc)
        raise HTTPException(
            status_code=409,
            detail={
                "code": "exam_incomplete",
                "message": "This level exam cannot be generated from its data yet.",
                "family": exc.family,
                "type": exc.item_type,
                "needed": exc.needed,
                "found": exc.found,
            },
        ) from exc
    except exam_items.ExamPipelineError as exc:
        logger.error("Level exam %s is not usable: %s", level.code, exc)
        raise HTTPException(
            status_code=409,
            detail={"code": "exam_incomplete", "message": str(exc)},
        ) from exc


def _review_suggestions(user_id: int) -> List[Dict[str, Any]]:
    """Weak topics to repeat after a failed level exam (same policy as a block exam)."""
    try:
        return weakness.review_suggestions(user_id=user_id)
    except Exception as exc:  # noqa: BLE001 - suggestions are never fatal
        logger.warning("Could not compute review suggestions: %s", exc)
        return []


@router.get("/api/levels")
def list_levels(user_id: int = 1) -> Dict[str, Any]:
    return levels.overview(user_id)


@router.get("/api/levels/{code}/days")
def level_days(code: str, user_id: int = 1) -> Dict[str, Any]:
    try:
        level = levels.get_level(code)
        passed = db_levels.get_all(user_id)
        blocker = levels.blocking_level(level.code, passed)
    except levels.LevelError as exc:
        _raise(exc)
    if blocker:
        _raise(levels.LevelLocked(level.code, blocker))
    snap = levels.Snapshot.load(user_id)
    return {
        "code": level.code,
        "days": levels.level_days(level, snap),
        "progress": levels.level_progress(level, snap),
    }


@router.post("/api/levels/{code}/start")
async def start_level(code: str, user_id: int = 1) -> Dict[str, Any]:
    """Make an open level the active one (the screen's Start / Continue button)."""
    try:
        level = levels.get_level(code)
        blocker = levels.blocking_level(level.code, db_levels.get_all(user_id))
    except levels.LevelError as exc:
        _raise(exc)
    if blocker:
        _raise(levels.LevelLocked(level.code, blocker))
    levels.set_current_level(level.code)
    return {"success": True, "current_level": level.code}


def _check_attempt(submitted: int, current: int) -> None:
    if submitted != current:
        raise HTTPException(status_code=409, detail={
            "code": "stale_attempt",
            "message": "This attempt has already changed. Reopen the level exam.",
        })


def _save_submission(level: levels.Level, request: LevelExamSubmitRequest,
                     paper: Dict[str, Any], result: Dict[str, Any]) -> None:
    """Commit all effects together. Never hold a DB lock during LLM grading."""
    user_id = request.user_id
    items = {i["id"]: i for section in paper["sections"] for i in section["items"]}
    with write_connection() as conn:
        # Another tab may have finished the same attempt while grading ran.
        conn.execute("BEGIN IMMEDIATE")
        previous = conn.execute(
            "SELECT * FROM level_progress WHERE user_id = ? AND level_code = ?",
            (user_id, level.code),
        ).fetchone()
        _check_attempt(request.attempt, previous["attempts"] + 1 if previous else 1)

        for row in exam_grading.graded_items(result):
            item = items[row["item_id"]]
            db_curriculum.record_attempt(
                week=0, day=0, item_id=row["item_id"],
                item_type=str(row.get("type") or ""), skill=str(item.get("skill") or ""),
                section=f"EXAM:{row['section']}", answer=request.answers.get(row["item_id"]),
                correct=row.get("status") == "correct",
                almost_correct=bool(row.get("almost_correct")), user_id=user_id, transaction=conn,
            )
        result["result_id"] = db_curriculum.save_exam_result(
            week=0, day=0, level_code=level.code,
            total_points=result["total_points"], earned_points=result["earned_points"],
            pending_points=result["pending_points"], passed=result["passed"],
            completed=result["completed"],
            section_scores={
                section["code"]: {key: section[key] for key in ("points", "earned", "pending")}
                for section in result["sections"]
            },
            answers=request.answers, user_id=user_id, transaction=conn,
        )
        if not result["completed"]:
            result["level_progress"] = dict(previous) if previous else {
                "attempts": 0, "best_score": None, "passed": 0, "passed_at": None,
            }
            return

        result["level_progress"] = db_levels.record_exam(
            level.code, result["earned_points"], result["passed"],
            result_id=result["result_id"], user_id=user_id, transaction=conn,
        )
        db_exam_items.record_use(
            level.code, request.attempt, paper["fingerprints"].values(), user_id, transaction=conn,
        )
        if result["passed"]:
            following = levels.next_level(level.code)
            result["next_level"] = following.code if following else None
            result["advanced_to"] = levels.advance_after_pass(level.code, transaction=conn)


@router.post("/api/levels/{code}/exam/submit")
def submit_level_exam(code: str, request: LevelExamSubmitRequest) -> Dict[str, Any]:
    """Grade the level exam; only a completed *and* passed paper opens the next level.

    The paper is regenerated from the same seed as ``GET .../exam``; the client
    only sends its answers. A half-graded paper (PE/PO pending without an LLM)
    changes nothing: no attempt is counted and the level stays closed, so the
    learner finishes the same paper on the retry.
    """
    try:
        level = levels.exam_gate(code, request.user_id)
    except levels.LevelError as exc:
        _raise(exc)

    paper = _build_paper(level, request.user_id)
    _check_attempt(request.attempt, paper["attempt"])
    valid_ids = {item["id"] for section in paper["sections"] for item in section["items"]}
    if request.answers.keys() - valid_ids:
        raise HTTPException(status_code=409, detail={
            "code": "wrong_paper", "message": "These answers belong to another paper. Reopen the exam."
        })
    if not any(section.get("items") for section in paper["sections"]):
        raise HTTPException(
            status_code=409,
            detail={"code": "exam_empty", "message": "This level exam has no items yet."},
        )

    graded = exam_grading.grade_exam(
        paper, request.answers, level=level.code, grade_open=_grade_open_item
    )
    attempt = int(paper["attempt"])
    result: Dict[str, Any] = {
        "level": level.code,
        "exam": level.exam,
        "attempt": attempt,
        "seed": paper["seed"],
        **graded,
    }

    if request.record:
        try:
            _save_submission(level, request, paper, result)
        except sqlite3.Error as exc:
            logger.exception("Could not save level exam for %s", level.code)
            raise HTTPException(status_code=503, detail={
                "code": "save_failed", "message": "The exam could not be saved. Please submit again."
            }) from exc
        if result["completed"]:  # a pending paper is not an exam end yet
            progress_sync.level_exam_done(level.code, bool(result["passed"]),
                                          result["earned_points"], result["total_points"])

    result["review_suggestions"] = _review_suggestions(request.user_id)
    result["current_level"] = levels.current_level()
    return result


@router.get("/api/levels/{code}/exam")
def level_exam(code: str, user_id: int = 1) -> Dict[str, Any]:
    """The level exam. Opens only when every lesson day of the level is complete.

    The paper is generated for the attempt being served (``attempts + 1``); the
    items of the last three finished attempts are avoided, so a retake asks new
    questions while covering the same tags.
    """
    try:
        level = levels.exam_gate(code, user_id)
    except levels.LevelError as exc:
        _raise(exc)
    paper = _build_paper(level, user_id)
    return {
        **exam_items.public_paper(paper),
        "code": level.code,
        "exam": level.exam,
        "available": True,
    }

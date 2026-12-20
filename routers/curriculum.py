"""Curriculum routes for the v3 format (IS_PLANI.md §4.0, phase 1).

Read side:

* ``GET /api/curriculum/weeks``          - written weeks + status
* ``GET /api/curriculum/week/{week}``    - one week with its five days
* ``GET /api/curriculum/day/{day}``      - everything the lesson screen renders
* ``GET /api/curriculum/exam/{day}``     - the EXAM block, items flattened

Grading side:

* ``POST /api/curriculum/check``         - answer one item (server-side check)
* ``POST /api/curriculum/exam/submit``   - grade a whole exam (CO/CE auto)
* ``GET  /api/curriculum/attempts``      - stored attempts / accuracy for a day
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

import db_curriculum
from routers.levels import guard_day, guard_week
from services import (
    answer_check,
    curriculum_service,
    exam_grading,
    grading,
    levels,
    progress_sync,
    vocab_practice,
    weakness,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def _level_for_day(day: Any) -> str:
    """The week's ``syllabus_level`` (e.g. ``A2``) for prompt calibration."""
    try:
        week = curriculum_service.day_to_week(int(day))
        return str(curriculum_service.week_detail(week).get("syllabus_level") or "")
    except Exception:  # noqa: BLE001 - level is a hint, never fatal
        return ""


def _grade_open_item(item: Dict[str, Any], answer: Any, *, level: str = "") -> Optional[Dict[str, Any]]:
    """Grade a pending (open) item with the LLM; ``None`` when unavailable."""
    return exam_grading.grade_open_item(
        item, answer, level=level or _level_for_day(item.get("day"))
    )


class CheckRequest(BaseModel):
    item_id: str
    answer: Any = None
    user_id: int = 1
    record: bool = True


class ExamSubmitRequest(BaseModel):
    day: int
    answers: Dict[str, Any] = Field(default_factory=dict)
    user_id: int = 1
    record: bool = True


# ---------------------------------------------------------------------------
# Read endpoints
# ---------------------------------------------------------------------------

@router.get("/api/curriculum/weeks")
def list_curriculum_weeks(user_id: int = 1):
    """Every written week and the learner's current curriculum focus."""
    weeks = curriculum_service.available_weeks()
    snap = levels.Snapshot.load(user_id)
    for week in weeks:
        days = week.get("days") or []
        week["completed"] = bool(days) and all(
            levels.day_state(int(day), snap)["completed"] for day in days
        )
    first_day = min((w["days"][0] for w in weeks if w.get("days")), default=None)
    last_day = max((w["days"][-1] for w in weeks if w.get("days")), default=None)
    return {
        "weeks": weeks,
        "total": len(weeks),
        "first_day": first_day,
        "last_day": last_day,
        "focus": levels.current_focus(user_id).as_dict() if weeks else None,
    }


@router.get("/api/curriculum/week/{week}")
def get_curriculum_week(week: int, user_id: int = 1):
    """One week's front matter plus a light list of its days."""
    guard_week(week, user_id)
    try:
        detail = curriculum_service.week_detail(week)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    # Completion is computed from stored attempts (K13), never sent by the client.
    snap = levels.Snapshot.load(user_id)
    for entry in detail["days_detail"]:
        state = levels.day_state(entry["day"], snap)
        entry["completed"] = state["completed"]
        entry["speaking"] = state.get("speaking")
        entry["progress"] = state
    return detail


@router.get("/api/curriculum/day/{day}")
def get_curriculum_day(day: int, user_id: int = 1):
    """Structured content for one day (all sections, in teaching order)."""
    guard_day(day, user_id)
    try:
        payload = curriculum_service.day_payload(day)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    payload["progress"] = levels.day_state(day, levels.Snapshot.load(user_id))
    return payload


@router.post("/api/curriculum/day/{day}/speaking-skip")
async def skip_day_speaking(day: int, user_id: int = 1):
    """"No microphone": skip a lesson's SPEAKING section without blocking progress.

    The skip is remembered and shown on the level screen as a note; it does not
    count as a recording.
    """
    guard_day(day, user_id)
    try:
        _doc, day_doc = curriculum_service.find_day(day)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if "SPEAKING" not in (day_doc.get("sections") or {}):
        raise HTTPException(status_code=400, detail="This lesson day has no speaking section.")
    db_curriculum.mark_day(day, db_curriculum.MARK_SPEAKING_SKIPPED, user_id=user_id)
    progress_sync.day_touched(day)
    return {"day": day, "speaking": "skipped"}


class SpeakingFeedbackRequest(BaseModel):
    transcript: str
    user_id: int = 1


def _speaking_task(speaking: Dict[str, Any]) -> str:
    """The lesson's speaking task in one paragraph, as the AI tutor should judge it."""
    parts = [str(speaking.get("scenario") or "").strip()]
    if speaking.get("ai_role"):
        parts.append(f"Partner: {speaking['ai_role']}.")
    if speaking.get("starter"):
        parts.append(f"The partner opened with: \"{speaking['starter']}\"")
    goals = [str(goal) for goal in speaking.get("goals") or []]
    if goals:
        parts.append("Goals: " + "; ".join(goals) + ".")
    return " ".join(part for part in parts if part)


@router.post("/api/curriculum/day/{day}/speaking-feedback")
def speaking_feedback(day: int, request: SpeakingFeedbackRequest):
    """The AI tutor's review of what the learner said in the lesson's SPEAKING task.

    Read-aloud tasks are checked word by word by /api/speaking/reading-check;
    this is for role-play, free talk and monologues. Without the LLM the
    answer is ``pending`` with the reason, never an error.
    """
    guard_day(day, request.user_id)
    try:
        _doc, day_doc = curriculum_service.find_day(day)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    speaking = (day_doc.get("sections") or {}).get("SPEAKING")
    if not isinstance(speaking, dict):
        raise HTTPException(status_code=400, detail="This lesson day has no speaking task.")
    transcript = request.transcript.strip()
    if not transcript:
        raise HTTPException(status_code=400, detail="Nothing was said.")
    try:
        result = grading.grade_speaking(
            prompt=_speaking_task(speaking), transcript=transcript, level=_level_for_day(day)
        )
    except grading.LLMError as exc:
        logger.warning("Speaking feedback unavailable for day %s: %s", day, exc)
        return {"pending": True, "grading_error": str(exc) or "The AI tutor is not configured."}
    result["graded_by"] = "llm"
    return result


@router.get("/api/curriculum/exam/{day}")
async def get_curriculum_exam(day: int):
    """The EXAM block with concrete items (CO/CE/PE/PO)."""
    guard_day(day)
    try:
        return curriculum_service.exam_payload(day)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# Grading
# ---------------------------------------------------------------------------

def _card_for_missed(item: Dict[str, Any], user_id: int) -> bool:
    """A missed quiz item becomes an SRS card; never let that break grading."""
    try:
        return vocab_practice.register_missed_item(item, user_id=user_id)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not create a review card for %s: %s", item.get("id"), exc)
        return False


def _review_suggestions(user_id: int) -> List[Dict[str, Any]]:
    try:
        return weakness.review_suggestions(user_id=user_id)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not compute review suggestions: %s", exc)
        return []


@router.get("/api/curriculum/weaknesses")
async def get_weaknesses(user_id: int = 1):
    """Topic and skill accuracy from recent attempts, weakest first."""
    return {"user_id": user_id, **weakness.weaknesses(user_id=user_id)}


@router.post("/api/curriculum/check")
def check_curriculum_answer(request: CheckRequest):
    """Check one answer on the server and optionally store the attempt."""
    try:
        item = curriculum_service.find_item(request.item_id)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    guard_day(int(item["day"]), request.user_id)

    try:
        result = answer_check.check_answer(item, request.answer)
    except answer_check.InvalidAnswer as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    # ``write_free`` / ``speak_read`` are graded by the LLM when a key is set;
    # without one they stay pending and the model answer is shown instead.
    if result.get("pending"):
        try:
            graded = _grade_open_item(item, request.answer)
        except grading.LLMError as exc:
            logger.warning("LLM grading failed for %s: %s", request.item_id, exc)
            graded = None
            result["grading_error"] = str(exc)
        if graded is not None:
            graded["graded_by"] = "llm"
            result = graded

    result.update(
        {
            "item_id": item.get("id", request.item_id),
            "type": item.get("type"),
            "skill": item.get("skill"),
            "section": item.get("section"),
            "day": item.get("day"),
            "points": item.get("points", 1),
        }
    )

    attempt_id = None
    if request.record and not result.get("pending"):
        week = curriculum_service.day_to_week(int(item["day"]))
        try:
            attempt_id = db_curriculum.record_attempt(
                week=week,
                day=int(item["day"]),
                item_id=str(item.get("id", request.item_id)),
                item_type=str(item.get("type") or ""),
                skill=str(item.get("skill") or ""),
                section=str(item.get("section") or ""),
                answer=request.answer,
                correct=bool(result.get("correct")),
                almost_correct=bool(result.get("almost_correct")),
                user_id=request.user_id,
            )
        except Exception as exc:  # noqa: BLE001 - grading must not fail on logging
            logger.warning("Could not record attempt for %s: %s", request.item_id, exc)
        if attempt_id is not None:
            progress_sync.day_touched(int(item["day"]))
        if not result.get("correct"):
            result["review_card_created"] = _card_for_missed(item, request.user_id)
    result["attempt_id"] = attempt_id
    return result


@router.post("/api/curriculum/exam/submit")
def submit_exam(request: ExamSubmitRequest):
    """Grade an exam: CO/CE automatically, PE/PO with the rubric (or pending)."""
    guard_day(request.day, request.user_id)
    try:
        exam = curriculum_service.exam_payload(request.day)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    week = curriculum_service.day_to_week(request.day)
    exam_level = str(curriculum_service.week_detail(week).get("syllabus_level") or "")
    graded = exam_grading.grade_exam(
        exam, request.answers, level=exam_level, grade_open=_grade_open_item
    )

    result = {"day": request.day, "week": week, **graded}
    # A missed exam never locks the course: propose the weak topics as review.
    result["review_suggestions"] = _review_suggestions(request.user_id)

    if request.record:
        items_by_id = {
            str(item.get("id")): item
            for section in exam["sections"]
            for item in section["items"]
        }
        for row in exam_grading.graded_items(graded):
            item = items_by_id.get(row["item_id"], {})
            try:
                db_curriculum.record_attempt(
                    week=week,
                    day=request.day,
                    item_id=row["item_id"],
                    item_type=str(row.get("type") or ""),
                    skill=str(item.get("skill") or ""),
                    section=f"EXAM:{row['section']}",
                    answer=request.answers.get(row["item_id"]),
                    correct=row.get("status") == "correct",
                    almost_correct=bool(row.get("almost_correct")),
                    user_id=request.user_id,
                )
            except Exception as exc:  # noqa: BLE001
                logger.warning("Could not record exam attempt %s: %s", row["item_id"], exc)
            if row.get("status") != "correct":
                _card_for_missed({**item, "day": request.day}, request.user_id)

        try:
            result["result_id"] = db_curriculum.save_exam_result(
                week=week,
                day=request.day,
                total_points=graded["total_points"],
                earned_points=graded["earned_points"],
                pending_points=graded["pending_points"],
                passed=graded["passed"],
                completed=graded["completed"],
                section_scores={
                    section["code"]: {
                        "points": section["points"],
                        "earned": section["earned"],
                        "pending": section["pending"],
                    }
                    for section in graded["sections"]
                },
                answers=request.answers,
                user_id=request.user_id,
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning("Could not save exam result for day %s: %s", request.day, exc)
            result["result_id"] = None
        if result.get("result_id") is not None:
            progress_sync.block_exam_done(request.day, graded["earned_points"],
                                          graded["total_points"])
    return result


@router.get("/api/curriculum/attempts")
async def get_curriculum_attempts(
    day: Optional[int] = None,
    item_id: Optional[str] = None,
    user_id: int = 1,
    limit: int = 50,
):
    """Stored attempts (newest first) and, for a single day, an accuracy summary."""
    attempts = db_curriculum.get_attempts(
        day=day, item_id=item_id, user_id=user_id, limit=limit
    )
    payload: Dict[str, Any] = {"attempts": attempts, "count": len(attempts)}
    if day is not None:
        payload["summary"] = db_curriculum.day_summary(day, user_id)
    return payload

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
from services import answer_check, curriculum_service, grading, levels, llm, vocab_practice, weakness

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
    if not llm.is_configured():
        return None

    item_type = str(item.get("type") or "")
    prompt = str(item.get("prompt") or "")
    text = "" if answer is None else str(answer)
    level = level or _level_for_day(item.get("day"))

    if item_type == "write_free":
        return grading.grade_writing(
            prompt=prompt,
            answer=text,
            level=level,
            criteria=item.get("rubric"),
            model_answer=item.get("model_answer"),
            explanation=str(item.get("explanation") or ""),
        )
    if item_type == "speak_read":
        return grading.grade_speaking(
            prompt=prompt,
            transcript=text,
            level=level,
            reference=str(item.get("audio") or item.get("answer") or ""),
            criteria=item.get("rubric"),
        )
    return None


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
async def list_curriculum_weeks():
    """Every week written in the v3 format, with its validation status."""
    weeks = curriculum_service.available_weeks()
    first_day = min((w["days"][0] for w in weeks if w.get("days")), default=None)
    last_day = max((w["days"][-1] for w in weeks if w.get("days")), default=None)
    return {
        "weeks": weeks,
        "total": len(weeks),
        "first_day": first_day,
        "last_day": last_day,
    }


@router.get("/api/curriculum/week/{week}")
async def get_curriculum_week(week: int):
    """One week's front matter plus a light list of its days."""
    guard_week(week)
    try:
        detail = curriculum_service.week_detail(week)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    # Completion is computed from stored attempts (K13), never sent by the client.
    snap = levels.Snapshot.load()
    for entry in detail["days_detail"]:
        state = levels.day_state(entry["day"], snap)
        entry["completed"] = state["completed"]
        entry["speaking"] = state.get("speaking")
    return detail


@router.get("/api/curriculum/day/{day}")
async def get_curriculum_day(day: int):
    """Structured content for one day (all sections, in teaching order)."""
    guard_day(day)
    try:
        return curriculum_service.day_payload(day)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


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
    return {"day": day, "speaking": "skipped"}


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
async def check_curriculum_answer(request: CheckRequest):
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
        if not result.get("correct"):
            result["review_card_created"] = _card_for_missed(item, request.user_id)
    result["attempt_id"] = attempt_id
    return result


@router.post("/api/curriculum/exam/submit")
async def submit_exam(request: ExamSubmitRequest):
    """Grade an exam: CO/CE automatically, PE/PO kept as pending points."""
    guard_day(request.day, request.user_id)
    try:
        exam = curriculum_service.exam_payload(request.day)
    except curriculum_service.CurriculumNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    pass_rule = exam.get("pass") or {}
    overall_min = float(pass_rule.get("overall", 50) or 0)
    section_min = float(pass_rule.get("per_section_min", 0) or 0)
    week = curriculum_service.day_to_week(request.day)
    exam_level = str(curriculum_service.week_detail(week).get("syllabus_level") or "")
    grading_error = ""

    sections_out: List[Dict[str, Any]] = []
    earned_total = 0.0
    pending_total = 0.0
    total_points = float(exam.get("total_points") or 0)
    has_pending = False

    for section in exam["sections"]:
        code = section.get("code") or "?"
        section_points = float(section.get("points") or 0)
        section_earned = 0.0
        section_pending = 0.0
        item_results: List[Dict[str, Any]] = []

        for item in section["items"]:
            item_id = str(item.get("id"))
            points = float(item.get("points") or 0)
            item_type = str(item.get("type") or "")

            try:
                checked = answer_check.check_answer(item, request.answers.get(item_id))
            except answer_check.InvalidAnswer as exc:
                checked = {
                    "correct": False,
                    "almost_correct": False,
                    "expected": answer_check.accepted_values(item.get("answer")),
                    "explanation": item.get("explanation", ""),
                    "feedback": str(exc) or "No answer given.",
                    "pending": False,
                    "model_answer": None,
                    "rubric": None,
                }

            if checked.get("pending"):
                # PE/PO: try the LLM rubric before settling for "pending".
                try:
                    graded = _grade_open_item(item, request.answers.get(item_id), level=exam_level)
                except grading.LLMError as exc:
                    logger.warning("LLM grading failed for exam item %s: %s", item_id, exc)
                    graded = None
                    if not grading_error:
                        grading_error = str(exc)
                if graded is not None:
                    graded["graded_by"] = "llm"
                    checked = graded

            if checked.get("pending"):
                has_pending = True
                section_pending += points
                item_results.append(
                    {
                        "item_id": item_id,
                        "type": item_type,
                        "points": points,
                        "awarded": None,
                        "status": "pending",
                        "feedback": checked.get("feedback", ""),
                        "model_answer": checked.get("model_answer"),
                        "rubric": checked.get("rubric"),
                    }
                )
                continue

            awarded = points if checked.get("correct") else 0.0
            # Rubric-graded items earn partial credit from their 0-100 score.
            score = (checked.get("details") or {}).get("score")
            if item_type in answer_check.PENDING_TYPES and score is not None:
                awarded = round(points * float(score) / 100.0, 2)
            section_earned += awarded
            item_results.append(
                {
                    "item_id": item_id,
                    "type": item_type,
                    "points": points,
                    "awarded": awarded,
                    "status": "correct" if checked.get("correct") else "wrong",
                    "almost_correct": bool(checked.get("almost_correct")),
                    "feedback": checked.get("feedback", ""),
                    "expected": checked.get("expected", []),
                    "explanation": checked.get("explanation", ""),
                }
            )

            if request.record:
                try:
                    db_curriculum.record_attempt(
                        week=week,
                        day=request.day,
                        item_id=item_id,
                        item_type=item_type,
                        skill=str(item.get("skill") or ""),
                        section=f"EXAM:{code}",
                        answer=request.answers.get(item_id),
                        correct=bool(checked.get("correct")),
                        almost_correct=bool(checked.get("almost_correct")),
                        user_id=request.user_id,
                    )
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Could not record exam attempt %s: %s", item_id, exc)
                if not checked.get("correct"):
                    _card_for_missed({**item, "day": request.day}, request.user_id)

        earned_total += section_earned
        pending_total += section_pending
        sections_out.append(
            {
                "code": code,
                "points": section_points,
                "earned": round(section_earned, 2),
                "pending": round(section_pending, 2),
                # only meaningful once the section is fully graded
                "below_minimum": (section_earned < section_min) if (section_min and not section_pending) else False,
                "items": item_results,
            }
        )

    completed = not has_pending
    passed: Optional[bool] = None
    if completed:
        passed = earned_total >= overall_min and all(
            section["earned"] >= section_min for section in sections_out
        )

    result = {
        "day": request.day,
        "week": week,
        "format": exam.get("format", ""),
        "total_points": total_points,
        "earned_points": round(earned_total, 2),
        "pending_points": round(pending_total, 2),
        "auto_points": round(total_points - pending_total, 2),
        "completed": completed,
        "passed": passed,
        "pass_rule": {"overall": overall_min, "per_section_min": section_min},
        "sections": sections_out,
    }
    if grading_error:
        result["grading_error"] = grading_error
    # A missed exam never locks the course: propose the weak topics as review.
    result["review_suggestions"] = _review_suggestions(request.user_id)

    if request.record:
        try:
            result["result_id"] = db_curriculum.save_exam_result(
                week=week,
                day=request.day,
                total_points=total_points,
                earned_points=earned_total,
                pending_points=pending_total,
                passed=passed,
                completed=completed,
                section_scores={
                    section["code"]: {
                        "points": section["points"],
                        "earned": section["earned"],
                        "pending": section["pending"],
                    }
                    for section in sections_out
                },
                answers=request.answers,
                user_id=request.user_id,
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning("Could not save exam result for day %s: %s", request.day, exc)
            result["result_id"] = None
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

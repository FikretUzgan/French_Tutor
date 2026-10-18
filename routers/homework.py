"""
Homework Routes: Submission and grading
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, Optional

from services import curriculum_service, grading, llm
import db_homework
import logging
from datetime import datetime

router = APIRouter()
logger = logging.getLogger(__name__)


class HomeworkSubmitRequest(BaseModel):
    """Request model for homework submission."""
    lesson_id: str
    homework_text: str
    user_id: Optional[int] = 1


class HomeworkCheckRequest(BaseModel):
    """Request model for homework check."""
    lesson_id: str
    homework_text: str
    user_id: Optional[int] = 1


def _homework_prompt(lesson_id: str) -> str:
    """Best-effort lookup of the HOMEWORK instructions for ``lesson_id``."""
    if not lesson_id:
        return ""
    if lesson_id.startswith("v3-d") and lesson_id[4:].isdigit():
        try:
            payload = curriculum_service.day_payload(int(lesson_id[4:]))
            for section in payload.get("sections", []):
                if section.get("name") == "HOMEWORK":
                    data = section.get("data") or {}
                    if isinstance(data, dict):
                        return str(data.get("task") or data.get("prompt") or "")
                    if isinstance(data, str):
                        return data
        except Exception:  # noqa: BLE001 - prompt is a hint, never fatal
            return ""
    return ""


def _review(lesson_id: str, text: str) -> Dict[str, Any]:
    """Grade a submission with the LLM (raises LLMNotConfigured without a key)."""
    level = ""
    day = None
    if lesson_id.startswith("v3-d") and lesson_id[4:].isdigit():
        day = int(lesson_id[4:])
        try:
            week = curriculum_service.day_to_week(day)
            level = str(curriculum_service.week_detail(week).get("syllabus_level") or "")
        except Exception:  # noqa: BLE001
            level = ""
    return grading.review_homework(prompt=_homework_prompt(lesson_id), text=text, level=level)


def _average_grade(submissions) -> float:
    """Mean of the stored text scores (0 when nothing was graded yet)."""
    scores = [
        float(submission["text_score"])
        for submission in submissions or []
        if submission.get("text_score") is not None
    ]
    return round(sum(scores) / len(scores), 2) if scores else 0.0


@router.post("/api/homework/submit")
async def submit_homework(request: HomeworkSubmitRequest):
    """Submit homework for a lesson."""
    try:
        submission_id = db_homework.save_homework_submission(
            lesson_id=request.lesson_id,
            text_content=request.homework_text,
            character_count=len(request.homework_text or ""),
        )

        # LLM rubric review (Faz 3); without a key the submission is stored only.
        feedback: Dict[str, Any] = {}
        try:
            feedback = _review(request.lesson_id, request.homework_text)
            db_homework.save_homework_feedback(
                submission_id=submission_id,
                text_score=feedback["text_score"],
                audio_score=None,
                passed=bool(feedback["passed"]),
                grammar_feedback=feedback["grammar_feedback"],
                vocabulary_feedback=feedback["vocabulary_feedback"],
                pronunciation_feedback=None,
                overall_feedback=feedback["overall_feedback"],
            )
            db_homework.update_homework_status(submission_id, "graded")
        except llm.LLMNotConfigured:
            logger.warning("Homework stored without review: LLM not configured")
            feedback = {"pending": True, "overall_feedback": "Saved. Review needs the LLM key."}
        except (llm.LLMError, KeyError) as exc:
            logger.error("Homework review failed: %s", exc)
            feedback = {"pending": True, "overall_feedback": "Saved. Review failed: " + str(exc)}

        return {
            "status": "submitted",
            "submission_id": submission_id,
            "lesson_id": request.lesson_id,
            "feedback": feedback,
            "timestamp": datetime.now().isoformat(),
            "message": "Homework submitted successfully"
        }

    except Exception as e:
        logger.error(f"Homework submission failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/homework/status/{lesson_id}")
async def get_homework_status(lesson_id: str, user_id: int = 1):
    """Get submission status for a lesson's homework."""
    try:
        submission = db_homework.get_submission_by_lesson(
            lesson_id=lesson_id,
            user_id=user_id
        )
        
        if not submission:
            return {
                "lesson_id": lesson_id,
                "user_id": user_id,
                "status": "not_submitted",
                "message": "No homework submitted for this lesson"
            }
        
        return {
            "lesson_id": lesson_id,
            "user_id": user_id,
            "status": "submitted",
            "submission_id": submission.get("submission_id"),
            "submitted_at": submission.get("submitted_at"),
            "feedback": submission.get("feedback"),
            "grade": submission.get("grade")
        }
    except Exception as e:
        logger.error(f"Failed to get homework status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/homework/history")
async def get_homework_history(user_id: int = 1, limit: int = 50):
    """Get all submitted homework for a user."""
    try:
        submissions = db_homework.get_user_submissions(
            user_id=user_id,
            limit=limit
        )
        
        return {
            "user_id": user_id,
            "total_submissions": len(submissions),
            "submissions": submissions,
            "message": f"{len(submissions)} homework submissions found"
        }
    except Exception as e:
        logger.error(f"Failed to get homework history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/homework/pending")
async def get_pending_homework(user_id: int = 1):
    """Get lessons that have pending homework."""
    try:
        lessons = curriculum_service.homework_days()
        pending = []

        for lesson in lessons:
            submission = db_homework.get_submission_by_lesson(
                lesson_id=lesson.get("lesson_id"),
                user_id=user_id
            )
            if not submission:
                pending.append(lesson)
        
        return {
            "user_id": user_id,
            "pending_count": len(pending),
            "pending_lessons": pending,
            "message": f"{len(pending)} lessons with pending homework"
        }
    except Exception as e:
        logger.error(f"Failed to get pending homework: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/homework/check")
async def check_homework(request: HomeworkCheckRequest):
    """Check homework content for errors and improvements (AI feedback)."""
    try:
        # LLM rubric review without storing anything (preview mode).
        try:
            feedback = _review(request.lesson_id, request.homework_text)
        except llm.LLMNotConfigured as exc:
            raise HTTPException(status_code=503, detail="The LLM is not configured.") from exc
        except llm.LLMError as exc:
            raise HTTPException(status_code=502, detail="Review failed: " + str(exc)) from exc

        return {
            "user_id": request.user_id,
            "lesson_id": request.lesson_id,
            "feedback": feedback,
            "suggestions": [],
            "corrections": feedback.get("corrections", []),
            "overall_assessment": feedback.get("overall_feedback", ""),
            "message": "Homework checked successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to check homework: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/homework/stats")
async def get_homework_stats(user_id: int = 1):
    """Get homework completion statistics for a user."""
    try:
        submissions = db_homework.get_user_submissions(user_id=user_id, limit=1000)
        lessons = curriculum_service.homework_days()
        submitted_ids = {s.get("lesson_id") for s in submissions}
        submitted = sum(1 for lesson in lessons if lesson["lesson_id"] in submitted_ids)

        stats = {
            "user_id": user_id,
            "total_lessons": len(lessons),
            "submitted": submitted,
            "pending": len(lessons) - submitted,
            "completion_rate": round((submitted / len(lessons) * 100) if lessons else 0, 2),
            "average_grade": _average_grade(submissions),
        }
        
        return stats
    except Exception as e:
        logger.error(f"Failed to get homework stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


"""
Lesson Routes: Generate, retrieve, and list lessons

The legacy markdown files (``Research/NEW_CURRICULUM_REDESIGNED``) are still
served through ``curriculum_parser`` until phase 6, but every week that exists
in the v3 format (``curriculum/weeks/Week_NN.md``) is served by the new loader
(``services.curriculum_service``) instead.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
import json
import logging
from core.schemas import LessonResponse, LessonGenerateRequest
from routers.levels import guard_day
from services import ai_service, curriculum_service
import db_core
import db_lessons
import db_utils
import curriculum_parser
from pydantic import BaseModel

router = APIRouter()
logger = logging.getLogger(__name__)


class LoadLessonRequest(BaseModel):
    """Request model for loading a lesson."""
    week: int = 1
    day: int = 1
    user_id: int = 1

# Level progression order
LEVEL_ORDER = [
    "A1.1", "A1.2", "A2.1", "A2.2",
    "B1.1", "B1.2", "B2.1", "B2.2"
]

# v3 curriculum: 104 core weeks + optional B2 year (IS_PLANI.md §1)
MIN_WEEK = 1
MAX_WEEK = 156


def get_current_level() -> str:
    """Get the current learning level for the user."""
    level = db_core.get_app_setting("current_level")
    if level in LEVEL_ORDER:
        return level
    starting_level = db_core.get_app_setting("starting_level")
    if starting_level in LEVEL_ORDER:
        return starting_level
    return "A1.1"


def build_lesson_response(lesson: dict) -> LessonResponse:
    """Convert database lesson or curriculum lesson to API response format."""
    
    # Handle curriculum format (from curriculum_parser)
    if lesson.get('is_curriculum'):
        content = {
            "grammar": lesson.get("grammar", {}),
            "vocabulary": lesson.get("vocabulary", []),
            "speaking": lesson.get("speaking", {}),
            "homework": lesson.get("homework", {}),
            "quiz": lesson.get("quiz", {}),
        }
    else:
        # Handle database format
        content = {
            "grammar": json.loads(lesson.get("grammar_explanation", "{}")) if lesson.get("grammar_explanation") else {},
            "vocabulary": json.loads(lesson.get("vocabulary", "[]")) if lesson.get("vocabulary") else [],
            "speaking": json.loads(lesson.get("speaking_prompt", "{}")) if lesson.get("speaking_prompt") else {},
            "homework": lesson.get("homework_prompt", ""),
            "quiz": json.loads(lesson.get("quiz_questions", "{}")) if lesson.get("quiz_questions") else {},
        }

    return LessonResponse(
        lesson_id=lesson["lesson_id"],
        title=lesson.get("theme", "Untitled Lesson"),
        level=lesson.get("level", "Unknown"),
        description=f"Week {lesson.get('week_number', lesson.get('week', 'N/A'))} - {lesson.get('theme', '')}",
        content=content,
    )


def _load_v3_day(week: int, day: int) -> Dict[str, Any]:
    """Return the v3 payload for a day, or raise CurriculumNotFound."""
    payload = curriculum_service.day_payload(day)
    if week and payload.get("week") != week:
        raise curriculum_service.CurriculumNotFound(
            f"day {day} belongs to week {payload.get('week')}, not week {week}"
        )
    return payload


@router.post("/api/lessons/load")
async def load_lesson(request: LoadLessonRequest):
    """Load a lesson: v3 week files first, legacy markdown as the fallback."""
    week = request.week
    day = request.day
    user_id = request.user_id

    logger.info(f"Loading lesson: week={week}, day={day}, user={user_id}")

    # --- New format -------------------------------------------------------
    try:
        payload = _load_v3_day(week, day)
    except curriculum_service.CurriculumNotFound as exc:
        logger.info(f"No v3 week for day {day} ({exc}); falling back to the legacy curriculum")
    else:
        guard_day(day, user_id)
        lesson_id = f"v3-d{day:03d}"
        try:
            db_utils.store_generated_lesson(
                user_id=user_id,
                lesson_id=lesson_id,
                week=payload["week"],
                day=day,
                curriculum_file=payload.get("validation", {}).get("path", f"Week_{payload['week']:02d}.md"),
                status="loaded",
                api_duration_seconds=0,
            )
        except Exception as db_err:  # noqa: BLE001 - history logging is optional
            logger.warning(f"Failed to log lesson load to history: {db_err}")

        return {
            "success": True,
            "source": "curriculum_v3",
            "is_new": False,
            "lesson_id": lesson_id,
            "week": payload["week"],
            "day": day,
            "lesson": payload,
        }

    # --- Legacy format ----------------------------------------------------
    try:
        lesson_dict = curriculum_parser.load_redesigned_curriculum_day(
            week=week,
            day=day
        )
        logger.info(f"Loaded lesson from legacy curriculum: {lesson_dict['lesson_id']}")

        lesson_id = lesson_dict.get('lesson_id')
        if not lesson_id:
            raise HTTPException(status_code=500, detail="Lesson missing lesson_id")

        # Try to save to DB (but don't fail if it doesn't work)
        try:
            db_utils.store_generated_lesson(
                user_id=user_id,
                lesson_id=lesson_id,
                week=week,
                day=day,
                curriculum_file=f'Week_{week}_{lesson_dict["level"]}.md',
                status='loaded',
                api_duration_seconds=0
            )
        except Exception as db_err:
            logger.warning(f"Failed to log lesson load to history: {db_err}")

        # Try to save lesson content to lessons table
        try:
            db_lessons.save_lesson(
                lesson_id=lesson_dict.get('lesson_id'),
                level=lesson_dict.get('level', 'Unknown'),
                theme=lesson_dict.get('theme', 'Unknown'),
                week_number=lesson_dict.get('week', 0),
                grammar_explanation=json.dumps(lesson_dict.get('grammar', {})),
                vocabulary=json.dumps(lesson_dict.get('vocabulary', [])),
                speaking_prompt=json.dumps(lesson_dict.get('speaking', {})),
                homework_prompt=json.dumps(lesson_dict.get('homework', {})),
                quiz_questions=json.dumps(lesson_dict.get('quiz', {}))
            )
            logger.info(f"Saved lesson {lesson_id} to database")
        except Exception as save_err:
            logger.warning(f"Failed to save lesson to DB: {save_err}")

        # Retrieve from DB to ensure we have consistent formatting
        saved_lesson = db_lessons.get_lesson_by_id(lesson_id)

        if saved_lesson:
            lesson_response = build_lesson_response(saved_lesson)
        else:
            # If not in DB, use the loaded lesson directly
            lesson_response = build_lesson_response(lesson_dict)

        return {
            "success": True,
            "lesson": lesson_response.dict(),
            "is_new": True,
            "source": "curriculum"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Lesson loading failed: {e}", exc_info=True)
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/api/lessons/generate", response_model=LessonResponse)
async def generate_lesson_endpoint(request: LessonGenerateRequest):
    """Generate a lesson using AI Service."""
    try:
        user_id = request.user_id or 1
        level = request.student_level or get_current_level()

        # Use AI Service to generate lesson
        lesson_dict, is_new = ai_service.generate_lesson_from_curriculum(
            week_number=request.week,
            day_number=request.day,
            student_level=level,
            user_id=user_id
        )

        # Retrieve the saved lesson from database
        lesson_id = lesson_dict.get('lesson_id')
        saved_lesson = db_lessons.get_lesson_by_id(lesson_id)

        if not saved_lesson:
            raise HTTPException(status_code=500, detail="Lesson generated but could not be retrieved")

        return build_lesson_response(saved_lesson)

    except Exception as e:
        logger.error(f"Lesson generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ---------------------------------------------------------------------------
# Static routes must be declared before /api/lessons/{lesson_id}
# ---------------------------------------------------------------------------

@router.get("/api/lessons", response_model=List[Dict[str, Any]])
async def list_lessons():
    """List available lessons optimized for UI."""
    try:
        return db_lessons.get_available_lessons_for_ui()
    except Exception as e:
        logger.error(f"Failed to list lessons: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/lessons/available-weeks")
async def get_available_weeks():
    """Weeks that can be opened right now (v3 first, legacy as the fallback)."""
    try:
        from pathlib import Path

        weeks_map: Dict[int, Dict[str, Any]] = {}

        # v3 weeks
        for summary in curriculum_service.available_weeks():
            weeks_map[int(summary["week"])] = {
                "level": summary.get("syllabus_level") or "",
                "format": "v3",
                "status": summary.get("status", "draft"),
                "title": summary.get("title", ""),
            }

        # legacy weeks (only where no v3 file exists yet)
        curriculum_dir = Path(__file__).parent.parent / "Research" / "NEW_CURRICULUM_REDESIGNED"
        if curriculum_dir.exists():
            for week_num in range(MIN_WEEK, MAX_WEEK + 1):
                if week_num in weeks_map:
                    continue
                for level in LEVEL_ORDER:
                    filename = f"Week_{week_num}_{level}.md"
                    if (curriculum_dir / filename).exists():
                        weeks_map[week_num] = {"level": level, "format": "legacy"}
                        break

        return {
            "success": True,
            "available_weeks": sorted(weeks_map.keys()),
            "total_weeks": len(weeks_map),
            "weeks_map": weeks_map,
            "min_week": MIN_WEEK,
            "max_week": MAX_WEEK,
        }
    except Exception as e:
        logger.error(f"Failed to get available weeks: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/lessons/selection-ui")
async def get_lessons_for_selection_ui(user_id: int = 1):
    """Get lessons in format suitable for UI selection dropdown."""
    try:
        weeks = await get_available_weeks()
        return {
            "weeks": weeks['weeks_map'],
            "days_per_week": 5,
            "total_content": f"{len(weeks['weeks_map'])} weeks available"
        }
    except Exception as e:
        logger.error(f"Failed to get lessons for UI: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/lessons/history")
async def get_lesson_generation_history(user_id: int = 1, limit: int = 20):
    """Get lesson generation history for a student."""
    try:
        history = db_utils.get_lesson_generation_history(user_id=user_id, limit=limit)
        return {
            "success": True,
            "user_id": user_id,
            "count": len(history),
            "history": history
        }
    except Exception as e:
        logger.error(f"Failed to get history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/lessons/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: str):
    """Retrieve a specific lesson by ID."""
    try:
        lesson = db_lessons.get_lesson_by_id(lesson_id)
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        return build_lesson_response(lesson)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve lesson: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/lessons/{lesson_id}/start")
async def start_lesson(lesson_id: str, user_id: int = 1):
    """Mark lesson as started when user opens it."""
    try:
        db_lessons.mark_lesson_started(lesson_id)
        return {
            "success": True,
            "lesson_id": lesson_id,
            "message": "Lesson started"
        }
    except Exception as e:
        logger.error(f"Failed to start lesson: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/api/lessons/{lesson_id}/schedule-srs")
async def schedule_lesson_srs(lesson_id: str, user_id: int = 1):
    """Schedule vocabulary from a lesson for SRS review."""
    try:
        import db_srs
        count = db_srs.ensure_cards_for_lesson(lesson_id, user_id=user_id)

        return {
            "success": True,
            "lesson_id": lesson_id,
            "srs_items_created": count,
            "message": (
                f"Scheduled {count} vocabulary items for spaced repetition"
                if count else "No new vocabulary cards for this lesson"
            )
        }
    except Exception as e:
        logger.error(f"Failed to schedule SRS: {e}")
        raise HTTPException(status_code=500, detail=str(e))

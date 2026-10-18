"""
AI Service - legacy lesson-generation helpers, now backed by ``services/llm.py``.

The Gemini key was deleted on 2026-10-18. Since IS_PLANI.md Faz 3 this module
routes every call through the DeepSeek gateway:

* :func:`get_speaking_roleplay_response` - ``services.grading.roleplay_reply``;
* :func:`_call_gemini_for_lesson` - ``services.llm.chat`` (the legacy JSON lesson
  generator still validates and stores its reply the way it always did).

Nothing here talks to the network at import time, and :func:`_get_genai_client`
keeps raising so an accidental Gemini reference fails loudly.
"""

import logging
import json
import time
from typing import Dict, Any, Optional, Tuple, List
from datetime import datetime, timezone

import db_core as db  # Using refactored db modules via db_core or specific modules
import db_utils
import db_lessons
import curriculum_loader
from services import grading, llm, prompt_manager
from core import prompts

# Configure logging
logger = logging.getLogger(__name__)

# Configure Gemini API client
_GENAI_CLIENT = None

def _get_genai_client():
    """Legacy Gemini client - retired.

    The Gemini key was deleted (it no longer worked); the AI layer is
    ``services/llm.py`` (IS_PLANI.md Faz 3). Kept as an explicit error so callers
    get a clear message instead of a confusing credential failure.
    """
    global _GENAI_CLIENT
    if _GENAI_CLIENT is None:
        raise RuntimeError(
            "The legacy Gemini integration is retired (key removed). "
            "AI features move to services/llm.py (IS_PLANI.md Faz 3)."
        )
    return _GENAI_CLIENT


class LessonGenerationError(Exception):
    """Raised when lesson generation fails."""
    pass


def generate_lesson_from_curriculum(
    week_number: int,
    day_number: int,
    student_level: str,
    user_id: int = 1,
    fallback_on_error: bool = True
) -> Tuple[Dict[str, Any], bool]:
    """
    Generate a complete lesson from curriculum using Gemini API.
    """
    # Validate parameters
    if not (1 <= week_number <= 52):
        raise ValueError(f"Week must be 1-52, got {week_number}")
    if not (1 <= day_number <= 7):
        raise ValueError(f"Day must be 1-7, got {day_number}")
    
    valid_levels = ['A1.1', 'A1.2', 'A2.1', 'A2.2', 'B1.1', 'B1.2', 'B2.1', 'B2.2']
    if student_level not in valid_levels:
        raise ValueError(f"Level must be one of {valid_levels}, got {student_level}")
    
    try:
        # Step 1: Load curriculum
        logger.info(f"Loading curriculum for Week {week_number}")
        curriculum_data = curriculum_loader.load_curriculum_file(week_number)
        
        # Validate curriculum
        is_valid, errors = curriculum_loader.validate_curriculum(curriculum_data)
        if not is_valid:
            logger.warning(f"Curriculum validation warnings: {errors}")
        
        # Step 1b: Determine attempt number
        # Note: We need a function to get lesson generation count. 
        # Assuming db_utils has it or we add it there. 
        # For now, using a placeholder or checking if it exists in db_utils.
        # It was in db.py previously. Let's assume we moved it to db_utils or we query directly.
        # Since I refactored db_utils, I need to check if it has get_lesson_generation_count.
        # It does NOT. I should add it or implement it here using get_db_cursor.
        # For safety/speed, I'll implement a local helper for now.
        attempt_number = _get_lesson_generation_count(user_id, week_number, day_number) + 1
        
        variation_seed = int(datetime.now(timezone.utc).timestamp()) % 100000
        logger.info(f"Generation attempt #{attempt_number} for Week {week_number} Day {day_number} (seed: {variation_seed})")
        
        # Step 2: Get student profile
        logger.info(f"Fetching student profile for user {user_id}")
        student_profile = db_utils.get_student_profile(user_id)
        if not student_profile:
            student_profile = {
                'user_id': user_id,
                'level': student_level,
                'completed_weeks': [],
                'started_at': datetime.now(timezone.utc).isoformat()
            }
        else:
            student_profile['level'] = student_level
        
        # Step 3: Get student weaknesses
        logger.info(f"Fetching weaknesses for user {user_id}")
        weaknesses = db_utils.get_student_weaknesses(user_id, limit=5)
        
        # Step 4: Build prompts
        logger.info(f"Building prompts (attempt #{attempt_number})")
        system_prompt = prompt_manager.build_system_prompt(
            student_level=student_level,
            completed_weeks=student_profile.get('completed_weeks', []),
            weaknesses=[w.get('topic', 'Unknown') for w in weaknesses]
        )
        
        lesson_prompt = prompt_manager.build_lesson_generation_context(
            week_number=week_number,
            day_number=day_number,
            curriculum_data=curriculum_data,
            student_profile=student_profile,
            weaknesses_data=weaknesses,
            attempt_number=attempt_number,
            variation_seed=variation_seed
        )
        
        # Step 5: Call Gemini API
        temperature = min(0.8 + (attempt_number - 1) * 0.15, 1.5)
        logger.info(f"Calling Gemini API for lesson generation (temp={temperature:.2f})")
        lesson_json, api_call_duration = _call_gemini_for_lesson(
            system_prompt=system_prompt,
            lesson_prompt=lesson_prompt,
            temperature=temperature,
            max_tokens=4096
        )
        
        # Step 6: Validate response
        logger.info("Validating generated lesson JSON")
        lesson_dict = _validate_lesson_json(lesson_json)
        
        # Step 7: Store in database
        logger.info(f"Storing lesson in database")
        lesson_id = lesson_dict.get('lesson_id', f"week_{week_number}_day_{day_number}")
        db_utils.store_generated_lesson(
            user_id=user_id,
            lesson_id=lesson_id,
            week=week_number,
            day=day_number,
            curriculum_file=curriculum_data.get('filepath', f'wk{week_number}.md'),
            status='generated',
            api_duration_seconds=api_call_duration
        )
        
        # Also save the lesson content (previously this might have been separate)
        # In the original code, store_generated_lesson just logged history.
        # We likely need to save the actual lesson content to 'lessons' table.
        # db_lessons.save_lesson handles this.
        try:
            _save_full_lesson_to_db(lesson_dict)
        except Exception as e:
            logger.error(f"Failed to save lesson content to database: {e}", exc_info=True)
            # Continue anyway - the lesson_dict was validated and returned
            # even if the DB save failed
        
        logger.info(f"Successfully generated lesson {lesson_id}")
        return lesson_dict, True
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error generating lesson: {error_msg}", exc_info=True)
        
        if fallback_on_error:
            logger.warning(f"Falling back to curriculum-based lesson. Error was: {error_msg}")
            fallback_lesson = _create_fallback_lesson(
                week_number=week_number,
                day_number=day_number,
                student_level=student_level,
                curriculum_data=curriculum_data if 'curriculum_data' in locals() else None,
                error_message=error_msg
            )
            
            # Store the fallback to history
            try:
                db_utils.store_generated_lesson(
                    user_id=user_id,
                    lesson_id=fallback_lesson['lesson_id'],
                    week=week_number,
                    day=day_number,
                    curriculum_file=curriculum_data.get('filepath', f'wk{week_number}.md') if 'curriculum_data' in locals() else 'unknown',
                    status='fallback',
                    error_message=str(e)
                )
            except Exception as db_error:
                logger.error(f"Failed to store fallback lesson history: {db_error}")
            
            # Also save the fallback lesson content to the lessons table
            try:
                _save_full_lesson_to_db(fallback_lesson)
            except Exception as save_error:
                logger.error(f"Failed to save fallback lesson content: {save_error}", exc_info=True)
            
            return fallback_lesson, False
        else:
            raise LessonGenerationError(
                f"Failed to generate lesson for Week {week_number}, Day {day_number}: {str(e)}"
            )


def get_speaking_roleplay_response(scenario: str, transcribed_text: str) -> str:
    """The AI character's reply in a role-play (DeepSeek, IS_PLANI.md Faz 3)."""
    try:
        return grading.roleplay_reply(
            scenario=scenario,
            ai_role="",
            history=[],
            message=transcribed_text,
        )
    except llm.LLMError as exc:
        logger.error("Error generating speaking response: %s", exc)
        return "Desole, je ne peux pas repondre maintenant."


def _call_gemini_for_lesson(
    system_prompt: str,
    lesson_prompt: str,
    temperature: float = 0.7,
    max_tokens: int = 2000,
    max_retries: int = 2
) -> Tuple[str, float]:
    """Generate a lesson JSON with the DeepSeek gateway (name kept for callers).

    Returns ``(raw_text, seconds)``; the caller validates the JSON. Retries once
    per attempt and raises :class:`LessonGenerationError` when the LLM is
    unreachable or not configured.
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": lesson_prompt},
    ]
    started = time.monotonic()
    last_error: Optional[Exception] = None

    for attempt in range(max(1, max_retries)):
        try:
            text = llm.chat(messages, temperature=temperature, max_tokens=max_tokens)
            return text, time.monotonic() - started
        except llm.LLMError as exc:
            last_error = exc
            logger.warning("Lesson generation attempt %s failed: %s", attempt + 1, exc)

    raise LessonGenerationError(
        f"Lesson generation failed: {last_error}"
    )


def _validate_lesson_json(response_text: str) -> Dict[str, Any]:
    """Validate and extract JSON from API response."""
    try:
        if response_text.strip().startswith('```'):
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                response_text = response_text[json_start:json_end]
        
        lesson_dict = json.loads(response_text)
        
        # Validation Logic (simplified for brevity, can expand)
        required_fields = ['lesson_id', 'week', 'day', 'level', 'grammar', 'vocabulary']
        missing = [f for f in required_fields if f not in lesson_dict]
        if missing:
            raise ValueError(f"Missing required lesson fields: {missing}")
            
        return lesson_dict
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Response is not valid JSON: {str(e)}")


def _get_lesson_generation_count(user_id: int, week: int, day: int) -> int:
    """Helper to count previous attempts."""
    from core.database import get_db_cursor
    with get_db_cursor() as cursor:
        cursor.execute("""
            SELECT COUNT(*) as count FROM lesson_generation_history
            WHERE user_id = ? AND week = ? AND day = ?
        """, (user_id, week, day))
        result = cursor.fetchone()
        return result['count'] if result else 0


def _save_full_lesson_to_db(lesson: Dict[str, Any]) -> None:
    """Save the full lesson content to the lessons table."""
    # Extract vocabulary - handle both list and dict formats
    vocab = lesson.get('vocabulary', [])
    if isinstance(vocab, dict):
        vocab = vocab.get('words', [])
    
    db_lessons.save_lesson(
        lesson_id=lesson['lesson_id'],
        level=lesson.get('level', 'Unknown'),
        theme=lesson.get('theme', 'Unknown'),
        week_number=lesson.get('week', 0),
        grammar_explanation=json.dumps(lesson.get('grammar', {})),
        vocabulary=json.dumps(vocab),
        speaking_prompt=json.dumps(lesson.get('speaking', {})),
        homework_prompt=json.dumps(lesson.get('homework', {})),
        quiz_questions=json.dumps(lesson.get('quiz', {}))
    )


def _create_fallback_lesson(
    week_number: int,
    day_number: int,
    student_level: str,
    curriculum_data: Optional[Dict[str, Any]] = None,
    error_message: str = ""
) -> Dict[str, Any]:
    """Create a fallback lesson when API generation fails."""
    # (Implementation copied from lesson_generator.py - minimized for brevity)
    # Ideally we'd import this from a utility or have it here. 
    # For now, I'll implement a basic one to ensure function exists.
    timestamp = datetime.now(timezone.utc).isoformat()
    return {
        'lesson_id': f"week_{week_number}_day_{day_number}_fallback",
        'week': week_number,
        'day': day_number,
        'level': student_level,
        'theme': 'Fallback Lesson',
        'grammar': {'explanation': f"Generation failed: {error_message}. Please check curriculum."},
        'vocabulary': [],  # Empty list instead of dict
        'speaking': {'prompt': 'No speaking prompt available.'},
        'homework': {'prompt': 'No homework available.'},
        'quiz': {},
        'is_fallback': True
    }

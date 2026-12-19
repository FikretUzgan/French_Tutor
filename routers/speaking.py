"""Speaking routes: TTS synthesis, verbatim STT and reading/pronunciation checks."""

from __future__ import annotations

import asyncio
import json
import logging
import random
from dataclasses import asdict

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from pydantic import BaseModel, Field

import db_curriculum
from core.schemas import SpeakingRequest, TTSRequest
from routers.levels import guard_day
from services import grading, llm, progress_sync, speaking_topics
from services import levels as level_service
from services.stt import get_stt_service, levels as audio_levels
from services.stt.align import align_reference
from services.tts import TTSError, VoiceError, get_tts_service

router = APIRouter()
logger = logging.getLogger(__name__)

MAX_UPLOAD_BYTES = 15 * 1024 * 1024


async def _read_upload(file: UploadFile) -> bytes:
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty audio upload")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="audio upload is too large (max 15 MB)")
    return data


# ---------------------------------------------------------------------------
# TTS
# ---------------------------------------------------------------------------

@router.get("/api/audio/voices")
async def list_tts_voices():
    """List every configured voice (edge, Pocket, and Piper when enabled)."""
    voices = [asdict(voice) for voice in get_tts_service().voices()]
    return {"voices": voices, "count": len(voices)}


@router.post("/api/audio/tts")
async def text_to_speech(request: TTSRequest):
    """Synthesize French text.

    Returns MP3 (edge-tts) or WAV (Pocket TTS) with the matching MIME type.
    When the engine cannot change its speaking rate, the slowdown is baked into
    the WAV (``X-TTS-Stretch`` > 1) so no client can ignore it; for engines that
    do render a rate the file already carries it. ``X-TTS-Playback-Rate`` stays
    as the fallback speed for anything the server could not stretch.
    Audio is cached by content hash, so repeated requests never re-synthesize.
    """
    try:
        result = await get_tts_service().synthesize(
            text=request.text,
            voice=request.voice,
            rate=request.rate,
            engine=request.engine,
        )
    except VoiceError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except TTSError as exc:
        logger.error("TTS failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return Response(
        content=result.audio,
        media_type=result.media_type,
        headers={
            "Cache-Control": "public, max-age=86400",
            "X-TTS-Engine": result.engine,
            "X-TTS-Voice": result.voice,
            "X-TTS-Rate": result.rate,
            "X-TTS-Playback-Rate": f"{result.playback_rate:.3f}",
            "X-TTS-Stretch": f"{result.stretch:.3f}",
            "X-TTS-Cached": "hit" if result.cached else "miss",
        },
    )


# ---------------------------------------------------------------------------
# STT
# ---------------------------------------------------------------------------

def _note_speaking(day: int | None, spoke: bool) -> None:
    """A lesson's SPEAKING counts as done once a recording was scored on the server.

    The client only says which lesson day it is practising; the evidence (speech
    that was actually transcribed) comes from here, so it cannot be faked.
    """
    if day is None or not spoke:
        return
    try:
        db_curriculum.mark_day(day, db_curriculum.MARK_SPEAKING_DONE)
    except Exception as exc:  # noqa: BLE001 - bookkeeping must not fail the scoring
        logger.warning("Could not record speaking for day %s: %s", day, exc)
        return
    progress_sync.day_touched(day)


async def _is_silent(data: bytes) -> bool:
    """True when the recording holds no sound at all: a muted or wrong microphone.

    Only asked when nothing was transcribed. A recording that cannot be decoded is
    not called silent (the speech check reports that problem itself).
    """
    try:
        return await asyncio.to_thread(audio_levels.is_silent, data)
    except Exception:  # noqa: BLE001 - a warning must never break the check
        return False


@router.post("/api/audio/transcribe")
async def transcribe_audio_endpoint(
    file: UploadFile = File(...),
    reference: str | None = Form(None),
    targets: str | None = Form(None),
    day: int | None = Form(None),
):
    """Transcribe an uploaded recording verbatim.

    ``targets`` is accepted only for compatibility with the old client and is
    ignored: hints are what used to hide learner mistakes. Pass ``reference``
    (a single sentence) to also get a word-by-word alignment.
    """
    if day is not None:
        guard_day(day)
    data = await _read_upload(file)
    if targets:
        logger.debug("Ignoring 'targets' STT hint (verbatim transcription is enforced)")

    stt = get_stt_service()
    try:
        transcription = await stt.transcribe(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - model/runtime failure
        logger.error("Transcription failed: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=f"transcription failed: {exc}") from exc

    payload = transcription.as_dict()
    heard = bool(str(payload.get("text") or "").strip())
    payload["silent"] = False if heard else await _is_silent(data)
    _note_speaking(day, heard)
    if reference:
        payload["alignment"] = align_reference(
            reference, transcription.words, low_confidence=stt.low_confidence
        ).as_dict()
    return payload


@router.post("/api/speaking/reading-check")
async def reading_check(
    file: UploadFile = File(...),
    reference: str = Form(...),
    day: int | None = Form(None),
):
    """Score a read-aloud recording against the reference sentence.

    Returns per-word status (correct / uncertain / different / missing) plus
    extra words the learner added and an accuracy figure.
    """
    if day is not None:
        guard_day(day)
    data = await _read_upload(file)
    if not reference.strip():
        raise HTTPException(status_code=400, detail="reference sentence is required")

    try:
        result = await get_stt_service().check_reading(data, reference)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - model/runtime failure
        logger.error("Reading check failed: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=f"reading check failed: {exc}") from exc
    payload = result.as_dict()
    heard = bool(str(payload.get("transcript") or "").strip())
    payload["silent"] = False if heard else await _is_silent(data)
    _note_speaking(day, heard)
    return payload


# ---------------------------------------------------------------------------
# Role-play (LLM-backed; moved to services/llm.py in plan phase 3)
# ---------------------------------------------------------------------------

@router.get("/api/speaking/scenario")
def speaking_scenario():
    """The speaking task of the lesson the learner is on.

    The tab used to offer a random role-play ("Bank", "Airport") to an A1
    learner, with no relation to the week being studied. This serves the task
    the curriculum already writes for the current day (week title, goals,
    starter line, target vocabulary) and falls back to the LLM only to make a
    *variant* of it.
    """
    focus = level_service.current_focus()
    task = speaking_topics.curriculum_task(focus)
    if task:
        return {"success": True, **task}

    words = speaking_topics.week_words(focus.week)
    location = random.choice(speaking_topics.locations_for(focus.level))
    try:
        text = llm.chat(
            [
                {
                    "role": "system",
                    "content": "Tu es un professeur de français qui prépare des jeux de rôle.",
                },
                {"role": "user", "content": speaking_topics.llm_prompt(focus, words, location)},
            ],
            temperature=0.7,
            max_tokens=600,
        )
    except (llm.LLMNotConfigured, llm.LLMError) as exc:
        logger.warning("scenario variant unavailable: %s", exc)
        return {
            "success": True,
            **speaking_topics.fallback_task(focus, words, location),
        }
    return {
        "success": True,
        **speaking_topics.parse_llm_scenario(text, focus, words, location),
    }


@router.get("/api/speaking/random-scenario")
def generate_random_scenario():
    """A *variant* of this week's task (kept for the "try another" button).

    Constrained to the current level, week theme and vocabulary; when the LLM is
    unavailable the deterministic variant keeps the button alive instead of
    answering 503.
    """
    focus = level_service.current_focus()
    words = speaking_topics.week_words(focus.week)
    location = random.choice(speaking_topics.locations_for(focus.level))

    prompt = speaking_topics.llm_prompt(focus, words, location)
    try:
        scenario_text = llm.chat(
            [
                {"role": "system", "content": "Tu es un professeur de français qui prépare des jeux de rôle."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.8,
            max_tokens=600,
        )
    except llm.LLMNotConfigured as exc:
        logger.warning("random-scenario unavailable: %s", exc)
        return {"success": True, **speaking_topics.fallback_task(focus, words, location)}
    except llm.LLMError as exc:
        logger.error("Scenario generation failed: %s", exc)
        return {"success": True, **speaking_topics.fallback_task(focus, words, location)}

    return {
        "success": True,
        **speaking_topics.parse_llm_scenario(scenario_text, focus, words, location),
    }


class RoleplayTurnRequest(BaseModel):
    """One turn of a tier 2/3 role-play exchange."""

    scenario: str = ""
    message: str
    ai_role: str = ""
    goals: list[str] = Field(default_factory=list)
    history: list[dict] = Field(default_factory=list)
    level: str = "A2"


class RoleplayFeedbackRequest(BaseModel):
    """Post-exchange review: summary plus at most three corrections."""

    scenario: str = ""
    history: list[dict] = Field(default_factory=list)
    level: str = "A2"


@router.post("/api/speaking/roleplay")
def roleplay_turn(request: RoleplayTurnRequest):
    """The AI character's next line in French (tier 2/3 conversation partner)."""
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="message is required")
    try:
        reply = grading.roleplay_reply(
            scenario=request.scenario,
            ai_role=request.ai_role,
            goals=request.goals,
            history=request.history,
            message=request.message,
            level=request.level,
        )
    except llm.LLMNotConfigured as exc:
        raise HTTPException(status_code=503, detail="The LLM is not configured.") from exc
    except llm.LLMError as exc:
        logger.error("Role-play turn failed: %s", exc)
        raise HTTPException(status_code=502, detail="Role-play turn failed.") from exc
    return {"reply": reply, "success": True}


@router.post("/api/speaking/roleplay/feedback")
def roleplay_review(request: RoleplayFeedbackRequest):
    """Summarise the exchange and list at most three corrections."""
    try:
        review = grading.roleplay_feedback(
            scenario=request.scenario, history=request.history, level=request.level
        )
    except llm.LLMNotConfigured as exc:
        raise HTTPException(status_code=503, detail="The LLM is not configured.") from exc
    except llm.LLMError as exc:
        logger.error("Role-play feedback failed: %s", exc)
        raise HTTPException(status_code=502, detail="Role-play feedback failed.") from exc
    return review


@router.post("/api/speaking/feedback")
def get_speaking_feedback(request: SpeakingRequest):
    """Legacy alias: returns the AI character's reply for one learner turn."""
    try:
        reply = grading.roleplay_reply(
            scenario=request.scenario,
            ai_role="",
            goals=request.targets or [],
            history=[],
            message=request.transcribed_text,
        )
    except llm.LLMNotConfigured as exc:
        raise HTTPException(status_code=503, detail="The LLM is not configured.") from exc
    except llm.LLMError as exc:
        logger.error("Speaking feedback failed: %s", exc)
        raise HTTPException(status_code=502, detail="Speaking feedback failed.") from exc
    return {"feedback": reply}

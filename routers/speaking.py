"""Speaking routes: TTS synthesis, verbatim STT and reading/pronunciation checks."""

from __future__ import annotations

import json
import logging
import os
import random
from dataclasses import asdict

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from core.schemas import SpeakingRequest, TTSRequest
from services import ai_service
from services.stt import get_stt_service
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
    """List every configured voice (edge-tts and Piper fallback)."""
    voices = [asdict(voice) for voice in get_tts_service().voices()]
    return {"voices": voices, "count": len(voices)}


@router.post("/api/audio/tts")
async def text_to_speech(request: TTSRequest):
    """Synthesize French text.

    Returns MP3 (edge-tts) or WAV (Piper fallback) with the matching MIME type.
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
            "X-TTS-Cached": "hit" if result.cached else "miss",
        },
    )


# ---------------------------------------------------------------------------
# STT
# ---------------------------------------------------------------------------

@router.post("/api/audio/transcribe")
async def transcribe_audio_endpoint(
    file: UploadFile = File(...),
    reference: str | None = Form(None),
    targets: str | None = Form(None),
):
    """Transcribe an uploaded recording verbatim.

    ``targets`` is accepted only for compatibility with the old client and is
    ignored: hints are what used to hide learner mistakes. Pass ``reference``
    (a single sentence) to also get a word-by-word alignment.
    """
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
    if reference:
        payload["alignment"] = align_reference(
            reference, transcription.words, low_confidence=stt.low_confidence
        ).as_dict()
    return payload


@router.post("/api/speaking/reading-check")
async def reading_check(
    file: UploadFile = File(...),
    reference: str = Form(...),
):
    """Score a read-aloud recording against the reference sentence.

    Returns per-word status (correct / uncertain / different / missing) plus
    extra words the learner added and an accuracy figure.
    """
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
    return result.as_dict()


# ---------------------------------------------------------------------------
# Role-play (LLM-backed; moved to services/llm.py in plan phase 3)
# ---------------------------------------------------------------------------

@router.get("/api/speaking/random-scenario")
async def generate_random_scenario():
    """Generate a detailed random French speaking scenario using AI."""
    try:
        import google.genai as genai

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return {"error": "API key not configured", "scenario": None}

        locations = [
            "Ticket office",
            "Restaurant",
            "Café",
            "Shopping center",
            "Kitchen (cooking class)",
            "Education (classroom)",
            "Travel agency",
            "Hotel",
            "Train station",
            "Airport",
            "Pharmacy",
            "Bank",
        ]
        location = random.choice(locations)

        prompt = f"""Create a French conversation role-play scenario at a {location}.

Language Level: A1-A2 (Beginner)

The student will have a CONVERSATION with an AI character. You are NOT creating teacher feedback - you are setting up a real dialogue.

Structure your response exactly like this:

**Scenario Title** (2-3 words)
[Name of the roleplay]

**Your Role** 
[Student role description]

**AI Character's Role**
[Character description]

**Opening Dialogue**
AI: [Opening sentence in French - keep it simple]

**Your Goals**
- [Goal 1]
- [Goal 2]
- [Goal 3]"""

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        scenario_text = response.text.strip() if response else ""

        return {
            "location": location,
            "scenario": scenario_text,
            "success": bool(scenario_text),
        }

    except Exception as e:  # noqa: BLE001 - LLM boundary
        logger.error(f"Failed to generate scenario: {e}")
        return {"error": f"Failed to generate scenario: {str(e)}", "scenario": None}


@router.post("/api/speaking/feedback")
async def get_speaking_feedback(request: SpeakingRequest):
    """Get AI feedback on the learner's speaking (conversation partner)."""
    try:
        response_text = ai_service.get_speaking_roleplay_response(
            scenario=request.scenario,
            transcribed_text=request.transcribed_text,
        )
        return {"feedback": response_text}
    except Exception as e:  # noqa: BLE001 - LLM boundary
        logger.error(f"Speaking feedback failed: {e}")
        raise HTTPException(status_code=500, detail=str(e)) from e

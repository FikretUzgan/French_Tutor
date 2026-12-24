"""
French Tutor - FastAPI Backend
High-performance web application for French language learning
Refactored to use modular architecture (Routers, Services, Core)
"""

import asyncio
import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Database
import db_core
from core.config import settings


class NoStaleStaticFiles(StaticFiles):
    """Static files that must be revalidated before reuse.

    Without this the browser is free to keep ``app.js``/``curriculum.js`` for
    hours (heuristic caching, no ``Cache-Control`` on the mount), so a fixed
    client could keep running old JavaScript against a new server contract.
    """

    def file_response(self, *args, **kwargs):  # type: ignore[override]
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache"
        return response

# Routers
from routers import (
    curriculum_router,
    grammar_router,
    homework_router,
    lessons_router,
    levels_router,
    srs_router,
    speaking_router,
    system_router,
    vocabulary_router,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# FastAPI Application Setup
# ============================================================================

app = FastAPI(
    title="French Tutor API",
    description="Fast French language learning platform with AI tutoring",
    version="2.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# API Routers Registration
# ============================================================================

# System routes (health, settings, setup)
app.include_router(system_router)

# Lesson routes (generate, retrieve, list)
app.include_router(lessons_router)

# Curriculum routes (v3 format: weeks, days, answer checking, exam grading)
app.include_router(curriculum_router)

# Speaking routes (feedback, transcription, TTS)
app.include_router(speaking_router)

# Homework routes (submission, grading)
app.include_router(homework_router)

# Vocabulary routes (learning management)
app.include_router(vocabulary_router)
app.include_router(grammar_router)

# SRS routes (spaced repetition system)
app.include_router(srs_router)

# Level routes (level screen, level exam gate)
app.include_router(levels_router)


# ============================================================================
# Static Files & Frontend
# ============================================================================

# Mount static files (CSS, JS)
# ``no-cache`` means "revalidate every load": the browser still gets a 304 when
# nothing changed, but it can no longer keep a stale app.js/curriculum.js for
# hours behind heuristic caching -- a stale client silently ignores new response
# headers (the slow-speech playback rate was exactly that trap).
app.mount("/static", NoStaleStaticFiles(directory="static"), name="static")


async def _warm_up_stt() -> None:
    """Load the STT model once at startup so the first request is fast."""
    from services.stt import get_stt_service

    try:
        service = get_stt_service()
        await service.warm_up()
        logger.info(
            "STT ready: model=%s device=%s",
            service.engine.model_name,
            service.engine.active_device,
        )
    except Exception as exc:  # noqa: BLE001 - optional at startup
        logger.error("STT warm-up failed (transcription will retry on demand): %s", exc)


async def _warm_up_tts() -> None:
    """Load the local TTS model at startup so the first click is not slow.

    Pocket TTS takes a few seconds to load its weights; without this the first
    "listen" request paid that cost (measured 6.5 s vs 0.8 s once warm).
    """
    from services.tts import get_tts_service

    try:
        service = get_tts_service()
        engine_name = await service.warm_up()
        if engine_name:
            logger.info("TTS model warm: %s", engine_name)
        else:
            logger.info("TTS warm-up skipped (no local model on %s)", service.default_engine)
    except Exception as exc:  # noqa: BLE001 - optional at startup
        logger.error("TTS warm-up failed (synthesis will retry on demand): %s", exc)


@app.on_event("startup")
async def startup_event():
    """Initialize app on startup."""
    logger.info("French Tutor API starting...")

    # Initialize database
    try:
        db_core.init_db()
        import db_curriculum

        db_curriculum.init_tables()
        logger.info("Database initialized")
    except Exception as e:  # noqa: BLE001 - startup must continue
        logger.error(f"Failed to initialize database: {e}", exc_info=True)

    # Curriculum (v3 week files)
    try:
        from services import curriculum_service

        weeks = curriculum_service.available_weeks()
        logger.info(
            "Curriculum ready: %d week file(s) %s",
            len(weeks),
            [w["week"] for w in weeks],
        )
    except Exception as e:  # noqa: BLE001 - startup must continue
        logger.error(f"Curriculum loader failed: {e}", exc_info=True)

    # Progress sync (private repo in data/progress): push what an offline session left
    try:
        from services import progress_sync

        progress_sync.start()
        if progress_sync.enabled():
            logger.info("Progress sync on: %s", progress_sync.REPO_DIR)
        else:
            logger.info("Progress sync off (run tools/progress_sync.py setup)")
    except Exception as e:  # noqa: BLE001 - startup must continue
        logger.error(f"Progress sync failed to start: {e}", exc_info=True)

    # TTS engines (edge-tts default, Piper offline fallback)
    try:
        from services.tts import get_tts_service
        tts = get_tts_service()
        logger.info(
            "TTS ready: engines=%s default_engine=%s voice=%s cache=%s",
            ",".join(sorted(tts.engines)),
            tts.default_engine,
            settings.TTS_VOICE,
            settings.TTS_CACHE_DIR,
        )
    except Exception as e:  # noqa: BLE001 - startup must continue
        logger.error(f"TTS initialisation failed: {e}", exc_info=True)

    # STT warm-up in the background (loads/loads-down the model once)
    if settings.STT_WARMUP:
        asyncio.create_task(_warm_up_stt())
    else:
        logger.info("STT warm-up disabled (STT_WARMUP=false)")

    # TTS warm-up in the background (Pocket weights take a few seconds)
    if settings.TTS_WARMUP:
        asyncio.create_task(_warm_up_tts())
    else:
        logger.info("TTS warm-up disabled (TTS_WARMUP=false)")

    # LLM key: value never logged, only where it came from (env / gitignored file)
    if settings.LLM_API_KEY:
        logger.info(
            "LLM key loaded from %s (model=%s)",
            settings.LLM_API_KEY_SOURCE or "env",
            settings.LLM_MODEL,
        )
    else:
        logger.warning(
            "LLM key missing: put it in %s (gitignored) or set LLM_API_KEY. "
            "Phase 3 features will stay disabled.",
            settings.LLM_API_KEY_FILE,
        )


@app.on_event("shutdown")
async def shutdown_event():
    """Let a running checkpoint finish so Ctrl+C never leaves a half commit."""
    from services import progress_sync

    await asyncio.to_thread(progress_sync.wait_idle, 60)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)

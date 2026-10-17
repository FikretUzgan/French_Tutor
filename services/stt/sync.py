"""Synchronous helpers for scripts and one-off checks."""

from __future__ import annotations

from .models import Transcription
from .service import get_stt_service


def transcribe_sync(audio) -> Transcription:
    """Blocking transcription helper (scripts, tests, prerender checks)."""
    return get_stt_service().engine.transcribe(audio)

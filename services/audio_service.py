"""Audio service facade.

The real work lives in :mod:`services.stt` (verbatim local faster-whisper
transcription + reference alignment) and :mod:`services.tts`.

This module only keeps a small, synchronous, backwards-compatible surface for
scripts. It intentionally contains **no** prompt hints, no "correction"
dictionary and no similarity-based snapping to the target sentence: those
mechanics hid learner errors (IS_PLANI.md §3.3).
"""

from __future__ import annotations

from .stt import (
    AlignmentResult,
    Transcription,
    get_stt_service,
    transcribe_sync as _transcribe_sync,
)


def transcribe_audio(audio, reference: str | None = None) -> str:
    """Return the verbatim transcript of ``audio`` (path, bytes or file object).

    ``reference`` is never sent to the model; it is only kept for call-site
    compatibility. Use :func:`check_reading` to compare against it.
    """
    return _transcribe_sync(audio).text


def transcribe_audio_detailed(audio) -> Transcription:
    """Return the full transcription (text, language, word timings/probabilities)."""
    return _transcribe_sync(audio)


def check_reading(audio, reference: str) -> AlignmentResult:
    """Align a read-aloud recording against ``reference`` (sync helper)."""
    from .stt.align import align_reference

    transcript = _transcribe_sync(audio)
    return align_reference(reference, transcript.words)


__all__ = [
    "AlignmentResult",
    "Transcription",
    "check_reading",
    "get_stt_service",
    "transcribe_audio",
    "transcribe_audio_detailed",
]

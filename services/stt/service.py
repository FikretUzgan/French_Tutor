"""STT service: verbatim transcription plus reference-based reading checks."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import BinaryIO

from core.config import settings

from .align import align_reference
from .engine import FasterWhisperEngine
from .models import AlignmentResult, SpokenWord, Transcription

logger = logging.getLogger(__name__)


class STTService:
    def __init__(self, engine: FasterWhisperEngine | None = None, low_confidence: float | None = None):
        self.engine = engine or FasterWhisperEngine(
            model_name=settings.STT_MODEL,
            device=settings.STT_DEVICE,
            compute_type=settings.STT_COMPUTE,
            cpu_compute_type=settings.STT_CPU_COMPUTE,
            language=settings.STT_LANGUAGE,
            beam_size=settings.STT_BEAM_SIZE,
            vad_filter=settings.STT_VAD_FILTER,
            download_root=Path(settings.STT_MODEL_DIR),
        )
        self.low_confidence = (
            settings.STT_LOW_CONFIDENCE if low_confidence is None else low_confidence
        )

    # -- transcription ----------------------------------------------------
    async def transcribe(self, audio) -> Transcription:
        """Transcribe a path, bytes or binary file object, verbatim."""
        if isinstance(audio, (bytes, bytearray, memoryview)) and len(audio) == 0:
            raise ValueError("empty audio")
        if hasattr(audio, "seek"):
            try:
                audio.seek(0)
            except Exception:  # noqa: BLE001 - non-seekable stream
                pass
        return await asyncio.to_thread(self.engine.transcribe, audio)

    async def transcribe_bytes(self, data: bytes) -> Transcription:
        return await self.transcribe(data)

    # -- reading check ----------------------------------------------------
    async def check_reading(
        self,
        audio,
        reference: str,
        low_confidence: float | None = None,
    ) -> AlignmentResult:
        transcript = await self.transcribe(audio)
        return align_reference(
            reference=reference,
            spoken_words=transcript.words,
            low_confidence=self.low_confidence if low_confidence is None else low_confidence,
        )

    async def warm_up(self) -> None:
        await asyncio.to_thread(self.engine.warm_up)


_service: STTService | None = None


def get_stt_service() -> STTService:
    global _service
    if _service is None:
        _service = STTService()
    return _service


def reset_stt_service() -> None:
    """Testing helper: drop the cached singleton."""
    global _service
    _service = None

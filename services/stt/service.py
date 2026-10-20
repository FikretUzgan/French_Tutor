"""STT service: verbatim transcription plus reference-based reading checks.

Two engines are available and both keep the same contract (``transcribe`` +
``warm_up``):

* ``kyutai`` — default, Kyutai STT (delayed streams modeling), streaming decoder
  with word timestamps but no per-word confidence (IS_PLANI.md §3.3).
* ``faster-whisper`` — legacy, only built when ``WHISPER_ENABLED=true``; local
  GPU with per-word probabilities.
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from core.config import settings

from .align import align_reference
from .engine import FasterWhisperEngine
from .kyutai_engine import KyutaiSTTEngine
from .models import AlignmentResult, Transcription

logger = logging.getLogger(__name__)

KYUTAI_ALIASES = {"kyutai", "kyutai-stt", "delayed-streams", "delayed-streams-modeling"}
WHISPER_ALIASES = {"faster-whisper", "faster_whisper", "whisper"}


def build_engine(choice: str | None = None) -> FasterWhisperEngine | KyutaiSTTEngine:
    """Build the engine named by ``STT_ENGINE``; Kyutai unless whisper is enabled."""
    name = (choice if choice is not None else settings.STT_ENGINE or "").strip().lower()
    if name in WHISPER_ALIASES:
        if not settings.WHISPER_ENABLED:
            logger.warning(
                "STT_ENGINE=%r asks for faster-whisper, which is legacy and disabled "
                "(WHISPER_ENABLED=false); using Kyutai STT instead",
                name,
            )
        else:
            return FasterWhisperEngine(
                model_name=settings.STT_MODEL,
                device=settings.STT_DEVICE,
                compute_type=settings.STT_COMPUTE,
                cpu_compute_type=settings.STT_CPU_COMPUTE,
                language=settings.STT_LANGUAGE,
                beam_size=settings.STT_BEAM_SIZE,
                vad_filter=settings.STT_VAD_FILTER,
                download_root=Path(settings.STT_MODEL_DIR),
            )
    elif name not in KYUTAI_ALIASES:
        logger.warning("Unknown STT_ENGINE %r; using Kyutai STT", name)
    return KyutaiSTTEngine(
        hf_repo=settings.KYUTAI_MODEL,
        device=settings.KYUTAI_DEVICE,
        dtype=settings.KYUTAI_DTYPE,
        language=settings.STT_LANGUAGE,
        hf_home=settings.MODELS_HF_HOME,
    )


class STTService:
    def __init__(
        self,
        engine: FasterWhisperEngine | KyutaiSTTEngine | None = None,
        low_confidence: float | None = None,
    ):
        self.engine = engine if engine is not None else build_engine()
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

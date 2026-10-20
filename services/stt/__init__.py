"""STT package: two interchangeable engines + reference alignment.

* :class:`KyutaiSTTEngine` (default) — Kyutai STT (delayed streams modeling),
  streaming decoder with word timestamps, no per-word probability.
* :class:`FasterWhisperEngine` — legacy local faster-whisper; only built when
  ``WHISPER_ENABLED=true`` (comparison tools, machines that cannot run Kyutai).

Typical use::

    from services.stt import get_stt_service, align_reference

    stt = get_stt_service()
    result = await stt.transcribe(audio_bytes)        # verbatim transcript
    check = await stt.check_reading(audio_bytes, "S'il fait beau, je sors.")
"""

from .align import align_reference, compare_key, normalize_text, tokenize
from .engine import FasterWhisperEngine, cuda_device_count, register_cuda_dlls
from .kyutai_engine import KyutaiSTTEngine, STTEngineError, words_from_tokens
from .models import AlignmentResult, SpokenWord, TokenFeedback, Transcription
from .service import STTService, build_engine, get_stt_service, reset_stt_service
from .sync import transcribe_sync

__all__ = [
    "AlignmentResult",
    "FasterWhisperEngine",
    "KyutaiSTTEngine",
    "STTEngineError",
    "STTService",
    "SpokenWord",
    "TokenFeedback",
    "Transcription",
    "align_reference",
    "build_engine",
    "compare_key",
    "cuda_device_count",
    "get_stt_service",
    "normalize_text",
    "register_cuda_dlls",
    "reset_stt_service",
    "tokenize",
    "transcribe_sync",
    "words_from_tokens",
]

"""STT package: local faster-whisper + reference alignment.

Typical use::

    from services.stt import get_stt_service, align_reference

    stt = get_stt_service()
    result = await stt.transcribe(audio_bytes)        # verbatim transcript
    check = await stt.check_reading(audio_bytes, "S'il fait beau, je sors.")
"""

from .align import align_reference, compare_key, normalize_text, tokenize
from .engine import FasterWhisperEngine, cuda_device_count, register_cuda_dlls
from .models import AlignmentResult, SpokenWord, TokenFeedback, Transcription
from .service import STTService, get_stt_service, reset_stt_service
from .sync import transcribe_sync

__all__ = [
    "AlignmentResult",
    "FasterWhisperEngine",
    "STTService",
    "SpokenWord",
    "TokenFeedback",
    "Transcription",
    "align_reference",
    "compare_key",
    "cuda_device_count",
    "get_stt_service",
    "normalize_text",
    "register_cuda_dlls",
    "reset_stt_service",
    "tokenize",
    "transcribe_sync",
]

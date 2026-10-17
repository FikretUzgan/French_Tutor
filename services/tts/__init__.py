"""TTS package: edge-tts (default) with a Piper offline fallback.

Typical use::

    from services.tts import get_tts_service

    result = await get_tts_service().synthesize("Bonjour !", voice="fr-FR-DeniseNeural")
    result.audio         # bytes
    result.media_type    # "audio/mpeg"
"""

from .base import (
    ALL_VOICES,
    DEFAULT_FALLBACK_VOICE,
    DEFAULT_VOICE,
    EDGE_VOICES,
    PIPER_VOICES,
    SynthesisResult,
    TTSEngine,
    TTSError,
    VoiceError,
    VoiceInfo,
    normalize_rate,
    rate_to_length_scale,
    resolve_voice,
)
from .cache import AudioCache
from .edge_engine import EdgeEngine
from .piper_engine import PiperEngine
from .service import TTSService, get_tts_service, reset_tts_service

__all__ = [
    "ALL_VOICES",
    "AudioCache",
    "DEFAULT_FALLBACK_VOICE",
    "DEFAULT_VOICE",
    "EDGE_VOICES",
    "EdgeEngine",
    "PIPER_VOICES",
    "PiperEngine",
    "SynthesisResult",
    "TTSEngine",
    "TTSError",
    "TTSService",
    "VoiceError",
    "VoiceInfo",
    "get_tts_service",
    "normalize_rate",
    "rate_to_length_scale",
    "reset_tts_service",
    "resolve_voice",
]

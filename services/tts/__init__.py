"""TTS package: edge-tts (default) with Piper and Pocket TTS alternatives.

Typical use::

    from services.tts import get_tts_service

    result = await get_tts_service().synthesize("Bonjour !", voice="fr-FR-DeniseNeural")
    result.audio         # bytes
    result.media_type    # "audio/mpeg"

Engine roles (IS_PLANI.md §3.2):

* ``edge``   — default, network, MP3, full rate control.
* ``piper``  — offline fallback, WAV, full rate control.
* ``pocket`` — Kyutai Pocket TTS, offline CPU, WAV, **no** rate control: a
  slowed request is served by ``edge`` instead of silently ignoring the rate.
"""

from .base import (
    ALL_VOICES,
    DEFAULT_FALLBACK_VOICE,
    DEFAULT_VOICE,
    EDGE_VOICES,
    PIPER_VOICES,
    POCKET_VOICES,
    SynthesisResult,
    TTSEngine,
    TTSError,
    VoiceError,
    VoiceInfo,
    is_neutral_rate,
    normalize_rate,
    rate_to_length_scale,
    resolve_voice,
)
from .cache import AudioCache
from .edge_engine import EdgeEngine
from .piper_engine import PiperEngine
from .pocket_engine import PocketTTSEngine
from .service import TTSService, build_default_engines, get_tts_service, reset_tts_service

__all__ = [
    "ALL_VOICES",
    "AudioCache",
    "DEFAULT_FALLBACK_VOICE",
    "DEFAULT_VOICE",
    "EDGE_VOICES",
    "EdgeEngine",
    "PIPER_VOICES",
    "POCKET_VOICES",
    "PiperEngine",
    "PocketTTSEngine",
    "SynthesisResult",
    "TTSEngine",
    "TTSError",
    "TTSService",
    "VoiceError",
    "VoiceInfo",
    "build_default_engines",
    "get_tts_service",
    "is_neutral_rate",
    "normalize_rate",
    "rate_to_length_scale",
    "reset_tts_service",
    "resolve_voice",
]

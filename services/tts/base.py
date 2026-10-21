"""Shared types and helpers for the TTS layer.

The TTS layer is deliberately engine-agnostic: every engine implements
``TTSEngine.synthesize`` and returns bytes plus the matching MIME type.

Engines differ in what they can do with a speaking rate.  ``edge`` and
``piper`` take a rate, Kyutai Pocket TTS does not, so an engine advertises
that with ``accepts_rate`` and :class:`~services.tts.service.TTSService`
routes a slowed request elsewhere (see IS_PLANI.md §3.2).
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass


class TTSError(RuntimeError):
    """Raised when a synthesis request cannot be fulfilled."""


class VoiceError(TTSError, ValueError):
    """Raised when a voice id is unknown or unavailable."""


@dataclass(frozen=True)
class VoiceInfo:
    id: str
    label: str
    lang: str
    gender: str
    engine: str


@dataclass(frozen=True)
class SynthesisResult:
    audio: bytes
    media_type: str
    engine: str
    voice: str
    rate: str
    text: str
    cached: bool = False
    #: Playback speed the client must apply to honour ``rate``. 1.0 means the
    #: audio already carries the requested speed (edge, Piper, or a Pocket take
    #: that was time-stretched on the server).
    playback_rate: float = 1.0
    #: Duration factor actually applied to the audio before it was returned.
    #: 1.0 means untouched; 1.33 means the file is a third longer than the
    #: engine's normal take.
    stretch: float = 1.0


class TTSEngine(ABC):
    """Interface every TTS engine must implement."""

    name: str = "base"
    media_type: str = "audio/mpeg"
    #: ``False`` when the engine cannot change the speaking rate at all.
    #: The service then serves slowed requests with another engine instead of
    #: silently returning normal-speed audio.
    accepts_rate: bool = True

    @abstractmethod
    async def synthesize(self, text: str, voice: str, rate: str) -> bytes:
        """Return encoded audio for ``text``."""

    def available_voices(self) -> dict[str, VoiceInfo]:
        return {}


# ---------------------------------------------------------------------------
# Voice catalogue
# ---------------------------------------------------------------------------

EDGE_VOICES: dict[str, VoiceInfo] = {
    v.id: v
    for v in [
        VoiceInfo("fr-FR-DeniseNeural", "Denise (Fransiz, kadin)", "fr-FR", "f", "edge"),
        VoiceInfo("fr-FR-HenriNeural", "Henri (Fransiz, erkek)", "fr-FR", "m", "edge"),
        VoiceInfo(
            "fr-FR-VivienneMultilingualNeural",
            "Vivienne (cok dilli, kadin)",
            "fr-FR",
            "f",
            "edge",
        ),
        VoiceInfo(
            "fr-FR-RemyMultilingualNeural",
            "Remy (cok dilli, erkek)",
            "fr-FR",
            "m",
            "edge",
        ),
        VoiceInfo("fr-CA-SylvieNeural", "Sylvie (Kanada, kadin)", "fr-CA", "f", "edge"),
        VoiceInfo("fr-CA-AntoineNeural", "Antoine (Kanada, erkek)", "fr-CA", "m", "edge"),
        VoiceInfo("fr-BE-CharlineNeural", "Charline (Belcika, kadin)", "fr-BE", "f", "edge"),
        VoiceInfo("fr-BE-GerardNeural", "Gerard (Belcika, erkek)", "fr-BE", "m", "edge"),
        VoiceInfo("fr-CH-ArianeNeural", "Ariane (Isvicre, kadin)", "fr-CH", "f", "edge"),
        VoiceInfo("fr-CH-FabriceNeural", "Fabrice (Isvicre, erkek)", "fr-CH", "m", "edge"),
    ]
}

PIPER_VOICES: dict[str, VoiceInfo] = {
    "fr_FR-siwis-medium": VoiceInfo(
        "fr_FR-siwis-medium", "Piper siwis (cevrimdisi, kadin)", "fr-FR", "f", "piper"
    ),
    "fr_FR-upmc-medium": VoiceInfo(
        "fr_FR-upmc-medium", "Piper upmc (cevrimdisi, kadin/erkek)", "fr-FR", "f", "piper"
    ),
}

#: Kyutai Pocket TTS (local, ~100M parameters, GPU when available). All 27
#: French voices were measured with ``tools/probe_voices.py`` (median F0) and
#: then listened to; these eight are the shortlist — 4 male, 4 female, spread
#: over the pitch range so the learners hear different speakers. Swap any of
#: them for another measured voice by changing its line here and its entry in
#: ``POCKET_VOICE_PROMPTS`` (pitch table: IS_PLANI.md §3.2.1).
#: ``pocket-clone`` conditions on a local wav file (POCKET_CLONE_WAV).
POCKET_VOICES: dict[str, VoiceInfo] = {
    "pocket-fr-anna": VoiceInfo(
        "pocket-fr-anna", "Pocket anna (yerel, kadin, ~203 Hz)", "fr-FR", "f", "pocket"
    ),
    "pocket-fr-estelle": VoiceInfo(
        "pocket-fr-estelle", "Pocket estelle (yerel, kadin, ~231 Hz)", "fr-FR", "f", "pocket"
    ),
    "pocket-fr-eve": VoiceInfo(
        "pocket-fr-eve", "Pocket eve (yerel, kadin, ~176 Hz)", "fr-FR", "f", "pocket"
    ),
    "pocket-fr-caro": VoiceInfo(
        "pocket-fr-caro", "Pocket caro (yerel, kadin, ~166 Hz)", "fr-FR", "f", "pocket"
    ),
    "pocket-fr-charles": VoiceInfo(
        "pocket-fr-charles", "Pocket charles (yerel, erkek, ~72 Hz)", "fr-FR", "m", "pocket"
    ),
    "pocket-fr-jean": VoiceInfo(
        "pocket-fr-jean", "Pocket jean (yerel, erkek, ~94 Hz)", "fr-FR", "m", "pocket"
    ),
    "pocket-fr-george": VoiceInfo(
        "pocket-fr-george", "Pocket george (yerel, erkek, ~109 Hz)", "fr-FR", "m", "pocket"
    ),
    "pocket-fr-peter": VoiceInfo(
        "pocket-fr-peter", "Pocket peter (yerel, erkek, ~87 Hz)", "fr-FR", "m", "pocket"
    ),
    "pocket-clone": VoiceInfo(
        "pocket-clone", "Pocket klon (POCKET_CLONE_WAV dosyasi)", "fr-FR", "f", "pocket"
    ),
}

ALL_VOICES: dict[str, VoiceInfo] = {**EDGE_VOICES, **PIPER_VOICES, **POCKET_VOICES}

DEFAULT_VOICE = "fr-FR-DeniseNeural"
DEFAULT_FALLBACK_VOICE = "fr_FR-siwis-medium"


def resolve_voice(voice: str | None) -> VoiceInfo:
    """Look up a voice by id, defaulting to Denise."""
    if not voice:
        return EDGE_VOICES[DEFAULT_VOICE]
    info = ALL_VOICES.get(voice)
    if info is None:
        known = ", ".join(sorted(ALL_VOICES))
        raise VoiceError(f"unknown voice '{voice}'. Known voices: {known}")
    return info


# ---------------------------------------------------------------------------
# Rate handling
# ---------------------------------------------------------------------------

_RATE_RE = re.compile(r"^\s*([+-]?)\s*(\d{1,3})\s*%?\s*$")


def normalize_rate(rate: str | int | float | None, default: str = "+0%") -> str:
    """Normalise a rate to edge-tts format, e.g. ``-15`` -> ``-15%``."""
    if rate is None or rate == "":
        return default
    if isinstance(rate, (int, float)):
        pct = int(round(float(rate)))
        return f"{pct:+d}%"
    match = _RATE_RE.match(str(rate))
    if not match:
        raise ValueError(f"invalid rate '{rate}' (expected e.g. '+0%' or '-15%')")
    sign, digits = match.groups()
    pct = int(digits)
    if sign == "-":
        pct = -pct
    if pct > 100 or pct < -90:
        raise ValueError(f"rate out of range: '{rate}'")
    return f"{pct:+d}%"


def is_neutral_rate(rate: str | None) -> bool:
    """True when ``rate`` asks for normal speed (``"+0%"`` / empty)."""
    if rate is None or rate == "":
        return True
    try:
        return normalize_rate(rate) == "+0%"
    except ValueError:
        return False


def rate_to_length_scale(rate: str) -> float:
    """Convert an edge-style rate string to a Piper ``length_scale``."""
    pct = int(round(float(rate.replace("%", ""))))
    speed = max(0.1, 1.0 + pct / 100.0)
    return round(1.0 / speed, 4)


def rate_to_playback_rate(rate: str | None) -> float:
    """Playback speed (1.0 = normal) that reproduces an edge-style rate.

    ``-15%`` means "85 % of normal speed", so a browser playing the same audio
    with ``playbackRate = 0.85`` sounds exactly like a native -15 % rendering
    (Chrome/Edge keep the pitch unless ``preservesPitch`` is turned off).
    """
    if is_neutral_rate(rate):
        return 1.0
    try:
        pct = int(round(float(str(rate).replace("%", ""))))
    except (TypeError, ValueError):
        return 1.0
    return round(min(2.0, max(0.25, 1.0 + pct / 100.0)), 4)

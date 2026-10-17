"""Unit tests for the TTS layer (no network, no model)."""

from __future__ import annotations

import asyncio

import pytest

from core.config import settings
from services.tts.base import (
    EDGE_VOICES,
    TTSEngine,
    TTSError,
    VoiceError,
    normalize_rate,
    rate_to_length_scale,
    resolve_voice,
)
from services.tts.cache import AudioCache
from services.tts.service import TTSService


class StubEngine(TTSEngine):
    def __init__(self, name: str, media_type: str = "audio/mpeg", payload: bytes = b"ID3data", fail: int = 0):
        self.name = name
        self.media_type = media_type
        self.payload = payload
        self.fail = fail
        self.calls: list[tuple[str, str, str]] = []

    def available_voices(self):
        from services.tts.base import EDGE_VOICES, PIPER_VOICES

        return PIPER_VOICES if self.name == "piper" else EDGE_VOICES
    async def synthesize(self, text: str, voice: str, rate: str) -> bytes:
        self.calls.append((text, voice, rate))
        if self.fail:
            self.fail -= 1
            raise TTSError(f"{self.name} is down")
        return self.payload


def make_service(tmp_path, edge: StubEngine, piper: StubEngine | None = None, **kwargs) -> TTSService:
    engines = {"edge": edge}
    if piper is not None:
        engines["piper"] = piper
    return TTSService(
        engines=engines,
        cache=AudioCache(tmp_path / "cache"),
        default_engine="edge",
        fallback_engine="piper" if piper is not None else None,
        **kwargs,
    )


# -- rate handling -----------------------------------------------------------

@pytest.mark.parametrize(
    "value,expected",
    [(None, "+0%"), ("-15", "-15%"), ("-15%", "-15%"), ("+20%", "+20%"), ("0", "+0%"), (-10, "-10%")],
)
def test_normalize_rate(value, expected):
    assert normalize_rate(value) == expected


@pytest.mark.parametrize("value", ["fast", "--5", "500%", "abc"])
def test_normalize_rate_rejects_garbage(value):
    with pytest.raises(ValueError):
        normalize_rate(value)


def test_rate_to_length_scale():
    assert rate_to_length_scale("+0%") == 1.0
    assert rate_to_length_scale("-15%") == pytest.approx(1.1765, abs=1e-4)
    assert rate_to_length_scale("+25%") == pytest.approx(0.8)


# -- voices ------------------------------------------------------------------

def test_resolve_voice_defaults_to_denise():
    assert resolve_voice(None).id == "fr-FR-DeniseNeural"
    assert resolve_voice("").id == "fr-FR-DeniseNeural"


def test_resolve_voice_knows_piper_and_edge():
    assert resolve_voice("fr_FR-siwis-medium").engine == "piper"
    assert resolve_voice("fr-FR-HenriNeural").engine == "edge"


def test_resolve_voice_rejects_unknown():
    with pytest.raises(VoiceError):
        resolve_voice("xx-YY-Nope")


# -- cache -------------------------------------------------------------------

def test_cache_key_is_stable_and_sensitive():
    key = AudioCache.make_key("edge", "fr-FR-DeniseNeural", "+0%", "Bonjour")
    assert key == AudioCache.make_key("edge", "fr-FR-DeniseNeural", "+0%", "Bonjour")
    assert key != AudioCache.make_key("edge", "fr-FR-DeniseNeural", "-15%", "Bonjour")
    assert key != AudioCache.make_key("piper", "fr-FR-DeniseNeural", "+0%", "Bonjour")


def test_cache_roundtrip(tmp_path):
    cache = AudioCache(tmp_path)
    key = AudioCache.make_key("edge", "v", "+0%", "Salut")
    assert cache.get(key) is None
    cache.put(key, b"mp3-bytes", "audio/mpeg")
    audio, media_type = cache.get(key)
    assert audio == b"mp3-bytes"
    assert media_type == "audio/mpeg"
    assert cache.delete(key) == 1


# -- service -----------------------------------------------------------------

def test_service_synthesizes_and_caches(tmp_path):
    edge = StubEngine("edge")
    service = make_service(tmp_path, edge)

    first = asyncio.run(service.synthesize("Bonjour", voice="fr-FR-DeniseNeural", use_cache=True))
    second = asyncio.run(service.synthesize("Bonjour", voice="fr-FR-DeniseNeural", use_cache=True))

    assert first.audio == b"ID3data"
    assert first.media_type == "audio/mpeg"
    assert first.engine == "edge"
    assert first.cached is False
    assert second.cached is True
    assert len(edge.calls) == 1


def test_service_falls_back_to_piper(tmp_path):
    edge = StubEngine("edge", fail=10)
    piper = StubEngine("piper", media_type="audio/wav", payload=b"RIFFwav")
    service = make_service(tmp_path, edge, piper)

    result = asyncio.run(service.synthesize("Bonjour"))

    assert result.engine == "piper"
    assert result.media_type == "audio/wav"
    assert result.voice == settings.PIPER_VOICE
    assert result.audio == b"RIFFwav"


def test_service_raises_when_every_engine_fails(tmp_path):
    service = make_service(tmp_path, StubEngine("edge", fail=10), StubEngine("piper", fail=10))
    with pytest.raises(TTSError):
        asyncio.run(service.synthesize("Bonjour"))


def test_service_rejects_empty_and_long_text(tmp_path):
    service = make_service(tmp_path, StubEngine("edge"))
    with pytest.raises(TTSError):
        asyncio.run(service.synthesize("   "))

    original = settings.TTS_MAX_CHARS
    settings.TTS_MAX_CHARS = 10
    try:
        with pytest.raises(TTSError):
            asyncio.run(service.synthesize("x" * 50))
    finally:
        settings.TTS_MAX_CHARS = original


def test_service_voices_include_both_engines(tmp_path):
    from services.tts.base import PIPER_VOICES

    service = make_service(tmp_path, StubEngine("edge"), StubEngine("piper"))
    ids = {voice.id for voice in service.voices()}
    assert set(EDGE_VOICES) <= ids
    assert set(PIPER_VOICES) <= ids

"""Unit tests for the Pocket TTS engine and the rate routing (no model, no net)."""

from __future__ import annotations

import asyncio

import pytest

from core.config import settings
from services.tts.base import (
    POCKET_VOICES,
    TTSEngine,
    TTSError,
    VoiceError,
    is_neutral_rate,
)
from services.tts.cache import AudioCache
from services.tts.pocket_engine import (
    POCKET_VOICE_PROMPTS,
    PocketTTSEngine,
    ungated_voice_url,
)
from services.tts.service import TTSService


class StubEngine(TTSEngine):
    def __init__(
        self,
        name: str,
        media_type: str = "audio/mpeg",
        payload: bytes = b"ID3data",
        accepts_rate: bool = True,
    ):
        self.name = name
        self.media_type = media_type
        self.payload = payload
        self.accepts_rate = accepts_rate
        self.calls: list[tuple[str, str, str]] = []

    def available_voices(self):
        return {}

    async def synthesize(self, text: str, voice: str, rate: str) -> bytes:
        self.calls.append((text, voice, rate))
        return self.payload


def make_service(tmp_path, engines: dict[str, TTSEngine], **kwargs) -> TTSService:
    return TTSService(
        engines=engines,
        cache=AudioCache(tmp_path / "cache"),
        default_engine="edge",
        **kwargs,
    )


# -- rate semantics ----------------------------------------------------------

@pytest.mark.parametrize(
    "value,expected",
    [(None, True), ("", True), ("+0%", True), ("0", True), ("-15%", False), ("+20%", False)],
)
def test_is_neutral_rate(value, expected):
    assert is_neutral_rate(value) is expected


def test_pocket_declares_no_rate_control():
    engine = PocketTTSEngine()
    assert engine.accepts_rate is False
    assert engine.media_type == "audio/wav"


def test_pocket_rejects_a_slow_request_before_loading_the_model():
    engine = PocketTTSEngine()
    with pytest.raises(TTSError) as excinfo:
        asyncio.run(engine.synthesize("Bonjour", "pocket-fr-estelle", "-15%"))
    assert "rate" in str(excinfo.value)
    # the guard runs first: no weights were touched
    assert engine._model is None


# -- voice catalogue ---------------------------------------------------------

def test_pocket_voice_catalogue_matches_prompt_table():
    engine = PocketTTSEngine()
    assert engine.available_voices() == POCKET_VOICES
    assert set(POCKET_VOICES) == set(POCKET_VOICE_PROMPTS)
    assert POCKET_VOICE_PROMPTS["pocket-fr-estelle"] == "estelle"


def test_pocket_estelle_prompt_prefers_the_precomputed_voice():
    engine = PocketTTSEngine()
    candidates = engine._prompt_candidates("pocket-fr-estelle")
    assert candidates[0] == "estelle"
    # the ungated mirror keeps the voice usable without a Hugging Face login
    assert candidates[1] == ungated_voice_url("estelle")


def test_pocket_male_voice_uses_the_measured_embedding():
    engine = PocketTTSEngine()
    candidates = engine._prompt_candidates("pocket-fr-jean")
    assert candidates[0] == "jean"
    assert candidates[1] == (
        "hf://kyutai/pocket-tts-without-voice-cloning/languages/french/embeddings/jean.safetensors"
    )
    # only estelle has a published sample wav to fall back on
    assert len(candidates) == 2


def test_pocket_clone_voice_needs_a_reference_wav():
    engine = PocketTTSEngine()
    with pytest.raises(VoiceError):
        engine._prompt_candidates("pocket-clone")

    configured = PocketTTSEngine(clone_wav="C:/tmp/voix.wav")
    assert configured._prompt_candidates("pocket-clone") == ["C:/tmp/voix.wav"]


def test_pocket_accepts_an_explicit_prompt():
    engine = PocketTTSEngine()
    # ids outside the catalogue are passed through as paths/URLs
    explicit = "hf://kyutai/tts-voices/alba/casual.wav"
    assert engine._prompt_candidates(explicit) == [explicit]


# -- service routing ---------------------------------------------------------

def test_slow_request_is_served_by_edge_not_pocket(tmp_path):
    edge = StubEngine("edge")
    pocket = PocketTTSEngine()  # real engine: no model may be loaded here
    service = make_service(tmp_path, {"edge": edge, "pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-estelle", rate="-15%"))

    assert result.engine == "edge"
    assert result.voice == settings.TTS_VOICE
    assert pocket._model is None


def test_normal_speed_request_reaches_pocket(tmp_path):
    edge = StubEngine("edge")
    pocket = StubEngine("pocket", media_type="audio/wav", payload=b"RIFFwav", accepts_rate=False)
    service = make_service(tmp_path, {"edge": edge, "pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-estelle"))

    assert result.engine == "pocket"
    assert result.media_type == "audio/wav"
    assert pocket.calls == [("Bonjour", "pocket-fr-estelle", "+0%")]
    assert edge.calls == []


def test_edge_voice_at_slow_speed_stays_on_edge(tmp_path):
    edge = StubEngine("edge")
    pocket = StubEngine("pocket", accepts_rate=False)
    service = make_service(tmp_path, {"edge": edge, "pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="fr-FR-DeniseNeural", rate="-15%"))

    assert result.engine == "edge"
    assert result.rate == "-15%"
    assert pocket.calls == []


def test_rate_engine_is_used_when_the_only_engine_has_no_rate_control(tmp_path):
    pocket = StubEngine("pocket", accepts_rate=False)
    service = make_service(tmp_path, {"pocket": pocket})

    with pytest.raises(TTSError) as excinfo:
        asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-estelle", rate="-15%"))
    assert "no configured engine" in str(excinfo.value)
    assert pocket.calls == []


def test_pocket_failure_falls_back_to_the_configured_fallback_engine(tmp_path):
    class FailingPocket(StubEngine):
        async def synthesize(self, text, voice, rate):
            raise TTSError("pocket is down")

    piper = StubEngine("piper", media_type="audio/wav", payload=b"RIFFwav")
    service = make_service(
        tmp_path,
        {"pocket": FailingPocket("pocket", accepts_rate=False), "piper": piper},
        fallback_engine="piper",
    )

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-estelle"))

    assert result.engine == "piper"
    assert result.media_type == "audio/wav"


def test_service_voices_include_the_pocket_catalogue(tmp_path):
    service = make_service(
        tmp_path,
        {"edge": StubEngine("edge"), "pocket": PocketTTSEngine()},
    )
    ids = {voice.id for voice in service.voices()}
    assert set(POCKET_VOICES) <= ids


def test_voice_mapping_for_pocket_engine(tmp_path):
    from services.tts.base import resolve_voice

    service = make_service(tmp_path, {"edge": StubEngine("edge"), "pocket": PocketTTSEngine()})

    female = service._voice_for_engine("pocket", resolve_voice("fr-FR-DeniseNeural"))
    assert female == (settings.POCKET_VOICE_F or "pocket-fr-estelle")

    # the app's male voice must stay male when it lands on pocket
    male = service._voice_for_engine("pocket", resolve_voice("fr-FR-HenriNeural"))
    assert male == (settings.POCKET_VOICE_M or "pocket-fr-jean")
    assert resolve_voice(male).gender == "m"

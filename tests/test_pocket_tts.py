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
    resolve_device,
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
        asyncio.run(engine.synthesize("Bonjour", "pocket-fr-anna", "-15%"))
    assert "rate" in str(excinfo.value)
    # the guard runs first: no weights were touched
    assert engine._model is None


# -- voice catalogue ---------------------------------------------------------

def test_pocket_voice_catalogue_matches_prompt_table():
    engine = PocketTTSEngine()
    assert engine.available_voices() == POCKET_VOICES
    assert set(POCKET_VOICES) == set(POCKET_VOICE_PROMPTS)
    assert POCKET_VOICE_PROMPTS["pocket-fr-anna"] == "anna"
    assert POCKET_VOICE_PROMPTS["pocket-fr-charles"] == "charles"


def test_pocket_female_voice_prefers_the_precomputed_voice():
    engine = PocketTTSEngine()
    candidates = engine._prompt_candidates("pocket-fr-anna")
    assert candidates[0] == "anna"
    # the ungated mirror keeps the voice usable without a Hugging Face login
    assert candidates[1] == ungated_voice_url("anna")


def test_pocket_male_voice_uses_the_measured_embedding():
    engine = PocketTTSEngine()
    candidates = engine._prompt_candidates("pocket-fr-charles")
    assert candidates[0] == "charles"
    assert candidates[1] == (
        "hf://kyutai/pocket-tts-without-voice-cloning/languages/french/embeddings/charles.safetensors"
    )
    # only estelle has a published sample wav to fall back on
    assert len(candidates) == 2


@pytest.mark.parametrize(
    "requested, cuda, expected",
    [
        ("auto", True, "cuda"),
        ("auto", False, "cpu"),
        ("", True, "cuda"),
        ("cuda", True, "cuda"),
        ("cuda", False, "cpu"),  # asked for the GPU, the machine has none
        ("gpu", True, "cuda"),
        ("cpu", True, "cpu"),  # an explicit opt-out survives a present GPU
    ],
)
def test_resolve_device_follows_the_setting(requested, cuda, expected):
    assert resolve_device(requested, cuda) == expected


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

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%"))

    assert result.engine == "edge"
    assert result.voice == settings.TTS_VOICE
    assert pocket._model is None


def test_normal_speed_request_reaches_pocket(tmp_path):
    edge = StubEngine("edge")
    pocket = StubEngine("pocket", media_type="audio/wav", payload=b"RIFFwav", accepts_rate=False)
    service = make_service(tmp_path, {"edge": edge, "pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna"))

    assert result.engine == "pocket"
    assert result.media_type == "audio/wav"
    assert pocket.calls == [("Bonjour", "pocket-fr-anna", "+0%")]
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
        asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%"))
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

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna"))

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
    assert female == (settings.POCKET_VOICE_F or "pocket-fr-anna")

    # the app's male voice must stay male when it lands on pocket
    male = service._voice_for_engine("pocket", resolve_voice("fr-FR-HenriNeural"))
    assert male == (settings.POCKET_VOICE_M or "pocket-fr-charles")
    assert resolve_voice(male).gender == "m"


def test_voice_mapping_for_edge_never_leaks_a_pocket_id(tmp_path, monkeypatch):
    """A slowed Pocket request lands on edge: it must get a real edge voice.

    Regression: ``_voice_for_engine`` used to hand edge ``settings.TTS_VOICE``
    unchanged, so a slowed ``pocket-fr-*`` request reached edge-tts as
    ``voice="pocket-fr-anna"`` -> "Invalid voice" -> the request quietly
    degraded to Piper.
    """
    from services.tts.base import resolve_voice

    # the trial setup points the app's voice settings at pocket ids
    monkeypatch.setattr(settings, "TTS_VOICE_F", "pocket-fr-anna", raising=False)
    monkeypatch.setattr(settings, "TTS_VOICE_M", "pocket-fr-charles", raising=False)

    service = make_service(tmp_path, {"edge": StubEngine("edge"), "pocket": PocketTTSEngine()})

    male = service._voice_for_engine("edge", resolve_voice("pocket-fr-charles"))
    assert resolve_voice(male).engine == "edge"
    assert resolve_voice(male).gender == "m"

    female = service._voice_for_engine("edge", resolve_voice("pocket-fr-anna"))
    assert resolve_voice(female).engine == "edge"
    assert resolve_voice(female).gender == "f"

    # an edge voice keeps its own id
    assert service._voice_for_engine("edge", resolve_voice("fr-FR-VivienneMultilingualNeural")) == (
        "fr-FR-VivienneMultilingualNeural"
    )

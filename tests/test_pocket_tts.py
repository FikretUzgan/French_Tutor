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


@pytest.fixture(autouse=True)
def _no_tempo_normalisation(monkeypatch):
    """These tests are about rate routing, not about the house tempo."""
    monkeypatch.setattr(settings, "TTS_TEMPO_NORMALIZE", False)


def wav_payload(seconds: float = 1.0, rate: int = 16000) -> bytes:
    """A real 16-bit WAV, so the server-side stretch has something to chew on."""
    import io
    import wave

    import numpy as np

    t = np.arange(int(seconds * rate)) / rate
    pcm = (0.4 * np.sin(2 * np.pi * 200 * t) * 32768).astype(np.int16)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(pcm.tobytes())
    return buffer.getvalue()


def wav_seconds(data: bytes) -> float:
    import io
    import wave

    with wave.open(io.BytesIO(data)) as wav:
        return wav.getnframes() / wav.getframerate()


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

def test_slow_request_is_baked_into_the_audio_by_default(tmp_path):
    """Pocket cannot change rate: the server stretches the audio itself.

    The browser applied ``playbackRate`` badly (a stale bundle ignored the
    header), so the default strategy puts the slowdown inside the file: the
    answer is ~1.18x longer, ``playback_rate`` stays 1.0 and ``stretch`` records
    what happened.
    """
    edge = StubEngine("edge")
    pocket = StubEngine(
        "pocket", media_type="audio/wav", payload=wav_payload(1.0), accepts_rate=False
    )
    service = make_service(tmp_path, {"edge": edge, "pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%"))

    assert result.engine == "pocket"
    assert result.rate == "-15%"
    # nothing is left to the client
    assert result.playback_rate == 1.0
    assert result.stretch == pytest.approx(1 / 0.85, rel=1e-3)
    assert wav_seconds(result.audio) == pytest.approx(1 / 0.85, rel=0.05)
    assert pocket.calls == [("Bonjour", "pocket-fr-anna", "+0%")]
    assert edge.calls == []


def test_a_slow_request_and_a_normal_one_get_different_cache_entries(tmp_path):
    """The stretched take must never be served for a normal request."""
    pocket = StubEngine(
        "pocket", media_type="audio/wav", payload=wav_payload(1.0), accepts_rate=False
    )
    service = make_service(tmp_path, {"pocket": pocket})

    normal = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna", use_cache=True))
    slow = asyncio.run(
        service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%", use_cache=True)
    )
    slow_again = asyncio.run(
        service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%", use_cache=True)
    )

    assert wav_seconds(normal.audio) == pytest.approx(1.0, rel=0.02)
    assert wav_seconds(slow.audio) == pytest.approx(1 / 0.85, rel=0.05)
    assert slow_again.cached is True
    assert wav_seconds(slow_again.audio) == pytest.approx(wav_seconds(slow.audio), rel=1e-6)


def test_playback_strategy_is_still_available(tmp_path):
    """TTS_SLOW_STRATEGY=playback keeps the old client-side behaviour."""
    pocket = StubEngine(
        "pocket", media_type="audio/wav", payload=wav_payload(1.0), accepts_rate=False
    )
    service = make_service(tmp_path, {"pocket": pocket}, slow_strategy="playback")

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%"))

    assert result.playback_rate == pytest.approx(0.85)
    assert result.stretch == 1.0
    assert wav_seconds(result.audio) == pytest.approx(1.0, rel=0.02)


def test_normal_speed_request_has_no_playback_shift(tmp_path):
    edge = StubEngine("edge")
    pocket = StubEngine("pocket", media_type="audio/wav", payload=b"RIFFwav", accepts_rate=False)
    service = make_service(tmp_path, {"edge": edge, "pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna"))

    assert result.engine == "pocket"
    assert result.media_type == "audio/wav"
    assert result.playback_rate == 1.0
    assert pocket.calls == [("Bonjour", "pocket-fr-anna", "+0%")]
    assert edge.calls == []


def test_edge_voice_at_slow_speed_stays_on_edge(tmp_path):
    edge = StubEngine("edge")
    pocket = StubEngine("pocket", accepts_rate=False)
    service = make_service(tmp_path, {"edge": edge, "pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="fr-FR-DeniseNeural", rate="-15%"))

    assert result.engine == "edge"
    assert result.rate == "-15%"
    # edge renders the slowdown itself, so nothing is left to the client
    assert result.playback_rate == 1.0
    assert pocket.calls == []


def test_engine_strategy_hands_slow_requests_to_the_rate_engine(tmp_path):
    """TTS_SLOW_STRATEGY=engine is the old behaviour, still available."""
    edge = StubEngine("edge")
    pocket = StubEngine("pocket", media_type="audio/wav", payload=b"RIFFwav", accepts_rate=False)
    service = make_service(
        tmp_path,
        {"edge": edge, "pocket": pocket},
        slow_strategy="engine",
        rate_engine="edge",
    )

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%"))

    assert result.engine == "edge"
    assert result.playback_rate == 1.0
    assert pocket.calls == []
    # edge must get a real edge voice, never the pocket id
    assert edge.calls == [("Bonjour", settings.TTS_VOICE_F, "-15%")]


def test_a_lone_no_rate_engine_still_serves_a_slow_request(tmp_path):
    """Baking: no second engine is needed for the slow button."""
    pocket = StubEngine(
        "pocket", media_type="audio/wav", payload=wav_payload(1.0), accepts_rate=False
    )
    service = make_service(tmp_path, {"pocket": pocket})

    result = asyncio.run(service.synthesize("Bonjour", voice="pocket-fr-anna", rate="-15%"))

    assert result.engine == "pocket"
    assert result.stretch == pytest.approx(1 / 0.85, rel=1e-3)
    assert pocket.calls == [("Bonjour", "pocket-fr-anna", "+0%")]


def test_engine_strategy_needs_another_engine_for_a_slow_request(tmp_path):
    pocket = StubEngine("pocket", accepts_rate=False)
    service = make_service(tmp_path, {"pocket": pocket}, slow_strategy="engine")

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


def test_the_catalogue_keeps_four_male_and_four_female_voices():
    by_gender = {"f": [], "m": []}
    for voice in POCKET_VOICES.values():
        if voice.id == "pocket-clone":  # depends on a local file, not a shipped voice
            continue
        by_gender[voice.gender].append(voice.id)

    assert len(by_gender["f"]) == 4
    assert len(by_gender["m"]) == 4
    # the two voices picked by ear are the defaults
    assert settings.POCKET_VOICE_F in by_gender["f"]
    assert settings.POCKET_VOICE_M in by_gender["m"]


@pytest.mark.parametrize(
    "rate,expected",
    [(None, 1.0), ("+0%", 1.0), ("-15%", 0.85), ("+10%", 1.1), ("-50%", 0.5), ("+900%", 2.0)],
)
def test_rate_to_playback_rate(rate, expected):
    from services.tts.base import rate_to_playback_rate

    assert rate_to_playback_rate(rate) == pytest.approx(expected)


def test_warm_up_loads_the_local_model_and_skips_network_engines(tmp_path):
    class LoadableStub(StubEngine):
        loads = 0

        def load(self):
            type(self).loads += 1
            return self

    pocket = LoadableStub("pocket", media_type="audio/wav", payload=b"RIFFwav")
    edge = StubEngine("edge")
    service = TTSService(
        engines={"edge": edge, "pocket": pocket},
        cache=AudioCache(tmp_path / "cache"),
        default_engine="pocket",
    )

    assert asyncio.run(service.warm_up()) == "pocket"
    assert pocket.loads == 1

    # edge has no model to load: nothing to warm
    only_edge = TTSService(
        engines={"edge": edge},
        cache=AudioCache(tmp_path / "e"),
        default_engine="edge",
    )
    assert asyncio.run(only_edge.warm_up()) is None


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

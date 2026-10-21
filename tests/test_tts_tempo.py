"""House tempo: measurement and clamping (no model downloads here)."""

from __future__ import annotations

import asyncio
import io
import wave

import numpy as np
import pytest

from services.tts import service as service_module
from services.tts.base import TTSEngine
from services.tts.cache import AudioCache
from services.tts.service import TTSService
from services.tts.tempo import count_letters, letters_per_second, tempo_factor


def tone_wav(seconds: float = 1.0, rate: int = 16000) -> bytes:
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
    with wave.open(io.BytesIO(data)) as wav:
        return wav.getnframes() / wav.getframerate()


def test_letters_ignore_punctuation_and_digits():
    assert count_letters("Tu t'es levé tard samedi ?") == 19
    assert count_letters("À 14 h, 3 amis !") == 6
    assert count_letters("") == 0


@pytest.mark.parametrize(
    "rate,expected",
    [
        (16.0, 1.0),   # already at the house tempo
        (20.0, 1.25),  # fast take: stretch it out
        (13.0, 0.85),  # slow take: tighten it (clamped)
        (24.0, 1.25),  # far too fast: still clamped
        (9.0, 0.85),   # far too slow: still clamped
    ],
)
def test_tempo_factor_is_clamped(rate, expected):
    assert tempo_factor(rate, 16.0) == pytest.approx(expected, abs=0.01)


def test_tempo_factor_leaves_near_misses_alone():
    """A 2% nudge is not worth WSOLA artefacts."""
    assert tempo_factor(16.4, 16.0) == 1.0
    assert tempo_factor(None, 16.0) == 1.0
    assert tempo_factor(16.0, 0) == 1.0


def test_a_clean_tone_is_measured_across_its_whole_span():
    """The energy gate is what catches takes whose VAD result is noisy."""
    rate = letters_per_second(tone_wav(1.0), "Bonjour")

    assert rate is not None
    assert rate == pytest.approx(7.0, rel=0.05)


def test_a_silent_file_has_no_tempo():
    import io as _io
    import wave as _wave

    buffer = _io.BytesIO()
    with _wave.open(buffer, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(16000)
        out.writeframes(b"\x00\x00" * 16000)

    assert letters_per_second(buffer.getvalue(), "Bonjour") is None


def test_garbage_bytes_are_not_measured():
    assert letters_per_second(b"RIFFnonsense", "Bonjour") is None


class SpeechishEngine(TTSEngine):
    """A pocket stand-in whose takes have a controllable length."""

    name = "pocket"
    media_type = "audio/wav"
    accepts_rate = False

    def __init__(self, seconds: float = 2.0) -> None:
        self.seconds = seconds
        self.calls: list[tuple[str, str, str]] = []

    def available_voices(self):
        return {}

    async def synthesize(self, text: str, voice: str, rate: str) -> bytes:
        self.calls.append((text, voice, rate))
        return tone_wav(self.seconds)


def make_service(tmp_path, engine: TTSEngine) -> TTSService:
    return TTSService(
        engines={"pocket": engine},
        cache=AudioCache(tmp_path / "cache"),
        default_engine="pocket",
    )


def test_a_measured_take_is_stretched_towards_the_house_tempo(tmp_path, monkeypatch):
    """The measurement is injected: a take that speaks at 20 letters/s is slowed."""
    monkeypatch.setattr(service_module, "letters_per_second", lambda audio, text: 20.0)
    engine = SpeechishEngine(seconds=2.0)
    service = make_service(tmp_path, engine)

    result = asyncio.run(service.synthesize("Bonjour mon ami", voice="pocket-fr-anna"))

    assert result.playback_rate == 1.0
    assert result.stretch == pytest.approx(1.25, abs=0.01)
    assert wav_seconds(result.audio) == pytest.approx(2.5, rel=0.05)


def test_a_slow_take_is_tightened(tmp_path, monkeypatch):
    monkeypatch.setattr(service_module, "letters_per_second", lambda audio, text: 13.0)
    engine = SpeechishEngine(seconds=2.0)
    service = make_service(tmp_path, engine)

    result = asyncio.run(service.synthesize("Bonjour mon ami", voice="pocket-fr-anna"))

    assert result.stretch == pytest.approx(0.85, abs=0.01)
    assert wav_seconds(result.audio) == pytest.approx(1.7, rel=0.05)


def test_tempo_and_slowdown_combine_in_a_single_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(service_module, "letters_per_second", lambda audio, text: 20.0)
    engine = SpeechishEngine(seconds=2.0)
    service = make_service(tmp_path, engine)

    result = asyncio.run(
        service.synthesize("Bonjour mon ami", voice="pocket-fr-anna", rate="-25%")
    )

    # 1.25 (tempo) * 1.333 (slow) = 1.667, applied once to the 2 s take
    assert result.stretch == pytest.approx(1.25 * 4 / 3, abs=0.01)
    assert result.playback_rate == 1.0
    assert wav_seconds(result.audio) == pytest.approx(2.0 * 1.25 * 4 / 3, rel=0.05)


def test_normalisation_can_be_switched_off(tmp_path, monkeypatch):
    monkeypatch.setattr(service_module, "letters_per_second", lambda audio, text: 20.0)
    monkeypatch.setattr(service_module.settings, "TTS_TEMPO_NORMALIZE", False)
    engine = SpeechishEngine(seconds=2.0)
    service = make_service(tmp_path, engine)

    result = asyncio.run(service.synthesize("Bonjour mon ami", voice="pocket-fr-anna"))

    assert result.stretch == 1.0
    assert wav_seconds(result.audio) == pytest.approx(2.0, rel=0.02)

"""The server-side slowdown: duration changes, pitch does not."""

from __future__ import annotations

import io
import wave

import numpy as np
import pytest

from services.tts.stretch import FRAME, stretch_wav, time_stretch

RATE = 16000


def tone(seconds: float, frequency: float = 440.0, rate: int = RATE) -> np.ndarray:
    t = np.arange(int(seconds * rate)) / rate
    return (0.4 * np.sin(2 * np.pi * frequency * t)).astype(np.float32)


def peak_frequency(samples: np.ndarray, rate: int = RATE) -> float:
    spectrum = np.abs(np.fft.rfft(samples * np.hanning(samples.size)))
    return float(np.argmax(spectrum) * rate / samples.size)


def wav_bytes(samples: np.ndarray, rate: int = RATE, channels: int = 1) -> bytes:
    pcm = np.clip(samples * 32768.0, -32768, 32767).astype(np.int16)
    if channels > 1:
        pcm = np.repeat(pcm[:, None], channels, axis=1).reshape(-1)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setnchannels(channels)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(pcm.tobytes())
    return buffer.getvalue()


@pytest.mark.parametrize("factor", [1.3333, 1.6, 0.8])
def test_duration_follows_the_factor(factor):
    signal = tone(2.0)
    out = time_stretch(signal, factor, RATE)

    assert out.size / signal.size == pytest.approx(factor, rel=0.02)


def test_pitch_is_preserved():
    """A slowed take must not sound like a slowed tape."""
    signal = tone(2.0, 440.0)
    out = time_stretch(signal, 1.3333, RATE)

    assert peak_frequency(out) == pytest.approx(440.0, abs=5.0)
    # amplitude must not run away at the seams
    assert float(np.abs(out).max()) == pytest.approx(0.4, abs=0.02)


def test_factor_one_is_untouched():
    signal = tone(1.0)
    assert time_stretch(signal, 1.0, RATE) is signal


def test_short_clips_do_not_crash():
    out = time_stretch(tone(0.05), 1.3333, RATE)

    assert out.size > 0


def test_stretch_wav_round_trip():
    data = wav_bytes(tone(1.0))
    stretched = stretch_wav(data, 1.3333)

    with wave.open(io.BytesIO(stretched)) as wav:
        assert wav.getnchannels() == 1
        assert wav.getframerate() == RATE
        seconds = wav.getnframes() / wav.getframerate()
    assert seconds == pytest.approx(1.3333, rel=0.03)


def test_stereo_input_becomes_mono():
    data = wav_bytes(tone(1.0), channels=2)
    stretched = stretch_wav(data, 1.3333)

    with wave.open(io.BytesIO(stretched)) as wav:
        assert wav.getnchannels() == 1


def test_mp3_is_rejected_not_corrupted():
    with pytest.raises(ValueError):
        stretch_wav(b"ID3\x03\x00\x00\x00", 1.3333)


def test_frame_size_is_short_enough_for_consonants():
    # 64 ms at 16 kHz: the module owns this constant so the service stays agnostic
    assert FRAME == 1024

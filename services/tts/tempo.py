"""Keep every clip at the same speaking tempo.

Kyutai Pocket TTS samples each take, so the same sentence can come back at
13 letters/second in one request and 20 in the next -- and the voices sit at
different speeds too (measured on day 51: the female voice 13-16 letters/s, the
male voice 17-20). The learner hears that as "this line is always slow, that one
is always fast", and a 25% slowdown on top of a fast take still sounds fast.

So every take is measured (speech time from Silero, letters from the text) and
stretched towards a house tempo. The clamp keeps WSOLA inside the range where it
is transparent; anything already close to the target is left untouched.
"""

from __future__ import annotations

import io
import logging
import re
import wave

import numpy as np

from services.stt import vad

logger = logging.getLogger(__name__)

#: Shorter clips cannot be measured reliably (one syllable is not a tempo).
MIN_SPEECH_SECONDS = 0.4
#: Bump when the measurement changes, so cached takes are re-shaped.
POLICY_VERSION = "2"
#: Frame size for the energy gate (20 ms at 16 kHz).
ENERGY_FRAME = 320


def count_letters(text: str) -> int:
    """Letters only: punctuation and spaces say nothing about speaking rate."""
    return len(re.findall(r"[A-Za-z\u00C0-\u024F]", text or ""))


def _decode(audio: bytes) -> tuple[np.ndarray, int] | None:
    try:
        with wave.open(io.BytesIO(audio)) as wav:
            rate = wav.getframerate()
            channels = wav.getnchannels()
            frames = wav.readframes(wav.getnframes())
    except (wave.Error, EOFError):
        return None
    if not frames:
        return None
    samples = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    if channels > 1:
        samples = samples.reshape(-1, channels).mean(axis=1)
    return samples, int(rate)


def energy_seconds(samples: np.ndarray, rate: int) -> float | None:
    """Duration between the first and last loud frame.

    TTS files carry a lot of lead/tail padding; this is what "how long did the
    voice actually speak" means when the model is not perfectly clean.
    """
    frame = max(1, int(round(0.02 * rate)))
    usable = samples.size // frame * frame
    if usable == 0:
        return None
    blocks = samples[:usable].reshape(-1, frame)
    rms = np.sqrt((blocks**2).mean(axis=1))
    peak = float(rms.max())
    if peak <= 1e-5:
        return None
    active = np.flatnonzero(rms >= max(peak * 0.05, 1e-3))
    if active.size == 0:
        return None
    first, last = int(active[0]) * frame, (int(active[-1]) + 1) * frame
    return (last - first) / rate


def vad_seconds(samples: np.ndarray, rate: int) -> float | None:
    """Silero speaking time, or ``None`` when the model is unavailable."""
    detector = vad.get_vad()
    if detector is None:
        return None
    if rate != vad.SAMPLE_RATE:
        samples = vad.resample(samples, rate, vad.SAMPLE_RATE)
    spans = detector.speech_spans(samples, min_silence_ms=0, min_speech_ms=120, pad_ms=0)
    return sum(span.duration for span in spans) or None


def speech_seconds(audio: bytes) -> float | None:
    """Speaking time of a 16-bit PCM WAV, padding excluded.

    Both estimates can only err by counting noise as speech, which would make
    the take look slow and get stretched the wrong way. Taking the smaller of
    the two keeps that mistake from driving the normaliser.
    """
    decoded = _decode(audio)
    if decoded is None:
        return None
    samples, rate = decoded
    candidates = [value for value in (vad_seconds(samples, rate), energy_seconds(samples, rate)) if value]
    if not candidates:
        return None
    return min(candidates)


def letters_per_second(audio: bytes, text: str) -> float | None:
    """How fast this take actually speaks, or ``None`` when unmeasurable."""
    letters = count_letters(text)
    seconds = speech_seconds(audio)
    if not letters or not seconds or seconds < MIN_SPEECH_SECONDS:
        return None
    return letters / seconds


def tempo_factor(
    rate: float | None,
    target: float,
    low: float = 0.85,
    high: float = 1.25,
) -> float:
    """Stretch factor that brings ``rate`` to ``target``, clamped.

    > 1 makes the clip longer (slower speech), < 1 makes it shorter.
    """
    if not rate or rate <= 0 or target <= 0:
        return 1.0
    factor = rate / target
    clamped = max(low, min(high, factor))
    if abs(clamped - 1.0) < 0.03:
        return 1.0
    return clamped

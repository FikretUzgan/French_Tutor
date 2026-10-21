"""Time-stretch synthesised speech without changing its pitch.

Slow playback used to be a browser job: the server returned normal audio plus a
``X-TTS-Playback-Rate`` header and the page applied ``audio.playbackRate``. That
works in a fresh Chromium, but if a tab runs an older bundle -- or anything else
ignores the header -- the learner simply hears normal speed and reports "the
slow button does nothing". Baking the slowdown into the audio removes the client
from the loop entirely.

WSOLA (waveform-similarity overlap-add) is enough here: the input is clean,
mono, 16 kHz TTS audio, and the stretch factors we use (0.6x-1.0x playback) stay
inside the range where WSOLA is transparent.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

#: 64 ms at 16 kHz: long enough for pitch periods, short enough for consonants.
FRAME = 1024
#: Search radius for the best continuation, in samples (~16 ms at 16 kHz).
TOLERANCE = 256


@dataclass(frozen=True)
class StretchResult:
    audio: bytes
    factor: float


def _hann(size: int) -> np.ndarray:
    return np.hanning(size + 1)[:-1].astype(np.float32)


def time_stretch(samples: np.ndarray, factor: float, sample_rate: int) -> np.ndarray:
    """Change duration by ``factor`` (>1 = longer) keeping the pitch.

    The window/hop sizes are expressed in seconds so the result does not depend
    on the sample rate of the engine that produced the audio.
    """
    if factor <= 0:
        raise ValueError("stretch factor must be positive")
    if abs(factor - 1.0) < 1e-3 or samples.size == 0:
        return samples

    frame = int(round(0.064 * sample_rate)) // 2 * 2
    hop_out = frame // 2
    hop_in = max(1, int(round(hop_out / factor)))
    tolerance = max(1, int(round(0.012 * sample_rate)))
    window = _hann(frame)

    padded = np.concatenate(
        [np.zeros(hop_in + tolerance, dtype=np.float32), samples, np.zeros(frame, dtype=np.float32)]
    )
    pads = hop_in + tolerance

    out_length = int(round(samples.size * factor)) + frame
    output = np.zeros(out_length, dtype=np.float32)
    weights = np.zeros(out_length, dtype=np.float32)

    out_position = 0
    previous = None
    while out_position + frame < out_length:
        centre = out_position  # analysis position in the padded signal follows the output
        start = int(round(centre / factor)) + pads
        if start + frame + tolerance >= padded.size:
            break

        if previous is None:
            chosen = start
        else:
            # Look for the segment that continues the previous one most smoothly.
            template = previous
            best_offset = 0
            best_score = -np.inf
            for offset in range(-tolerance, tolerance + 1, 8):
                candidate_start = start + offset
                if candidate_start < 0 or candidate_start + frame > padded.size:
                    continue
                candidate = padded[candidate_start : candidate_start + frame] * window
                score = float(np.dot(template, candidate))
                if score > best_score:
                    best_score = score
                    best_offset = offset
            chosen = start + best_offset

        segment = padded[chosen : chosen + frame]
        output[out_position : out_position + frame] += segment * window
        weights[out_position : out_position + frame] += window
        previous = segment * window
        out_position += hop_out

    nonzero = weights > 1e-6
    output[nonzero] /= weights[nonzero]
    trimmed = output[: int(round(samples.size * factor))]
    return np.clip(trimmed, -1.0, 1.0)


def stretch_wav(data: bytes, factor: float) -> bytes:
    """Apply :func:`time_stretch` to a 16-bit PCM WAV file."""
    import io
    import wave

    try:
        with wave.open(io.BytesIO(data)) as wav:
            channels = wav.getnchannels()
            width = wav.getsampwidth()
            rate = wav.getframerate()
            frames = wav.readframes(wav.getnframes())
    except (wave.Error, EOFError) as exc:
        raise ValueError(f"not a readable WAV file: {exc}") from exc
    if width != 2:
        raise ValueError(f"only 16-bit PCM is supported (got {width * 8}-bit)")

    audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    if channels > 1:
        audio = audio.reshape(-1, channels).mean(axis=1)

    stretched = time_stretch(audio, factor, rate)
    pcm = np.clip(stretched * 32768.0, -32768, 32767).astype(np.int16)

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(pcm.tobytes())
    return buffer.getvalue()

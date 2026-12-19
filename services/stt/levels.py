"""Is a recording silent? Tells a muted or wrong microphone from a mispronounced word.

A browser records "successfully" from a muted or captured input and sends
digital silence, so the speech check would report 0 % and blame the learner.
"""

from __future__ import annotations

from .kyutai_engine import decode_audio

#: Peak amplitude (0..1 of full scale) below which nothing was recorded. A dead
#: input stays at the rounding noise (about 0.00003); even a microphone turned
#: down to 1 % still peaks around 0.003 and is understood by the recogniser.
SILENCE_PEAK = 0.001


def peak_level(audio) -> float:
    """The loudest sample of a recording, 0..1 of full scale."""
    import numpy as np

    waveform, _rate = decode_audio(audio)
    return float(np.abs(waveform).max())


def is_silent(audio) -> bool:
    return peak_level(audio) < SILENCE_PEAK

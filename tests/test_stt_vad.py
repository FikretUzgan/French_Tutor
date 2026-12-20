"""Silero VAD: span logic, and the engine skipping the model when nobody spoke.

Kyutai STT has no VAD of its own, so the streaming decoder used to describe
silence as words ("Sure. I will marry Mrs. Wolverine...") and paid 1.4 s for an
empty recording. These tests pin the decision logic with scripted probabilities
(no model, no GPU) and one engine-level check that silence never loads the LM.
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np
import pytest

from services.stt import vad
from services.stt.vad import SileroVAD, SpeechSpan, find_vad_model, resample

WINDOW_S = 512 / 16000.0


def test_gain_preserves_silence_steady_noise_and_normal_levels():
    from services.stt.kyutai_engine import boost_quiet_audio

    for peak in (0, 0.001, 0.8):
        samples = np.zeros(16000, dtype=np.float32)
        samples[2000:4000] = peak
        assert boost_quiet_audio(samples, 16000) is samples
    noise = np.random.default_rng(0).normal(0, 0.01, 16000).astype('float32')
    assert boost_quiet_audio(noise, 16000) is noise


def test_quiet_speech_retry_is_bounded(monkeypatch):
    from services.stt import kyutai_engine as engine

    samples = np.zeros(16000, dtype=np.float32)
    samples[2000:4000] = -0.01
    peaks = []

    class Detector:
        def speech_spans(self, audio, rate):
            peaks.append(abs(audio.min()))
            return [SpeechSpan(0.1, 0.4)] if peaks[-1] > 0.1 else []

    monkeypatch.setattr(vad, "get_vad", Detector)
    monkeypatch.setattr(engine, "decode_audio", lambda audio, rate: (samples, rate))
    assert engine.KyutaiSTTEngine()._speech_trim(b"") == (0.1, 0.4, 1.0)
    assert peaks == pytest.approx([0.01, 0.16])
    assert engine.boost_quiet_audio(samples * 10, 16000).min() == pytest.approx(-0.5)


class ScriptedVAD(SileroVAD):
    """A detector whose probabilities are handed to it, so tests are exact."""

    def __init__(self, probabilities, seconds: float | None = None):
        self._probabilities = list(probabilities)
        self._seconds = seconds
        self.model_path = Path("scripted.onnx")

    def probabilities(self, samples):  # noqa: D102 - test double
        return self._probabilities


def spans(probabilities, seconds: float | None = None, **kwargs) -> list[SpeechSpan]:
    """Run the span logic on scripted probabilities (32 ms per window).

    ``pad_ms`` is pinned so the expectations do not move with the setting.
    """
    kwargs.setdefault("pad_ms", 60)
    size = max(len(probabilities) * 512, int((seconds or 0) * 16000))
    return ScriptedVAD(probabilities).speech_spans(
        np.zeros(size, dtype="float32"), 16000, **kwargs
    )


# -- resampling ------------------------------------------------------------

def test_resample_keeps_the_duration():
    samples = np.zeros(24000, dtype="float32")
    out = resample(samples, 24000, 16000)
    assert out.size == 16000
    assert out.dtype == np.float32


def test_resample_of_nothing_stays_empty():
    assert resample(np.zeros(0, dtype="float32"), 24000, 16000).size == 0


# -- span logic ------------------------------------------------------------

def test_a_block_of_speech_becomes_one_span():
    result = spans([0.0] * 10 + [0.9] * 20 + [0.0] * 10, seconds=1.5)
    assert len(result) == 1
    assert result[0].start == pytest.approx(10 * WINDOW_S - 0.06, abs=0.02)
    assert result[0].end == pytest.approx(30 * WINDOW_S + 0.06, abs=0.02)


def test_a_short_dropout_inside_a_sentence_is_bridged():
    # three silent windows (96 ms) sit under min_silence_ms=100
    result = spans([0.9] * 10 + [0.0] * 3 + [0.9] * 10, seconds=1.5, min_silence_ms=100)
    assert len(result) == 1
    # bridged into one span; the start is already at 0 so only the tail pads
    assert result[0].duration == pytest.approx(23 * WINDOW_S + 0.06, abs=0.02)


def test_a_long_pause_splits_two_spans():
    result = spans([0.9] * 10 + [0.0] * 30 + [0.9] * 10)
    assert len(result) == 2
    assert result[0].end < result[1].start


def test_a_blip_shorter_than_min_speech_is_dropped():
    # six windows = 192 ms, under the 250 ms default
    assert spans([0.0] * 5 + [0.9] * 6 + [0.0] * 5, seconds=1.0) == []
    result = spans([0.0] * 5 + [0.9] * 6 + [0.0] * 5, seconds=1.0, min_speech_ms=150)
    assert len(result) == 1


def test_padding_never_goes_past_the_recording():
    result = spans([0.9] * 20, pad_ms=500)
    assert result[0].start == 0.0
    assert result[0].end == pytest.approx(20 * WINDOW_S, abs=1e-6)


def test_no_probabilities_mean_no_speech():
    assert spans([]) == []
    assert spans([0.0] * 50) == []


def test_the_threshold_decides_what_counts_as_speech():
    probabilities = [0.4] * 20
    assert spans(probabilities, threshold=0.5) == []
    assert len(spans(probabilities, threshold=0.3)) == 1


def test_the_configured_padding_is_used_by_default(monkeypatch):
    monkeypatch.setattr("core.config.settings.STT_VAD_PAD_MS", 400)
    result = ScriptedVAD([0.0] * 10 + [0.9] * 20 + [0.0] * 10).speech_spans(
        np.zeros(50 * 512, dtype="float32"), 16000
    )
    # speech ends at window 30 (0.96 s); the front pad clamps at 0
    assert result[0].duration == pytest.approx(30 * WINDOW_S + 0.4, abs=0.02)


# -- model discovery -------------------------------------------------------

def test_a_configured_model_path_wins(tmp_path, monkeypatch):
    model = tmp_path / "mine.onnx"
    model.write_bytes(b"not really a model")
    monkeypatch.setattr(vad, "_local_candidates", lambda explicit: [Path(explicit)])
    assert find_vad_model(str(model)) == model


def test_missing_models_are_reported_as_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr(vad, "_local_candidates", lambda explicit: [tmp_path / "gone.onnx"])

    def explode(*args, **kwargs):
        raise RuntimeError("offline")

    monkeypatch.setattr("huggingface_hub.hf_hub_download", explode)
    assert find_vad_model(None) is None
    assert SileroVAD(str(tmp_path / "gone.onnx")).available is False


# -- the engine skips silence ---------------------------------------------

def write_silence(path: Path, seconds: float = 2.0, rate: int = 16000) -> Path:
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(np.zeros(int(seconds * rate), dtype="<i2").tobytes())
    return path


def test_silence_is_transcribed_without_loading_the_model(tmp_path, monkeypatch):
    from services.stt.kyutai_engine import KyutaiSTTEngine

    class NoSpeech:
        def speech_spans(self, samples, sample_rate=16000, **kwargs):
            return []

    monkeypatch.setattr(vad, "get_vad", lambda: NoSpeech())
    engine = KyutaiSTTEngine()
    result = engine.transcribe(write_silence(tmp_path / "silence.wav"))

    assert result.text == ""
    assert result.words == []
    assert result.duration == pytest.approx(2.0, abs=0.01)
    assert engine._lm_gen is None, "the model must not be loaded for silence"


def test_a_broken_vad_falls_back_to_the_whole_file(tmp_path, monkeypatch):
    from services.stt.kyutai_engine import KyutaiSTTEngine

    class Broken:
        def speech_spans(self, samples, sample_rate=16000, **kwargs):
            raise RuntimeError("onnx blew up")

    monkeypatch.setattr(vad, "get_vad", lambda: Broken())
    engine = KyutaiSTTEngine()
    assert engine._speech_trim(write_silence(tmp_path / "clip.wav")) is None


def test_no_vad_means_use_the_whole_file(tmp_path, monkeypatch):
    from services.stt.kyutai_engine import KyutaiSTTEngine

    monkeypatch.setattr(vad, "get_vad", lambda: None)
    assert KyutaiSTTEngine()._speech_trim(write_silence(tmp_path / "clip.wav")) is None


def test_vad_can_be_switched_off(tmp_path, monkeypatch):
    from services.stt.kyutai_engine import KyutaiSTTEngine

    monkeypatch.setattr(vad, "get_vad", lambda: pytest.fail("VAD should not be built"))
    monkeypatch.setattr("core.config.settings.STT_VAD", False)
    assert KyutaiSTTEngine()._speech_trim(write_silence(tmp_path / "clip.wav")) is None


def test_a_spanning_recording_reports_where_the_speech_is(tmp_path, monkeypatch):
    from services.stt.kyutai_engine import KyutaiSTTEngine

    class TwoSpans:
        def speech_spans(self, samples, sample_rate=16000, **kwargs):
            return [SpeechSpan(0.5, 1.5), SpeechSpan(2.0, 2.5)]

    monkeypatch.setattr(vad, "get_vad", lambda: TwoSpans())
    trim = KyutaiSTTEngine()._speech_trim(write_silence(tmp_path / "clip.wav", 3.0))
    assert trim == pytest.approx((0.5, 2.5, 3.0), abs=0.01)

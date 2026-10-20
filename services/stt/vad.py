"""Silero voice-activity detection, used to find the speech in a recording.

Kyutai STT has no VAD of its own: ``moshi`` ships none and the Kyutai hub has no
VAD model (checked 2026-10-20). The model is therefore fed the whole file,
which costs latency when a learner leaves silence around the sentence and makes
the streaming decoder describe silence as words. Silero VAD (MIT, ~1 MB ONNX)
is the standard answer and runs on the ``onnxruntime`` that is already
installed.

Pure numpy + onnxruntime: no torch, no engine, so it is cheap to test and it
does not drag faster-whisper in (the ONNX asset is only *read* from that
package's directory when no other copy exists).
"""

from __future__ import annotations

import importlib.util
import logging
import os
from dataclasses import dataclass
from pathlib import Path

from core.config import settings

logger = logging.getLogger(__name__)

#: Silero v5/v6 ONNX API: 512 new samples plus 64 samples of context, 16 kHz.
SAMPLE_RATE = 16000
WINDOW = 512
CONTEXT = 64
STATE_SIZE = 128

#: Hugging Face mirror used only when no local copy of the model exists.
VAD_REPO = "onnx-community/silero-vad"
VAD_FILE = "onnx/model.onnx"

#: Process-wide detector, see ``get_vad()``.
_SHARED: "SileroVAD | None" = None
_SHARED_READY = False


@dataclass(frozen=True)
class SpeechSpan:
    """One stretch of speech, in seconds."""

    start: float
    end: float

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


def _local_candidates(explicit: str | None) -> list[Path]:
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(Path(settings.MODELS_DIR) / "silero_vad.onnx")
    # faster-whisper bundles the same Silero model; reuse it instead of
    # downloading a second copy. find_spec does not import the package.
    spec = importlib.util.find_spec("faster_whisper")
    if spec is not None and spec.origin:
        assets = Path(spec.origin).parent / "assets"
        candidates.extend([assets / "silero_vad_v6.onnx", assets / "silero_vad.onnx"])
    return candidates


def find_vad_model(explicit: str | None = None) -> Path | None:
    """Where the Silero ONNX lives, or ``None`` when there is no usable copy.

    A missing model only disables the filter (the transcript is then produced
    from the raw file), so this never raises.
    """
    for candidate in _local_candidates(explicit):
        try:
            if candidate.is_file() and candidate.stat().st_size > 0:
                return candidate
        except OSError:  # pragma: no cover - unreadable path
            continue
    try:  # last resort: one download into the shared HF cache
        from huggingface_hub import hf_hub_download

        downloaded = hf_hub_download(
            repo_id=VAD_REPO,
            filename=VAD_FILE,
            cache_dir=settings.MODELS_HF_HOME,
        )
        return Path(downloaded)
    except Exception as exc:  # noqa: BLE001 - offline machine, no cache
        logger.warning("Silero VAD model unavailable, VAD disabled: %s", exc)
        return None


def resample(samples, from_rate: int, to_rate: int):
    """Linear resampling; good enough for a 32 ms speech/silence decision."""
    import numpy as np

    data = np.asarray(samples, dtype="float32").reshape(-1)
    if from_rate == to_rate or data.size == 0:
        return data
    duration = data.size / float(from_rate)
    target = max(1, int(round(duration * to_rate)))
    source_times = np.arange(data.size, dtype="float32") / float(from_rate)
    target_times = np.arange(target, dtype="float32") / float(to_rate)
    return np.interp(target_times, source_times, data).astype("float32")


def get_vad() -> SileroVAD | None:
    """Process-wide detector, or ``None`` when no model is available.

    Built once: loading the ONNX session is cheap, but a machine without the
    model should not pay a filesystem search (or a download attempt) per
    request.
    """
    global _SHARED, _SHARED_READY
    if not _SHARED_READY:
        _SHARED_READY = True
        try:
            detector = SileroVAD(settings.STT_VAD_MODEL or None)
        except Exception as exc:  # noqa: BLE001 - VAD is an optimisation
            logger.warning("Silero VAD could not be created: %s", exc)
            detector = None
        _SHARED = detector if (detector is not None and detector.available) else None
    return _SHARED


class SileroVAD:
    """Thin wrapper over the Silero ONNX model (16 kHz mono float32 in)."""

    def __init__(self, model_path: str | os.PathLike[str] | None = None) -> None:
        self.model_path = find_vad_model(str(model_path) if model_path else None)
        self._session = None
        self._state_style: str | None = None

    # -- model ------------------------------------------------------------
    @property
    def available(self) -> bool:
        return self.model_path is not None

    def _ensure_session(self):
        if self._session is not None:
            return self._session
        if self.model_path is None:
            raise RuntimeError("no Silero VAD model available")
        import onnxruntime

        options = onnxruntime.SessionOptions()
        options.inter_op_num_threads = 1
        options.intra_op_num_threads = 1
        options.enable_cpu_mem_arena = False
        options.log_severity_level = 4
        self._session = onnxruntime.InferenceSession(
            str(self.model_path), providers=["CPUExecutionProvider"], sess_options=options
        )
        names = {item.name for item in self._session.get_inputs()}
        # v5 export: input/h/c.  transformers-style export: input/state/sr.
        self._state_style = "state" if "state" in names and "h" not in names else "hc"
        logger.info("Silero VAD loaded from %s (%s state)", self.model_path, self._state_style)
        return self._session

    # -- inference --------------------------------------------------------
    def probabilities(self, samples) -> "list[float]":
        """Speech probability per 32 ms window of 16 kHz audio."""
        import numpy as np

        data = np.asarray(samples, dtype="float32").reshape(-1)
        if data.size == 0:
            return []
        remainder = data.size % WINDOW
        if remainder:
            data = np.concatenate([data, np.zeros(WINDOW - remainder, dtype="float32")])

        session = self._ensure_session()
        windows = data.reshape(-1, WINDOW)
        context = np.zeros((windows.shape[0], CONTEXT), dtype="float32")
        context[1:] = windows[:-1, -CONTEXT:]
        batch = np.concatenate([context, windows], axis=1)

        if self._state_style == "state":
            state = np.zeros((2, 1, STATE_SIZE), dtype="float32")
            sr = np.array(SAMPLE_RATE, dtype="int64")
            probs, _ = session.run(None, {"input": batch, "state": state, "sr": sr})
        else:
            h = np.zeros((1, 1, STATE_SIZE), dtype="float32")
            c = np.zeros((1, 1, STATE_SIZE), dtype="float32")
            probs, _, _ = session.run(None, {"input": batch, "h": h, "c": c})
        return [float(value) for value in np.asarray(probs).reshape(-1)]

    def speech_spans(
        self,
        samples,
        sample_rate: int = SAMPLE_RATE,
        threshold: float | None = None,
        min_speech_ms: int | None = None,
        min_silence_ms: int = 100,
        pad_ms: int | None = None,
    ) -> list[SpeechSpan]:
        """Speech stretches in seconds; an empty list means "nothing was said"."""
        audio = resample(samples, sample_rate, SAMPLE_RATE) if sample_rate != SAMPLE_RATE else samples
        probs = self.probabilities(audio)
        if not probs:
            return []

        threshold = settings.STT_VAD_THRESHOLD if threshold is None else threshold
        pad_ms = settings.STT_VAD_PAD_MS if pad_ms is None else pad_ms
        min_speech_ms = (
            settings.STT_VAD_MIN_SPEECH_MS if min_speech_ms is None else min_speech_ms
        )
        window_ms = WINDOW * 1000.0 / SAMPLE_RATE
        segments: list[list[float]] = []
        for index, prob in enumerate(probs):
            if prob < threshold:
                continue
            start = index * window_ms
            end = start + window_ms
            if segments and start - segments[-1][1] <= min_silence_ms:
                segments[-1][1] = end
            else:
                segments.append([start, end])

        total_ms = len(audio) * 1000.0 / SAMPLE_RATE
        spans: list[SpeechSpan] = []
        for start, end in segments:
            if end - start < min_speech_ms:
                continue
            spans.append(
                SpeechSpan(
                    start=max(0.0, (start - pad_ms) / 1000.0),
                    end=min(total_ms / 1000.0, (end + pad_ms) / 1000.0),
                )
            )
        return spans


"""Kyutai STT engine (delayed streams modeling), word timestamps included.

The model streams over 80 ms frames and emits text tokens with word
boundaries, so word timings come from the decoder itself instead of a separate
forced-alignment pass.

Two things differ from the faster-whisper engine and are deliberate:

* **No per-word confidence.** The published recipe decodes with ``temp=0``; it
  exposes no token probability, so :class:`SpokenWord.probability` stays
  ``None``. :func:`services.stt.align.align_reference` then reports
  ``correct``/``different``/``missing`` but never ``uncertain`` — documented in
  IS_PLANI.md §3.3.
* **Punctuation arrives as its own segment.** It is glued back onto the
  previous word so alignment sees the same shape faster-whisper produces.

The token -> word conversion is a pure function (``words_from_tokens``) ported
from ``scripts/stt_from_file_pytorch.py`` in kyutai-labs/delayed-streams-modeling
(MIT) and tested without torch.
"""

from __future__ import annotations

import io
import itertools
import logging
import math
import os
import threading
from dataclasses import dataclass
from typing import Callable, Iterable, Sequence

from core.config import settings
from core.hf_cache import configure_hf_home

from .models import SpokenWord, Transcription

logger = logging.getLogger(__name__)

#: Extra silence pushed through the stream after the last sample so the delayed
#: decoder can emit the words it still owes (0.5 s is the model's own delay).
TAIL_FLUSH_SECONDS = 1.0


class STTEngineError(RuntimeError):
    """Raised when the Kyutai STT model cannot transcribe."""


@dataclass(frozen=True)
class TimedText:
    """A word (or a punctuation mark) with its time span in the recording."""

    text: str
    start: float
    end: float


# ---------------------------------------------------------------------------
# Pure post-processing (no torch, no model)
# ---------------------------------------------------------------------------

def words_from_tokens(
    token_ids: Sequence[int],
    decode: Callable[[Sequence[int]], str],
    *,
    frame_rate: float,
    offset_seconds: float,
    eos_id: int,
    encode: Callable[[str], Sequence[int]] | None = None,
    end_of_padding_id: int = 0,
    padding_token_id: int = 3,
) -> list[TimedText]:
    """Turn the model's text tokens into words with timestamps.

    ``end_of_padding`` tokens mark word ends.  Normally everything between two
    boundaries is one word; two rare cases need care:

    * several words so close together that the boundary was skipped -> the
      segment is split, each word taking as many frames as it has tokens;
    * the last word may never see a closing boundary -> it ends at the first
      ``eos`` token, otherwise one second after it started.
    """
    ids = list(token_ids)
    boundaries = [index for index, token in enumerate(ids) if token == end_of_padding_id]
    if not boundaries:
        return []

    found: list[TimedText] = []

    def stamp(start: int, end: int) -> tuple[float, float]:
        return (
            max(0.0, start / frame_rate - offset_seconds),
            max(0.0, end / frame_rate - offset_seconds),
        )

    def decode_segment(start: int, end: int) -> list[str]:
        chunk = [token for token in ids[start:end] if token > padding_token_id]
        return (decode(chunk) or "").split()

    def add_segment(start: int, end: int) -> None:
        words = decode_segment(start, end)
        if not words:
            return
        if len(words) == 1:
            first, last = stamp(start, end)
            found.append(TimedText(words[0], first, last))
            return
        cursor = start
        for word in words[:-1]:
            span = len(encode(word)) if encode is not None else 1
            first, last = stamp(cursor, cursor + max(span, 1))
            found.append(TimedText(word, first, last))
            cursor += max(span, 1)
        first, last = stamp(cursor, end)
        found.append(TimedText(words[-1], first, last))

    for left, right in zip(boundaries, boundaries[1:]):
        add_segment(left + 1, right)

    last_start = boundaries[-1] + 1
    tail = ids[last_start:]
    try:
        tail_eos = tail.index(eos_id)
    except ValueError:
        tail_eos = None
    if tail_eos is None:
        last_end = min(len(ids), last_start + max(1, int(round(frame_rate))))
    else:
        last_end = last_start + tail_eos
    add_segment(last_start, last_end)

    return found


def _has_letters(text: str) -> bool:
    return any(character.isalnum() for character in text)


def attach_punctuation(words: Iterable[TimedText]) -> list[TimedText]:
    """Glue punctuation-only segments onto the preceding word, drop leading ones.

    A mark with no word before it (an opening quote, a stray dash) carries no
    pronunciation information and would surface as a spurious "extra" word in
    the reading report, so it is dropped.
    """
    merged: list[TimedText] = []
    for word in words:
        text = word.text.strip()
        if not text:
            continue
        if _has_letters(text):
            merged.append(TimedText(text, word.start, word.end))
        elif merged:
            previous = merged[-1]
            merged[-1] = TimedText(previous.text + text, previous.start, max(previous.end, word.end))
    return merged


def fit_word_timings(words: Sequence[TimedText], duration: float) -> list[TimedText]:
    """Keep the word timeline inside the recording.

    The delayed-stream decoder emits the last words while the synthetic tail
    silence is streaming in, so their timestamps land *after* the audio ends
    (measured: last word +1.0 s past the file, i.e. the flush length). Without
    a correction the reading report would place words outside the recording.
    The spans are rescaled proportionally, which preserves their order and
    their relative lengths; a timeline that already fits is returned unchanged.
    """
    if not words or duration <= 0:
        return list(words)
    last_end = max(word.end for word in words)
    if last_end <= duration:
        return list(words)
    scale = duration / last_end
    return [
        TimedText(word.text, min(word.start * scale, duration), min(word.end * scale, duration))
        for word in words
    ]


def decode_audio(audio, target_rate: int = 24000):
    """Decode any audio PyAV understands into mono float32 at ``target_rate``.

    Accepts a path, raw bytes or an open binary file (what the API receives:
    webm/ogg/wav/mp3 from the browser).
    """
    import av
    import numpy as np

    source = io.BytesIO(bytes(audio)) if isinstance(audio, (bytes, bytearray, memoryview)) else audio
    container = av.open(source, mode="r")
    try:
        stream = next((item for item in container.streams if item.type == "audio"), None)
        if stream is None:
            raise STTEngineError("no audio stream in the recording")
        resampler = av.AudioResampler(format="flt", layout="mono", rate=target_rate)
        chunks: list["np.ndarray"] = []
        for frame in container.decode(stream):
            for converted in resampler.resample(frame):
                chunks.append(converted.to_ndarray().reshape(-1))
        for converted in resampler.resample(None):
            chunks.append(converted.to_ndarray().reshape(-1))
    finally:
        container.close()

    if not chunks:
        raise STTEngineError("the recording contains no audio samples")
    waveform = np.concatenate(chunks).astype("float32")
    if waveform.size == 0:
        raise STTEngineError("the recording contains no audio samples")
    return waveform, target_rate


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

def boost_quiet_audio(waveform, rate):
    """Raise quiet speech by at most 24 dB, preserving headroom and pauses."""
    import numpy as np

    peak = float(np.max(np.abs(waveform), initial=0))
    if not 0.002 <= peak < 0.5:
        return waveform
    # Avoid boosting a steady fan/hum. Compare energy in 20 ms windows.
    width = rate // 50
    count = waveform.size // width
    if count < 3:
        return waveform
    frames = waveform[:count * width].reshape(count, width)
    power = np.mean(frames ** 2, axis=1)
    if power.max() < 4 * np.median(power):
        return waveform
    return waveform * min(16.0, 0.5 / peak)


class KyutaiSTTEngine:
    """Kyutai STT via the ``moshi`` package; streams the file through the model."""

    name = "kyutai"

    def __init__(
        self,
        hf_repo: str = "kyutai/stt-1b-en_fr",
        device: str = "cuda",
        dtype: str = "bfloat16",
        language: str = "fr",
        hf_home: str | os.PathLike[str] | None = None,
    ) -> None:
        # ``model_name``/``active_device`` keep the startup log in main.py working.
        self.hf_repo = hf_repo
        self.model_name = hf_repo
        self.device = (device or "cuda").lower()
        self.dtype = dtype or "bfloat16"
        self.language = language or "fr"
        self.hf_home = hf_home
        self._mimi = None
        self._tokenizer = None
        self._lm_gen = None
        self._device = None
        self._silence_prefix_seconds = 1.0
        self._audio_delay_seconds = 0.5
        self._padding_token_id = 3
        self._lock = threading.Lock()
        self._active_device: str | None = None

    @property
    def active_device(self) -> str | None:
        return self._active_device

    # -- model handling ---------------------------------------------------
    def load(self):
        if self._lm_gen is not None:
            return self._lm_gen
        with self._lock:
            if self._lm_gen is not None:
                return self._lm_gen

            configure_hf_home(self.hf_home)
            # moshi decorates its streaming steps with torch.compile, and the
            # generated kernels need Triton, which has no Windows build: without
            # this the first step raises TritonMissing. The flag is read when
            # moshi is imported, so it must be set before the import below.
            os.environ.setdefault("NO_TORCH_COMPILE", "1")
            try:
                import torch
                from moshi.models import LMGen, loaders
            except Exception as exc:  # noqa: BLE001 - optional dependency boundary
                raise STTEngineError(
                    f"moshi/torch is not installed ({exc}); install with: "
                    "python -m pip install moshi"
                ) from exc

            device = self.device
            if device == "cuda" and not torch.cuda.is_available():
                logger.warning("CUDA unavailable for Kyutai STT; falling back to CPU")
                device = "cpu"
            torch_dtype = getattr(torch, self.dtype, torch.float32)
            if device == "cpu" and torch_dtype in {torch.bfloat16, torch.float16}:
                torch_dtype = torch.float32

            logger.info(
                "Loading Kyutai STT %s (device=%s, dtype=%s)", self.hf_repo, device, torch_dtype
            )
            info = loaders.CheckpointInfo.from_hf_repo(self.hf_repo)
            mimi = info.get_mimi(device=device)
            tokenizer = info.get_text_tokenizer()
            lm = info.get_moshi(device=device, dtype=torch_dtype)
            lm_gen = LMGen(lm, temp=0, temp_text=0.0)

            stt_config = getattr(info, "stt_config", {}) or {}
            self._silence_prefix_seconds = float(
                stt_config.get("audio_silence_prefix_seconds", 1.0)
            )
            self._audio_delay_seconds = float(stt_config.get("audio_delay_seconds", 0.5))
            raw_config = getattr(info, "raw_config", {}) or {}
            self._padding_token_id = int(raw_config.get("text_padding_token_id", 3))

            self._mimi = mimi
            self._tokenizer = tokenizer
            self._lm_gen = lm_gen
            self._device = device
            self._active_device = device
            return lm_gen

    # -- inference --------------------------------------------------------
    def _decode_tokens(self, ids: Sequence[int]) -> str:
        tokenizer = self._tokenizer
        # sentencepiece decoders accept a plain list of ints
        text = tokenizer.decode([int(token) for token in ids])
        return text.replace("\u2581", " ")

    def _encode_text(self, word: str) -> Sequence[int]:
        return self._tokenizer.encode(word)

    def _speech_trim(self, audio) -> tuple[float, float, float] | None:
        """Where the speech is: ``(start, end, recording_seconds)`` or ``None``.

        ``None`` means "use the whole file" (VAD off or unavailable). A zero
        length span means the recording holds no speech at all.
        """
        if not settings.STT_VAD:
            return None
        from .vad import get_vad

        detector = get_vad()
        if detector is None:
            return None
        try:
            waveform, rate = decode_audio(audio, 16000)
            total = waveform.size / float(rate)
            spans = detector.speech_spans(waveform, rate)
            # Preserve normal detections. Retry a weak signal once before
            # declaring silence, without lowering the speech threshold.
            if not spans:
                louder = boost_quiet_audio(waveform, rate)
                if louder is not waveform:
                    spans = detector.speech_spans(louder, rate)
        except Exception as exc:  # noqa: BLE001 - never lose a transcript to the VAD
            logger.warning("Silero VAD failed, transcribing the whole file: %s", exc)
            return None
        if not spans:
            return (0.0, 0.0, total)
        return (spans[0].start, spans[-1].end, total)

    def transcribe(self, audio) -> Transcription:
        trim = self._speech_trim(audio)
        if trim is not None and trim[1] <= trim[0]:
            # Nothing was said: the model would describe the silence as words
            # (it invented English on an empty file), and loading it costs 8 s.
            logger.info("Silero VAD found no speech (%.1fs), skipping the model", trim[2])
            return Transcription(
                text="",
                language=self.language,
                language_probability=None,
                duration=round(trim[2], 3),
                words=[],
            )

        self.load()
        import torch

        sample_rate = int(self._mimi.sample_rate)
        waveform, _ = decode_audio(audio, sample_rate)
        if trim is not None:
            start = max(0, int(trim[0] * sample_rate))
            end = min(waveform.size, int(trim[1] * sample_rate))
            if end > start:
                logger.debug(
                    "VAD trimmed %.2fs of silence (%.2f-%.2f of %.2fs)",
                    trim[2] - (trim[1] - trim[0]),
                    trim[0],
                    trim[1],
                    trim[2],
                )
                waveform = waveform[start:end]

        waveform = boost_quiet_audio(waveform, sample_rate)
        frame_size = int(self._mimi.frame_size)
        frame_rate = float(self._mimi.frame_rate)
        # mimi's encoder takes [batch, channels, time]; a mono file is [1, 1, T].
        samples = (
            torch.from_numpy(waveform).to(self._device).to(torch.float32).reshape(1, 1, -1)
        )
        if samples.shape[-1] % frame_size != 0:
            pad = frame_size - samples.shape[-1] % frame_size
            samples = torch.nn.functional.pad(samples, (0, pad))

        prefix_chunks = math.ceil(self._silence_prefix_seconds * frame_rate)
        # The decoder emits text one audio delay behind the sound, so the tail of
        # a file is only transcribed if the stream keeps running after the last
        # sample: without the extra flush the final words are silently dropped.
        suffix_chunks = math.ceil(
            (self._audio_delay_seconds + TAIL_FLUSH_SECONDS) * frame_rate
        )
        silence = torch.zeros(
            (1, 1, frame_size), dtype=torch.float32, device=self._device
        )

        token_ids: list[int] = []
        chunks = itertools.chain(
            itertools.repeat(silence, prefix_chunks),
            torch.split(samples, frame_size, dim=-1),
            itertools.repeat(silence, suffix_chunks),
        )
        with torch.inference_mode(), self._mimi.streaming(1), self._lm_gen.streaming(1):
            for chunk in chunks:
                audio_tokens = self._mimi.encode(chunk)
                text_tokens = self._lm_gen.step(audio_tokens)
                if text_tokens is None:
                    continue
                token_ids.append(int(text_tokens[0, 0, 0].cpu().item()))

        timed = words_from_tokens(
            token_ids,
            self._decode_tokens,
            frame_rate=frame_rate,
            offset_seconds=prefix_chunks / frame_rate + self._audio_delay_seconds,
            eos_id=int(self._tokenizer.eos_id()),
            encode=self._encode_text,
            padding_token_id=self._padding_token_id,
        )
        duration = samples.shape[-1] / float(sample_rate)
        words = [
            SpokenWord(word=item.text, start=round(item.start, 3), end=round(item.end, 3))
            for item in fit_word_timings(attach_punctuation(timed), duration)
        ]
        return Transcription(
            text=" ".join(word.word for word in words).strip(),
            language=self.language,
            language_probability=None,
            duration=duration,
            words=words,
        )

    def warm_up(self) -> None:
        self.load()

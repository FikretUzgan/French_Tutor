"""Local faster-whisper engine (GPU by default, CPU fallback).

Transcription is deliberately *verbatim*: no initial prompt, no vocabulary
hints and no post-hoc "correction" towards the target sentence, because those
tricks hide learner errors (see IS_PLANI.md §3.3).
"""

from __future__ import annotations

import io
import logging
import os
import sysconfig
import threading
from pathlib import Path
from typing import BinaryIO, Iterable

from .models import SpokenWord, Transcription

logger = logging.getLogger(__name__)

_DLL_HANDLES: list = []


def register_cuda_dlls() -> list[str]:
    """Add the CUDA/cuDNN DLL folders shipped by pip packages to the loader.

    Windows does not look into ``site-packages/nvidia/*/bin`` by default, so
    ctranslate2 cannot find ``cublas64_12.dll`` / ``cudnn64_9.dll`` without this.
    """
    candidates: list[str] = []
    try:
        import nvidia  # noqa: F401  (namespace package installed by pip wheels)
        nvidia_root = Path(nvidia.__file__).parent
    except Exception:  # noqa: BLE001 - nvidia wheels are optional
        nvidia_root = None

    if nvidia_root is not None:
        for library in ("cublas", "cudnn", "cuda_runtime", "cuda_nvrtc"):
            for sub in ("bin", "lib"):
                folder = nvidia_root / library / sub
                if folder.is_dir():
                    candidates.append(str(folder))

    registered: list[str] = []
    for folder in candidates:
        try:
            _DLL_HANDLES.append(os.add_dll_directory(folder))
        except (AttributeError, OSError):
            pass
        if folder not in os.environ.get("PATH", ""):
            os.environ["PATH"] = folder + os.pathsep + os.environ.get("PATH", "")
        registered.append(folder)
    if registered:
        logger.debug("Registered CUDA DLL folders: %s", registered)
    return registered


def cuda_device_count() -> int:
    try:
        import ctranslate2

        return int(ctranslate2.get_cuda_device_count())
    except Exception as exc:  # noqa: BLE001 - no driver / no package
        logger.debug("CUDA device detection failed: %s", exc)
        return 0


def _as_file(audio) -> str | BinaryIO:
    """Accept a path, bytes or an open binary file."""
    if isinstance(audio, (bytes, bytearray, memoryview)):
        return io.BytesIO(bytes(audio))
    return audio


class FasterWhisperEngine:
    name = "faster-whisper"

    def __init__(
        self,
        model_name: str = "large-v3-turbo",
        device: str = "cuda",
        compute_type: str = "int8_float16",
        cpu_compute_type: str = "int8",
        language: str = "fr",
        beam_size: int = 5,
        vad_filter: bool = False,
        download_root: Path | str | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = (device or "cuda").lower()
        self.compute_type = compute_type
        self.cpu_compute_type = cpu_compute_type
        self.language = language
        self.beam_size = beam_size
        self.vad_filter = vad_filter
        self.download_root = str(download_root) if download_root else None
        self._model = None
        self._active_device: str | None = None
        self._lock = threading.Lock()

    # -- model loading ----------------------------------------------------
    def load(self):
        """Load the model once; reuse it for every request."""
        with self._lock:
            if self._model is not None:
                return self._model

            if self.download_root:
                Path(self.download_root).mkdir(parents=True, exist_ok=True)
            register_cuda_dlls()

            device, compute_type = self.device, self.compute_type
            if device == "cuda" and cuda_device_count() == 0:
                logger.warning(
                    "No CUDA device available for faster-whisper; falling back to CPU (%s)",
                    self.cpu_compute_type,
                )
                device, compute_type = "cpu", self.cpu_compute_type

            from faster_whisper import WhisperModel

            logger.info(
                "Loading faster-whisper model %s (device=%s, compute_type=%s)",
                self.model_name,
                device,
                compute_type,
            )
            try:
                model = WhisperModel(
                    self.model_name,
                    device=device,
                    compute_type=compute_type,
                    download_root=self.download_root,
                )
            except Exception as exc:  # noqa: BLE001 - GPU/driver failures
                if device == "cpu":
                    raise
                logger.warning(
                    "GPU model load failed (%s); retrying on CPU with %s",
                    exc,
                    self.cpu_compute_type,
                )
                model = WhisperModel(
                    self.model_name,
                    device="cpu",
                    compute_type=self.cpu_compute_type,
                    download_root=self.download_root,
                )
                device, compute_type = "cpu", self.cpu_compute_type

            self._model = model
            self._active_device = device
            return model

    @property
    def active_device(self) -> str | None:
        return self._active_device

    # -- inference --------------------------------------------------------
    def transcribe(self, audio) -> Transcription:
        model = self.load()
        segments, info = model.transcribe(
            _as_file(audio),
            language=self.language,
            task="transcribe",
            beam_size=self.beam_size,
            temperature=0.0,
            condition_on_previous_text=False,
            word_timestamps=True,
            vad_filter=self.vad_filter,
            initial_prompt=None,
        )

        words: list[SpokenWord] = []
        parts: list[str] = []
        for segment in segments:  # lazy generator: consume it here
            text = (segment.text or "").strip()
            if text:
                parts.append(text)
            for word in segment.words or []:
                token = (word.word or "").strip()
                if not token:
                    continue
                words.append(
                    SpokenWord(
                        word=token,
                        start=word.start,
                        end=word.end,
                        probability=getattr(word, "probability", None),
                    )
                )

        return Transcription(
            text=" ".join(parts).strip(),
            language=getattr(info, "language", self.language) or self.language,
            language_probability=getattr(info, "language_probability", None),
            duration=getattr(info, "duration", None),
            words=words,
        )

    def warm_up(self) -> None:
        self.load()


def merge_words(chunks: Iterable[list[SpokenWord]]) -> list[SpokenWord]:
    merged: list[SpokenWord] = []
    for chunk in chunks:
        merged.extend(chunk)
    return merged

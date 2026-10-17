"""Piper engine: offline CPU fallback, WAV output."""

from __future__ import annotations

import asyncio
import io
import logging
import threading
import wave
from pathlib import Path

from .base import PIPER_VOICES, TTSEngine, TTSError, VoiceError, rate_to_length_scale

logger = logging.getLogger(__name__)


class PiperEngine(TTSEngine):
    """Runs piper-tts locally. Model files are downloaded once on first use."""

    name = "piper"
    media_type = "audio/wav"

    def __init__(self, model_dir: Path, auto_download: bool = True) -> None:
        self.model_dir = Path(model_dir)
        self.auto_download = auto_download
        self._voices: dict[str, object] = {}
        self._lock = threading.Lock()

    def available_voices(self):
        return PIPER_VOICES

    # -- model handling ---------------------------------------------------
    def model_path(self, voice: str) -> Path:
        return self.model_dir / f"{voice}.onnx"

    def _ensure_model(self, voice: str) -> Path:
        path = self.model_path(voice)
        if path.exists():
            return path
        if not self.auto_download:
            raise VoiceError(
                f"Piper voice model missing: {path} (set PIPER_AUTO_DOWNLOAD=true to fetch it)"
            )
        try:
            from piper.download_voices import download_voice
        except Exception as exc:  # noqa: BLE001 - optional dependency boundary
            raise TTSError(f"piper-tts is not installed: {exc}") from exc

        self.model_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Downloading Piper voice %s into %s", voice, self.model_dir)
        download_voice(voice, self.model_dir)
        if not path.exists():
            raise TTSError(f"Piper voice download did not produce {path}")
        return path

    def _load_voice(self, voice: str):
        with self._lock:
            cached = self._voices.get(voice)
            if cached is not None:
                return cached
            model_path = self._ensure_model(voice)
            from piper.voice import PiperVoice

            loaded = PiperVoice.load(str(model_path), config_path=None)
            self._voices[voice] = loaded
            return loaded

    # -- synthesis --------------------------------------------------------
    def synthesize_sync(self, text: str, voice: str, rate: str) -> bytes:
        from piper.voice import SynthesisConfig

        piper_voice = self._load_voice(voice)
        config = SynthesisConfig(length_scale=rate_to_length_scale(rate))

        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav_file:
            piper_voice.synthesize_wav(text, wav_file, syn_config=config)
        data = buffer.getvalue()
        if len(data) <= 44:  # WAV header only
            raise TTSError("piper returned no audio")
        return data

    async def synthesize(self, text: str, voice: str, rate: str) -> bytes:
        return await asyncio.to_thread(self.synthesize_sync, text, voice, rate)

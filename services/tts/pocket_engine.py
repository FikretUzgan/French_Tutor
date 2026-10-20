"""Kyutai Pocket TTS engine: local CPU synthesis, WAV output.

Pocket TTS (~100M parameters) runs faster than real time on two CPU cores, so
it costs nothing on the GPU the whisper model uses, and it needs no network
once the weights are cached.

Deliberate limitation: the model exposes **no speaking-rate control** (no
``rate`` / ``length_scale`` / ``tempo`` argument — checked against
<https://kyutai-labs.github.io/pocket-tts/API%20Reference/python-api/>).  The
engine therefore declares ``accepts_rate = False`` and :class:`TTSService`
serves a slowed request with another engine, so the "listen slowly" button
keeps its current voice (see IS_PLANI.md §3.2).

Weights and the gated repository
--------------------------------
The voice-cloning weights and the precomputed voices live in
``kyutai/pocket-tts``, which is **gated** on Hugging Face.  Kyutai also
publishes an ungated mirror (``kyutai/pocket-tts-without-voice-cloning``) that
contains the same language models *and* the same precomputed voice embeddings.
The engine walks a candidate list, so a plain install without a Hugging Face
login still speaks with the French ``estelle`` voice; cloning an arbitrary wav
additionally needs the gated weights.
"""

from __future__ import annotations

import asyncio
import io
import logging
import os
import threading
from pathlib import Path

import numpy as np

from core.hf_cache import configure_hf_home

from .base import POCKET_VOICES, TTSEngine, TTSError, VoiceError, is_neutral_rate

logger = logging.getLogger(__name__)

#: Voice ids -> the precomputed voice name inside the model repository.
#: ``None`` means "use the wav file from POCKET_CLONE_WAV". The ids mirror
#: ``POCKET_VOICES`` in :mod:`services.tts.base`; the pitch figures there were
#: measured with ``tools/probe_voices.py``.
POCKET_VOICE_PROMPTS: dict[str, str | None] = {
    "pocket-fr-anna": "anna",
    "pocket-fr-estelle": "estelle",
    "pocket-fr-eve": "eve",
    "pocket-fr-caro": "caro_davy",
    "pocket-fr-charles": "charles",
    "pocket-fr-jean": "jean",
    "pocket-fr-george": "george",
    "pocket-fr-peter": "peter_yearsley",
    "pocket-clone": None,
}

#: The **ungated** mirror of the weights. It carries the same precomputed French
#: voices as the gated repository, so a plain install without a Hugging Face
#: login still speaks.
UNGATED_REPO = "kyutai/pocket-tts-without-voice-cloning"


def ungated_voice_url(name: str) -> str:
    """``hf://`` URL of a precomputed French voice in the ungated mirror."""
    return f"hf://{UNGATED_REPO}/languages/french/embeddings/{name}.safetensors"

#: Published 30 s sample of the same voice; needs the gated (cloning) weights.
FALLBACK_FRENCH_PROMPT = "hf://kyutai/tts-voices/unmute-prod-website/developpeuse-3.wav"

#: Shown whenever the gated weights are the reason a voice cannot be built.
GATED_HINT = (
    "Pocket TTS voice cloning is gated: accept the terms at "
    "https://huggingface.co/kyutai/pocket-tts and log in on this machine "
    "(huggingface-cli login, or set HF_TOKEN)"
)


def resolve_device(requested: str, cuda_available: bool) -> str:
    """Pick the torch device for the model.

    ``auto`` (the default) takes the GPU when there is one: measured on the
    RTX 3050 Ti, warm synthesis goes from 2.5x to 4.1x real time and the model
    costs ~450 MB, which fits next to faster-whisper in 4 GB. ``cpu`` is the
    explicit opt-out for machines where the card is already busy.
    """
    choice = (requested or "auto").strip().lower()
    if choice in {"cuda", "gpu"}:
        return "cuda" if cuda_available else "cpu"
    if choice in {"cpu", "false", "no", "off"}:
        return "cpu"
    return "cuda" if cuda_available else "cpu"


class PocketTTSEngine(TTSEngine):
    """Runs Kyutai Pocket TTS in-process; the model loads on first use."""

    name = "pocket"
    media_type = "audio/wav"
    accepts_rate = False

    def __init__(
        self,
        language: str = "french",
        clone_wav: str = "",
        quantize: bool = False,
        device: str = "auto",
        hf_home: str | os.PathLike[str] | None = None,
    ) -> None:
        self.language = language or "french"
        self.clone_wav = (clone_wav or "").strip()
        self.quantize = bool(quantize)
        self.device = (device or "auto").strip().lower()
        self.hf_home = hf_home
        self._model = None
        self.device_used = "cpu"
        self._voices: dict[str, object] = {}
        self._lock = threading.Lock()

    def available_voices(self):
        return POCKET_VOICES

    # -- model handling ---------------------------------------------------
    def load(self):
        """Load the model once. Kept in memory afterwards (~0.4 GB)."""
        if self._model is not None:
            return self._model
        with self._lock:
            if self._model is not None:
                return self._model
            configure_hf_home(self.hf_home)
            try:
                from pocket_tts import TTSModel
            except Exception as exc:  # noqa: BLE001 - optional dependency boundary
                raise TTSError(
                    f"pocket-tts is not installed ({exc}); "
                    "install with: python -m pip install pocket-tts"
                ) from exc

            try:
                import torch

                cuda_available = bool(torch.cuda.is_available())
            except Exception:  # noqa: BLE001 - torch is a hard dep of pocket-tts
                cuda_available = False
            target = resolve_device(self.device, cuda_available)
            # int8 dynamic quantization is an x86 CPU trick; on the GPU it only
            # costs a conversion step.
            quantize = self.quantize and target == "cpu"

            logger.info(
                "Loading Pocket TTS (language=%s, quantize=%s, device=%s)",
                self.language,
                quantize,
                target,
            )
            try:
                model = TTSModel.load_model(language=self.language, quantize=quantize)
            except Exception as exc:  # noqa: BLE001 - download / weights problem
                raise TTSError(f"Pocket TTS model could not be loaded: {exc}") from exc

            if target == "cuda":
                try:
                    model = model.to("cuda")
                    torch.cuda.synchronize()
                except Exception as exc:  # noqa: BLE001 - out of memory, driver
                    logger.warning(
                        "Pocket TTS could not move to the GPU (%s); staying on the CPU", exc
                    )
                    model = model.to("cpu")
                    target = "cpu"
            self.device_used = target

            if not getattr(model, "has_voice_cloning", True):
                logger.info(
                    "Pocket TTS loaded from the ungated mirror: the precomputed French "
                    "voice still works, cloning an arbitrary wav does not. %s",
                    GATED_HINT,
                )
            logger.info("Pocket TTS ready on %s", self.device_used)
            self._model = model
            return model

    def _prompt_candidates(self, voice: str) -> list[str]:
        """Prompts to try, most faithful first."""
        if voice not in POCKET_VOICE_PROMPTS:
            # An explicit prompt (voice name, local path or hf:// URL).
            return [voice]

        prompt = POCKET_VOICE_PROMPTS[voice]
        if prompt is None:
            if not self.clone_wav:
                raise VoiceError(
                    f"voice '{voice}' needs POCKET_CLONE_WAV (path to a reference wav)"
                )
            return [self.clone_wav]
        # The named voice resolves through the gated repository first; the
        # ungated mirror keeps it usable without a Hugging Face login.
        candidates = [prompt, ungated_voice_url(prompt)]
        if prompt == "estelle":
            candidates.append(FALLBACK_FRENCH_PROMPT)
        return candidates

    def _voice_state(self, voice: str):
        model = self.load()
        errors: list[str] = []
        for candidate in self._prompt_candidates(voice):
            with self._lock:
                cached = self._voices.get(candidate)
            if cached is not None:
                return cached
            try:
                state = model.get_state_for_audio_prompt(candidate)
            except Exception as exc:  # noqa: BLE001 - missing voice / no access
                errors.append(f"{candidate}: {exc}")
                logger.warning("Pocket voice prompt %s unusable: %s", candidate, exc)
                continue
            with self._lock:
                self._voices[candidate] = state
            return state

        raise VoiceError(
            f"Pocket TTS voice '{voice}' could not be prepared ({'; '.join(errors)})"
        )

    # -- synthesis --------------------------------------------------------
    def synthesize_sync(self, text: str, voice: str, rate: str = "+0%") -> bytes:
        if not is_neutral_rate(rate):
            raise TTSError(
                f"pocket cannot honour rate {rate}: the model has no speaking-rate control"
            )
        model = self.load()
        state = self._voice_state(voice)

        audio = model.generate_audio(state, text)
        samples = audio.detach().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio)
        samples = np.asarray(samples, dtype=np.float32).reshape(-1)
        if samples.size == 0:
            raise TTSError("pocket-tts returned no audio")

        import soundfile as sf

        buffer = io.BytesIO()
        sf.write(
            buffer,
            samples,
            int(getattr(model, "sample_rate", 24000)),
            format="WAV",
            subtype="PCM_16",
        )
        return buffer.getvalue()

    async def synthesize(self, text: str, voice: str, rate: str) -> bytes:
        return await asyncio.to_thread(self.synthesize_sync, text, voice, rate)

    def warm_up(self) -> None:
        self.load()

"""TTS orchestration: engine selection, fallback and caching."""

from __future__ import annotations

import asyncio
import logging

from core.config import settings

from .base import (
    DEFAULT_FALLBACK_VOICE,
    SynthesisResult,
    TTSEngine,
    TTSError,
    VoiceError,
    VoiceInfo,
    is_neutral_rate,
    normalize_rate,
    rate_to_playback_rate,
    resolve_voice,
)
from .cache import AudioCache
from .edge_engine import EdgeEngine
from .french_text import prepare_for_speech
from .piper_engine import PiperEngine
from .pocket_engine import PocketTTSEngine
from .stretch import stretch_wav
from .tempo import POLICY_VERSION, letters_per_second, tempo_factor

logger = logging.getLogger(__name__)


def build_default_engines() -> dict[str, TTSEngine]:
    """Build the configured engines. No model is loaded here (all lazy)."""
    engines: dict[str, TTSEngine] = {"edge": EdgeEngine()}
    # Piper stays available for a machine with neither network nor a working
    # Pocket install, but it is not part of the default path any more: its
    # robotic voice is what the slow button used to fall back to.
    if settings.PIPER_ENABLED:
        engines["piper"] = PiperEngine(
            model_dir=settings.PIPER_MODEL_DIR,
            auto_download=settings.PIPER_AUTO_DOWNLOAD,
        )
    if settings.POCKET_ENABLED:
        engines["pocket"] = PocketTTSEngine(
            language=settings.POCKET_LANGUAGE,
            clone_wav=settings.POCKET_CLONE_WAV,
            quantize=settings.POCKET_QUANTIZE,
            device=settings.POCKET_DEVICE,
            hf_home=settings.MODELS_HF_HOME,
        )
    return engines


class TTSService:
    def __init__(
        self,
        engines: dict[str, TTSEngine] | None = None,
        cache: AudioCache | None = None,
        default_engine: str | None = None,
        fallback_engine: str | None = None,
        default_rate: str | None = None,
        slow_rate: str | None = None,
        rate_engine: str | None = None,
        slow_strategy: str | None = None,
    ) -> None:
        self.engines = build_default_engines() if engines is None else engines
        self.cache = cache if cache is not None else AudioCache(settings.TTS_CACHE_DIR)
        self.default_engine = (default_engine or settings.TTS_ENGINE or "edge").lower()
        self.fallback_engine = (fallback_engine or settings.TTS_FALLBACK or "").lower() or None
        #: How a slowed request is satisfied when the engine cannot change rate:
        #: ``playback`` (default) synthesises at normal speed and lets the client
        #: play it slower; ``engine`` hands the request to ``rate_engine``.
        self.slow_strategy = (slow_strategy or settings.TTS_SLOW_STRATEGY or "playback").lower()
        #: Engine that serves a rate-shifted request under the ``engine`` strategy.
        self.rate_engine = (rate_engine or settings.TTS_RATE_FALLBACK or "edge").lower()
        self.default_rate = normalize_rate(default_rate or settings.TTS_RATE)
        self.slow_rate = normalize_rate(slow_rate or settings.TTS_SLOW_RATE)

    # -- helpers ----------------------------------------------------------
    def voices(self) -> list[VoiceInfo]:
        catalogue: dict[str, VoiceInfo] = {}
        for engine in self.engines.values():
            catalogue.update(engine.available_voices())
        return list(catalogue.values())

    def _voice_for_engine(self, engine_name: str, voice: VoiceInfo) -> str:
        """Map a requested voice id onto a voice that the target engine knows."""
        if engine_name == voice.engine:
            return voice.id
        if engine_name == "piper":
            return settings.PIPER_VOICE or DEFAULT_FALLBACK_VOICE
        if engine_name == "pocket":
            # Two defaults: the app distinguishes male and female voices and
            # pocket has no per-gender fallback of its own.
            if voice.gender == "m":
                return settings.POCKET_VOICE_M or "pocket-fr-charles"
            return settings.POCKET_VOICE_F or "pocket-fr-anna"
        if engine_name == "edge":
            # Never hand edge a voice id that belongs to another engine: a
            # slowed Pocket request used to arrive as voice="pocket-fr-anna",
            # which edge-tts rejects ("Invalid voice") so the request quietly
            # degraded to Piper.  Take the configured edge voice of the same
            # gender when it really is an edge voice, else the known-good one.
            configured = settings.TTS_VOICE_M if voice.gender == "m" else settings.TTS_VOICE_F
            fallback = "fr-FR-HenriNeural" if voice.gender == "m" else "fr-FR-DeniseNeural"
            for candidate in (configured, fallback):
                if not candidate:
                    continue
                try:
                    if resolve_voice(candidate).engine == "edge":
                        return candidate
                except VoiceError:  # an unknown id is not usable here
                    continue
            return fallback
        return voice.id

    def accepts_rate(self, engine_name: str, rate: str) -> bool:
        """True when ``engine_name`` can honour ``rate``."""
        if is_neutral_rate(rate):
            return True
        return bool(getattr(self.engines.get(engine_name), "accepts_rate", True))

    def _attempt_order(self, primary: str, rate: str) -> list[str]:
        """Engine order for this rate: the request, the rate engine, fallbacks."""
        queue = [primary]
        if not is_neutral_rate(rate):
            queue.append(self.rate_engine)
        if self.fallback_engine:
            queue.append(self.fallback_engine)

        order: list[str] = []
        for name in queue:
            if name not in self.engines or name in order:
                continue
            if not self.accepts_rate(name, rate):
                logger.info("TTS engine %s has no rate control; skipping for %s", name, rate)
                continue
            order.append(name)
        return order

    # -- public API -------------------------------------------------------
    def _shape_factor(self, audio: bytes, spoken: str, bake_slow: bool, rate: str) -> float:
        """Combined stretch: house tempo first, then the requested slowdown.

        One pass over the audio instead of two keeps the WSOLA artefacts down.
        """
        factor = 1.0
        if settings.TTS_TEMPO_NORMALIZE:
            measured = letters_per_second(audio, spoken)
            factor = tempo_factor(
                measured,
                settings.TTS_TEMPO_TARGET,
                settings.TTS_TEMPO_MIN_FACTOR,
                settings.TTS_TEMPO_MAX_FACTOR,
            )
        if bake_slow:
            factor *= 1.0 / rate_to_playback_rate(rate)
        # A 2% change is not worth the artefacts.
        return factor if abs(factor - 1.0) > 0.02 else 1.0

    async def synthesize(
        self,
        text: str,
        voice: str | None = None,
        rate: str | None = None,
        engine: str | None = None,
        use_cache: bool | None = None,
    ) -> SynthesisResult:
        clean = (text or "").strip()
        if not clean:
            raise TTSError("text is empty")
        if len(clean) > settings.TTS_MAX_CHARS:
            raise TTSError(
                f"text is too long ({len(clean)} > {settings.TTS_MAX_CHARS} characters)"
            )
        # Markdown scaffolding out, numbers spelled out: Pocket TTS has no
        # spoken form for digits, so "25" used to come out as noise.
        spoken = prepare_for_speech(clean)
        if not spoken:
            raise TTSError("text has nothing to say once the markup is removed")

        normalized_rate = normalize_rate(rate, default=self.default_rate)
        info = resolve_voice(voice)
        primary = (engine or info.engine or self.default_engine).lower()
        if primary not in self.engines:
            raise TTSError(f"engine '{primary}' is not configured")

        # A slowed request for an engine without rate control (Pocket TTS) is
        # synthesised at normal speed and then made slow here or by the client.
        # Baking it into the file is the default: a page that ignores the
        # playback header (stale bundle, unusual browser) used to leave the
        # learner with normal speed and a useless "slow" button.
        needed_slow = not is_neutral_rate(normalized_rate)
        no_rate_control = needed_slow and not self.accepts_rate(primary, normalized_rate)
        bake = no_rate_control and self.slow_strategy == "bake"
        synthesised_rate = normalized_rate
        playback_rate = 1.0
        if no_rate_control and self.slow_strategy in ("bake", "playback"):
            synthesised_rate = "+0%"
            if not bake:
                playback_rate = rate_to_playback_rate(normalized_rate)
                logger.info(
                    "TTS engine %s has no rate control; synthesising at normal speed and "
                    "asking the client for playback_rate=%.2f",
                    primary,
                    playback_rate,
                )

        order = self._attempt_order(primary, synthesised_rate)
        if not order:
            raise TTSError(
                f"no configured engine can serve rate {normalized_rate} "
                f"(engines: {', '.join(sorted(self.engines))})"
            )
        attempts: list[tuple[str, str]] = [
            (name, self._voice_for_engine(name, info)) for name in order
        ]

        cache_enabled = settings.TTS_CACHE_ENABLED if use_cache is None else use_cache

        errors: list[str] = []
        for index, (engine_name, voice_id) in enumerate(attempts):
            engine_impl = self.engines[engine_name]
            media_type = getattr(engine_impl, "media_type", "audio/mpeg")
            # Engines without rate control produce PCM we can rewrite: that is
            # where both the house tempo and the baked slowdown happen. An MP3
            # take from edge/piper already carries whatever rate it was asked
            # for, so it is left alone.
            engine_has_rate = bool(getattr(engine_impl, "accepts_rate", True))
            can_shape = media_type == "audio/wav" and not engine_has_rate
            bake_slow = bake and can_shape
            if can_shape:
                # The shaping depends on the take, and the take is what the
                # cache pins down; the key records the tempo policy too so an
                # entry rendered under another target is never served.
                key_rate = f"n{POLICY_VERSION}-{settings.TTS_TEMPO_TARGET:g}:{normalized_rate}"
            else:
                key_rate = synthesised_rate
            key = AudioCache.make_key(engine_name, voice_id, key_rate, spoken)
            effective_playback_rate = 1.0 if bake_slow else playback_rate
            if cache_enabled:
                hit = self.cache.get(key)
                if hit is not None:
                    audio, cached_type = hit
                    return SynthesisResult(
                        audio=audio,
                        media_type=cached_type,
                        engine=engine_name,
                        voice=voice_id,
                        rate=normalized_rate,
                        text=clean,
                        cached=True,
                        playback_rate=effective_playback_rate,
                        stretch=1.0,
                    )

            try:
                audio = await engine_impl.synthesize(spoken, voice_id, synthesised_rate)
            except Exception as exc:  # noqa: BLE001 - engine boundary
                errors.append(f"{engine_name}: {exc}")
                logger.warning("TTS engine %s failed: %s", engine_name, exc)
                if index + 1 < len(attempts):
                    logger.info("Switching to fallback TTS engine %s", attempts[index + 1][0])
                continue

            stretch = 1.0
            if can_shape:
                stretch = await asyncio.to_thread(self._shape_factor, audio, spoken, bake_slow, normalized_rate)
                if stretch != 1.0:
                    audio = await asyncio.to_thread(stretch_wav, audio, stretch)
                    media_type = "audio/wav"
                    logger.info(
                        "Shaped the audio x%.2f (tempo target %.1f, rate %s) for %r",
                        stretch,
                        settings.TTS_TEMPO_TARGET,
                        normalized_rate,
                        clean[:40],
                    )

            if cache_enabled:
                self.cache.put(key, audio, media_type)
            return SynthesisResult(
                audio=audio,
                media_type=media_type,
                engine=engine_name,
                voice=voice_id,
                rate=normalized_rate,
                text=clean,
                cached=False,
                playback_rate=effective_playback_rate,
                stretch=stretch,
            )

        raise TTSError("all TTS engines failed - " + "; ".join(errors))

    async def warm_up(self) -> str | None:
        """Load the default engine's local model so the first click is fast.

        Only engines that own a model (Pocket) do any work; edge is a network
        call and Piper is legacy. Returns the engine name that warmed up, or
        `None` when there was nothing to load.
        """
        engine = self.engines.get(self.default_engine)
        if engine is None or not hasattr(engine, "load"):
            return None
        await asyncio.to_thread(engine.load)
        return self.default_engine

    async def synthesize_file(
        self,
        text: str,
        destination,
        voice: str | None = None,
        rate: str | None = None,
        engine: str | None = None,
    ) -> SynthesisResult:
        """Synthesize and write the result to ``destination``."""
        result = await self.synthesize(text=text, voice=voice, rate=rate, engine=engine)
        with open(str(destination), "wb") as handle:
            handle.write(result.audio)
        return result


_service: TTSService | None = None


def get_tts_service() -> TTSService:
    global _service
    if _service is None:
        _service = TTSService()
    return _service


def reset_tts_service() -> None:
    """Testing helper: drop the cached singleton."""
    global _service
    _service = None

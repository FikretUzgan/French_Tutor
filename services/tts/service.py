"""TTS orchestration: engine selection, fallback and caching."""

from __future__ import annotations

import logging

from core.config import settings

from .base import (
    DEFAULT_FALLBACK_VOICE,
    SynthesisResult,
    TTSEngine,
    TTSError,
    VoiceInfo,
    normalize_rate,
    resolve_voice,
)
from .cache import AudioCache
from .edge_engine import EdgeEngine
from .piper_engine import PiperEngine

logger = logging.getLogger(__name__)


class TTSService:
    def __init__(
        self,
        engines: dict[str, TTSEngine] | None = None,
        cache: AudioCache | None = None,
        default_engine: str | None = None,
        fallback_engine: str | None = None,
        default_rate: str | None = None,
        slow_rate: str | None = None,
    ) -> None:
        self.engines = engines or {
            "edge": EdgeEngine(),
            "piper": PiperEngine(
                model_dir=settings.PIPER_MODEL_DIR,
                auto_download=settings.PIPER_AUTO_DOWNLOAD,
            ),
        }
        self.cache = cache if cache is not None else AudioCache(settings.TTS_CACHE_DIR)
        self.default_engine = (default_engine or settings.TTS_ENGINE or "edge").lower()
        self.fallback_engine = (fallback_engine or settings.TTS_FALLBACK or "").lower() or None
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
        if engine_name == "edge":
            return settings.TTS_VOICE or "fr-FR-DeniseNeural"
        return voice.id

    # -- public API -------------------------------------------------------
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

        normalized_rate = normalize_rate(rate, default=self.default_rate)
        info = resolve_voice(voice)
        primary = (engine or info.engine or self.default_engine).lower()
        if primary not in self.engines:
            raise TTSError(f"engine '{primary}' is not configured")

        cache_enabled = settings.TTS_CACHE_ENABLED if use_cache is None else use_cache

        attempts: list[tuple[str, str]] = [(primary, self._voice_for_engine(primary, info))]
        if (
            self.fallback_engine
            and self.fallback_engine != primary
            and self.fallback_engine in self.engines
        ):
            attempts.append(
                (self.fallback_engine, self._voice_for_engine(self.fallback_engine, info))
            )

        errors: list[str] = []
        for index, (engine_name, voice_id) in enumerate(attempts):
            key = AudioCache.make_key(engine_name, voice_id, normalized_rate, clean)
            if cache_enabled:
                hit = self.cache.get(key)
                if hit is not None:
                    audio, media_type = hit
                    return SynthesisResult(
                        audio=audio,
                        media_type=media_type,
                        engine=engine_name,
                        voice=voice_id,
                        rate=normalized_rate,
                        text=clean,
                        cached=True,
                    )

            engine_impl = self.engines[engine_name]
            try:
                audio = await engine_impl.synthesize(clean, voice_id, normalized_rate)
            except Exception as exc:  # noqa: BLE001 - engine boundary
                errors.append(f"{engine_name}: {exc}")
                logger.warning("TTS engine %s failed: %s", engine_name, exc)
                if index + 1 < len(attempts):
                    logger.info("Switching to fallback TTS engine %s", attempts[index + 1][0])
                continue

            if cache_enabled:
                self.cache.put(key, audio, engine_impl.media_type)
            return SynthesisResult(
                audio=audio,
                media_type=engine_impl.media_type,
                engine=engine_name,
                voice=voice_id,
                rate=normalized_rate,
                text=clean,
                cached=False,
            )

        raise TTSError("all TTS engines failed - " + "; ".join(errors))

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

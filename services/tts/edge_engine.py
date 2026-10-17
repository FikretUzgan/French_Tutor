"""edge-tts engine: Microsoft neural voices, no API key, requires network."""

from __future__ import annotations

import asyncio
import logging

import edge_tts

from .base import EDGE_VOICES, TTSEngine, TTSError

logger = logging.getLogger(__name__)

RETRY_DELAY_SECONDS = 0.6


class EdgeEngine(TTSEngine):
    name = "edge"
    media_type = "audio/mpeg"

    def __init__(self, attempts: int = 2, timeout: float = 20.0) -> None:
        self.attempts = max(1, attempts)
        self.timeout = timeout

    def available_voices(self):
        return EDGE_VOICES

    async def synthesize(self, text: str, voice: str, rate: str) -> bytes:
        """Synthesize ``text`` to MP3 bytes.

        Streams the audio into memory (no temporary files) and retries once,
        because the (unofficial) edge endpoint occasionally returns nothing.
        """
        last_error: Exception | None = None
        for attempt in range(1, self.attempts + 1):
            try:
                return await asyncio.wait_for(
                    self._stream(text, voice, rate), timeout=self.timeout
                )
            except Exception as exc:  # noqa: BLE001 - engine boundary
                last_error = exc
                logger.warning(
                    "edge-tts attempt %d/%d failed (voice=%s): %s",
                    attempt,
                    self.attempts,
                    voice,
                    exc,
                )
                if attempt < self.attempts:
                    await asyncio.sleep(RETRY_DELAY_SECONDS)
        raise TTSError(f"edge-tts failed after {self.attempts} attempts: {last_error}") from last_error

    async def _stream(self, text: str, voice: str, rate: str) -> bytes:
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
        buffer = bytearray()
        async for chunk in communicate.stream():
            if chunk.get("type") == "audio":
                data = chunk.get("data") or b""
                buffer.extend(data)
        if not buffer:
            raise TTSError("edge-tts returned no audio")
        return bytes(buffer)

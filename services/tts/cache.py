"""Content-hash audio cache.

Key = engine + voice + rate + text, so identical requests never hit the
network twice and the bundled curriculum can be pre-rendered once.
"""

from __future__ import annotations

import hashlib
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

EXTENSIONS = {
    "audio/mpeg": ".mp3",
    "audio/wav": ".wav",
    "audio/ogg": ".ogg",
}
MEDIA_TYPES = {ext: media for media, ext in EXTENSIONS.items()}


class AudioCache:
    def __init__(self, directory: Path) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def make_key(engine: str, voice: str, rate: str, text: str) -> str:
        payload = "\x1f".join([engine, voice, rate, text]).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()[:40]

    def path_for(self, key: str, media_type: str) -> Path:
        ext = EXTENSIONS.get(media_type, ".bin")
        return self.directory / f"{key}{ext}"

    def get(self, key: str) -> tuple[bytes, str] | None:
        for ext, media_type in MEDIA_TYPES.items():
            candidate = self.directory / f"{key}{ext}"
            if candidate.exists():
                try:
                    return candidate.read_bytes(), media_type
                except OSError as exc:  # pragma: no cover - disk failure
                    logger.warning("Could not read cached audio %s: %s", candidate, exc)
                    return None
        return None

    def put(self, key: str, audio: bytes, media_type: str) -> Path:
        target = self.path_for(key, media_type)
        tmp = target.with_suffix(target.suffix + ".tmp")
        try:
            tmp.write_bytes(audio)
            os.replace(tmp, target)
        except OSError as exc:  # pragma: no cover - disk failure
            logger.warning("Could not write cached audio %s: %s", target, exc)
            tmp.unlink(missing_ok=True)
        return target

    def delete(self, key: str) -> int:
        removed = 0
        for ext in MEDIA_TYPES:
            candidate = self.directory / f"{key}{ext}"
            if candidate.exists():
                candidate.unlink(missing_ok=True)
                removed += 1
        return removed

    def clear(self) -> int:
        removed = 0
        for item in self.directory.glob("*"):
            if item.is_file():
                item.unlink(missing_ok=True)
                removed += 1
        return removed

"""Point Hugging Face downloads at the project's gitignored ``models/`` folder.

Both new engines (Kyutai Pocket TTS, Kyutai STT) pull weights from the Hugging
Face hub.  ``HF_HOME`` is process-global, so it is configured once here instead
of per engine: whichever engine loads first must not decide the cache location
for the other.  An ``HF_HOME`` already present in the environment always wins.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def configure_hf_home(home: str | os.PathLike[str] | None) -> str | None:
    """Make ``home`` the Hugging Face cache root; return the effective value."""
    if not home:
        return os.environ.get("HF_HOME")
    path = Path(home)
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as exc:  # pragma: no cover - disk/permission problem
        logger.warning("Could not create HF cache folder %s: %s", path, exc)
    os.environ.setdefault("HF_HOME", str(path))
    return os.environ.get("HF_HOME")

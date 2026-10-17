"""Pytest fixtures: keep tests offline and model-free by default."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Startup must not download a 1.6 GB model during unit tests.
os.environ.setdefault("STT_WARMUP", "false")
os.environ.setdefault("TTS_CACHE_ENABLED", "false")


@pytest.fixture()
def anyio_backend():
    return "asyncio"

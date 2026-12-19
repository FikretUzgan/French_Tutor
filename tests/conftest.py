"""Pytest fixtures: keep tests offline and model-free by default."""

from __future__ import annotations

import os
import re
import shutil
import stat
import sys
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Startup must not download a 1.6 GB model during unit tests.
os.environ.setdefault("STT_WARMUP", "false")
os.environ.setdefault("TTS_WARMUP", "false")
os.environ.setdefault("TTS_CACHE_ENABLED", "false")


@pytest.fixture(autouse=True)
def _isolated_database(monkeypatch, tmp_path):
    """Default to a fresh SQLite file even for tests without their own DB fixture."""
    import db_curriculum
    import db_srs
    from core.config import settings

    monkeypatch.setattr(settings, "DB_NAME", str(tmp_path / "test.db"))
    monkeypatch.setattr(db_curriculum, "_initialised", False)
    monkeypatch.setattr(db_srs, "_initialised", False)


@pytest.fixture(autouse=True)
def _no_progress_sync(monkeypatch, tmp_path):
    """Never commit test data into the learner's real progress repo (data/progress)."""
    from services import progress_sync

    monkeypatch.setattr(progress_sync, "REPO_DIR", tmp_path / "no-progress-repo")
    yield
    progress_sync.reset()


@pytest.fixture(autouse=True)
def _offline_llm(monkeypatch):
    """No test may reach the gateway: hide the key and drop any cached client.

    LLM code paths are exercised with injected fake clients (see
    ``tests/test_grading.py``); live calls live in ``tests/test_llm_live.py``,
    which is skipped unless ``RUN_LLM_LIVE=1``.
    """
    from core.config import settings
    from services import llm

    monkeypatch.setattr(settings, "LLM_DISABLED", True, raising=False)
    llm.reset_client()
    try:
        yield
    finally:
        llm.reset_client()


@pytest.fixture()
def anyio_backend():
    return "asyncio"


@pytest.fixture()
def tmp_path(request):
    """Workspace-local replacement for pytest's ``tmp_path``.

    pytest's temp root lives outside the sandbox on Windows, so writing there
    raises ``PermissionError``. Tests only need a throw-away directory, so it
    is created inside the workspace and removed afterwards.
    """
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", request.node.nodeid)[:80]
    path = ROOT / ".pytest_tmp" / f"{safe}_{uuid.uuid4().hex[:8]}"
    path.mkdir(parents=True, exist_ok=True)
    try:
        yield path
    finally:
        try:
            shutil.rmtree(path, onexc=_remove_read_only)
        except OSError:
            pass  # a file still open elsewhere; .pytest_tmp is gitignored


def _remove_read_only(func, target, _exc):
    """Git marks its object files read-only; Windows refuses to delete them as they are."""
    os.chmod(target, stat.S_IWRITE)
    func(target)

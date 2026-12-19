"""Progress sync: commit the learner's progress to a private git repo.

A checkpoint happens only at the end of something: a lesson day that has just
become complete, a submitted block exam, or a level exam that was graded and
counted. It dumps the whole SQLite database as text (``progress.sql``), writes
a short ``DURUM.md``, commits and pushes. One background thread does the work,
so a lesson request never waits for git or the network.

The repo is a separate clone in ``data/progress`` (gitignored by the code repo).
Without that clone nothing here does anything, so a fresh install and the test
suite behave as before. A push is never forced: when another PC has pushed
newer progress, the state becomes ``diverged`` and nothing is overwritten.

Design: docs/plans/2026-12-19-progress-sync-design.md
"""

from __future__ import annotations

import logging
import os
import queue
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from core.config import settings
from core.database import get_db_path

logger = logging.getLogger(__name__)

REPO_DIR: Path = settings.BASE_DIR / "data" / "progress"
DUMP_NAME = "progress.sql"
STATUS_NAME = "DURUM.md"

_state: Dict[str, Any] = {}
_jobs: "queue.Queue[Tuple[Any, ...]]" = queue.Queue()
_worker: Optional[threading.Thread] = None
_start_lock = threading.Lock()


def _clear_state() -> None:
    _state.clear()
    _state.update(state="starting", last_message=None, last_at=None, unpushed=0, error=None)


_clear_state()


def enabled() -> bool:
    """True once ``tools/progress_sync.py setup`` (or ``restore``) made the clone."""
    return (REPO_DIR / ".git").exists()


def status() -> Dict[str, Any]:
    """What ``/api/health`` reports; cheap (no git call)."""
    if not enabled():
        return {"enabled": False, "state": "disabled", "last_message": None,
                "last_at": None, "unpushed": 0, "error": None}
    return {"enabled": True, **_state}


# ---------------------------------------------------------------------------
# Database <-> text
# ---------------------------------------------------------------------------

def dump_database(target: Path, db_path: Optional[Path] = None) -> None:
    """Write the whole database as SQL text, from a consistent snapshot."""
    source = sqlite3.connect(db_path or get_db_path())
    snapshot = sqlite3.connect(":memory:")
    try:
        source.backup(snapshot)  # copies committed data only, while the app keeps running
    finally:
        source.close()
    tmp = target.with_name(target.name + ".tmp")
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as handle:
            for statement in snapshot.iterdump():
                handle.write(statement + "\n")
    finally:
        snapshot.close()
    os.replace(tmp, target)


def restore_database(dump: Path, db_path: Path) -> None:
    """Rebuild ``db_path`` from a dump; the old file is replaced only on success."""
    tmp = db_path.with_name(db_path.name + ".restoring")
    tmp.unlink(missing_ok=True)
    conn = sqlite3.connect(tmp)
    try:
        conn.executescript(dump.read_text(encoding="utf-8"))
    except Exception:
        conn.close()
        tmp.unlink(missing_ok=True)
        raise
    conn.close()
    os.replace(tmp, db_path)


# ---------------------------------------------------------------------------
# Public triggers (called by the routers; they only enqueue)
# ---------------------------------------------------------------------------

def start() -> None:
    """Server startup: clear a stale lock, read the last save, push what waits."""
    if _ensure_started():
        _jobs.put(("start",))


def day_touched(day: int) -> None:
    """A lesson day got new evidence; the worker checks whether it just became complete."""
    if _ensure_started():
        _jobs.put(("day", int(day)))


def block_exam_done(day: int, earned: float, total: float) -> None:
    if _ensure_started():
        _jobs.put(("note", f"Blok sınavı · Gün {day} · {earned:g}/{total:g}", int(day)))


def level_exam_done(code: str, passed: bool, earned: float, total: float) -> None:
    if _ensure_started():
        verdict = "geçti" if passed else "kaldı"
        _jobs.put(("note", f"{code} seviye sınavı · {verdict} · {earned:g}/{total:g}", None))


def wait_idle(timeout: float = 60.0) -> bool:
    """Block until every queued job is done (server shutdown, tests)."""
    deadline = time.monotonic() + timeout
    while _jobs.unfinished_tasks:
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.05)
    return True


def reset() -> None:
    """Forget the in-memory state (tests)."""
    wait_idle(30)
    _clear_state()


# ---------------------------------------------------------------------------
# Worker
# ---------------------------------------------------------------------------

def _ensure_started() -> bool:
    global _worker
    if not enabled():
        return False
    with _start_lock:
        if _worker is None or not _worker.is_alive():
            _worker = threading.Thread(target=_run, name="progress-sync", daemon=True)
            _worker.start()
    return True


def _run() -> None:
    while True:
        jobs = [_jobs.get()]
        while True:  # merge whatever queued up meanwhile into one commit
            try:
                jobs.append(_jobs.get_nowait())
            except queue.Empty:
                break
        try:
            _handle(jobs)
        except Exception:  # noqa: BLE001 - the worker must survive anything
            logger.exception("Progress sync worker error")
        finally:
            for _ in jobs:
                _jobs.task_done()


def _handle(jobs: List[Tuple[Any, ...]]) -> None:
    raise NotImplementedError  # Task 6

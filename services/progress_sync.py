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

import functools
import logging
import os
import queue
import sqlite3
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import db_curriculum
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
# DURUM.md
# ---------------------------------------------------------------------------

_STATUS_TR = {
    "passed": "geçti",
    "in_progress": "devam ediyor",
    "available": "açık",
    "locked": "kilitli",
    "skipped": "atlandı",
}


def render_status(message: str, now: datetime) -> str:
    """``DURUM.md``: the current level, the next lesson and every level's state."""
    from services import levels  # late import: levels pulls in the curriculum

    overview = levels.overview()
    current = next(card for card in overview["levels"] if card["code"] == overview["current_level"])
    progress = current["progress"]
    if progress["completed_days"] >= progress["total_days"]:
        next_step = f"{current['code']} seviye sınavı"
    else:
        focus = levels.current_focus()
        next_step = f"Gün {focus.day} · Hafta {focus.week} · {focus.week_title}"

    lines = [
        "# French Tutor — ilerleme durumu",
        "",
        f"Son kayıt: {now:%Y-%m-%d %H:%M} — {message}",
        "",
        f"- Etkin seviye: {current['code']} ({current['title']})",
        f"- Sıradaki: {next_step}",
        f"- Seviye ilerlemesi: {progress['completed_days']}/{progress['total_days']} gün "
        f"(%{progress['percent']:g})",
        "",
        "| Seviye | Durum | Tamamlanan gün | Seviye sınavı |",
        "|---|---|---|---|",
    ]
    for card in overview["levels"]:
        exam = card["exam"]
        if exam["passed_at"]:
            exam_text = f"geçti ({exam['best_score'] or 0:g} puan)"
        elif exam["attempts"]:
            exam_text = f"{exam['attempts']} deneme, en iyi {exam['best_score'] or 0:g}"
        else:
            exam_text = "—"
        days = card["progress"]
        lines.append(
            f"| {card['code']} | {_STATUS_TR.get(card['status'], card['status'])} | "
            f"{days['completed_days']}/{days['total_days']} | {exam_text} |"
        )
    lines += ["", "Yeni bir PC'de: `python tools/progress_sync.py restore`", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Git
# ---------------------------------------------------------------------------

GIT_TIMEOUT = 90  # seconds per git command
_REJECTED = ("non-fast-forward", "fetch first", "[rejected]")


@functools.lru_cache(maxsize=1)
def _ssh_command() -> str:
    """The user's own ssh (``core.sshCommand``), told never to prompt."""
    try:
        configured = subprocess.run(
            ["git", "config", "--get", "core.sshCommand"],
            capture_output=True, text=True, timeout=15, stdin=subprocess.DEVNULL,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        configured = ""
    return f"{configured or 'ssh'} -o BatchMode=yes -o ConnectTimeout=15"


def run_git(*args: str, repo: Optional[Path] = None,
            timeout: int = GIT_TIMEOUT) -> subprocess.CompletedProcess:
    """Run git in the progress repo; a password prompt fails fast instead of hanging."""
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.setdefault("GIT_SSH_COMMAND", _ssh_command())
    return subprocess.run(
        ["git", "-C", str(repo or REPO_DIR), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=timeout, env=env, stdin=subprocess.DEVNULL,
    )


def _git_ok(*args: str) -> str:
    result = run_git(*args)
    if result.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {result.stderr.strip()[-300:]}")
    return result.stdout


def unpushed_count() -> int:
    result = run_git("rev-list", "--count", "@{u}..HEAD")
    if result.returncode != 0:  # nothing pushed yet: every local commit is waiting
        result = run_git("rev-list", "--count", "HEAD")
    try:
        return int(result.stdout.strip() or 0)
    except ValueError:
        return 0


def last_commit() -> Tuple[Optional[str], Optional[str]]:
    """``(subject, ISO time)`` of the newest local save, or ``(None, None)``."""
    result = run_git("log", "-1", "--format=%s%x1f%cI")
    if result.returncode != 0 or not result.stdout.strip():
        return None, None
    subject, _, when = result.stdout.strip().partition("\x1f")
    return subject, when or None


def push() -> None:
    """Push without force; a rejection means another PC saved newer progress."""
    if last_commit()[0] is None:
        _state.update(state="ok", error=None, unpushed=0)
        return
    try:
        result = run_git("push", "-q", "-u", "origin", "HEAD")
    except subprocess.TimeoutExpired:
        _state.update(state="pending", error="push timed out")
    else:
        if result.returncode == 0:
            _state.update(state="ok", error=None)
        elif any(marker in result.stderr for marker in _REJECTED):
            _state.update(state="diverged", error="The cloud has newer progress from another PC.")
            logger.error("Progress push rejected: run tools/progress_sync.py restore on this PC")
        else:
            _state.update(state="pending", error=result.stderr.strip()[-300:])
            logger.warning("Progress push failed, will retry: %s", _state["error"])
    _state["unpushed"] = unpushed_count()


def checkpoint_now(messages: Sequence[str]) -> Dict[str, Any]:
    """Dump, commit (only when the data changed) and push. Never raises."""
    try:
        if messages:
            _commit(list(messages))
        push()
    except Exception as exc:  # noqa: BLE001 - a lesson must never fail because of the backup
        logger.exception("Progress checkpoint failed")
        _state.update(state="error", error=str(exc))
    return status()


def _commit(messages: List[str]) -> None:
    now = datetime.now()
    dump_database(REPO_DIR / DUMP_NAME)
    if not _git_ok("status", "--porcelain", "--", DUMP_NAME).strip():
        logger.info("Progress unchanged, no commit for: %s", messages[-1])
        return
    try:
        summary = render_status(messages[-1], now)
    except Exception as exc:  # noqa: BLE001 - the dump matters more than the summary
        logger.exception("DURUM.md could not be built; saving a minimal one")
        summary = (f"# French Tutor — ilerleme durumu\n\nSon kayıt: {now:%Y-%m-%d %H:%M} — "
                   f"{messages[-1]}\n\n(Durum özeti üretilemedi: {exc})\n")
    (REPO_DIR / STATUS_NAME).write_text(summary, encoding="utf-8", newline="\n")
    _git_ok("add", "--", DUMP_NAME, STATUS_NAME)
    text = messages[-1]
    if len(messages) > 1:
        text += "\n\n" + "\n".join(f"- {message}" for message in messages)
    _git_ok("commit", "-q", "-m", text)
    _state.update(last_message=messages[-1], last_at=now.isoformat(timespec="minutes"))
    logger.info("Progress committed: %s", messages[-1])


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
    if not wait_idle(30):
        raise RuntimeError("progress sync worker still busy; its patches must not be undone yet")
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
    # A save whose commit failed is retried with the next job of any kind: its day
    # is already marked synced, so waiting for that day to be touched again could
    # wait forever once the learner has moved on.
    # The pending messages live in the progress repo's .git, so they also survive a
    # server restart (the "start" job then commits them).
    messages: List[str] = _load_retry()
    starting = False
    for job in jobs:
        try:
            if job[0] == "start":
                starting = True
                _recover()
            elif job[0] == "day":
                message = _day_message(job[1])
                if message:
                    messages.append(message)
            elif job[0] == "note":
                messages.append(job[1])
                if job[2] is not None:  # an exam day: do not report it again as a lesson end
                    db_curriculum.mark_day(job[2], db_curriculum.MARK_SYNCED)
        except Exception:  # noqa: BLE001 - one bad job must not drop the others
            logger.exception("Progress sync job %s failed", job)
    if messages or starting:  # a half-done day costs no git call and no network
        result = checkpoint_now(messages)
        # "error" means the commit itself failed (a failed push leaves the commit
        # in place and is retried by push); keep the messages for the next job.
        _save_retry(messages if result.get("state") == "error" else [])


def _retry_file() -> Path:
    return REPO_DIR / ".git" / "progress-sync-retry.txt"


def _load_retry() -> List[str]:
    try:
        return [line for line in _retry_file().read_text(encoding="utf-8").splitlines() if line]
    except OSError:
        return []


def _save_retry(messages: List[str]) -> None:
    try:
        if messages:
            _retry_file().write_text("\n".join(messages) + "\n", encoding="utf-8")
        else:
            _retry_file().unlink(missing_ok=True)
    except OSError:
        logger.exception("Could not record the progress messages to retry")


def _recover() -> None:
    lock = REPO_DIR / ".git" / "index.lock"
    if lock.exists():  # an earlier server was killed mid-commit; only this app writes here
        lock.unlink(missing_ok=True)
        logger.warning("Removed a stale lock in the progress repo")
    subject, when = last_commit()
    _state.update(last_message=subject, last_at=when)


def _day_message(day: int) -> Optional[str]:
    """``Gün N tamamlandı · LEVEL · Hafta W`` the first time ``day`` is complete, else None."""
    from services import levels

    snap = levels.Snapshot.load()
    if db_curriculum.MARK_SYNCED in snap.marks.get(day, set()):
        return None
    if not levels.day_state(day, snap).get("completed"):
        return None
    db_curriculum.mark_day(day, db_curriculum.MARK_SYNCED)  # lands in the same dump
    level = levels.level_of_day(day)
    week = (day - 1) // levels.DAYS_PER_WEEK + 1
    return f"Gün {day} tamamlandı · {level.code if level else '?'} · Hafta {week}"

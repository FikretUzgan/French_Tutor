# Progress Sync Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use executing-plans to implement this plan task-by-task.

**Goal:** At the end of a lesson day, a block exam or a counted level exam, commit the learner's whole progress database as text to a private git repo and push it, so the course can continue on another PC.

**Architecture:** A new `services/progress_sync.py` owns one background worker thread and a job queue. Routers only enqueue jobs (`day_touched`, `block_exam_done`, `level_exam_done`). The worker decides whether a day has just become complete, using a new `day_marks` kind `synced`, so the same day is saved only once. Then it dumps the SQLite DB with `iterdump()` into `data/progress/progress.sql`, writes `DURUM.md`, commits and pushes without `--force`. `data/progress/` is a separate clone of `FikretUzgan/French_Tutor_Progress` (private) and is gitignored. Without that clone every call is a no-op. A CLI `tools/progress_sync.py` handles `setup`, `restore` and `status`.

**Tech Stack:** Python 3.12, FastAPI, SQLite (`sqlite3` backup API and `iterdump`), git CLI via `subprocess`, pytest, vanilla JS.

**Design:** `docs/plans/2026-12-19-progress-sync-design.md` (approved 2026-12-19).

---

## Ground rules for every task

- Work on branch `feature/progress-sync` (already created).
- The working tree has **unrelated uncommitted curriculum edits** (`curriculum/weeks/*.md`, `curriculum/exams/data/A1.1/translations.yaml`, `Master_To-do_List.md`). Never stage them. Always commit with explicit paths: `git add <files> && git commit -m "..." -- <files>`.
- Run Python with the venv: `.venv/Scripts/python.exe` (the system Python has no fastapi).
- Never touch the real `french_tutor.db`. Tests get a temp DB from the autouse fixture in `tests/conftest.py`.
- End each commit message with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Environment facts, verified 2026-12-19:
  - Git's `core.sshCommand` is `C:/Windows/System32/OpenSSH/ssh.exe`. It authenticates as FikretUzgan with `BatchMode=yes`, i.e. without prompting.
  - `gh` is logged in to a different GitHub account than the repo owner. So the progress repo is created by the user on github.com, not with `gh`.

---

### Task 1: Fix the backup tool (restore depends on it)

`tools/backup_db.py:48` passes `str(args.db)` into `backup()`, which calls `.exists()` and `.stem`, so the tool always crashes with `AttributeError`.

**Files:**
- Modify: `tools/backup_db.py:48`
- Create: `tests/test_backup_db.py`

**Step 1: Write the failing test**

```python
"""tools/backup_db.py: an online SQLite copy into data/backups."""

from __future__ import annotations

import importlib.util
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_tool():
    spec = importlib.util.spec_from_file_location("backup_db_tool", ROOT / "tools" / "backup_db.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_main_backs_up_the_given_database(tmp_path):
    source = tmp_path / "source.db"
    with closing(sqlite3.connect(source)) as conn:
        conn.execute("CREATE TABLE t (x INTEGER)")
        conn.execute("INSERT INTO t VALUES (1)")
        conn.commit()
    out = tmp_path / "backups"

    assert load_tool().main(["--db", str(source), "--out", str(out), "--keep", "3"]) == 0

    [copy] = list(out.glob("source_*.db"))
    with closing(sqlite3.connect(copy)) as conn:
        assert conn.execute("SELECT x FROM t").fetchall() == [(1,)]
```

**Step 2: Run it to verify it fails**

Run: `.venv/Scripts/python.exe -m pytest tests/test_backup_db.py -v`
Expected: FAIL with `AttributeError: 'str' object has no attribute 'exists'`

**Step 3: Fix line 48**

```python
    target = backup(Path(args.db), Path(args.out))
```

**Step 4: Run it to verify it passes**

Run: `.venv/Scripts/python.exe -m pytest tests/test_backup_db.py -v`
Expected: 1 passed

**Step 5: Commit**

```bash
git add tools/backup_db.py tests/test_backup_db.py
git commit -m "fix(tools): backup_db passes a Path to backup()" -- tools/backup_db.py tests/test_backup_db.py
```

---

### Task 2: Module skeleton, `synced` mark and test isolation

The test isolation must exist **before** any code can commit. Once the user runs `setup`, `data/progress/.git` exists, and a test that completes a day would otherwise push test data into the real progress repo.

**Files:**
- Create: `services/progress_sync.py`
- Modify: `db_curriculum.py:77-78` (add the constant)
- Modify: `tests/conftest.py` (add an autouse fixture)
- Create: `tests/test_progress_sync.py`

**Step 1: Write the failing test** (`tests/test_progress_sync.py`)

```python
"""Progress sync: dump, commit and push the learner's progress (design 2026-12-19)."""

from __future__ import annotations

from services import progress_sync


def test_status_is_disabled_without_a_clone():
    status = progress_sync.status()
    assert status["enabled"] is False and status["state"] == "disabled"


def test_calls_do_nothing_without_a_clone():
    progress_sync.day_touched(1)
    progress_sync.block_exam_done(20, 40.0, 100.0)
    progress_sync.level_exam_done("A1.1", True, 78.0, 100.0)
    assert progress_sync.wait_idle(1)
    assert progress_sync._jobs.unfinished_tasks == 0
```

**Step 2: Run it to verify it fails**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v`
Expected: FAIL with `ImportError: cannot import name 'progress_sync'`

**Step 3: Add the mark constant** in `db_curriculum.py` below `MARK_SPEAKING_SKIPPED`:

```python
#: the day's completion is already in the progress repo (services.progress_sync)
MARK_SYNCED = "synced"
```

`services/levels.py:292-298` reads only `speaking_done` and `speaking_skipped`, so a new kind changes no completion rule.

**Step 4: Create `services/progress_sync.py`** with the full worker API. Later tasks fill in the git and dump parts.

```python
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
import queue
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from core.config import settings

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
```

**Step 5: Add the isolation fixture** to `tests/conftest.py`, after `_isolated_database`:

```python
@pytest.fixture(autouse=True)
def _no_progress_sync(monkeypatch, tmp_path):
    """Never commit test data into the learner's real progress repo (data/progress)."""
    from services import progress_sync

    monkeypatch.setattr(progress_sync, "REPO_DIR", tmp_path / "no-progress-repo")
    yield
    progress_sync.reset()
```

**Step 6: Run the tests**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v`
Expected: 2 passed

**Step 7: Commit**

```bash
git add services/progress_sync.py db_curriculum.py tests/conftest.py tests/test_progress_sync.py
git commit -m "feat(sync): progress sync skeleton, synced day mark, test isolation" -- services/progress_sync.py db_curriculum.py tests/conftest.py tests/test_progress_sync.py
```

---

### Task 3: Dump and restore the database as text

**Files:**
- Modify: `services/progress_sync.py`
- Modify: `tests/test_progress_sync.py`

**Step 1: Write the failing tests** (append to `tests/test_progress_sync.py`; merge the new imports at the top of the file)

```python
import sqlite3
from contextlib import closing

import pytest

from core.database import get_db_connection


def make_rows():
    with get_db_connection() as conn:
        conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT)")
        conn.execute("INSERT INTO notes (body) VALUES (?)", ("C'est l'été\nencore « oui »",))
        conn.commit()


def test_dump_and_restore_rebuild_the_same_database(tmp_path):
    make_rows()
    dump = tmp_path / "progress.sql"
    progress_sync.dump_database(dump)
    restored = tmp_path / "restored.db"

    progress_sync.restore_database(dump, restored)

    with closing(sqlite3.connect(restored)) as conn:
        assert conn.execute("SELECT id, body FROM notes").fetchall() == [
            (1, "C'est l'été\nencore « oui »")
        ]
        conn.execute("INSERT INTO notes (body) VALUES ('next')")
        assert conn.execute("SELECT MAX(id) FROM notes").fetchone()[0] == 2


def test_a_broken_dump_leaves_the_old_database_alone(tmp_path):
    target = tmp_path / "keep.db"
    with closing(sqlite3.connect(target)) as conn:
        conn.execute("CREATE TABLE kept (x)")
        conn.commit()
    bad = tmp_path / "bad.sql"
    bad.write_text("CREATE TABLE oops (;\n", encoding="utf-8")

    with pytest.raises(sqlite3.Error):
        progress_sync.restore_database(bad, target)

    with closing(sqlite3.connect(target)) as conn:
        assert conn.execute("SELECT name FROM sqlite_master").fetchall() == [("kept",)]
```

**Step 2: Run them to verify they fail**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v -k "dump or broken"`
Expected: FAIL with `AttributeError: module 'services.progress_sync' has no attribute 'dump_database'`

**Step 3: Implement** (add `import os` and `import sqlite3` to the imports, plus `from core.database import get_db_path`):

```python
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
```

**Step 4: Run the tests**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v`
Expected: 4 passed. If the AUTOINCREMENT assertion fails, inspect the `sqlite_sequence` lines of the dump. Python 3.12's `iterdump` emits `DELETE FROM "sqlite_sequence"` plus the INSERTs.

**Step 5: Commit**

```bash
git add services/progress_sync.py tests/test_progress_sync.py
git commit -m "feat(sync): dump and restore the database as SQL text" -- services/progress_sync.py tests/test_progress_sync.py
```

---

### Task 4: `DURUM.md`: where the learner is, readable on GitHub

**Files:**
- Modify: `services/progress_sync.py`
- Modify: `tests/test_progress_sync.py`

**Step 1: Write the failing test** (uses the real level map and curriculum; a fresh temp DB is an A1.1 learner on day 1)

```python
from datetime import datetime


def test_status_file_shows_the_next_lesson_of_a_new_learner():
    text = progress_sync.render_status("İlk kayıt", datetime(2026, 12, 19, 21, 40))

    assert "Son kayıt: 2026-12-19 21:40 — İlk kayıt" in text
    assert "- Etkin seviye: A1.1 (" in text
    assert "- Sıradaki: Gün 1 · Hafta 1 · " in text
    assert "| A1.1 | açık | 0/50 | — |" in text
    assert "| B2.2 | kilitli | 0/130 | — |" in text
```

Note: A1.1 is `available` ("açık") before any attempt, and later levels are `locked` behind the A1.1 exam. If the first assertion about A1.1 fails, print `levels.overview()` and adjust the expected status word only.

**Step 2: Run it to verify it fails**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v -k status_file`
Expected: FAIL with `AttributeError: ... no attribute 'render_status'`

**Step 3: Implement** (add `from datetime import datetime` to the imports)

```python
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
```

**Step 4: Run the tests**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v`
Expected: 5 passed. The first run loads the 156 weeks, roughly 15 s.

**Step 5: Commit**

```bash
git add services/progress_sync.py tests/test_progress_sync.py
git commit -m "feat(sync): DURUM.md status file" -- services/progress_sync.py tests/test_progress_sync.py
```

---

### Task 5: Commit and push, never forced

**Files:**
- Modify: `services/progress_sync.py`
- Modify: `tests/test_progress_sync.py`

**Step 1: Write the failing tests.** They need a local bare repo as the "cloud" and a clone as `REPO_DIR`.

```python
import subprocess
from types import SimpleNamespace

import db_curriculum


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


def remote_subjects(remote) -> list:
    """Commit subjects on the cloud's main branch, newest first ([] when empty)."""
    result = subprocess.run(["git", "log", "--format=%s", "main"], cwd=remote,
                            capture_output=True, text=True)
    return result.stdout.splitlines() if result.returncode == 0 else []


@pytest.fixture()
def synced(tmp_path, monkeypatch):
    for key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(key, "Test Learner")
    for key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(key, "learner@example.invalid")
    remote = tmp_path / "remote.git"
    git("init", "-q", "--bare", str(remote), cwd=tmp_path)
    clone = tmp_path / "progress"
    git("clone", "-q", str(remote), str(clone), cwd=tmp_path)
    git("symbolic-ref", "HEAD", "refs/heads/main", cwd=clone)
    monkeypatch.setattr(progress_sync, "REPO_DIR", clone)
    monkeypatch.setattr(progress_sync, "render_status", lambda message, now: f"# test\n{message}\n")
    progress_sync.reset()
    db_curriculum.init_tables(force=True)
    yield SimpleNamespace(remote=remote, clone=clone)
    progress_sync.wait_idle(30)


def test_a_checkpoint_commits_and_pushes(synced):
    status = progress_sync.checkpoint_now(["Gün 1 tamamlandı"])

    assert status["state"] == "ok" and status["unpushed"] == 0
    assert status["last_message"] == "Gün 1 tamamlandı"
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı"]
    assert "CREATE TABLE" in (synced.clone / "progress.sql").read_text(encoding="utf-8")


def test_unchanged_progress_makes_no_commit(synced):
    progress_sync.checkpoint_now(["Gün 1 tamamlandı"])
    progress_sync.checkpoint_now(["Gün 1 tamamlandı"])
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı"]


def test_merged_events_become_one_commit(synced):
    progress_sync.checkpoint_now(["Gün 5 tamamlandı", "Blok sınavı · Gün 5 · 40/100"])
    body = git("log", "-1", "--format=%B", "main", cwd=synced.remote)
    assert body.startswith("Blok sınavı · Gün 5 · 40/100")
    assert "- Gün 5 tamamlandı" in body


def test_offline_save_stays_local_and_goes_up_later(synced, tmp_path):
    git("remote", "set-url", "origin", str(tmp_path / "missing.git"), cwd=synced.clone)
    status = progress_sync.checkpoint_now(["Gün 1 tamamlandı"])
    assert status["state"] == "pending" and status["unpushed"] == 1

    git("remote", "set-url", "origin", str(synced.remote), cwd=synced.clone)
    status = progress_sync.checkpoint_now([])
    assert status["state"] == "ok" and status["unpushed"] == 0
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı"]


def test_newer_cloud_progress_is_never_overwritten(synced, tmp_path):
    other = tmp_path / "other-pc"
    git("clone", "-q", str(synced.remote), str(other), cwd=tmp_path)
    git("symbolic-ref", "HEAD", "refs/heads/main", cwd=other)
    (other / "progress.sql").write_text("-- from the other PC\n", encoding="utf-8")
    git("add", "progress.sql", cwd=other)
    git("commit", "-q", "-m", "other PC", cwd=other)
    git("push", "-q", "origin", "HEAD", cwd=other)

    status = progress_sync.checkpoint_now(["Gün 1 tamamlandı"])

    assert status["state"] == "diverged"
    assert remote_subjects(synced.remote) == ["other PC"]
```

**Step 2: Run them to verify they fail**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v -k "checkpoint or unchanged or merged or offline or newer"`
Expected: FAIL with `AttributeError: ... no attribute 'checkpoint_now'`

**Step 3: Implement** (add `import functools`, `import os`, `import subprocess` and `Sequence` to the typing import)

```python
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
    (REPO_DIR / STATUS_NAME).write_text(render_status(messages[-1], now),
                                        encoding="utf-8", newline="\n")
    _git_ok("add", "--", DUMP_NAME, STATUS_NAME)
    text = messages[-1]
    if len(messages) > 1:
        text += "\n\n" + "\n".join(f"- {message}" for message in messages)
    _git_ok("commit", "-q", "-m", text)
    _state.update(last_message=messages[-1], last_at=now.isoformat(timespec="minutes"))
    logger.info("Progress committed: %s", messages[-1])
```

**Step 4: Run the tests**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v`
Expected: 10 passed

**Step 5: Commit**

```bash
git add services/progress_sync.py tests/test_progress_sync.py
git commit -m "feat(sync): commit and push progress without force" -- services/progress_sync.py tests/test_progress_sync.py
```

---

### Task 6: The worker decides what is a lesson end

**Files:**
- Modify: `services/progress_sync.py` (replace the `_handle` stub)
- Modify: `tests/test_progress_sync.py`

**Step 1: Write the failing tests**

```python
import db_levels
from services import answer_check, curriculum_service


def complete_day_one():
    """Everything K13 asks of day 1: every graded item tried and right, speaking skipped."""
    _doc, day_doc = curriculum_service.find_day(1)
    for item in curriculum_service.collect_items(day_doc):
        if item["section"] in ("PRACTICE", "QUIZ") and item.get("type") in answer_check.AUTO_GRADED:
            db_curriculum.record_attempt(week=1, day=1, item_id=str(item["id"]), correct=True)
    db_curriculum.mark_day(1, db_curriculum.MARK_SPEAKING_SKIPPED)


def test_a_day_is_saved_once_when_it_becomes_complete(synced):
    progress_sync.day_touched(1)                       # half done: nothing to save
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == []

    complete_day_one()
    progress_sync.day_touched(1)
    progress_sync.day_touched(1)
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı · A1.1 · Hafta 1"]

    db_curriculum.record_attempt(week=1, day=1, item_id="repeat", correct=True)
    progress_sync.day_touched(1)                       # repeating a finished day
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı · A1.1 · Hafta 1"]


def test_a_block_exam_is_saved_with_its_score(synced):
    progress_sync.block_exam_done(20, 40.0, 100.0)
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == ["Blok sınavı · Gün 20 · 40/100"]
    assert db_curriculum.MARK_SYNCED in db_curriculum.day_marks().get(20, set())


def test_a_counted_level_exam_is_saved(synced):
    db_levels.record_exam("A1.1", 78.0, True)
    progress_sync.level_exam_done("A1.1", True, 78.0, 100.0)
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == ["A1.1 seviye sınavı · geçti · 78/100"]


def test_startup_reads_the_last_save_and_pushes(synced):
    progress_sync.checkpoint_now(["Gün 1 tamamlandı"])
    progress_sync.reset()

    progress_sync.start()
    assert progress_sync.wait_idle(60)

    status = progress_sync.status()
    assert status["last_message"] == "Gün 1 tamamlandı" and status["state"] == "ok"
```

**Step 2: Run them to verify they fail**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v -k "saved or startup"`
Expected: FAIL. The worker logs `NotImplementedError` and the remote stays empty.

**Step 3: Replace the `_handle` stub**

```python
def _handle(jobs: List[Tuple[Any, ...]]) -> None:
    messages: List[str] = []
    starting = False
    for job in jobs:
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
    if messages or starting:  # a half-done day costs no git call and no network
        checkpoint_now(messages)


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
```

Add `import db_curriculum` to the module imports. The `synced` mark lives in the DB, so it travels with the dump and survives restarts. It also works when `setup` ran while the server was already up.

**Step 4: Run the tests**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync.py -v`
Expected: 14 passed

**Step 5: Commit**

```bash
git add services/progress_sync.py tests/test_progress_sync.py
git commit -m "feat(sync): worker saves lesson ends and exams once" -- services/progress_sync.py tests/test_progress_sync.py
```

---

### Task 7: Hook the routers

**Files:**
- Modify: `routers/curriculum.py`: services import (line 27-35), `check_curriculum_answer` (after the `record_attempt` try/except, around line 225), `skip_day_speaking` (after `mark_day`, line 134), `submit_exam` (after the `save_exam_result` try/except, around line 304)
- Modify: `routers/speaking.py`: import (line 18), `_note_speaking` (lines 95-106)
- Modify: `routers/levels.py`: import (line 39), `submit_level_exam` (after `_save_submission`)
- Create: `tests/test_progress_sync_hooks.py`
- Modify: `tests/test_levels.py` (two tests at the end)

**Step 1: Write the failing tests** (`tests/test_progress_sync_hooks.py`)

```python
"""The routers ask for a checkpoint at lesson ends and exam ends, nowhere else."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import curriculum as curriculum_router_module
from routers import speaking as speaking_router_module
from routers import system as system_router_module
from services import curriculum_service, progress_sync


@pytest.fixture()
def calls(monkeypatch):
    seen = {"day": [], "block": []}
    monkeypatch.setattr(progress_sync, "day_touched", lambda day: seen["day"].append(day))
    monkeypatch.setattr(progress_sync, "block_exam_done",
                        lambda day, earned, total: seen["block"].append((day, earned, total)))
    return seen


@pytest.fixture()
def client():
    app = FastAPI()
    for module in (curriculum_router_module, speaking_router_module, system_router_module):
        app.include_router(module.router)
    return TestClient(app)


def scalar_item(day: int):
    _doc, day_doc = curriculum_service.find_day(day)
    return next(item for item in curriculum_service.collect_items(day_doc)
                if item["section"] in ("PRACTICE", "QUIZ")
                and item.get("type") in ("mcq", "fill_blank", "translate"))


def answer_key(item):
    value = item.get("answer")
    return value[0] if isinstance(value, list) else value


def test_a_recorded_answer_touches_its_day(client, calls):
    item = scalar_item(1)
    response = client.post("/api/curriculum/check",
                           json={"item_id": item["id"], "answer": answer_key(item)})
    assert response.status_code == 200
    assert calls["day"] == [1]


def test_an_unrecorded_check_touches_nothing(client, calls):
    item = scalar_item(1)
    client.post("/api/curriculum/check",
                json={"item_id": item["id"], "answer": answer_key(item), "record": False})
    assert calls["day"] == []


def test_skipping_speaking_touches_the_day(client, calls):
    assert client.post("/api/curriculum/day/1/speaking-skip").status_code == 200
    assert calls["day"] == [1]


def test_only_a_scored_recording_touches_the_day(calls):
    speaking_router_module._note_speaking(1, True)
    speaking_router_module._note_speaking(2, False)
    assert calls["day"] == [1]


def test_a_block_exam_submission_is_saved(client, calls):
    day = next(d for d in range(1, 100)
               if "EXAM" in (curriculum_service.find_day(d)[1].get("sections") or {}))
    response = client.post("/api/curriculum/exam/submit", json={"day": day, "answers": {}})
    assert response.status_code == 200
    body = response.json()
    assert calls["block"] == [(day, body["earned_points"], body["total_points"])]


def test_health_reports_the_sync_state(client):
    assert client.get("/api/health").json()["progress_sync"]["state"] == "disabled"
```

Append to `tests/test_levels.py` (add `from services import progress_sync` to its imports):

```python
def test_a_counted_level_exam_requests_one_checkpoint(client, monkeypatch):
    calls = []
    monkeypatch.setattr(progress_sync, "level_exam_done", lambda *args: calls.append(args))
    complete_level()
    write_test_exam()

    client.post("/api/levels/T.1/exam/submit",
                json={"attempt": 1, "answers": correct_answers(generated_paper())})

    assert len(calls) == 1 and calls[0][:2] == ("T.1", True)


def test_a_pending_level_exam_requests_no_checkpoint(client, monkeypatch):
    calls = []
    monkeypatch.setattr(progress_sync, "level_exam_done", lambda *args: calls.append(args))
    complete_level()
    write_test_exam([
        {"code": "CO", "points": 10,
         "pools": [{"family": "listening", "type": "listen_mcq", "count": 2, "points": 5}]},
        {"code": "PO", "points": 10,
         "items": [{"type": "write_free", "skill": "speaking", "points": 10,
                    "prompt": "Parlez de vos projets.", "rubric": ["task"],
                    "model_answer": "Je partirai en France."}]},
    ])

    body = client.post("/api/levels/T.1/exam/submit",
                       json={"attempt": 1, "answers": correct_answers(generated_paper())}).json()

    assert body["completed"] is False and calls == []
```

**Step 2: Run them to verify they fail**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync_hooks.py tests/test_levels.py -v -k "touch or saved or health or checkpoint"`
Expected: FAIL. The `calls` lists stay empty and `KeyError: 'progress_sync'` comes from health. The health test passes only after Task 8, so ignore it here.

**Step 3: Implement the hooks**

`routers/curriculum.py`: add `progress_sync,` to the `from services import (...)` block (alphabetical, after `levels,`). In `check_curriculum_answer`, directly after the `record_attempt` try/except:

```python
        if attempt_id is not None:
            progress_sync.day_touched(int(item["day"]))
```

In `skip_day_speaking`, after `db_curriculum.mark_day(...)`:

```python
    progress_sync.day_touched(day)
```

In `submit_exam`, after the `save_exam_result` try/except, still inside `if request.record:`:

```python
        if result.get("result_id") is not None:
            progress_sync.block_exam_done(request.day, graded["earned_points"],
                                          graded["total_points"])
```

`routers/speaking.py`: change line 18 to `from services import grading, llm, progress_sync, speaking_topics`, and make `_note_speaking` end like this:

```python
    try:
        db_curriculum.mark_day(day, db_curriculum.MARK_SPEAKING_DONE)
    except Exception as exc:  # noqa: BLE001 - bookkeeping must not fail the scoring
        logger.warning("Could not record speaking for day %s: %s", day, exc)
        return
    progress_sync.day_touched(day)
```

`routers/levels.py`: change line 39 to `from services import exam_grading, exam_items, levels, progress_sync, weakness`. In `submit_level_exam`, after the `try: _save_submission(...) except sqlite3.Error ...` block, inside `if request.record:`:

```python
        if result["completed"]:  # a pending paper is not an exam end yet
            progress_sync.level_exam_done(level.code, bool(result["passed"]),
                                          result["earned_points"], result["total_points"])
```

Always call through the module (`progress_sync.x(...)`), never `from services.progress_sync import x`. Otherwise the tests' monkeypatch cannot see the call.

**Step 4: Run the tests**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync_hooks.py tests/test_levels.py -v`
Expected: all pass except `test_health_reports_the_sync_state`, which waits for Task 8.

**Step 5: Commit**

```bash
git add routers/curriculum.py routers/speaking.py routers/levels.py tests/test_progress_sync_hooks.py tests/test_levels.py
git commit -m "feat(sync): routers request checkpoints at lesson and exam ends" -- routers/curriculum.py routers/speaking.py routers/levels.py tests/test_progress_sync_hooks.py tests/test_levels.py
```

---

### Task 8: Health, startup/shutdown and the status line

**Files:**
- Modify: `routers/system.py:62-74` (`health_check`)
- Modify: `main.py` (startup after the curriculum block; new shutdown handler)
- Modify: `static/app.js:77` (interval) and `static/app.js:89-115` (`checkHealth`)

**Step 1: Health**: in `health_check`, import and report:

```python
    from services import llm, progress_sync

    return {
        "status": "ok",
        "database": "connected",
        # the LLM key lives in data/api.txt; the value is never echoed here
        "llm_configured": llm.is_configured(),
        "llm_model": settings.LLM_MODEL if llm.is_configured() else None,
        "progress_sync": progress_sync.status(),
        "message": "API running"
    }
```

**Step 2: Run the hook test**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync_hooks.py -v`
Expected: 6 passed

**Step 3: Startup and shutdown** in `main.py`. Insert after the `# Curriculum (v3 week files)` try/except, because the worker needs the warm curriculum cache:

```python
    # Progress sync (private repo in data/progress): push what an offline session left
    try:
        from services import progress_sync

        progress_sync.start()
        if progress_sync.enabled():
            logger.info("Progress sync on: %s", progress_sync.REPO_DIR)
        else:
            logger.info("Progress sync off (run tools/progress_sync.py setup)")
    except Exception as e:  # noqa: BLE001 - startup must continue
        logger.error(f"Progress sync failed to start: {e}", exc_info=True)
```

Below `startup_event`:

```python
@app.on_event("shutdown")
async def shutdown_event():
    """Let a running checkpoint finish so Ctrl+C never leaves a half commit."""
    from services import progress_sync

    await asyncio.to_thread(progress_sync.wait_idle, 60)
```

**Step 4: Status line** in `static/app.js`. Add this function above `checkHealth`:

```js
// Cloud save of the progress (services/progress_sync.py); empty when not set up.
function progressSyncText(sync) {
    if (!sync || !sync.enabled) return '';
    if (sync.state === 'diverged') return ' · ⚠️ Newer progress in the cloud: run tools/progress_sync.py restore';
    if (sync.state === 'error') return ' · ⚠️ Cloud save failed';
    if (sync.unpushed > 0) return ` · ☁ ${sync.unpushed} save(s) waiting to upload`;
    if (sync.last_at) {
        const when = new Date(sync.last_at);
        const label = Number.isNaN(when.getTime())
            ? sync.last_at
            : when.toLocaleString([], { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
        return ` · ☁ Saved ${label}`;
    }
    return ' · ☁ Cloud save ready';
}
```

In `checkHealth`, build the text with it and put the last commit subject in the tooltip:

```js
            const statusText = (data.llm_configured
                ? '✅ Ready (LLM configured)'
                : '⚠️ Ready (No LLM key - AI features disabled)') + progressSyncText(data.progress_sync);
            statusEl.textContent = statusText;
            statusEl.title = (data.progress_sync && data.progress_sync.last_message) || '';
```

At line 77, keep the first call and refresh once a minute so a lesson-end save shows up:

```js
            try { checkHealth(); setInterval(checkHealth, 60000); } catch (e) { console.error('checkHealth error:', e); }
```

The UI text is English like the rest of the app. The commit messages and `DURUM.md` in the private repo are Turkish.

**Step 5: Check the UI flow test still passes**

Run (PowerShell):
```powershell
$env:NODE_PATH = (Resolve-Path .pytest_tmp/ui-check/node_modules).Path; node tests/ui_flow.cjs
```
Expected: `pass 1`, `fail 0`, and the process exits (the interval dies with `window.close()`). If it hangs, guard the interval with `if (!window.__uiTest)` instead. Do not change the test.

**Step 6: Commit**

```bash
git add routers/system.py main.py static/app.js
git commit -m "feat(sync): report cloud save in health and the status line" -- routers/system.py main.py static/app.js
```

---

### Task 9: CLI `tools/progress_sync.py` (setup, restore, status)

**Files:**
- Create: `tools/progress_sync.py`
- Create: `tests/test_progress_sync_cli.py`

**Step 1: Write the failing tests**

```python
"""tools/progress_sync.py: setup on this PC, restore on a new one."""

from __future__ import annotations

import importlib.util
import sqlite3
import subprocess
from argparse import Namespace
from contextlib import closing
from pathlib import Path

import pytest

import db_curriculum
from core.config import settings
from services import progress_sync

ROOT = Path(__file__).resolve().parent.parent


def load_cli():
    spec = importlib.util.spec_from_file_location("progress_sync_cli", ROOT / "tools" / "progress_sync.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


@pytest.fixture()
def cloud(tmp_path, monkeypatch):
    for key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(key, "Test Learner")
    for key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(key, "learner@example.invalid")
    remote = tmp_path / "remote.git"
    git("init", "-q", "--bare", str(remote), cwd=tmp_path)
    monkeypatch.setattr(progress_sync, "REPO_DIR", tmp_path / "progress")
    monkeypatch.setattr(progress_sync, "render_status", lambda message, now: f"# test\n{message}\n")
    db_curriculum.init_tables(force=True)
    return remote


@pytest.mark.parametrize("origin, expected", [
    ("git@github.com:Owner/French_Tutor.git", "git@github.com:Owner/French_Tutor_Progress.git"),
    ("https://github.com/Owner/French_Tutor.git\n", "https://github.com/Owner/French_Tutor_Progress.git"),
])
def test_the_progress_repo_sits_next_to_origin(origin, expected):
    assert load_cli().progress_remote(origin) == expected


def test_setup_clones_and_pushes_a_first_save(cloud):
    assert load_cli().cmd_setup(Namespace(remote=str(cloud), yes=False)) == 0
    assert git("log", "--format=%s", "main", cwd=cloud).splitlines() == ["İlk kayıt (kurulum)"]
    assert progress_sync.enabled()


def test_setup_refuses_a_cloud_that_already_has_progress(cloud, tmp_path, monkeypatch):
    cli = load_cli()
    cli.cmd_setup(Namespace(remote=str(cloud), yes=False))
    monkeypatch.setattr(progress_sync, "REPO_DIR", tmp_path / "second-pc")  # no local clone there

    assert cli.cmd_setup(Namespace(remote=str(cloud), yes=False)) == 1


def test_restore_rebuilds_the_database_on_a_new_pc(cloud, tmp_path, monkeypatch):
    cli = load_cli()
    db_curriculum.record_attempt(week=1, day=1, item_id="d001-q01", correct=True)
    cli.cmd_setup(Namespace(remote=str(cloud), yes=False))

    monkeypatch.setattr(progress_sync, "REPO_DIR", tmp_path / "new-pc-progress")
    monkeypatch.setattr(settings, "DB_NAME", str(tmp_path / "new-pc.db"))
    monkeypatch.setattr(cli, "server_running", lambda port=8000: False)

    assert cli.cmd_restore(Namespace(remote=str(cloud), yes=False)) == 0
    with closing(sqlite3.connect(tmp_path / "new-pc.db")) as conn:
        assert conn.execute("SELECT item_id FROM quiz_attempts").fetchall() == [("d001-q01",)]


def test_restore_asks_before_replacing_answers(cloud, monkeypatch):
    cli = load_cli()
    cli.cmd_setup(Namespace(remote=str(cloud), yes=False))
    db_curriculum.record_attempt(week=1, day=1, item_id="local-only", correct=True)
    monkeypatch.setattr(cli, "server_running", lambda port=8000: False)
    monkeypatch.setattr("builtins.input", lambda prompt: "n")

    assert cli.cmd_restore(Namespace(remote=str(cloud), yes=False)) == 1
    assert [row["item_id"] for row in db_curriculum.get_attempts()] == ["local-only"]


def test_restore_refuses_while_the_server_runs(cloud, monkeypatch):
    cli = load_cli()
    monkeypatch.setattr(cli, "server_running", lambda port=8000: True)
    assert cli.cmd_restore(Namespace(remote=str(cloud), yes=True)) == 1
```

`db_curriculum.get_attempts()` takes keyword-only filters, all optional, and returns dict rows with `item_id` (newest first).

**Step 2: Run them to verify they fail**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync_cli.py -v`
Expected: FAIL with `FileNotFoundError` for `tools/progress_sync.py`

**Step 3: Implement `tools/progress_sync.py`**

```python
"""Back up learning progress to a private git repo, or bring it to a new PC.

  python tools/progress_sync.py setup     # once, on the PC you study on
  python tools/progress_sync.py restore   # on a new PC, with the server stopped
  python tools/progress_sync.py status

``setup`` needs an EMPTY PRIVATE GitHub repo named French_Tutor_Progress under
the same account as this code repo's ``origin``: create it at
https://github.com/new (Private, no README). ``--remote`` takes another URL.
Design: docs/plans/2026-12-19-progress-sync-design.md
"""

from __future__ import annotations

import argparse
import socket
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for _path in (ROOT, ROOT / "tools"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from backup_db import backup  # noqa: E402
from core.database import get_db_path  # noqa: E402
from services import progress_sync  # noqa: E402

REPO_NAME = "French_Tutor_Progress"
BACKUP_DIR = ROOT / "data" / "backups"


def progress_remote(origin_url: str) -> str:
    """``git@github.com:Owner/French_Tutor.git`` -> ``git@github.com:Owner/French_Tutor_Progress.git``."""
    head, sep, _name = origin_url.strip().rpartition("/")
    if not sep or not head:
        raise SystemExit(f"Cannot derive the progress repo from {origin_url!r}; pass --remote.")
    return f"{head}/{REPO_NAME}.git"


def default_remote() -> str:
    result = progress_sync.run_git("remote", "get-url", "origin", repo=ROOT)
    if result.returncode != 0:
        raise SystemExit("This code repo has no origin remote; pass --remote.")
    return progress_remote(result.stdout)


def server_running(port: int = 8000) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    except OSError:
        return False


def _clone(remote: str) -> bool:
    result = progress_sync.run_git("clone", "-q", remote, str(progress_sync.REPO_DIR), repo=ROOT)
    if result.returncode != 0:
        print(result.stderr.strip())
        return False
    return True


def _answer_count(db_path: Path) -> int:
    try:
        with closing(sqlite3.connect(db_path)) as conn:
            return int(conn.execute("SELECT COUNT(*) FROM quiz_attempts").fetchone()[0])
    except sqlite3.Error:
        return 0


def cmd_setup(args: argparse.Namespace) -> int:
    if progress_sync.enabled():
        print(f"Already set up: {progress_sync.REPO_DIR}")
        return cmd_status(args)
    remote = args.remote or default_remote()
    probe = progress_sync.run_git("ls-remote", remote, repo=ROOT)
    if probe.returncode != 0:
        print(f"Cannot reach {remote}:\n{probe.stderr.strip()}\n")
        print(f"Create an empty PRIVATE repo named {REPO_NAME} at https://github.com/new "
              "(no README), then run this again.")
        return 1
    if probe.stdout.strip():
        print(f"{remote} already holds progress. On this PC run: python tools/progress_sync.py restore")
        return 1
    if not _clone(remote):
        return 1
    progress_sync.run_git("symbolic-ref", "HEAD", "refs/heads/main")
    print("Saving the first checkpoint (loading the curriculum takes a few seconds)…")
    result = progress_sync.checkpoint_now(["İlk kayıt (kurulum)"])
    print(f"Progress repo: {progress_sync.REPO_DIR} -> {remote}")
    print(f"State: {result['state']}  {result['error'] or ''}".rstrip())
    return 0 if result["state"] == "ok" else 1


def cmd_restore(args: argparse.Namespace) -> int:
    if server_running():
        print("Stop the server first (Ctrl+C in its window), then run restore again.")
        return 1
    if progress_sync.enabled():
        waiting = progress_sync.unpushed_count()
        for step in (("fetch", "-q", "origin"), ("reset", "-q", "--hard", "@{u}")):
            result = progress_sync.run_git(*step)
            if result.returncode != 0:
                print(f"git {step[0]} failed: {result.stderr.strip()}")
                return 1
        if waiting:
            print(f"Dropped {waiting} local save(s) that never reached the cloud; "
                  "the database backup below still holds them.")
    elif not _clone(args.remote or default_remote()):
        return 1

    dump = progress_sync.REPO_DIR / progress_sync.DUMP_NAME
    if not dump.exists():
        print("The cloud repo holds no progress yet; nothing to restore.")
        return 1
    db_path = get_db_path()
    if db_path.exists():
        answers = _answer_count(db_path)
        if answers and not args.yes:
            reply = input(f"This PC has {answers} saved answers. "
                          "Replace them with the cloud progress? [y/N] ")
            if reply.strip().lower() not in ("y", "yes", "e", "evet"):
                print("Nothing changed.")
                return 1
        print(f"Backed up this PC's database to {backup(db_path, BACKUP_DIR)}")
    progress_sync.restore_database(dump, db_path)
    status_file = progress_sync.REPO_DIR / progress_sync.STATUS_NAME
    print(status_file.read_text(encoding="utf-8") if status_file.exists() else "Restored.")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    if not progress_sync.enabled():
        print(f"Not set up (no clone at {progress_sync.REPO_DIR}). "
              "Run: python tools/progress_sync.py setup")
        return 1
    subject, when = progress_sync.last_commit()
    remote = progress_sync.run_git("remote", "get-url", "origin").stdout.strip()
    print(f"Repo:      {progress_sync.REPO_DIR} -> {remote}")
    print(f"Last save: {when or '—'}  {subject or ''}")
    print(f"Unpushed:  {progress_sync.unpushed_count()}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name, func in (("setup", cmd_setup), ("restore", cmd_restore), ("status", cmd_status)):
        command = commands.add_parser(name)
        command.add_argument("--remote", help="progress repo URL (default: next to origin)")
        command.add_argument("--yes", action="store_true", help="restore: replace without asking")
        command.set_defaults(func=func)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
```

**Step 4: Run the tests**

Run: `.venv/Scripts/python.exe -m pytest tests/test_progress_sync_cli.py -v`
Expected: 7 passed

**Step 5: Commit**

```bash
git add tools/progress_sync.py tests/test_progress_sync_cli.py
git commit -m "feat(sync): setup, restore and status commands" -- tools/progress_sync.py tests/test_progress_sync_cli.py
```

---

### Task 10: Ignore the clone, document the feature

**Files:**
- Modify: `.gitignore` (after `data/backups/`, line 58)
- Modify: `README.md` (new section after "Dersler ve seviye sınavları")

**Step 1:** Add `data/progress/` to `.gitignore` below `data/backups/`.

**Step 2:** Add to `README.md`:

```markdown
## İlerleme yedeği (bulut)

İlerleme `french_tutor.db` içinde durur ve bu repoya girmez. Uygulama bir ders günü tamamlandığında, blok sınavı gönderildiğinde ve seviye sınavı puanlandığında veritabanını metin olarak (`progress.sql`) ayrı bir **özel** repoya commit edip push eder. Her cevapta kayıt yapılmaz. Üstteki durum satırı son kaydı gösterir.

Kurulum (bir kez, ders çalıştığınız PC'de):

1. GitHub'da `French_Tutor_Progress` adlı boş bir **private** repo açın (README eklemeyin). Hesap, bu repo'nun `origin`'iyle aynı olmalı.
2. `python tools/progress_sync.py setup`

Yeni bir PC'ye geçiş:

1. Bu repoyu klonlayın ve yukarıdaki kurulumu yapın: `.venv`, `pip install -r requirements.txt`, `python tools/set_api_key.py`. Anahtar makineye bağlı şifrelendiği için yeniden girilir.
2. Sunucu kapalıyken `python tools/progress_sync.py restore` çalıştırın.
3. `python start_server.py`: uygulama kaldığınız günden açılır.

Aynı anda tek PC kullanın. Bulutta daha yeni ilerleme varsa uygulama onun üzerine yazmaz ve durum satırında uyarı gösterir; o PC'de `restore` çalıştırın. Durum için: `python tools/progress_sync.py status`.
```

**Step 3: Commit**

```bash
git add .gitignore README.md
git commit -m "docs: progress sync setup and moving to a new PC" -- .gitignore README.md
```

---

### Task 11: Full verification, real setup, merge

**Step 1: Full test suite**

Run: `.venv/Scripts/python.exe -m pytest tests -q -p no:cacheprovider`
Expected: 511 earlier tests plus the new ones pass, 4 skipped, 0 failed.

**Step 2: UI flow test**

Run (PowerShell): `$env:NODE_PATH = (Resolve-Path .pytest_tmp/ui-check/node_modules).Path; node tests/ui_flow.cjs`
Expected: `pass 1`

**Step 3: Confirm the real DB was not touched**

Run: `git status --short` (no `french_tutor.db` change can show since it is ignored). Then open the real DB read-only and count rows. `quiz_attempts`, `exam_results`, `day_marks` and `level_progress` must still be 0.

**Step 4: Real setup (needs the user)**

1. The user creates `French_Tutor_Progress` at https://github.com/new while logged in as **FikretUzgan**: Private, no README.
2. Run: `.venv/Scripts/python.exe tools/progress_sync.py setup`
   Expected: `State: ok`. On GitHub the repo shows `progress.sql`, `DURUM.md` and the commit `İlk kayıt (kurulum)`. `DURUM.md` says A1.1, "Sıradaki: Gün 1 · Hafta 1".
3. Run: `.venv/Scripts/python.exe tools/progress_sync.py status`. Expected: `Unpushed: 0`.
4. Start the server. The status line ends with `☁ Saved …`.

**Step 5: Merge**

Use the finishing-a-development-branch skill: merge `feature/progress-sync` into `master`. The unrelated curriculum edits stay uncommitted in the working tree; the user commits them separately.

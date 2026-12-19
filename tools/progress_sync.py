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
import os
import re
import shutil
import socket
import sqlite3
import stat
import sys
import urllib.error
import urllib.request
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


def _clone(remote: str, branch: str | None = None) -> bool:
    # restore names the branch: a remote whose HEAD points elsewhere would clone empty
    extra = ("-b", branch) if branch else ()
    result = progress_sync.run_git("clone", "-q", *extra, remote, str(progress_sync.REPO_DIR), repo=ROOT)
    if result.returncode != 0:
        print(result.stderr.strip())
        return False
    return True


_GITHUB_REMOTE = re.compile(
    r"^(?:git@github\.com:|ssh://git@github\.com/|https://github\.com/)"
    r"(?P<owner>[^/]+)/(?P<repo>[^/]+?)(?:\.git)?/?$"
)


def github_repo(remote: str) -> tuple[str, str] | None:
    """``(owner, repo)`` of a GitHub remote URL, ``None`` for anything else."""
    match = _GITHUB_REMOTE.match(remote.strip())
    return (match["owner"], match["repo"]) if match else None


def github_visibility(remote: str) -> str | None:
    """``public``, ``private`` or ``unknown (...)``; ``None`` when not on GitHub.

    An anonymous API call sees only public repos: 200 means anyone can read the
    progress, 404 (for a repo ``git ls-remote`` just reached) means private.
    """
    repo = github_repo(remote)
    if repo is None:
        return None
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo[0]}/{repo[1]}",
        headers={"User-Agent": "french-tutor-progress-sync", "Accept": "application/vnd.github+json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15):
            return "public"
    except urllib.error.HTTPError as exc:
        return "private" if exc.code == 404 else f"unknown (HTTP {exc.code})"
    except OSError as exc:
        return f"unknown ({exc})"


def _ensure_identity() -> None:
    """A fresh PC may have no git identity, and then every save would fail."""
    if progress_sync.run_git("config", "user.email").stdout.strip():
        return
    name = progress_sync.run_git("config", "user.name", repo=ROOT).stdout.strip() or "French Tutor"
    email = progress_sync.run_git("config", "user.email", repo=ROOT).stdout.strip() or "french-tutor@localhost"
    progress_sync.run_git("config", "user.name", name)
    progress_sync.run_git("config", "user.email", email)


def _remove_read_only(func, target, _exc):
    os.chmod(target, stat.S_IWRITE)  # git marks its object files read-only on Windows
    func(target)


def _undo(cloned: bool, old_head: str | None) -> None:
    """Put the clone back, so a declined or failed restore really changes nothing."""
    if cloned:
        shutil.rmtree(progress_sync.REPO_DIR, onexc=_remove_read_only)
    elif old_head:
        progress_sync.run_git("reset", "-q", "--hard", old_head)


def _answer_count(db_path: Path) -> int:
    try:
        with closing(sqlite3.connect(db_path)) as conn:
            return int(conn.execute("SELECT COUNT(*) FROM quiz_attempts").fetchone()[0])
    except sqlite3.Error:
        return 0


def cmd_setup(args: argparse.Namespace) -> int:
    if server_running():
        print("Stop the server first (Ctrl+C in its window), then run setup again.")
        return 1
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
    visibility = github_visibility(remote)
    if visibility == "public":
        print(f"{remote} is PUBLIC: anyone could read your answers. Make it private on GitHub "
              "(Settings → Danger Zone → Change visibility), then run setup again.")
        return 1
    if visibility not in (None, "private"):
        print(f"Could not confirm that {remote} is private: {visibility}. Try again when online.")
        return 1
    if not _clone(remote):
        return 1
    progress_sync.run_git("symbolic-ref", "HEAD", "refs/heads/main")
    _ensure_identity()
    print("Saving the first checkpoint (loading the curriculum takes a few seconds)…")
    result = progress_sync.checkpoint_now(["İlk kayıt (kurulum)"])
    print(f"Progress repo: {progress_sync.REPO_DIR} -> {remote}")
    print(f"State: {result['state']}  {result['error'] or ''}".rstrip())
    return 0 if result["state"] == "ok" else 1


def cmd_restore(args: argparse.Namespace) -> int:
    """Replace this PC's progress with the cloud's. Asks first; touches nothing on "no"."""
    if server_running():
        print("Stop the server first (Ctrl+C in its window), then run restore again.")
        return 1
    db_path = get_db_path()
    answers = _answer_count(db_path) if db_path.exists() else 0
    if answers and not args.yes:
        reply = input(f"This PC has {answers} saved answers. "
                      "Replace them with the cloud progress? [y/N] ")
        if reply.strip().lower() not in ("y", "yes", "e", "evet"):
            print("Nothing changed.")
            return 1

    cloned = not progress_sync.enabled()
    old_head = None
    if cloned:
        if not _clone(args.remote or default_remote(), "main"):
            return 1
        _ensure_identity()
    else:
        old_head = progress_sync.run_git("rev-parse", "HEAD").stdout.strip() or None
        waiting = progress_sync.unpushed_count()
        for step in (("fetch", "-q", "origin"), ("reset", "-q", "--hard", "@{u}")):
            result = progress_sync.run_git(*step)
            if result.returncode != 0:
                print(f"git {step[0]} failed: {result.stderr.strip()}")
                _undo(cloned, old_head)
                return 1
        if waiting:
            print(f"Dropped {waiting} local save(s) that never reached the cloud; "
                  "the database backup below keeps this PC's data.")

    dump = progress_sync.REPO_DIR / progress_sync.DUMP_NAME
    if not dump.exists():
        print("The cloud repo holds no progress yet; nothing to restore.")
        _undo(cloned, old_head)
        return 1
    try:
        if db_path.exists():
            saved = backup(db_path, BACKUP_DIR, label="before_restore")
            print(f"Backed up this PC's database to {saved}")
        progress_sync.restore_database(dump, db_path)
    except Exception as exc:  # noqa: BLE001 - report, put the clone back, keep the DB
        _undo(cloned, old_head)
        print(f"Restore failed; this PC's database was not replaced: {exc}")
        return 1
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

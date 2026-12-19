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


def _clone(remote: str, branch: str | None = None) -> bool:
    # restore names the branch: a remote whose HEAD points elsewhere would clone empty
    extra = ("-b", branch) if branch else ()
    result = progress_sync.run_git("clone", "-q", *extra, remote, str(progress_sync.REPO_DIR), repo=ROOT)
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
    elif not _clone(args.remote or default_remote(), "main"):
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

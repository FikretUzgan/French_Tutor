"""Back up the SQLite database.

Usage: python tools/backup_db.py [--keep N]

Creates ``data/backups/french_tutor_YYYYmmdd_HHMMSS.db`` using SQLite's online
backup API (safe while the server is running) and prunes old copies.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "french_tutor.db"
BACKUP_DIR = ROOT / "data" / "backups"


def backup(db_path: Path, backup_dir: Path, label: str | None = None) -> Path:
    """Copy ``db_path``. A ``label`` (``..._before_restore.db``) keeps it out of prune()."""
    if not db_path.exists():
        raise SystemExit(f"database not found: {db_path}")
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = f"_{label}" if label else ""
    target = backup_dir / f"{db_path.stem}_{stamp}{suffix}.db"

    # closing(): a bare ``with connect()`` only commits; the files would stay open
    with closing(sqlite3.connect(str(db_path))) as source, closing(sqlite3.connect(str(target))) as dest:
        source.backup(dest)
    return target


AUTO_BACKUP_RE = re.compile(r"^.+_\d{8}_\d{6}\.db$")


def prune(backup_dir: Path, keep: int) -> list[Path]:
    files = sorted(
        (p for p in backup_dir.glob("*.db") if AUTO_BACKUP_RE.match(p.name)),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    removed = files[keep:]
    for path in removed:
        path.unlink(missing_ok=True)
    return removed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Back up the French Tutor database")
    parser.add_argument("--db", default=str(DB_PATH), help="database file to back up")
    parser.add_argument("--out", default=str(BACKUP_DIR), help="backup directory")
    parser.add_argument("--keep", type=int, default=10, help="how many backups to keep")
    args = parser.parse_args(argv)

    target = backup(Path(args.db), Path(args.out))
    size_kb = target.stat().st_size / 1024
    print(f"backup written: {target} ({size_kb:.0f} kB)")
    for removed in prune(Path(args.out), args.keep):
        print(f"pruned old backup: {removed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

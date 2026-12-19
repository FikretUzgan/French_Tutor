"""tools/backup_db.py: an online SQLite copy into data/backups."""

from __future__ import annotations

import importlib.util
import os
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


def test_prune_keeps_hand_made_backups(tmp_path):
    """prune() only deletes automatic <stem>_YYYYmmdd_HHMMSS.db backups."""
    files = {
        "french_tutor_20261217_100000.db": 1000,
        "french_tutor_20261218_100000.db": 2000,
        "french_tutor_20261219_183000.db": 3000,
        "before_A11_20261219.db": 4000,
    }
    for name, mtime in files.items():
        path = tmp_path / name
        path.write_bytes(b"")
        os.utime(path, (mtime, mtime))

    removed = load_tool().prune(tmp_path, keep=1)

    assert sorted(p.name for p in removed) == [
        "french_tutor_20261217_100000.db",
        "french_tutor_20261218_100000.db",
    ]
    assert sorted(p.name for p in tmp_path.glob("*.db")) == [
        "before_A11_20261219.db",
        "french_tutor_20261219_183000.db",
    ]

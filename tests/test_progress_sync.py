"""Progress sync: dump, commit and push the learner's progress (design 2026-12-19)."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime

import pytest

from core.database import get_db_connection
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


# -- database <-> text --------------------------------------------------------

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


# -- DURUM.md -----------------------------------------------------------------

def test_status_file_shows_the_next_lesson_of_a_new_learner():
    text = progress_sync.render_status("İlk kayıt", datetime(2026, 12, 19, 21, 40))

    assert "Son kayıt: 2026-12-19 21:40 — İlk kayıt" in text
    assert "- Etkin seviye: A1.1 (" in text
    assert "- Sıradaki: Gün 1 · Hafta 1 · " in text
    assert "| A1.1 | açık | 0/50 | — |" in text
    assert "| B2.2 | kilitli | 0/130 | — |" in text

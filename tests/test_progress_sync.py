"""Progress sync: dump, commit and push the learner's progress (design 2026-12-19)."""

from __future__ import annotations

import sqlite3
import subprocess
from contextlib import closing
from datetime import datetime
from types import SimpleNamespace

import pytest

import db_curriculum
import db_levels
from core.database import get_db_connection
from services import answer_check, curriculum_service, progress_sync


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


# -- commit and push ----------------------------------------------------------

def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


def remote_subjects(remote) -> list:
    """Commit subjects on the cloud's main branch, newest first ([] when empty)."""
    result = subprocess.run(["git", "log", "--format=%s", "main"], cwd=remote,
                            capture_output=True, text=True, encoding="utf-8")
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
    body = subprocess.run(["git", "log", "-1", "--format=%B", "main"], cwd=synced.remote,
                          capture_output=True, text=True, encoding="utf-8").stdout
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


# -- the worker: what counts as a lesson end -----------------------------------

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


def break_the_dump(monkeypatch):
    real = progress_sync.dump_database

    def broken(target, db_path=None):
        raise OSError("disk full")

    monkeypatch.setattr(progress_sync, "dump_database", broken)
    return lambda: monkeypatch.setattr(progress_sync, "dump_database", real)


def test_a_failed_save_is_retried_with_the_next_job(synced, monkeypatch):
    complete_day_one()
    repair = break_the_dump(monkeypatch)
    progress_sync.day_touched(1)
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == []
    assert progress_sync.status()["state"] == "error"

    repair()
    progress_sync.day_touched(2)                       # any later activity, even a half-done day
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı · A1.1 · Hafta 1"]


def test_a_failed_save_survives_a_server_restart(synced, monkeypatch):
    complete_day_one()
    repair = break_the_dump(monkeypatch)
    progress_sync.day_touched(1)
    assert progress_sync.wait_idle(60)
    repair()

    progress_sync.reset()                              # the server stops and starts again
    progress_sync.start()
    assert progress_sync.wait_idle(60)
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı · A1.1 · Hafta 1"]


def test_a_broken_status_file_does_not_block_the_backup(synced, monkeypatch):
    def broken(message, now):
        raise ValueError("curriculum file unreadable")

    monkeypatch.setattr(progress_sync, "render_status", broken)
    status = progress_sync.checkpoint_now(["Gün 1 tamamlandı"])

    assert status["state"] == "ok"
    assert remote_subjects(synced.remote) == ["Gün 1 tamamlandı"]
    text = (synced.clone / "DURUM.md").read_text(encoding="utf-8")
    assert "Gün 1 tamamlandı" in text and "curriculum file unreadable" in text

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

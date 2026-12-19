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
    module.server_running = lambda port=8000: False   # tests decide; a dev server may run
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


# -- review 2026-12-19 --------------------------------------------------------

def push_from_other_pc(cloud, tmp_path, text="-- from the other PC\n"):
    other = tmp_path / "other-pc"
    git("clone", "-q", "-b", "main", str(cloud), str(other), cwd=tmp_path)
    (other / "progress.sql").write_text(text, encoding="utf-8")
    git("commit", "-q", "-am", "other PC newer", cwd=other)
    git("push", "-q", "origin", "HEAD", cwd=other)


def cloud_subjects(cloud):
    return git("log", "--format=%s", "main", cwd=cloud).splitlines()


def test_declining_restore_changes_nothing_and_keeps_the_cloud_safe(cloud, tmp_path, monkeypatch):
    cli = load_cli()
    cli.cmd_setup(Namespace(remote=str(cloud), yes=False))
    push_from_other_pc(cloud, tmp_path)
    db_curriculum.record_attempt(week=1, day=1, item_id="old-pc", correct=True)
    assert progress_sync.checkpoint_now(["Gün 1 tamamlandı"])["state"] == "diverged"
    head = git("rev-parse", "HEAD", cwd=progress_sync.REPO_DIR).strip()
    monkeypatch.setattr("builtins.input", lambda prompt: "n")

    assert cli.cmd_restore(Namespace(remote=str(cloud), yes=False)) == 1

    assert git("rev-parse", "HEAD", cwd=progress_sync.REPO_DIR).strip() == head
    db_curriculum.record_attempt(week=1, day=2, item_id="next-lesson", correct=True)
    assert progress_sync.checkpoint_now(["Gün 2 tamamlandı"])["state"] == "diverged"
    assert cloud_subjects(cloud)[0] == "other PC newer"


def test_a_failed_restore_puts_the_clone_back(cloud, tmp_path, monkeypatch):
    cli = load_cli()
    cli.cmd_setup(Namespace(remote=str(cloud), yes=False))
    push_from_other_pc(cloud, tmp_path)
    head = git("rev-parse", "HEAD", cwd=progress_sync.REPO_DIR).strip()

    def broken(dump, db_path):
        raise sqlite3.OperationalError("disk full")

    monkeypatch.setattr(progress_sync, "restore_database", broken)
    assert cli.cmd_restore(Namespace(remote=str(cloud), yes=True)) == 1
    assert git("rev-parse", "HEAD", cwd=progress_sync.REPO_DIR).strip() == head


def test_the_pre_restore_backup_is_never_pruned(cloud, tmp_path, monkeypatch):
    cli = load_cli()
    cli.cmd_setup(Namespace(remote=str(cloud), yes=False))
    db_curriculum.record_attempt(week=1, day=1, item_id="local", correct=True)
    monkeypatch.setattr(cli, "BACKUP_DIR", tmp_path / "backups")

    assert cli.cmd_restore(Namespace(remote=str(cloud), yes=True)) == 0

    [saved] = list((tmp_path / "backups").glob("*.db"))
    assert "before_restore" in saved.name
    prune = importlib.import_module("backup_db").prune      # tools/ is on sys.path via the CLI
    assert prune(tmp_path / "backups", keep=0) == []


def test_setup_gives_the_clone_an_identity_on_a_fresh_pc(cloud, tmp_path, monkeypatch):
    for key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.delenv(key, raising=False)
    empty = tmp_path / "empty.gitconfig"
    empty.write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    cli = load_cli()
    monkeypatch.setattr(cli, "ROOT", tmp_path)          # no code-repo identity either

    assert cli.cmd_setup(Namespace(remote=str(cloud), yes=False)) == 0
    assert git("config", "user.email", cwd=progress_sync.REPO_DIR).strip()


def test_setup_refuses_a_public_github_repo(cloud, monkeypatch):
    cli = load_cli()
    monkeypatch.setattr(cli, "github_visibility", lambda remote: "public")

    assert cli.cmd_setup(Namespace(remote=str(cloud), yes=False)) == 1
    assert not progress_sync.enabled()


@pytest.mark.parametrize("remote, expected", [
    ("git@github.com:Owner/French_Tutor_Progress.git", ("Owner", "French_Tutor_Progress")),
    ("https://github.com/Owner/French_Tutor_Progress.git", ("Owner", "French_Tutor_Progress")),
    ("C:/somewhere/remote.git", None),
])
def test_github_remotes_are_recognised(remote, expected):
    assert load_cli().github_repo(remote) == expected


def test_setup_refuses_while_the_server_runs(cloud, monkeypatch):
    cli = load_cli()
    monkeypatch.setattr(cli, "server_running", lambda port=8000: True)
    assert cli.cmd_setup(Namespace(remote=str(cloud), yes=False)) == 1
    assert not progress_sync.enabled()

"""The LLM key must never leave the machine, in any form.

These tests guard the promise:
1. config reads the encrypted key file (data/api.key, DPAPI) so the app works
   without a secret in .env;
2. no key file and no settings object expose it (git / logs / repr).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from core.config import load_secret_file, settings
from core.secrets import load_encrypted

ROOT = Path(__file__).resolve().parent.parent


# -- reading the secret ------------------------------------------------------

def test_secret_file_is_read_and_stripped(tmp_path):
    key_file = tmp_path / "api.txt"
    key_file.write_text("  sk_test_12345  \n", encoding="utf-8")
    assert load_secret_file(key_file) == "sk_test_12345"


def test_missing_secret_file_is_not_an_error(tmp_path):
    assert load_secret_file(tmp_path / "nope.txt") == ""
    assert load_secret_file("") == ""


def test_settings_uses_the_encrypted_key_file_when_env_is_empty():
    # .env has no LLM_API_KEY; the key comes from data/api.key (DPAPI).
    if not settings.LLM_KEY_FILE.is_file():
        pytest.skip("no local data/api.key in this checkout")
    assert settings.LLM_API_KEY
    assert settings.LLM_API_KEY == load_encrypted(settings.LLM_KEY_FILE)
    assert settings.LLM_API_KEY_SOURCE == "dpapi"
    assert settings.has_llm_key is True


# -- not leaking -------------------------------------------------------------

def test_settings_repr_never_contains_the_key(monkeypatch):
    monkeypatch.setattr(settings, "LLM_API_KEY", "sk_super_secret_value", raising=False)
    text = repr(settings)
    assert "sk_super_secret_value" not in text
    assert "set" in text


def test_env_example_does_not_contain_a_key():
    example = (ROOT / ".env.example").read_text(encoding="utf-8")
    line = [row for row in example.splitlines() if row.startswith("LLM_API_KEY=")]
    assert line == ["LLM_API_KEY="]
    assert "sk_" not in example


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_key_files_are_gitignored_and_untracked():
    if _git("rev-parse", "--is-inside-work-tree").returncode != 0:
        pytest.skip("not a git checkout")

    for name in ("data/api.key", "data/api.txt"):
        ignored = _git("check-ignore", "-q", name)
        assert ignored.returncode == 0, f"{name} must be ignored by git"

        tracked = _git("ls-files", "--", name)
        assert tracked.stdout.strip() == "", f"{name} must never be tracked"


def test_key_file_never_appears_in_history():
    if _git("rev-parse", "--is-inside-work-tree").returncode != 0:
        pytest.skip("not a git checkout")
    if not _git("rev-parse", "--verify", "HEAD").returncode == 0:
        pytest.skip("repository has no commits yet")

    for name in ("data/api.key", "data/api.txt"):
        history = _git("log", "--all", "--oneline", "--", name)
        assert history.stdout.strip() == "", f"{name} must not be in git history"

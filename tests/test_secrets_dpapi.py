"""Windows DPAPI secret storage: encrypted at rest, unusable elsewhere."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from core import secrets

pytestmark = pytest.mark.skipif(not secrets.available(), reason="DPAPI is Windows-only")

SAMPLE = "sk_test_abcdefghijklmnopqrstuvwxyz0123456789"


def test_roundtrip_returns_the_same_value():
    blob = secrets.protect(SAMPLE)
    assert secrets.unprotect(blob) == SAMPLE


def test_ciphertext_does_not_contain_the_plaintext():
    blob = secrets.protect(SAMPLE)
    assert SAMPLE.encode() not in blob
    assert b"sk_test" not in blob


def test_same_value_encrypts_to_different_blobs():
    assert secrets.protect(SAMPLE) != secrets.protect(SAMPLE)


def test_empty_payloads_are_rejected():
    with pytest.raises(ValueError):
        secrets.protect("")
    with pytest.raises(ValueError):
        secrets.unprotect(b"")


def test_garbage_blob_is_rejected():
    with pytest.raises(OSError):
        secrets.unprotect(b"definitely-not-dpapi")


def test_wrong_entropy_cannot_decrypt():
    blob = secrets.protect(SAMPLE)
    with pytest.raises(OSError):
        secrets.unprotect(blob, entropy=b"another-app")


def test_save_and_load_encrypted(tmp_path):
    target = tmp_path / "api.key"
    secrets.save_encrypted(target, SAMPLE)

    assert target.is_file()
    assert SAMPLE.encode() not in target.read_bytes()
    assert secrets.load_encrypted(target) == SAMPLE


def test_load_encrypted_handles_missing_and_corrupt_files(tmp_path):
    assert secrets.load_encrypted(tmp_path / "nope.key") == ""

    corrupt = tmp_path / "broken.key"
    corrupt.write_bytes(b"garbage")
    assert secrets.load_encrypted(corrupt) == ""


def test_save_encrypted_replaces_atomically(tmp_path):
    target = tmp_path / "api.key"
    secrets.save_encrypted(target, "first")
    secrets.save_encrypted(target, "second")

    assert secrets.load_encrypted(target) == "second"
    assert not (tmp_path / "api.key.tmp").exists()


def test_restrict_to_current_user_reports_success(tmp_path):
    target = tmp_path / "api.key"
    secrets.save_encrypted(target, SAMPLE)

    assert secrets.restrict_to_current_user(target) is True
    assert secrets.load_encrypted(target) == SAMPLE


def test_fingerprint_is_stable_and_short():
    assert secrets.key_fingerprint(SAMPLE) == secrets.key_fingerprint(SAMPLE)
    assert len(secrets.key_fingerprint(SAMPLE)) == 8
    assert secrets.key_fingerprint("") == "none"


def test_cli_status_does_not_print_the_key(monkeypatch, capsys):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from core.config import settings
    import tools.set_api_key as tool

    if not settings.has_llm_key:
        pytest.skip("no key configured on this machine")

    assert tool.main(["--status"]) == 0
    out = capsys.readouterr().out
    assert settings.LLM_API_KEY not in out
    assert "active key" in out

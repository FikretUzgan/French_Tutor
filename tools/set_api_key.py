"""Store the LLM key encrypted (Windows DPAPI) instead of a plaintext file.

Usage::

    python tools/set_api_key.py                 # prompt for the key, encrypt it
    python tools/set_api_key.py --from-file data/api.txt   # migrate plaintext
    python tools/set_api_key.py --status
    python tools/set_api_key.py --delete        # remove the encrypted key

The encrypted blob (``data/api.key``) can only be decrypted by the same Windows
user on the same machine: copying it to another machine or another account is
useless. The plaintext source is deleted after a successful migration.
"""

from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import secrets  # noqa: E402
from core.config import load_secret_file, settings  # noqa: E402


def _mask(value: str) -> str:
    """Describe the key without revealing any of its characters."""
    if not value:
        return "none"
    return f"<set: {len(value)} chars, sha256:{secrets.key_fingerprint(value)}>"


def status() -> int:
    encrypted = secrets.load_encrypted(settings.LLM_KEY_FILE)
    plain = load_secret_file(settings.LLM_API_KEY_FILE)
    print(f"DPAPI available : {secrets.available()}")
    print(f"encrypted file  : {settings.LLM_KEY_FILE} -> {_mask(encrypted)}")
    print(f"plaintext file  : {settings.LLM_API_KEY_FILE} -> {_mask(plain)}")
    print(f"env LLM_API_KEY : {_mask((__import__('os').environ.get('LLM_API_KEY') or '').strip())}")
    print(f"resolved source : {settings.LLM_API_KEY_SOURCE or 'none'}")
    print(f"active key      : {_mask(settings.LLM_API_KEY)}")
    if plain and encrypted:
        print("NOTE: both files exist; the encrypted one wins - delete the plaintext.")
    if plain and not encrypted:
        print("ACTION: run this tool without flags (or --from-file) to encrypt and delete the plaintext.")
    return 0


def store(value: str) -> int:
    value = value.strip()
    if not value:
        print("No key given; nothing to do.", file=sys.stderr)
        return 2
    if not secrets.available():
        print("DPAPI is not available on this platform.", file=sys.stderr)
        return 2

    secrets.save_encrypted(settings.LLM_KEY_FILE, value)
    secrets.restrict_to_current_user(settings.LLM_KEY_FILE)
    print(f"Encrypted key written : {settings.LLM_KEY_FILE}")
    print(f"Fingerprint           : sha256:{secrets.key_fingerprint(value)}")

    # Verify the round-trip before deleting anything.
    if secrets.load_encrypted(settings.LLM_KEY_FILE) != value:
        print("Verification failed; the plaintext source was kept.", file=sys.stderr)
        return 1
    print("Verified              : decrypts to the same value")

    plain_path = Path(settings.LLM_API_KEY_FILE)
    if plain_path.is_file():
        plain_path.unlink()
        print(f"Plaintext removed     : {plain_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Store the LLM key encrypted with Windows DPAPI.")
    parser.add_argument("--from-file", type=Path, help="read the plaintext key from this file")
    parser.add_argument("--status", action="store_true", help="show what is stored, without printing the key")
    parser.add_argument("--delete", action="store_true", help="delete the encrypted key file")
    args = parser.parse_args(argv)

    if args.status:
        return status()

    if args.delete:
        target = Path(settings.LLM_KEY_FILE)
        if target.is_file():
            target.unlink()
            print(f"Deleted: {target}")
        else:
            print(f"Nothing to delete: {target}")
        return 0

    source = args.from_file or Path(settings.LLM_API_KEY_FILE)
    if source.is_file():
        value = source.read_text(encoding="utf-8").strip()
        print(f"Reading the plaintext key from {source}")
    else:
        value = getpass.getpass("Paste the LLM API key (input hidden): ")

    return store(value)


if __name__ == "__main__":
    raise SystemExit(main())

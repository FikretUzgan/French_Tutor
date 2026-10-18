"""Secret storage helpers (Windows DPAPI, no third-party dependency).

The LLM key is not readable by another user and not usable after the file is
copied to another machine, because DPAPI binds the ciphertext to the current
Windows login.

Layout::

    data/api.key   DPAPI blob (this module)      <- primary
    data/api.txt   legacy plaintext (migrated)   <- read-only fallback
    LLM_API_KEY    environment variable          <- wins over both

``CryptProtectData``/``CryptUnprotectData`` come straight from ``crypt32.dll``
through ``ctypes`` so no extra package is needed. On non-Windows platforms
:func:`available` returns ``False`` and the callers fall back to a plain file.
"""

from __future__ import annotations

import ctypes
import logging
import os
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

#: Extra entropy mixed into the DPAPI key derivation.
ENTROPY = b"French_Tutor/LLM-v1"

#: Flag: never show a UI prompt (the app may run as a service / in tests).
CRYPTPROTECT_UI_FORBIDDEN = 0x1

_WINDOWS = os.name == "nt"


def available() -> bool:
    """True when DPAPI encryption is usable on this machine."""
    return _WINDOWS


if _WINDOWS:  # pragma: no branch - only defined on Windows

    from ctypes import wintypes

    class _DATA_BLOB(ctypes.Structure):
        _fields_ = [
            ("cbData", wintypes.DWORD),
            ("pbData", ctypes.POINTER(ctypes.c_byte)),
        ]

    _crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    _crypt32.CryptProtectData.argtypes = [
        ctypes.POINTER(_DATA_BLOB),
        wintypes.LPCWSTR,
        ctypes.POINTER(_DATA_BLOB),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(_DATA_BLOB),
    ]
    _crypt32.CryptProtectData.restype = wintypes.BOOL

    _crypt32.CryptUnprotectData.argtypes = [
        ctypes.POINTER(_DATA_BLOB),
        ctypes.POINTER(wintypes.LPWSTR),
        ctypes.POINTER(_DATA_BLOB),
        ctypes.c_void_p,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(_DATA_BLOB),
    ]
    _crypt32.CryptUnprotectData.restype = wintypes.BOOL

    _kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    _kernel32.LocalFree.restype = ctypes.c_void_p

    def _make_blob(data: bytes) -> tuple[object, ctypes.Array]:
        buffer = ctypes.create_string_buffer(data, len(data))
        blob = _DATA_BLOB(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_byte)))
        return blob, buffer

    def _take_bytes(blob: "_DATA_BLOB") -> bytes:
        try:
            return ctypes.string_at(blob.pbData, blob.cbData)
        finally:
            if blob.pbData:
                _kernel32.LocalFree(ctypes.cast(blob.pbData, ctypes.c_void_p))

    def protect(plaintext: str, entropy: bytes = ENTROPY) -> bytes:
        """Encrypt ``plaintext`` for the current Windows user."""
        if not plaintext:
            raise ValueError("nothing to encrypt")

        in_blob, _keep_in = _make_blob(plaintext.encode("utf-8"))
        entropy_blob, _keep_entropy = _make_blob(entropy)
        out_blob = _DATA_BLOB()

        ok = _crypt32.CryptProtectData(
            ctypes.byref(in_blob),
            "French Tutor LLM key",
            ctypes.byref(entropy_blob),
            None,
            None,
            CRYPTPROTECT_UI_FORBIDDEN,
            ctypes.byref(out_blob),
        )
        if not ok:
            error = ctypes.get_last_error()
            raise OSError(f"CryptProtectData failed (WinError {error})")
        return _take_bytes(out_blob)

    def unprotect(blob: bytes, entropy: bytes = ENTROPY) -> str:
        """Decrypt a DPAPI blob created by :func:`protect` for this user."""
        if not blob:
            raise ValueError("nothing to decrypt")

        in_blob, _keep_in = _make_blob(blob)
        entropy_blob, _keep_entropy = _make_blob(entropy)
        out_blob = _DATA_BLOB()

        ok = _crypt32.CryptUnprotectData(
            ctypes.byref(in_blob),
            None,
            ctypes.byref(entropy_blob),
            None,
            None,
            CRYPTPROTECT_UI_FORBIDDEN,
            ctypes.byref(out_blob),
        )
        if not ok:
            error = ctypes.get_last_error()
            raise OSError(f"CryptUnprotectData failed (WinError {error})")
        return _take_bytes(out_blob).decode("utf-8")

else:  # pragma: no cover - non-Windows hosts get the plaintext fallback

    def protect(plaintext: str, entropy: bytes = ENTROPY) -> bytes:
        raise NotImplementedError("DPAPI is only available on Windows")

    def unprotect(blob: bytes, entropy: bytes = ENTROPY) -> str:
        raise NotImplementedError("DPAPI is only available on Windows")


def save_encrypted(path: Path, value: str) -> Path:
    """Encrypt ``value`` into ``path`` (written atomically enough for a secret)."""
    blob = protect(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(blob)
    os.replace(tmp, path)
    return path


def load_encrypted(path: Path) -> str:
    """Decrypt ``path``; returns an empty string when it cannot be read."""
    try:
        if not path.is_file():
            return ""
        return unprotect(path.read_bytes()).strip()
    except (OSError, ValueError) as exc:
        logger.warning("Could not decrypt %s: %s", path.name, exc)
        return ""


def restrict_to_current_user(path: Path) -> bool:
    """Best-effort ACL: only the current user may read the secret file."""
    if not _WINDOWS or not path.is_file():
        return False
    import subprocess

    user = os.environ.get("USERNAME")
    if not user:
        return False
    try:
        subprocess.run(
            ["icacls", str(path), "/inheritance:r", "/grant:r", f"{user}:F"],
            capture_output=True,
            check=False,
            timeout=15,
        )
        return True
    except (OSError, subprocess.SubprocessError) as exc:  # pragma: no cover
        logger.warning("icacls could not tighten %s: %s", path.name, exc)
        return False


def key_fingerprint(value: str) -> str:
    """Short, non-reversible tag so a human can tell two keys apart."""
    if not value:
        return "none"
    import hashlib

    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:8]

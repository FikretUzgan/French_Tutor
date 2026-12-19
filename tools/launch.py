"""Double-click launcher for the desktop shortcut (run with the venv's pythonw.exe).

* Server already running -> open the browser.
* Otherwise start it in a minimised console window (the window *is* the app:
  Ctrl+C in it stops the server and lets a running cloud save finish), wait until
  it answers, then open the browser.

The server listens on 127.0.0.1 only and without --reload: nobody else on the
network can reach it, and editing code never restarts it in the middle of a lesson.
Create the shortcut with: powershell -ExecutionPolicy Bypass -File tools/create_shortcut.ps1
"""

from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST, PORT = "127.0.0.1", 8000
URL = f"http://{HOST}:{PORT}"
STARTUP_TIMEOUT = 180  # curriculum + speech model; the first start of the day is the slowest
TITLE = "French Tutor - Ctrl+C bu pencerede uygulamayi durdurur"


def server_ready() -> bool:
    try:
        with urllib.request.urlopen(URL + "/api/health", timeout=2) as response:
            return json.load(response).get("status") == "ok"
    except (OSError, ValueError):
        return False


def server_command() -> list[str]:
    python = ROOT / ".venv" / "Scripts" / "python.exe"
    return [str(python), "-m", "uvicorn", "main:app", "--host", HOST, "--port", str(PORT)]


def start_server() -> None:
    """A new, minimised console window titled with how to stop it."""
    command = subprocess.list2cmdline(server_command())
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 7  # SW_SHOWMINNOACTIVE
    subprocess.Popen(
        ["cmd.exe", "/c", f"title {TITLE} && {command}"],
        cwd=ROOT, startupinfo=startup, creationflags=subprocess.CREATE_NEW_CONSOLE,
        env=dict(os.environ, PYTHONUTF8="1"),
    )


def show_message(text: str) -> None:
    ctypes.windll.user32.MessageBoxW(None, text, "French Tutor", 0x10)  # MB_ICONERROR


def main() -> int:
    if not server_ready():
        start_server()
        deadline = time.monotonic() + STARTUP_TIMEOUT
        while not server_ready():
            if time.monotonic() > deadline:
                show_message("The server did not start. Open the minimised 'French Tutor' "
                             "window on the taskbar to see the error.")
                return 1
            time.sleep(1)
    webbrowser.open(URL)
    return 0


if __name__ == "__main__":
    sys.exit(main())

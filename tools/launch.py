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
import logging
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
LOG_FILE = ROOT / "data" / "launcher.log"  # pythonw has no console: every step goes here
log = logging.getLogger("launcher")


def server_ready() -> bool:
    try:
        with urllib.request.urlopen(URL + "/api/health", timeout=2) as response:
            return json.load(response).get("status") == "ok"
    except (OSError, ValueError):
        return False


def server_command() -> list[str]:
    python = ROOT / ".venv" / "Scripts" / "python.exe"
    return [str(python), "-m", "uvicorn", "main:app", "--host", HOST, "--port", str(PORT),
            "--no-use-colors"]  # the classic console shows colour codes as ←[32m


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


def open_browser() -> None:
    """The default browser. os.startfile is what a double-click on a link does."""
    try:
        os.startfile(URL)  # noqa: S606 - fixed local URL
        log.info("browser asked to open %s", URL)
    except OSError:
        log.exception("os.startfile failed; trying webbrowser")
        if not webbrowser.open(URL):
            show_message(f"French Tutor is running. Open {URL} in your browser.")


def main() -> int:
    if server_ready():
        log.info("server already running")
    else:
        log.info("starting the server")
        start_server()
        deadline = time.monotonic() + STARTUP_TIMEOUT
        while not server_ready():
            if time.monotonic() > deadline:
                log.error("server did not answer within %s s", STARTUP_TIMEOUT)
                show_message("The server did not start. Open the minimised 'French Tutor' "
                             "window on the taskbar to see the error.")
                return 1
            time.sleep(1)
        log.info("server ready")
    open_browser()
    return 0


def run() -> int:
    logging.basicConfig(filename=LOG_FILE, encoding="utf-8", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    try:
        return main()
    except Exception as exc:  # noqa: BLE001 - without a console this is the only trace
        log.exception("launcher failed")
        show_message(f"French Tutor could not start: {exc}\nDetails: {LOG_FILE}")
        return 1


if __name__ == "__main__":
    sys.exit(run())

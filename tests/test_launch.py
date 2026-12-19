"""tools/launch.py: the desktop shortcut's double-click."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_launcher():
    spec = importlib.util.spec_from_file_location("launch_tool", ROOT / "tools" / "launch.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def recorder(module, monkeypatch):
    calls = {"open": [], "start": 0, "message": []}
    monkeypatch.setattr(module, "open_browser", lambda: calls["open"].append(module.URL))
    monkeypatch.setattr(module, "start_server", lambda: calls.__setitem__("start", calls["start"] + 1))
    monkeypatch.setattr(module, "show_message", lambda text: calls["message"].append(text))
    monkeypatch.setattr(module.time, "sleep", lambda seconds: None)
    return calls


def test_a_running_server_only_gets_a_browser_tab(monkeypatch):
    launch = load_launcher()
    calls = recorder(launch, monkeypatch)
    monkeypatch.setattr(launch, "server_ready", lambda: True)

    assert launch.main() == 0
    assert calls == {"open": [launch.URL], "start": 0, "message": []}


def test_a_stopped_server_is_started_then_opened(monkeypatch):
    launch = load_launcher()
    calls = recorder(launch, monkeypatch)
    answers = iter([False, False, False, True])
    monkeypatch.setattr(launch, "server_ready", lambda: next(answers))

    assert launch.main() == 0
    assert calls["start"] == 1 and calls["open"] == [launch.URL]


def test_a_server_that_never_answers_is_reported(monkeypatch):
    launch = load_launcher()
    calls = recorder(launch, monkeypatch)
    monkeypatch.setattr(launch, "server_ready", lambda: False)
    clock = iter(range(0, 10_000, 5))
    monkeypatch.setattr(launch.time, "monotonic", lambda: next(clock))

    assert launch.main() == 1
    assert calls["open"] == [] and len(calls["message"]) == 1


def test_the_server_listens_only_on_this_pc():
    command = load_launcher().server_command()
    assert command[command.index("--host") + 1] == "127.0.0.1"
    assert "--reload" not in command


def test_the_browser_falls_back_and_finally_names_the_address(monkeypatch):
    launch = load_launcher()
    messages = []

    def no_startfile(url):
        raise OSError("no association")

    monkeypatch.setattr(launch.os, "startfile", no_startfile, raising=False)
    monkeypatch.setattr(launch.webbrowser, "open", lambda url: False)
    monkeypatch.setattr(launch, "show_message", messages.append)

    launch.open_browser()
    assert len(messages) == 1 and launch.URL in messages[0]


def test_an_unexpected_error_is_logged_and_shown(monkeypatch, tmp_path):
    launch = load_launcher()
    messages = []
    monkeypatch.setattr(launch, "LOG_FILE", tmp_path / "launcher.log")
    monkeypatch.setattr(launch, "show_message", messages.append)

    def boom():
        raise RuntimeError("venv missing")

    monkeypatch.setattr(launch, "main", boom)
    assert launch.run() == 1
    assert "venv missing" in messages[0]

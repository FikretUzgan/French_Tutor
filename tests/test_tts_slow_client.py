"""The slow button must be audibly slower, and the client must be able to see it.

Pocket TTS cannot change its speaking rate, so a slow request returns
normal-speed audio plus ``X-TTS-Playback-Rate``. Two things used to go wrong:
the factor was a barely audible 0.85, and a stale cached ``app.js``/``
curriculum.js`` silently ignored the header, so "slow" sounded exactly like
normal. These tests pin the audible factor and the cache policy that lets a
fixed client reach the browser.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import main
from core.config import settings
from services.tts.base import rate_to_playback_rate


def test_the_default_slow_rate_is_clearly_slower():
    """-25 % -> 0.75: a 2 s line takes 2.7 s, which no ear mistakes for normal."""
    assert settings.TTS_SLOW_RATE == "-25%"
    assert rate_to_playback_rate(settings.TTS_SLOW_RATE) == pytest.approx(0.75)


def test_static_files_are_revalidated_before_reuse():
    """Without no-cache a browser may run old JavaScript for hours."""
    response = TestClient(main.app).get("/static/app.js")

    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-cache"


def test_the_shared_tts_client_exists_and_applies_the_header():
    client = TestClient(main.app).get("/static/tts-client.js").text

    assert "X-TTS-Playback-Rate" in client
    assert "playbackRate" in client
    # every player goes through it; nothing constructs its own <audio> for TTS
    for asset in ("app.js", "ui-enhancements.js"):
        body = TestClient(main.app).get(f"/static/{asset}").text
        assert "TTSClient." in body, asset


def test_the_page_loads_the_shared_client_before_its_users():
    body = TestClient(main.app).get("/").text

    assert body.index("tts-client.js") < body.index("/static/app.js")


def test_static_urls_carry_a_version_stamp():
    """A cached old app.js silently ignores new response headers."""
    body = TestClient(main.app).get("/").text

    assert "app.js?v=" in body
    assert "curriculum.js?v=" in body
    assert "tts-client.js?v=" in body


def test_the_page_reports_which_build_it_runs():
    """The stamp turns "is my browser stale?" into an observation."""
    body = TestClient(main.app).get("/").text

    assert "__BUILD__" not in body
    assert 'data-build="' in body
    assert 'id="build-badge"' in body

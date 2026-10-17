"""HTTP-level tests for the TTS and STT endpoints (fake engines, fast)."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import speaking
from services.stt import align_reference
from services.stt.models import SpokenWord, Transcription
from services.tts import EDGE_VOICES, SynthesisResult, TTSError, VoiceError


class FakeTTS:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str | None, str | None, str | None]] = []

    async def synthesize(self, text, voice=None, rate=None, engine=None):
        self.calls.append((text, voice, rate, engine))
        if text == "fail":
            raise TTSError("edge: down and piper: down")
        if voice == "xx-YY-Nope":
            raise VoiceError("unknown voice 'xx-YY-Nope'")
        return SynthesisResult(
            audio=b"ID3fake-audio",
            media_type="audio/mpeg",
            engine="edge",
            voice=voice or "fr-FR-DeniseNeural",
            rate=rate or "+0%",
            text=text,
        )

    def voices(self):
        return list(EDGE_VOICES.values())


class FakeSTT:
    low_confidence = 0.8

    def __init__(self) -> None:
        self.words = [
            SpokenWord("Bonjour", 0.0, 0.3, 0.99),
            SpokenWord("je", 0.3, 0.45, 0.98),
            SpokenWord("voudrais", 0.45, 0.9, 0.97),
            SpokenWord("un", 0.9, 1.05, 0.99),
            SpokenWord("café", 1.05, 1.5, 0.96),
        ]

    async def transcribe(self, audio):
        return Transcription(
            text="Bonjour je voudrais un café",
            language="fr",
            language_probability=0.99,
            duration=1.5,
            words=self.words,
        )

    async def check_reading(self, audio, reference, low_confidence=None):
        return align_reference(reference, self.words, self.low_confidence)


@pytest.fixture()
def audio_env(monkeypatch):
    tts, stt = FakeTTS(), FakeSTT()
    app = FastAPI()
    app.include_router(speaking.router)
    monkeypatch.setattr(speaking, "get_tts_service", lambda: tts)
    monkeypatch.setattr(speaking, "get_stt_service", lambda: stt)
    client = TestClient(app)
    return client, tts, stt


# -- TTS ---------------------------------------------------------------------

def test_tts_returns_mp3_with_engine_headers(audio_env):
    client, tts, _ = audio_env
    response = client.post("/api/audio/tts", json={"text": "Bonjour"})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("audio/mpeg")
    assert response.content == b"ID3fake-audio"
    assert response.headers["x-tts-engine"] == "edge"
    assert response.headers["x-tts-cached"] == "miss"
    assert tts.calls == [("Bonjour", None, None, None)]


def test_tts_passes_voice_rate_and_engine(audio_env):
    client, tts, _ = audio_env
    response = client.post(
        "/api/audio/tts",
        json={"text": "Salut", "voice": "fr_FR-siwis-medium", "rate": "-15%", "engine": "piper"},
    )
    assert response.status_code == 200
    assert tts.calls[-1] == ("Salut", "fr_FR-siwis-medium", "-15%", "piper")


def test_tts_unknown_voice_is_400(audio_env):
    client, _, _ = audio_env
    response = client.post("/api/audio/tts", json={"text": "Salut", "voice": "xx-YY-Nope"})
    assert response.status_code == 400
    assert "unknown voice" in response.json()["detail"]


def test_tts_engine_failure_is_502(audio_env):
    client, _, _ = audio_env
    response = client.post("/api/audio/tts", json={"text": "fail"})
    assert response.status_code == 502


def test_voices_endpoint_list_configured_voices(audio_env):
    client, _, _ = audio_env
    response = client.get("/api/audio/voices")
    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] == len(payload["voices"])
    assert any(v["id"] == "fr-FR-DeniseNeural" for v in payload["voices"])


# -- STT ---------------------------------------------------------------------

def test_transcribe_returns_verbatim_transcript(audio_env):
    client, _, _ = audio_env
    response = client.post(
        "/api/audio/transcribe",
        files={"file": ("recording.webm", b"fake-webm-bytes", "audio/webm")},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["text"] == "Bonjour je voudrais un café"
    assert len(payload["words"]) == 5
    assert "alignment" not in payload


def test_transcribe_ignores_legacy_targets_hint(audio_env):
    client, _, _ = audio_env
    files = {"file": ("recording.webm", b"fake-webm-bytes", "audio/webm")}
    without = client.post("/api/audio/transcribe", files=files).json()
    with_hint = client.post(
        "/api/audio/transcribe",
        files={"file": ("recording.webm", b"fake-webm-bytes", "audio/webm")},
        data={"targets": "[\"Bonjour, je voudrais un café, s'il vous plaît.\"]"},
    ).json()
    assert with_hint["text"] == without["text"]


def test_transcribe_with_reference_adds_alignment(audio_env):
    client, _, _ = audio_env
    response = client.post(
        "/api/audio/transcribe",
        files={"file": ("recording.webm", b"fake", "audio/webm")},
        data={"reference": "Bonjour, je voudrais un café."},
    )
    payload = response.json()
    assert payload["alignment"]["accuracy"] == 1.0
    assert payload["alignment"]["counts"]["missing"] == 0


def test_reading_check_scores_the_recording(audio_env):
    client, _, _ = audio_env
    response = client.post(
        "/api/speaking/reading-check",
        files={"file": ("recording.webm", b"fake", "audio/webm")},
        data={"reference": "Bonjour, je voudrais un thé."},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["accuracy"] < 1.0
    assert any(t["status"] == "different" for t in payload["tokens"])


def test_reading_check_requires_reference(audio_env):
    client, _, _ = audio_env
    response = client.post(
        "/api/speaking/reading-check",
        files={"file": ("recording.webm", b"fake", "audio/webm")},
        data={"reference": "   "},
    )
    assert response.status_code == 400


def test_empty_upload_is_400(audio_env):
    client, _, _ = audio_env
    response = client.post(
        "/api/audio/transcribe",
        files={"file": ("empty.webm", b"", "audio/webm")},
    )
    assert response.status_code == 400

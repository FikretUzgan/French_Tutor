"""A recording with no sound at all (muted or wrong microphone) is reported as silent."""

from __future__ import annotations

import io
import math
import struct
import wave

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import speaking
from services.stt import align_reference, levels
from services.stt.models import SpokenWord, Transcription


def wav_bytes(amplitude: float, seconds: float = 0.5, rate: int = 16000) -> bytes:
    """A 440 Hz tone at ``amplitude`` (0..1 of full scale); 0 is digital silence."""
    frames = b"".join(
        struct.pack("<h", int(amplitude * 32767 * math.sin(2 * math.pi * 440 * n / rate)))
        for n in range(int(seconds * rate))
    )
    out = io.BytesIO()
    with wave.open(out, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(frames)
    return out.getvalue()


def test_digital_silence_is_silent_but_a_quiet_voice_is_not():
    assert levels.is_silent(wav_bytes(0.0))
    assert levels.is_silent(wav_bytes(0.0003))        # a dead input's rounding noise
    assert not levels.is_silent(wav_bytes(0.01))      # a very quiet microphone
    assert not levels.is_silent(wav_bytes(0.3))       # normal speech


class HearingSTT:
    """Transcribes nothing, whatever the audio (what the server saw in a silent recording)."""

    low_confidence = 0.8

    async def transcribe(self, audio):
        return Transcription(text="", language="fr", language_probability=None, duration=0.5, words=[])

    async def check_reading(self, audio, reference, low_confidence=None):
        return align_reference(reference, [], self.low_confidence)


class HeardSTT(HearingSTT):
    async def transcribe(self, audio):
        word = SpokenWord("Bonjour", 0.0, 0.3, 0.99)
        return Transcription(text="Bonjour", language="fr", language_probability=0.9,
                             duration=0.5, words=[word])

    async def check_reading(self, audio, reference, low_confidence=None):
        return align_reference(reference, [SpokenWord("Bonjour", 0.0, 0.3, 0.99)], self.low_confidence)


@pytest.fixture()
def client_for(monkeypatch):
    def build(stt):
        app = FastAPI()
        app.include_router(speaking.router)
        monkeypatch.setattr(speaking, "get_stt_service", lambda: stt)
        return TestClient(app)
    return build


@pytest.mark.parametrize("url, data", [
    ("/api/audio/transcribe", {}),
    ("/api/speaking/reading-check", {"reference": "Bonjour"}),
])
def test_nothing_heard_from_a_silent_recording_is_flagged(client_for, url, data):
    body = client_for(HearingSTT()).post(
        url, files={"file": ("recording.wav", wav_bytes(0.0), "audio/wav")}, data=data).json()
    assert body["silent"] is True


@pytest.mark.parametrize("url, data", [
    ("/api/audio/transcribe", {}),
    ("/api/speaking/reading-check", {"reference": "Bonjour"}),
])
def test_a_recording_with_sound_but_no_words_is_not_called_silent(client_for, url, data):
    body = client_for(HearingSTT()).post(
        url, files={"file": ("recording.wav", wav_bytes(0.3), "audio/wav")}, data=data).json()
    assert body["silent"] is False


def test_a_transcribed_recording_is_never_called_silent(client_for):
    body = client_for(HeardSTT()).post(
        "/api/audio/transcribe",
        files={"file": ("recording.wav", wav_bytes(0.0), "audio/wav")}).json()
    assert body["silent"] is False


def test_an_undecodable_upload_is_not_called_silent(client_for):
    body = client_for(HearingSTT()).post(
        "/api/audio/transcribe", files={"file": ("recording.wav", b"not audio", "audio/wav")}).json()
    assert body["silent"] is False

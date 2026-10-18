"""Tests for the transitional /api/lessons routes (v3 loader + route order)."""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import db_core
from core.config import settings
from routers import lessons as lessons_module

TMP_DIR = Path(__file__).resolve().parent / "_tmp"


@pytest.fixture()
def client(monkeypatch):
    TMP_DIR.mkdir(exist_ok=True)
    db_file = TMP_DIR / f"lessons_{uuid.uuid4().hex}.db"
    monkeypatch.setattr(settings, "DB_NAME", str(db_file))
    db_core.init_db()
    db_core.set_app_setting("starting_level", "B2.2")

    app = FastAPI()
    app.include_router(lessons_module.router)
    yield TestClient(app)

    for leftover in TMP_DIR.glob(db_file.name + "*"):
        leftover.unlink(missing_ok=True)


def test_load_serves_v3_weeks_from_the_new_loader(client):
    response = client.post("/api/lessons/load", json={"week": 29, "day": 141, "user_id": 1})
    assert response.status_code == 200

    payload = response.json()
    assert payload["source"] == "curriculum_v3"
    assert payload["week"] == 29
    assert payload["day"] == 141

    lesson = payload["lesson"]
    assert lesson["title"] == "Futur simple: regular verbs"
    assert lesson["meta"]["grammar_topic"].startswith("futur simple")
    assert [section["name"] for section in lesson["sections"]][:3] == [
        "DIALOGUE", "GRAMMAR", "TR NOTE",
    ]


def test_load_serves_exam_days_too(client):
    payload = client.post("/api/lessons/load", json={"week": 32, "day": 160}).json()
    assert payload["source"] == "curriculum_v3"
    assert payload["lesson"]["type"] == "exam"
    assert payload["lesson"]["exam"]["total_points"] == 100


def test_load_rejects_a_week_that_does_not_match_the_day(client):
    response = client.post("/api/lessons/load", json={"week": 32, "day": 141})
    assert response.status_code == 404


def test_available_weeks_includes_v3_weeks_with_status(client):
    payload = client.get("/api/lessons/available-weeks").json()
    assert payload["success"] is True
    assert payload["max_week"] == 156
    assert 29 in payload["available_weeks"]
    assert 32 in payload["available_weeks"]
    assert payload["weeks_map"]["29"]["format"] == "v3"
    assert payload["weeks_map"]["29"]["level"] == "A2"


def test_static_lesson_routes_are_not_shadowed(client):
    # these three used to be swallowed by /api/lessons/{lesson_id}
    assert client.get("/api/lessons/available-weeks").status_code == 200
    selection = client.get("/api/lessons/selection-ui")
    assert selection.status_code == 200
    assert "weeks" in selection.json()

    history = client.get("/api/lessons/history")
    assert history.status_code == 200
    assert history.json()["success"] is True

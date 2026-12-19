"""Tests for the curriculum plan endpoint and text renderer."""

import threading

from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import system


def test_plan_renders_available_v3_weeks_and_day_summaries():
    class Curriculum:
        @staticmethod
        def available_weeks():
            return [{"week": 4, "title": "At the café", "syllabus_level": "A1.1"}]

        @staticmethod
        def week_detail(week):
            assert week == 4
            return {"days_detail": [{"day": 16, "title": "Commander", "grammar_topic": "partitive articles",
                                     "can_do": "I can order a drink."}]}

    result = system._render_curriculum_plan(Curriculum)
    assert result.startswith("1 week ·")
    assert "Week 4 — At the café · A1.1" in result
    assert "Day 16 — Commander · partitive articles (I can order a drink.)" in result


def test_plan_endpoint_uses_worker_thread(monkeypatch):
    event_loop_threads = []
    worker_threads = []

    def render(_service):
        worker_threads.append(threading.get_ident())
        return "# French Course Plan"

    monkeypatch.setattr(system, "_render_curriculum_plan", render)
    app = FastAPI()
    app.include_router(system.router)

    @app.middleware("http")
    async def track_event_loop(request, call_next):
        event_loop_threads.append(threading.get_ident())
        return await call_next(request)

    response = TestClient(app).get("/api/curriculum/plan")

    assert response.status_code == 200
    assert response.json() == {"plan": "# French Course Plan"}
    assert worker_threads and worker_threads[0] != event_loop_threads[0]


def test_first_time_setup_uses_selected_level_and_validates_input():
    import db_core

    db_core.init_db()
    app = FastAPI()
    app.include_router(system.router)
    client = TestClient(app)
    path = "/api/setup/first-time"
    assert client.post(path, json={"starting_level": "A1.2"}).status_code == 200
    assert client.post(path, json={"starting_level": "unknown"}).status_code == 400
    mode = client.get("/api/mode").json()
    assert mode["starting_level"] == mode["current_level"] == "A1.2"

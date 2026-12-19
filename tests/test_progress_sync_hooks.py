"""The routers ask for a checkpoint at lesson ends and exam ends, nowhere else."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routers import curriculum as curriculum_router_module
from routers import speaking as speaking_router_module
from routers import system as system_router_module
from services import curriculum_service, progress_sync


@pytest.fixture()
def calls(monkeypatch):
    seen = {"day": [], "block": []}
    monkeypatch.setattr(progress_sync, "day_touched", lambda day: seen["day"].append(day))
    monkeypatch.setattr(progress_sync, "block_exam_done",
                        lambda day, earned, total: seen["block"].append((day, earned, total)))
    return seen


@pytest.fixture()
def client():
    app = FastAPI()
    for module in (curriculum_router_module, speaking_router_module, system_router_module):
        app.include_router(module.router)
    return TestClient(app)


def scalar_item(day: int):
    _doc, day_doc = curriculum_service.find_day(day)
    return next(item for item in curriculum_service.collect_items(day_doc)
                if item["section"] in ("PRACTICE", "QUIZ")
                and item.get("type") in ("mcq", "fill_blank", "translate"))


def answer_key(item):
    value = item.get("answer")
    return value[0] if isinstance(value, list) else value


def test_a_recorded_answer_touches_its_day(client, calls):
    item = scalar_item(1)
    response = client.post("/api/curriculum/check",
                           json={"item_id": item["id"], "answer": answer_key(item)})
    assert response.status_code == 200
    assert calls["day"] == [1]


def test_an_unrecorded_check_touches_nothing(client, calls):
    item = scalar_item(1)
    client.post("/api/curriculum/check",
                json={"item_id": item["id"], "answer": answer_key(item), "record": False})
    assert calls["day"] == []


def test_skipping_speaking_touches_the_day(client, calls):
    assert client.post("/api/curriculum/day/1/speaking-skip").status_code == 200
    assert calls["day"] == [1]


def test_only_a_scored_recording_touches_the_day(calls):
    speaking_router_module._note_speaking(1, True)
    speaking_router_module._note_speaking(2, False)
    assert calls["day"] == [1]


def test_a_block_exam_submission_is_saved(client, calls):
    day = next(d for d in range(1, 100)
               if "EXAM" in (curriculum_service.find_day(d)[1].get("sections") or {}))
    response = client.post("/api/curriculum/exam/submit", json={"day": day, "answers": {}})
    assert response.status_code == 200
    body = response.json()
    assert calls["block"] == [(day, body["earned_points"], body["total_points"])]


def test_health_reports_the_sync_state(client):
    assert client.get("/api/health").json()["progress_sync"]["state"] == "disabled"

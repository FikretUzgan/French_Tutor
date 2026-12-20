"""HTTP tests for the v3 curriculum endpoints (FastAPI TestClient, temp DB)."""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest
import db_core
from fastapi import FastAPI
from fastapi.testclient import TestClient

import db_curriculum
from core.config import settings
from routers import curriculum as curriculum_router_module
from services import answer_check

TMP_DIR = Path(__file__).resolve().parent / "_tmp"


@pytest.fixture()
def client(monkeypatch):
    # every test gets a throw-away database inside the workspace
    # (pytest's own tmp_path lives outside the sandbox on Windows)
    TMP_DIR.mkdir(exist_ok=True)
    db_file = TMP_DIR / f"curriculum_{uuid.uuid4().hex}.db"
    monkeypatch.setattr(settings, "DB_NAME", str(db_file))
    db_curriculum.init_tables(force=True)
    db_core.init_db()
    db_core.set_app_setting("starting_level", "B2.2")

    app = FastAPI()
    app.include_router(curriculum_router_module.router)
    yield TestClient(app)

    for leftover in TMP_DIR.glob(db_file.name + "*"):
        leftover.unlink(missing_ok=True)


# -- read endpoints ----------------------------------------------------------

def test_weeks_endpoint_lists_pilot_weeks(client):
    payload = client.get("/api/curriculum/weeks").json()
    weeks = [week["week"] for week in payload["weeks"]]
    assert {1, 29, 32} <= set(weeks)
    assert weeks == sorted(weeks)
    assert payload["first_day"] == 1
    assert payload["last_day"] == weeks[-1] * 5
    assert all(week["valid"] for week in payload["weeks"])


def test_weeks_endpoint_focus_follows_active_level_and_completion(client):
    db_core.set_app_setting("current_level", "A2.1")
    initial = client.get("/api/curriculum/weeks").json()["focus"]
    assert (initial["level"], initial["week"], initial["day"]) == ("A2.1", 21, 101)

    day = client.get("/api/curriculum/day/101").json()
    for section in day["sections"]:
        if section["name"] in ("PRACTICE", "QUIZ"):
            for item in section["data"]:
                if item["type"] in answer_check.AUTO_GRADED:
                    db_curriculum.record_attempt(week=21, day=101, item_id=item["id"], correct=True)
    assert client.post("/api/curriculum/day/101/speaking-skip").status_code == 200

    resumed = client.get("/api/curriculum/weeks").json()["focus"]
    assert (resumed["level"], resumed["week"], resumed["day"]) == ("A2.1", 21, 102)


def test_week_endpoint_returns_five_days(client):
    payload = client.get("/api/curriculum/week/32").json()
    assert payload["title"] == "Invitations"
    assert [day["day"] for day in payload["days_detail"]] == [156, 157, 158, 159, 160]
    assert payload["days_detail"][-1]["type"] == "exam"


def test_day_endpoint_returns_sections_and_exam(client):
    lesson = client.get("/api/curriculum/day/141").json()
    assert lesson["type"] == "lesson"
    assert lesson["title"] == "Futur simple: regular verbs"
    assert lesson["meta"]["can_do"]
    names = [section["name"] for section in lesson["sections"]]
    assert names == [
        "DIALOGUE", "GRAMMAR", "TR NOTE", "VOCABULARY", "PRACTICE", "SPEAKING",
        "QUIZ", "HOMEWORK", "CULTURE",
    ]
    assert lesson["exam"] is None

    exam_day = client.get("/api/curriculum/day/160").json()
    assert exam_day["type"] == "exam"
    assert exam_day["exam"]["total_points"] == 100
    assert [section["code"] for section in exam_day["exam"]["sections"]] == ["CO", "CE", "PE", "PO"]
    assert exam_day["progress"]["exam_submitted"] is False


def test_day_and_week_progress_report_stored_attempts_and_speaking(client):
    day_url = "/api/curriculum/day/141"
    before = client.get(day_url).json()["progress"]
    assert before["practice_attempted"] == before["quiz_attempted"] == before["quiz_correct"] == 0
    assert before["quiz_total"] == 7 and before["quiz_pass_ratio"] == 0.7
    assert before["next_quiz_item"] == before["next_quiz_retry"] == "d141-q01"
    assert len(before["missing_item_ids"]) == before["items_total"]
    assert before["speaking"] == "missing" and before["completed"] is False

    for item_id, answer in ((before["next_practice_item"], "x"), ("d141-q01", "prenderons")):
        assert client.post("/api/curriculum/check", json={"item_id": item_id, "answer": answer}).status_code == 200
    assert client.post(day_url + "/speaking-skip").status_code == 200

    week = client.get("/api/curriculum/week/29").json()
    after = week["days_detail"][0]["progress"]
    assert after == client.get(day_url).json()["progress"]
    assert after["practice_attempted"] == after["quiz_attempted"] == 1
    assert after["next_practice_item"] != before["next_practice_item"]
    assert after["next_quiz_item"] == "d141-q02"
    assert after["next_quiz_retry"] == "d141-q01"
    assert set(after["missing_item_ids"]) == set(before["missing_item_ids"]) - {
        before["next_practice_item"], "d141-q01"
    }
    assert after["quiz_correct"] == 0 and after["quiz_ok"] is False
    assert after["speaking"] == "skipped" and after["completed"] is False


def test_missing_day_and_week_are_404(client):
    assert client.get("/api/curriculum/day/999").status_code == 404
    assert client.get("/api/curriculum/week/999").status_code == 404
    assert client.get("/api/curriculum/exam/141").status_code == 404


def test_exam_endpoint_flattens_items(client):
    exam = client.get("/api/curriculum/exam/160").json()
    assert exam["total_points"] == 100
    assert [item["id"] for item in exam["sections"][0]["items"]][0] == "d160-q01"
    assert exam["sections"][0]["items"][0]["points"] == 5


# -- answer checking ---------------------------------------------------------

def test_check_endpoint_accepts_correct_answer(client):
    response = client.post("/api/curriculum/check", json={"item_id": "d141-q03", "answer": "achèterai"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["correct"] is True
    assert payload["day"] == 141
    assert payload["section"] == "QUIZ"
    assert payload["attempt_id"]


def test_check_endpoint_flags_missing_accent(client):
    payload = client.post(
        "/api/curriculum/check", json={"item_id": "d141-q03", "answer": "acheterai"}
    ).json()
    assert payload["correct"] is False
    assert payload["almost_correct"] is True


def test_check_endpoint_match_and_reorder(client):
    pairs = {
        "je": "parlerai",
        "tu": "parleras",
        "il": "parlera",
        "nous": "parlerons",
        "vous": "parlerez",
        "ils": "parleront",
    }
    match = client.post("/api/curriculum/check", json={"item_id": "d141-p07", "answer": pairs}).json()
    assert match["correct"] is True

    reorder = client.post(
        "/api/curriculum/check",
        json={
            "item_id": "d141-p08",
            "answer": ["En septembre,", "nous", "déménagerons", "à Lyon."],
        },
    ).json()
    assert reorder["correct"] is True


def test_check_endpoint_unknown_item_is_404(client):
    response = client.post("/api/curriculum/check", json={"item_id": "d141-p99", "answer": "x"})
    assert response.status_code == 404


def test_attempts_are_recorded_and_summarised(client):
    client.post("/api/curriculum/check", json={"item_id": "d141-q01", "answer": "prendrons"})
    client.post("/api/curriculum/check", json={"item_id": "d141-q01", "answer": "prenderons"})
    client.post("/api/curriculum/check", json={"item_id": "d141-q03", "answer": "achèterai"})

    payload = client.get("/api/curriculum/attempts", params={"day": 141}).json()
    assert payload["count"] == 3
    summary = payload["summary"]
    assert summary["attempts"] == 3
    assert summary["correct"] == 2
    assert summary["items"]["d141-q01"]["attempts"] == 2
    assert summary["items"]["d141-q01"]["correct"] == 1


def test_pending_item_is_not_recorded(client):
    response = client.post(
        "/api/curriculum/check",
        json={"item_id": "d160-q11", "answer": "Bonjour Julie, merci !"},
    )
    payload = response.json()
    assert payload["pending"] is True
    assert payload["model_answer"]
    assert payload["attempt_id"] is None


# -- exam grading ------------------------------------------------------------

ALL_CORRECT = {
    "d160-q01": "voie 5",
    "d160-q02": "environ quinze minutes",
    "d160-q03": "Elle est malade.",
    "d160-q04": "demain",
    "d160-q05": "Il y aura du vent.",
    "d160-q06": "Elle aura 30 ans.",
    "d160-q07": "mercredi",
    "d160-q08": "vrai",
    "d160-q09": "20 h 30",
    "d160-q10": "les enfants de moins de 12 ans",
}


def test_exam_scores_comprehension_and_waits_for_production(client):
    payload = client.post(
        "/api/curriculum/exam/submit",
        json={"day": 160, "answers": ALL_CORRECT},
    ).json()

    assert payload["total_points"] == 100
    assert payload["earned_points"] == 50
    assert payload["pending_points"] == 50
    assert payload["completed"] is False
    assert payload["passed"] is None
    assert [section["code"] for section in payload["sections"]] == ["CO", "CE", "PE", "PO"]
    assert payload["sections"][0]["earned"] == 25
    assert payload["sections"][1]["earned"] == 25
    assert payload["sections"][2]["pending"] == 25
    assert all(item["status"] == "pending" for item in payload["sections"][2]["items"])


def test_exam_reports_wrong_answers(client):
    answers = dict(ALL_CORRECT)
    answers["d160-q01"] = "voie 3"
    answers["d160-q08"] = "faux"
    payload = client.post(
        "/api/curriculum/exam/submit", json={"day": 160, "answers": answers}
    ).json()

    assert payload["earned_points"] == 40
    co_items = {item["item_id"]: item for item in payload["sections"][0]["items"]}
    assert co_items["d160-q01"]["status"] == "wrong"
    assert co_items["d160-q01"]["awarded"] == 0
    assert co_items["d160-q01"]["expected"] == ["voie 5"]

    ce_items = {item["item_id"]: item for item in payload["sections"][1]["items"]}
    assert ce_items["d160-q08"]["status"] == "wrong"
    assert ce_items["d160-q09"]["status"] == "correct"


def test_exam_attempts_are_stored(client):
    client.post("/api/curriculum/exam/submit", json={"day": 160, "answers": ALL_CORRECT})
    payload = client.get("/api/curriculum/attempts", params={"day": 160}).json()
    # ten auto-graded items, the two written tasks stay pending
    assert payload["summary"]["attempts"] == 10
    assert payload["summary"]["correct"] == 10
    assert "d160-q11" not in payload["summary"]["items"]


def test_exam_accepts_partial_answers(client):
    payload = client.post(
        "/api/curriculum/exam/submit", json={"day": 160, "answers": {}}
    ).json()
    assert payload["earned_points"] == 0
    assert payload["completed"] is False
    assert all(item["status"] == "pending" for item in payload["sections"][3]["items"])

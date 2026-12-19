"""Levels, day completion (K13) and the gate between levels.

The pilot weeks 29 (days 141-145) and 32 (days 156-160) stand in for whole
levels: a small test level map is patched in so the gates can be exercised with
real, fully written content.
"""

from __future__ import annotations

import sqlite3
import uuid
from contextlib import closing
from pathlib import Path

import pytest
import yaml
from fastapi import FastAPI
from fastapi.testclient import TestClient

import db_curriculum
import db_exam_items
import db_levels
import db_srs
from core.config import settings
from routers import curriculum as curriculum_router_module
from routers import lessons as lessons_router_module
from routers import levels as levels_router_module
from routers import speaking as speaking_router_module
from services import curriculum_service, exam_items, levels, progress_sync
from services.stt import align_reference
from services.stt.models import SpokenWord, Transcription

TMP_DIR = Path(__file__).resolve().parent / "_tmp"
A21_DATA = (Path(__file__).resolve().parent.parent / "curriculum" / "exams" / "data" / "A2.1").as_posix()

#: T.1 = week 29 (days 141-145), T.2 = week 32 (days 156-160), T.3 = a week that is not written yet
WEEKS_DIR = Path(__file__).resolve().parent.parent / "curriculum" / "weeks"
UNWRITTEN_WEEK = next(
    week for week in range(1, 500) if not (WEEKS_DIR / f"Week_{week:02d}.md").exists()
)
TEST_LEVELS = [
    levels.Level("T.1", "Test one", 29, 29, "Level_T1"),
    levels.Level("T.2", "Test two", 32, 32, "Level_T2"),
    levels.Level("T.3", "Test three", UNWRITTEN_WEEK, UNWRITTEN_WEEK, "Level_T3"),
]


@pytest.fixture()
def db(monkeypatch):
    TMP_DIR.mkdir(exist_ok=True)
    db_file = TMP_DIR / f"levels_{uuid.uuid4().hex}.db"
    monkeypatch.setattr(settings, "DB_NAME", str(db_file))
    db_curriculum.init_tables(force=True)
    db_srs.init_tables(force=True)
    set_setting("dev_mode", "false")                    # creates app_settings like db_core does
    monkeypatch.setattr(levels, "load_levels", lambda: TEST_LEVELS)
    monkeypatch.setattr(levels, "EXAMS_DIR", TMP_DIR / f"exams_{uuid.uuid4().hex}")
    # T.1 and T.2 stand for levels whose papers are authored: an unauthored exam
    # cannot be passed, so it must not hold the next level (see blocking_level).
    levels.EXAMS_DIR.mkdir(parents=True, exist_ok=True)
    for code in ("Level_T1", "Level_T2"):
        (levels.EXAMS_DIR / f"{code}.yaml").write_text(f"level: {code[6:]}\nsections: []\n",
                                                       encoding="utf-8")
    yield db_file
    for leftover in TMP_DIR.glob(db_file.name + "*"):
        leftover.unlink(missing_ok=True)


@pytest.fixture()
def client(db):
    app = FastAPI()
    for module in (levels_router_module, curriculum_router_module, lessons_router_module,
                   speaking_router_module):
        app.include_router(module.router)
    return TestClient(app)


def set_setting(key: str, value: str) -> None:
    with closing(sqlite3.connect(settings.BASE_DIR / settings.DB_NAME)) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL, "
                     "updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        conn.execute("INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)", (key, value))
        conn.commit()


def graded_items(day: int):
    _doc, day_doc = curriculum_service.find_day(day)
    return [
        item for item in curriculum_service.collect_items(day_doc)
        if item["section"] in ("PRACTICE", "QUIZ")
    ]


def answer(day: int, item_id: str, correct: bool) -> None:
    db_curriculum.record_attempt(week=curriculum_service.day_to_week(day), day=day,
                                 item_id=item_id, correct=correct)


def complete_day(day: int, speaking: bool = True) -> None:
    """Do everything K13 asks of a lesson day."""
    for item in graded_items(day):
        if item["type"] in ("write_free", "speak_read"):
            continue
        answer(day, item["id"], True)
    _doc, day_doc = curriculum_service.find_day(day)
    if speaking and "SPEAKING" in day_doc["sections"]:
        db_curriculum.mark_day(day, db_curriculum.MARK_SPEAKING_DONE)


def complete_exam_day(day: int) -> None:
    db_curriculum.save_exam_result(week=curriculum_service.day_to_week(day), day=day, total_points=100,
                                   earned_points=40, pending_points=60, passed=None, completed=False,
                                   section_scores={}, answers={})


# -- generated level exams (phase 5.6) -----------------------------------------

#: two auto-graded sections, 20 points: enough to test pass/fail without an LLM
AUTO_SECTIONS = [
    {"code": "CO", "points": 10,
     "pools": [{"family": "listening", "type": "listen_mcq", "count": 2, "points": 5}]},
    {"code": "CE", "points": 10,
     "pools": [{"family": "reading", "type": "read_answer", "count": 2, "points": 5}]},
]


def write_test_exam(sections=None, total_points: int = 20, pass_rule=None) -> None:
    """Write ``Level_T1.yaml`` with generated sections over the real A2.1 data."""
    levels.EXAMS_DIR.mkdir(parents=True, exist_ok=True)
    spec = {
        "level": "T.1",
        "format": "test paper",
        "total_points": total_points,
        "pass": pass_rule or {"overall": 10, "per_section_min": 2},
        "data": A21_DATA,
        "sections": sections or AUTO_SECTIONS,
    }
    (levels.EXAMS_DIR / "Level_T1.yaml").write_text(
        yaml.safe_dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    exam_items.clear_cache()


def generated_paper(code: str = "T.1", attempt: int = 1, user_id: int = 1):
    """Build the paper server-side (the client only ever gets the public view)."""
    return exam_items.build_exam(
        code,
        attempt,
        exam_path=levels.exam_file(levels.get_level(code)),
        exclude=db_exam_items.recent_fingerprints(code, user_id),
    )


def correct_answers(paper) -> dict:
    return {
        item_id: (value[0] if isinstance(value, list) else value)
        for item_id, value in exam_items.paper_answers(paper).items()
    }


def complete_level() -> None:
    """Every lesson day of T.1 (week 29: days 141-145)."""
    for day in range(141, 146):
        complete_day(day)


def graded(score: float) -> dict:
    """A rubric result in the shape ``services.grading`` returns."""
    return {
        "correct": score >= 60,
        "almost_correct": False,
        "pending": False,
        "expected": [],
        "explanation": "",
        "feedback": "Graded by rubric.",
        "model_answer": "",
        "rubric": [],
        "details": {"score": score},
    }


def state(day: int):
    return levels.day_state(day, levels.Snapshot.load())


# -- settings persistence (regression) -----------------------------------------

def test_app_settings_are_persisted(db):
    """``set_app_setting`` once lost every write: it never committed."""
    import db_core
    db_core.set_app_setting("starting_level", "T.2")
    assert db_core.get_app_setting("starting_level") == "T.2"
    db_core.set_app_setting("starting_level", "T.1")
    assert db_core.get_app_setting("starting_level") == "T.1"


# -- level map ---------------------------------------------------------------

def test_real_level_map_matches_the_plan():
    spans = [(l.code, l.first_day, l.last_day) for l in levels_from_file()]
    assert spans == [
        ("A1.1", 1, 50), ("A1.2", 51, 100), ("A2.1", 101, 170), ("A2.2", 171, 240),
        ("B1.1", 241, 380), ("B1.2", 381, 520), ("B2.1", 521, 650), ("B2.2", 651, 780),
    ]


def levels_from_file():
    """Read the real levels.yaml (the ``db`` fixture patches load_levels away)."""
    import yaml
    data = yaml.safe_load(levels.LEVELS_FILE.read_text(encoding="utf-8"))
    return [levels.Level(e["code"], e["title"], e["weeks"][0], e["weeks"][1], e["exam"])
            for e in data["levels"]]


def test_real_levels_are_contiguous_and_cover_each_week_once():
    previous_last = 0
    for level in levels_from_file():
        assert level.first_week == previous_last + 1
        previous_last = level.last_week


def test_level_lookup(db):
    assert levels.level_of_day(141).code == "T.1"
    assert levels.level_of_day(160).code == "T.2"
    assert levels.level_of_day(999) is None
    assert levels.level_of_week(32).code == "T.2"
    with pytest.raises(levels.UnknownLevel):
        levels.get_level("Z9")


# -- day completion (K13) -----------------------------------------------------

def test_untouched_day_is_not_complete(db):
    day = state(141)
    assert day["written"] is True and day["completed"] is False
    assert day["items_attempted"] == 0 and day["speaking"] == "missing"


def test_unwritten_day_is_never_complete(db):
    day = UNWRITTEN_WEEK * 5
    assert state(day) == {"day": day, "written": False, "completed": False}


def test_complete_requires_every_item_attempted(db):
    items = [i for i in graded_items(141) if i["type"] not in ("write_free", "speak_read")]
    for item in items[:-1]:
        answer(141, item["id"], True)
    db_curriculum.mark_day(141, db_curriculum.MARK_SPEAKING_DONE)
    assert state(141)["completed"] is False
    answer(141, items[-1]["id"], True)
    assert state(141)["completed"] is True


def test_quiz_needs_seventy_percent(db):
    quiz = [i for i in graded_items(141) if i["section"] == "QUIZ"]
    assert len(quiz) == 7
    for item in graded_items(141):
        if item["section"] == "PRACTICE":
            answer(141, item["id"], True)
    db_curriculum.mark_day(141, db_curriculum.MARK_SPEAKING_DONE)

    for index, item in enumerate(quiz):          # 4 of 7 right = 57 %
        answer(141, item["id"], index < 4)
    low = state(141)
    assert low["quiz_correct"] == 4 and low["quiz_ok"] is False and low["completed"] is False

    answer(141, quiz[4]["id"], True)              # 5 of 7 = 71 %
    assert state(141)["completed"] is True


def test_speaking_done_skipped_or_missing(db):
    complete_day(141, speaking=False)
    assert state(141)["speaking"] == "missing" and state(141)["completed"] is False
    db_curriculum.mark_day(141, db_curriculum.MARK_SPEAKING_SKIPPED)
    skipped = state(141)
    assert skipped["speaking"] == "skipped" and skipped["completed"] is True   # no mic never blocks
    db_curriculum.mark_day(141, db_curriculum.MARK_SPEAKING_DONE)
    assert state(141)["speaking"] == "done"


def test_repeating_a_lesson_never_takes_progress_back(db):
    complete_day(141)
    assert state(141)["completed"] is True
    for item in graded_items(141):                # a sloppy second run: everything wrong
        answer(141, item["id"], False)
    assert state(141)["completed"] is True
    assert state(141)["quiz_correct"] == state(141)["quiz_total"]


def test_days_can_be_done_in_any_order_and_all_in_one_sitting(db):
    complete_day(143)                              # skipped 141 and 142 on purpose
    complete_day(145)
    complete_day(141)
    snap = levels.Snapshot.load()
    progress = levels.level_progress(levels.get_level("T.1"), snap)
    assert progress["completed_days"] == 3 and progress["remaining_days"] == 2
    assert [d["completed"] for d in levels.level_days(levels.get_level("T.1"), snap)] == \
        [True, False, True, False, True]


def test_exam_day_is_complete_once_submitted(db):
    assert state(160)["completed"] is False
    complete_exam_day(160)
    assert state(160)["completed"] is True and state(160)["exam_submitted"] is True


def test_progress_does_not_depend_on_dates(db):
    """Every attempt of a level made within one second still counts in full."""
    for day in range(141, 146):
        complete_day(day)
    assert levels.level_progress(levels.get_level("T.1"), levels.Snapshot.load())["percent"] == 100.0


# -- status and gate ---------------------------------------------------------

def statuses():
    return {c["code"]: (c["status"], c["blocked_by"]) for c in levels.overview()["levels"]}


def test_fresh_start_opens_the_first_level_and_gates_fully_written_ones(db):
    # T.1 and T.2 are fully written, T.3 is not -> T.2 waits for T.1, T.3 for T.1
    assert statuses() == {
        "T.1": ("available", None),
        "T.2": ("locked", "T.1"),
        "T.3": ("locked", "T.1"),
    }


def test_passing_a_level_opens_the_next_one(db):
    db_levels.record_exam("T.1", 70, True)
    assert statuses() == {
        "T.1": ("passed", None),
        "T.2": ("available", None),
        "T.3": ("locked", "T.2"),
    }


def test_failing_never_unlocks_and_a_pass_is_permanent(db):
    db_levels.record_exam("T.1", 30, False)
    assert statuses()["T.2"] == ("locked", "T.1")
    db_levels.record_exam("T.1", 80, True)
    db_levels.record_exam("T.1", 20, False)        # a later bad retake does not undo it
    row = db_levels.get_all()["T.1"]
    assert row["passed"] == 1 and row["attempts"] == 3 and row["best_score"] == 80
    assert statuses()["T.1"][0] == "passed"


def test_unwritten_levels_never_block(db):
    db_levels.record_exam("T.1", 70, True)
    db_levels.record_exam("T.2", 70, True)
    assert statuses()["T.3"] == ("available", None)


def test_levels_below_the_chosen_start_are_skipped_not_required(db):
    set_setting("starting_level", "T.2")
    assert statuses() == {
        "T.1": ("skipped", None),
        "T.2": ("available", None),
        "T.3": ("locked", "T.2"),
    }


def test_in_progress_once_a_day_is_attempted(db):
    answer(141, "d141-q01", True)
    assert statuses()["T.1"][0] == "in_progress"


def test_unwritten_lower_level_does_not_lock_the_pilot(db, monkeypatch):
    """The real situation: learner started at A1.2, only the A2.1 pilot exists."""
    monkeypatch.setattr(levels, "load_levels", lambda: levels_from_file())
    set_setting("starting_level", "A1.2")
    assert levels.blocking_level("A2.1", {}) is None
    levels.require_day_allowed(141)                 # does not raise


def test_a_level_without_an_authored_exam_does_not_block(db):
    """A finished level whose paper is missing cannot be passed: never a dead end."""
    (levels.EXAMS_DIR / "Level_T1.yaml").unlink()
    assert levels.blocking_level("T.2", {}) is None
    levels.require_day_allowed(156)                # does not raise
    (levels.EXAMS_DIR / "Level_T1.yaml").write_text("level: T.1\nsections: []\n",
                                                    encoding="utf-8")
    assert levels.blocking_level("T.2", {}) == "T.1"
    with pytest.raises(levels.LevelLocked):
        levels.require_day_allowed(156)


# -- overview ----------------------------------------------------------------

def test_overview_payload(db):
    complete_day(141)
    overview = levels.overview()
    assert overview["starting_level"] == "T.1" and overview["current_level"] == "T.1"
    first = overview["levels"][0]
    assert first["days"] == [141, 145] and first["weeks"] == [29, 29]
    assert first["progress"] == {"completed_days": 1, "total_days": 5, "written_days": 5,
                                 "remaining_days": 4, "percent": 20.0}
    assert first["fully_written"] is True
    assert first["exam"]["eligible"] is False and first["exam"]["remaining_days"] == 4
    assert overview["levels"][2]["fully_written"] is False


# -- HTTP: levels API ----------------------------------------------------------

def test_levels_endpoint(client):
    data = client.get("/api/levels").json()
    assert [l["code"] for l in data["levels"]] == ["T.1", "T.2", "T.3"]
    assert data["levels"][1]["status"] == "locked" and data["levels"][1]["blocked_by"] == "T.1"


def test_level_days_endpoint(client):
    complete_day(141)
    data = client.get("/api/levels/T.1/days").json()
    assert data["progress"]["completed_days"] == 1
    assert data["days"][0]["completed"] is True and data["days"][1]["completed"] is False
    locked = client.get("/api/levels/T.2/days")
    assert locked.status_code == 403 and locked.json()["detail"]["code"] == "level_locked"
    assert client.get("/api/levels/NOPE/days").status_code == 404


def test_start_level(client):
    assert client.post("/api/levels/T.1/start").json() == {"success": True, "current_level": "T.1"}
    refused = client.post("/api/levels/T.2/start")
    assert refused.status_code == 403 and refused.json()["detail"]["required"] == "T.1"
    assert client.post("/api/levels/NOPE/start").status_code == 404
    db_levels.record_exam("T.1", 70, True)
    assert client.post("/api/levels/T.2/start").status_code == 200
    assert levels.current_level() == "T.2"


def test_week_response_marks_completed_days(client):
    complete_day(142)
    days = {d["day"]: d for d in client.get("/api/curriculum/week/29").json()["days_detail"]}
    assert days[142]["completed"] is True and days[141]["completed"] is False
    assert days[141]["speaking"] == "missing" and days[142]["speaking"] == "done"


# -- HTTP: server-side lock -----------------------------------------------------

def test_locked_content_is_refused_everywhere(client):
    detail = lambda r: r.json()["detail"]
    for response in (
        client.get("/api/curriculum/day/156"),
        client.get("/api/curriculum/week/32"),
        client.get("/api/curriculum/exam/160"),
        client.post("/api/curriculum/check", json={"item_id": "d156-q01", "answer": "x"}),
        client.post("/api/curriculum/exam/submit", json={"day": 160, "answers": {}}),
        client.post("/api/lessons/load", json={"week": 32, "day": 156}),
        client.post("/api/curriculum/day/156/speaking-skip"),
    ):
        assert response.status_code == 403, response.request.url
        assert detail(response)["code"] == "level_locked" and detail(response)["required"] == "T.1"
    assert db_curriculum.attempt_rows() == []       # nothing was stored behind the lock


def test_open_level_content_is_served_and_unlocks_after_passing(client):
    assert client.get("/api/curriculum/day/141").status_code == 200
    assert client.get("/api/curriculum/week/29").status_code == 200
    assert client.post("/api/lessons/load", json={"week": 29, "day": 141}).status_code == 200
    assert client.get("/api/curriculum/day/156").status_code == 403
    db_levels.record_exam("T.1", 70, True)
    assert client.get("/api/curriculum/day/156").status_code == 200


def test_any_day_of_an_open_level_opens_in_any_order(client):
    for day in (145, 143, 141, 144, 142):
        assert client.get(f"/api/curriculum/day/{day}").status_code == 200


# -- HTTP: level exam gate -------------------------------------------------------

def test_exam_is_refused_until_every_day_is_complete(client):
    complete_day(141)
    response = client.get("/api/levels/T.1/exam")
    assert response.status_code == 403
    assert response.json()["detail"] == {
        "code": "days_incomplete", "remaining": 4, "total": 5,
        "message": "4 of 5 lesson days are still open.",
    }


def test_exam_opens_when_the_last_day_is_completed(client):
    (levels.EXAMS_DIR / "Level_T1.yaml").unlink()       # not authored yet
    for day in range(141, 145):
        complete_day(day)
    assert client.get("/api/levels/T.1/exam").json()["detail"]["remaining"] == 1
    complete_day(145)
    unavailable = client.get("/api/levels/T.1/exam")                 # complete, but not authored
    assert unavailable.status_code == 404 and unavailable.json()["detail"]["code"] == "exam_unavailable"

    levels.EXAMS_DIR.mkdir(parents=True, exist_ok=True)
    (levels.EXAMS_DIR / "Level_T1.yaml").write_text("sections: []\n", encoding="utf-8")
    broken = client.get("/api/levels/T.1/exam")
    assert broken.status_code == 409
    assert broken.json()["detail"]["code"] == "exam_incomplete"

    write_test_exam()
    ok = client.get("/api/levels/T.1/exam")
    assert ok.status_code == 200 and ok.json()["code"] == "T.1"
    assert client.get("/api/levels").json()["levels"][0]["exam"] == {
        "eligible": True, "remaining_days": 0, "available": True,
        "attempts": 0, "best_score": None, "passed_at": None,
    }


def test_locked_level_exam_reports_the_lock_first(client):
    response = client.get("/api/levels/T.2/exam")
    assert response.status_code == 403 and response.json()["detail"]["code"] == "level_locked"


def test_completion_cannot_be_set_by_the_client(client):
    """There is no endpoint that marks a day complete; only evidence moves progress."""
    for method, url in (("post", "/api/levels/T.1/complete"), ("post", "/api/curriculum/day/141/complete"),
                        ("put", "/api/levels/T.1/progress")):
        assert getattr(client, method)(url, json={"completed": True}).status_code in (404, 405)
    assert levels.level_progress(levels.get_level("T.1"), levels.Snapshot.load())["completed_days"] == 0


# -- speaking evidence ------------------------------------------------------------

class FakeSTT:
    low_confidence = 0.8

    def __init__(self, text: str = "Bonjour"):
        self.text = text
        self.words = [SpokenWord(w, 0.0, 0.3, 0.99) for w in text.split()]

    async def transcribe(self, audio):
        return Transcription(text=self.text, language="fr", language_probability=0.99,
                             duration=1.0, words=self.words)

    async def check_reading(self, audio, reference, low_confidence=None):
        return align_reference(reference, self.words, self.low_confidence)


def post_recording(client, url, day=None, reference=None):
    data = {}
    if day is not None:
        data["day"] = str(day)
    if reference:
        data["reference"] = reference
    return client.post(url, files={"file": ("r.webm", b"fake", "audio/webm")}, data=data)


def test_scored_recording_counts_as_speaking_for_that_day(client, monkeypatch):
    monkeypatch.setattr(speaking_router_module, "get_stt_service", lambda: FakeSTT("Bonjour tout le monde"))
    assert post_recording(client, "/api/audio/transcribe", day=141).status_code == 200
    assert db_curriculum.day_marks()[141] == {db_curriculum.MARK_SPEAKING_DONE}

    assert post_recording(client, "/api/speaking/reading-check", day=142,
                          reference="Bonjour tout le monde").status_code == 200
    assert db_curriculum.MARK_SPEAKING_DONE in db_curriculum.day_marks()[142]


def test_recording_without_a_day_or_without_speech_counts_for_nothing(client, monkeypatch):
    monkeypatch.setattr(speaking_router_module, "get_stt_service", lambda: FakeSTT("Bonjour"))
    post_recording(client, "/api/audio/transcribe")
    monkeypatch.setattr(speaking_router_module, "get_stt_service", lambda: FakeSTT(""))
    post_recording(client, "/api/audio/transcribe", day=141)        # silence
    assert db_curriculum.day_marks() == {}


def test_speaking_skip_endpoint(client):
    assert client.post("/api/curriculum/day/141/speaking-skip").json() == {"day": 141, "speaking": "skipped"}
    assert state(141)["speaking"] == "skipped"
    # 403 once the curriculum is fully written (the level is not open yet), 404 while the week does not exist.
    assert client.post(f"/api/curriculum/day/{UNWRITTEN_WEEK * 5}/speaking-skip").status_code in (403, 404)
    db_levels.record_exam("T.1", 70, True)                           # open T.2 (day 160 is an exam day)
    assert client.post("/api/curriculum/day/160/speaking-skip").status_code == 400


# -- HTTP: generated level exam and its submission (phase 5.5 + 5.6) -------------

def test_generated_exam_hides_answers_and_uses_the_attempt_seed(client):
    complete_level()
    write_test_exam()
    body = client.get("/api/levels/T.1/exam").json()

    assert body["attempt"] == 1 and body["seed"] == "T.1:1"
    assert [section["code"] for section in body["sections"]] == ["CO", "CE"]
    assert body["total_points"] == 20
    items = [item for section in body["sections"] for item in section["items"]]
    assert len(items) == 4 and all(item["id"].startswith("T.1-a1-") for item in items)
    assert all("answer" not in item and "model_answer" not in item for item in items)
    assert "fingerprints" not in body


def test_passing_the_level_exam_opens_the_next_level(client):
    complete_level()
    write_test_exam()
    paper = generated_paper()

    response = client.post(
        "/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": correct_answers(paper)}
    )
    body = response.json()

    assert response.status_code == 200
    assert body["completed"] is True and body["passed"] is True
    assert body["earned_points"] == 20
    assert body["level_progress"]["attempts"] == 1
    assert body["level_progress"]["passed"] == 1
    assert body["advanced_to"] == "T.2" and body["current_level"] == "T.2"
    assert client.get("/api/curriculum/day/156").status_code == 200

    card = client.get("/api/levels").json()["levels"][0]
    assert card["status"] == "passed" and card["exam"]["best_score"] == 20


def test_failing_the_level_exam_counts_an_attempt_and_keeps_the_lock(client):
    complete_level()
    write_test_exam()

    body = client.post("/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": {}}).json()

    assert body["completed"] is True and body["passed"] is False
    assert body["earned_points"] == 0
    assert body["level_progress"]["attempts"] == 1
    assert "advanced_to" not in body
    assert body["current_level"] == "T.1"
    assert client.get("/api/curriculum/day/156").status_code == 403
    assert client.post("/api/levels/T.2/start").status_code == 403
    assert client.get("/api/levels/T.1/exam").json()["attempt"] == 2


def test_a_half_graded_exam_does_not_count_as_an_attempt(client):
    complete_level()
    write_test_exam([
        {"code": "CO", "points": 10,
         "pools": [{"family": "listening", "type": "listen_mcq", "count": 2, "points": 5}]},
        {"code": "PO", "points": 10,
         "items": [{
             "type": "write_free", "skill": "speaking", "points": 10,
             "prompt": "Parlez de vos projets pour l'année prochaine.",
             "rubric": ["task", "grammar"],
             "model_answer": "L'année prochaine, je partirai en France.",
         }]},
    ])

    body = client.post(
        "/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": correct_answers(generated_paper())}
    ).json()

    assert body["completed"] is False and body["passed"] is None
    assert body["pending_points"] == 10
    assert body["level_progress"]["attempts"] == 0
    assert body["current_level"] == "T.1"
    assert db_exam_items.history("T.1") == {}
    # the same paper is served again: the attempt number did not move
    assert client.get("/api/levels/T.1/exam").json()["seed"] == "T.1:1"


def test_production_items_are_graded_by_the_rubric_when_the_llm_answers(client, monkeypatch):
    complete_level()
    write_test_exam([
        {"code": "CO", "points": 10,
         "pools": [{"family": "listening", "type": "listen_mcq", "count": 2, "points": 5}]},
        {"code": "PO", "points": 10,
         "items": [{
             "type": "write_free", "skill": "speaking", "points": 10,
             "prompt": "Parlez de vos projets pour l'année prochaine.",
             "rubric": ["task", "grammar"],
             "model_answer": "L'année prochaine, je partirai en France.",
         }]},
    ])
    monkeypatch.setattr(
        levels_router_module, "_grade_open_item",
        lambda item, answer, level="": graded(80),
    )

    answers = correct_answers(generated_paper())
    body = client.post("/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": answers}).json()

    assert body["completed"] is True
    po = {section["code"]: section for section in body["sections"]}["PO"]
    assert po["earned"] == 8.0 and po["items"][0]["status"] == "correct"
    assert body["passed"] is True and body["advanced_to"] == "T.2"


def test_retake_uses_different_items(client):
    complete_level()
    write_test_exam()

    first = generated_paper()
    client.post("/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": {}})      # a completed fail
    second = generated_paper(attempt=2)

    assert second["seed"] == "T.1:2"
    assert not set(first["fingerprints"].values()) & set(second["fingerprints"].values())
    served = client.get("/api/levels/T.1/exam").json()
    assert served["seed"] == "T.1:2" and served["attempt"] == 2


def test_old_paper_and_duplicate_submission_do_not_consume_a_retake(client):
    complete_level()
    write_test_exam()
    url = "/api/levels/T.1/exam/submit"
    answers = correct_answers(generated_paper())
    assert client.post(url, json={"answers": answers}).status_code == 422
    assert client.post(url, json={"attempt": 1, "answers": {}}).status_code == 200
    for attempt, code in [(1, "stale_attempt"), (2, "wrong_paper")]:
        response = client.post(url, json={"attempt": attempt, "answers": answers})
        assert response.status_code == 409
        assert response.json()["detail"]["code"] == code
    assert db_levels.get_all()["T.1"]["attempts"] == 1
    assert db_exam_items.attempt_numbers("T.1") == [1]


def test_level_exam_rolls_back_every_write_on_late_failure(client, monkeypatch):
    complete_level()
    write_test_exam()

    def fail_after_writes(*args, **kwargs):
        raise sqlite3.OperationalError("simulated failure")

    monkeypatch.setattr(levels, "advance_after_pass", fail_after_writes)
    response = client.post("/api/levels/T.1/exam/submit", json={
        "attempt": 1, "answers": correct_answers(generated_paper()),
    })
    assert response.status_code == 503
    assert db_curriculum.get_attempts(day=0) == []
    assert db_curriculum.latest_level_result("T.1") is None
    assert db_levels.get_all() == {}
    assert db_exam_items.history("T.1") == {}
    assert levels.current_level() == "T.1"


def test_level_exam_rechecks_attempt_when_grading_finishes(client, monkeypatch):
    complete_level()
    write_test_exam()
    grade = levels_router_module.exam_grading.grade_exam

    def finish_in_other_tab(*args, **kwargs):
        result = grade(*args, **kwargs)
        db_levels.record_exam("T.1", 0, False)
        return result

    monkeypatch.setattr(levels_router_module.exam_grading, "grade_exam", finish_in_other_tab)
    response = client.post("/api/levels/T.1/exam/submit", json={
        "attempt": 1, "answers": correct_answers(generated_paper()),
    })
    assert response.status_code == 409
    assert db_levels.get_all()["T.1"]["attempts"] == 1
    assert db_curriculum.latest_level_result("T.1") is None


def test_level_exam_submit_is_gated_like_the_paper(client):
    assert client.post("/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": {}}).status_code == 403

    complete_level()
    write_test_exam()
    locked = client.post("/api/levels/T.2/exam/submit", json={"attempt": 1, "answers": {}})
    assert locked.status_code == 403 and locked.json()["detail"]["code"] == "level_locked"
    assert client.post("/api/levels/NOPE/exam/submit", json={"attempt": 1}).status_code == 404


def test_level_exam_result_is_stored_and_spares_lesson_days(client):
    complete_level()
    write_test_exam()
    client.post(
        "/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": correct_answers(generated_paper())}
    )

    stored = db_curriculum.latest_level_result("T.1")
    assert stored["level_code"] == "T.1" and stored["day"] == 0 and stored["week"] == 0
    assert stored["total_points"] == 20 and stored["earned_points"] == 20
    assert stored["passed"] is True and stored["completed"] is True
    assert db_curriculum.exam_days() == set()


def test_review_never_pulls_the_active_level_back(client):
    complete_level()
    write_test_exam()
    client.post(
        "/api/levels/T.1/exam/submit", json={"attempt": 1, "answers": correct_answers(generated_paper())}
    )
    assert levels.current_level() == "T.2"

    retake = generated_paper(attempt=2)
    body = client.post(
        "/api/levels/T.1/exam/submit", json={"attempt": retake["attempt"], "answers": correct_answers(retake)}
    ).json()

    assert body["passed"] is True and body["advanced_to"] is None
    assert body["current_level"] == "T.2"
    assert body["level_progress"]["attempts"] == 2


def test_a_quota_that_the_data_cannot_fill_is_reported(client):
    complete_level()
    write_test_exam(
        [{"code": "CO", "points": 20,
          "pools": [{"family": "listening", "type": "true_false", "count": 4, "points": 5}]}],
        total_points=20,
    )

    response = client.get("/api/levels/T.1/exam")
    assert response.status_code == 409
    detail = response.json()["detail"]
    assert detail["code"] == "exam_incomplete"
    assert detail["family"] == "listening" and detail["needed"] == 4 and detail["found"] == 0


def test_a_counted_level_exam_requests_one_checkpoint(client, monkeypatch):
    calls = []
    monkeypatch.setattr(progress_sync, "level_exam_done", lambda *args: calls.append(args))
    complete_level()
    write_test_exam()

    client.post("/api/levels/T.1/exam/submit",
                json={"attempt": 1, "answers": correct_answers(generated_paper())})

    assert len(calls) == 1 and calls[0][:2] == ("T.1", True)


def test_a_pending_level_exam_requests_no_checkpoint(client, monkeypatch):
    calls = []
    monkeypatch.setattr(progress_sync, "level_exam_done", lambda *args: calls.append(args))
    complete_level()
    write_test_exam([
        {"code": "CO", "points": 10,
         "pools": [{"family": "listening", "type": "listen_mcq", "count": 2, "points": 5}]},
        {"code": "PO", "points": 10,
         "items": [{"type": "write_free", "skill": "speaking", "points": 10,
                    "prompt": "Parlez de vos projets.", "rubric": ["task"],
                    "model_answer": "Je partirai en France."}]},
    ])

    body = client.post("/api/levels/T.1/exam/submit",
                       json={"attempt": 1, "answers": correct_answers(generated_paper())}).json()

    assert body["completed"] is False and calls == []

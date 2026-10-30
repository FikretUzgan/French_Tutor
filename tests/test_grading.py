"""Rubric grading tests with fake LLM clients (no network)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from services import grading, llm


class FakeCompletions:
    def __init__(self, contents):
        self.contents = list(contents)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        content = self.contents.pop(0) if self.contents else ""
        payload = {"choices": [{"message": {"content": content}}]}
        return SimpleNamespace(model_dump=lambda: payload)


class FakeClient:
    def __init__(self, contents):
        self.chat = SimpleNamespace(completions=FakeCompletions(contents))


def _graded(score, criteria=None, **extra):
    payload = {
        "score": score,
        "criteria": criteria or {"task": 20, "grammar": 20, "vocabulary": 20, "coherence": 20},
        "feedback": "Nice work, watch the agreement.",
        "errors": [{"wrong": "je suis allé", "right": "je suis allée", "why": "agreement"}],
    }
    payload.update(extra)
    return json.dumps(payload, ensure_ascii=False)


# -- writing ----------------------------------------------------------------


def test_grade_writing_marks_a_high_score_correct():
    client = FakeClient([_graded(85)])
    result = grading.grade_writing(
        prompt="Write three sentences about the future.",
        answer="Demain, je partirai. Je te promets de venir.",
        level="A2",
        model_answer="Demain, je partirai.",
        explanation="Futur simple",
        client=client,
    )

    assert result["correct"] is True
    assert result["almost_correct"] is False
    assert result["pending"] is False
    assert result["details"]["score"] == 85.0
    assert result["rubric"] == list(grading.DEFAULT_WRITING_CRITERIA)
    assert result["details"]["errors"][0]["right"] == "je suis allée"
    assert result["explanation"] == "Futur simple"

    system = client.chat.completions.requests[0]["messages"][1]["content"]
    assert "A2" in system
    assert "Return only the JSON object" in system


def test_grade_writing_maps_mid_scores_to_almost_correct():
    client = FakeClient([_graded(50)])
    result = grading.grade_writing(prompt="p", answer="a", client=client)
    assert result["correct"] is False
    assert result["almost_correct"] is True


def test_grade_writing_fails_a_low_score():
    client = FakeClient([_graded(20)])
    result = grading.grade_writing(prompt="p", answer="a", client=client)
    assert result["correct"] is False
    assert result["almost_correct"] is False


def test_grade_writing_honours_the_item_criteria():
    client = FakeClient([_graded(70, criteria={"task": 15, "grammar": 15})])
    result = grading.grade_writing(prompt="p", answer="a", criteria=["task", "grammar"], client=client)
    assert result["rubric"] == ["task", "grammar"]
    assert set(result["details"]["criteria"]) == {"task", "grammar"}

    schema = json.loads(client.chat.completions.requests[0]["messages"][0]["content"].split("\n", 1)[1])
    assert schema["properties"]["criteria"]["properties"]["task"]["maximum"] == 50


def test_grade_writing_rejects_out_of_range_scores():
    """A score above 100 breaks the schema, so the model is asked again."""
    client = FakeClient([
        _graded(140, criteria={"task": 90, "grammar": 90, "vocabulary": 90, "coherence": 90}),
        _graded(96, criteria={"task": 24, "grammar": 24, "vocabulary": 24, "coherence": 24}),
    ])
    result = grading.grade_writing(prompt="p", answer="a", client=client)
    assert result["details"]["score"] == 96.0
    assert result["details"]["criteria"]["task"] == 24.0
    assert len(client.chat.completions.requests) == 2


def test_grade_writing_retries_when_the_model_breaks_the_schema():
    client = FakeClient(['{"feedback": "no score"}', _graded(75)])
    result = grading.grade_writing(prompt="p", answer="a", client=client)
    assert result["details"]["score"] == 75.0
    assert len(client.chat.completions.requests) == 2


# -- speaking ---------------------------------------------------------------


def test_grade_speaking_uses_the_transcript_and_accuracy():
    client = FakeClient([_graded(72, criteria={"task": 18, "range": 18, "accuracy": 18, "coherence": 18})])
    result = grading.grade_speaking(
        prompt="Talk about your weekend.",
        transcript="Samedi j'ai vu mes amis et nous avons mangé.",
        level="A2.2",
        accuracy=0.9,
        reference="Samedi, j'ai vu mes amis.",
        client=client,
    )

    assert result["pending"] is False
    assert result["details"]["accuracy"] == 0.9
    assert result["correct"] is True  # 72/100 clears the 60% bar

    user = client.chat.completions.requests[0]["messages"][-1]["content"]
    assert "90%" in user
    assert "Samedi" in user


# -- homework ---------------------------------------------------------------


def _homework(score, passed, **extra):
    payload = {
        "score": score,
        "passed": passed,
        "grammar_feedback": "Watch the passé composé agreement.",
        "vocabulary_feedback": "Good range.",
        "overall_feedback": "Solid effort.",
        "corrections": [
            {"wrong": "j'ai allé", "right": "je suis allé", "why": "auxiliary"},
            {"wrong": "beaucoup des", "right": "beaucoup de", "why": "quantifier"},
        ],
    }
    payload.update(extra)
    return json.dumps(payload, ensure_ascii=False)


def test_review_homework_returns_grades_for_the_database():
    client = FakeClient([_homework(78, True)])
    review = grading.review_homework(prompt="Write 60 words.", text="Mon texte.", level="A2", client=client)

    assert review["text_score"] == 78.0
    assert review["passed"] is True
    assert review["grammar_feedback"].startswith("Watch")
    assert len(review["corrections"]) == 2
    assert review["audio_score"] is None


def test_review_homework_refuses_to_pass_a_weak_text():
    client = FakeClient([_homework(35, True)])
    review = grading.review_homework(prompt="p", text="t", client=client)
    assert review["passed"] is False


def test_review_homework_tolerates_a_schema_quibble():
    client = FakeClient([_homework(80, True, corrections="not a list"), _homework(80, True)])
    review = grading.review_homework(prompt="p", text="t", client=client)
    assert review["passed"] is True


# -- role-play --------------------------------------------------------------


def test_roleplay_reply_returns_plain_text():
    client = FakeClient(["Et toi, où habiteras-tu ?"])
    reply = grading.roleplay_reply(
        scenario="Time capsule",
        ai_role="Marie",
        goals=["talk about work"],
        message="J'habiterai à Lyon.",
        level="A2",
        client=client,
    )
    assert reply == "Et toi, où habiteras-tu ?"
    system = client.chat.completions.requests[0]["messages"][0]["content"]
    assert "Marie" in system
    assert "Never switch to English" in system


def test_roleplay_reply_keeps_the_last_twelve_turns():
    client = FakeClient(["ok"])
    history = [{"role": "user" if index % 2 else "ai", "content": f"turn {index}"} for index in range(30)]
    grading.roleplay_reply(
        scenario="s", ai_role="a", history=history, message="now", client=client
    )
    messages = client.chat.completions.requests[0]["messages"]
    assert messages[0]["role"] == "system"
    assert len(messages) == 1 + 12 + 1
    assert messages[-1]["content"] == "now"


def test_roleplay_feedback_caps_corrections_at_three():
    payload = {
        "summary": "Good exchange.",
        "corrections": [
            {"wrong": f"w{index}", "right": f"r{index}", "why": "x"} for index in range(5)
        ],
        "tip": "Slow down.",
        "score": 74,
    }
    client = FakeClient([json.dumps(payload)])
    review = grading.roleplay_feedback(scenario="s", history=[{"role": "user", "content": "hi"}], client=client)

    assert len(review["corrections"]) == grading.MAX_CORRECTIONS
    assert review["score"] == 74.0
    assert review["tip"] == "Slow down."


# -- degradation ------------------------------------------------------------


def test_grading_requires_a_key_when_no_client_is_injected():
    with pytest.raises(llm.LLMNotConfigured):
        grading.grade_writing(prompt="p", answer="a")


def test_level_guidance_falls_back_gracefully():
    assert "A2.2" in grading.level_guidance("a2.2")
    assert "A2" in grading.level_guidance("A2")
    assert "A2" in grading.level_guidance(None)
    assert "A2" in grading.level_guidance("nonsense")

def test_writing_prompt_no_longer_carries_the_model_answer():
    """The reference answer used to bias the reply; it is display-only now."""
    client = FakeClient([_graded(80)])
    grading.grade_writing(
        prompt="p", answer="Mon texte.", model_answer="Un modele complet.", client=client
    )
    user = client.chat.completions.requests[0]["messages"][-1]["content"]
    assert "Un modele complet." not in user


def test_grade_writing_falls_back_to_two_steps():
    """A looping full-schema request falls back to assessment + minimal JSON."""

    class Flaky(FakeCompletions):
        def create(self, **kwargs):
            self.requests.append(kwargs)
            if len(self.requests) <= 2:  # the full-schema path gives up
                raise ValueError("Error code: 500 - empty response content")
            if len(self.requests) == 3:  # prose assessment of the whole text
                content = "The task is done. Watch the agreement in 'je suis allé'. Model: Je suis allée."
            else:  # minimal JSON verdict
                content = json.dumps(
                    {"score": 70, "criteria": {"task": 36, "grammar": 34}, "feedback": "Good effort."}
                )
            payload = {"choices": [{"message": {"content": content}}]}
            return SimpleNamespace(model_dump=lambda: payload)

    completions = Flaky([])
    client = type("C", (), {"chat": SimpleNamespace(completions=completions)})()

    long_answer = "Nous avons visité le musée et nous avons beaucoup aimé le quartier. " * 40
    result = grading.grade_writing(prompt="p", answer=long_answer, client=client)

    assert result["details"]["score"] == 70.0
    assert list(result["details"]["criteria"]) == ["task", "grammar"]
    assert "The task is done." in result["feedback"]
    assert "Independent assessment of the full text" in completions.requests[-1]["messages"][-1]["content"]


# -- reasoning budget -------------------------------------------------------


def _request_schema(request):
    return json.loads(request["messages"][0]["content"].split("\n\n", 1)[1])


def test_full_grading_calls_skip_hidden_thinking_and_reason_in_analysis():
    """Hidden thinking ate the token budget; grading reasons in a visible field."""
    writing = FakeClient([_graded(85)])
    grading.grade_writing(prompt="p", answer="Demain, je partirai.", client=writing)
    homework = FakeClient([_homework(78, True)])
    grading.review_homework(prompt="p", text="Mon texte.", client=homework)

    for client in (writing, homework):
        request = client.chat.completions.requests[0]
        assert request["reasoning_effort"] == "none"
        assert request["max_tokens"] == grading.GRADING_MAX_TOKENS
        schema = _request_schema(request)
        assert next(iter(schema["properties"])) == "analysis"  # written before the score
        assert "analysis" not in schema["required"]  # optional: omitting it is no retry
        assert "Fill 'analysis' FIRST" in request["messages"][1]["content"]


def test_a_reply_without_analysis_is_still_graded():
    client = FakeClient([_homework(70, True)])  # no "analysis" key
    review = grading.review_homework(prompt="p", text="t", client=client)
    assert review["text_score"] == 70.0
    assert len(client.chat.completions.requests) == 1


def test_fallback_prompts_do_not_ask_for_analysis():
    """The minimal schemas have no analysis field, so the prompt must not ask for one."""
    messages = grading._writing_messages(
        prompt="p", answer="a", level="A2", criteria=("task",), analysis=False
    )
    assert "analysis" not in messages[0]["content"]


def test_exam_speaking_task_is_graded_against_the_model_answer(monkeypatch):
    """A PO task's ``audio`` is the examiner's question; the reference is the model answer."""
    from services import exam_grading

    seen = {}
    monkeypatch.setattr(llm, "is_configured", lambda: True)
    monkeypatch.setattr(grading, "grade_speaking", lambda **kwargs: seen.update(kwargs) or {"score": 1})
    item = {
        "type": "speak_read",
        "prompt": "Entretien dirigé",
        "audio": "Vous pouvez vous présenter ?",
        "answer": ["Je m'appelle Selim."],
        "rubric": ["task", "range"],
    }
    exam_grading.grade_open_item(item, "Je suis Selim.", level="A1")
    assert seen["reference"] == "Je m'appelle Selim."
    assert seen["criteria"] == ["task", "range"]

    exam_grading.grade_open_item({"type": "speak_read", "prompt": "Lisez", "audio": "Bonjour."}, "Bonjour")
    assert seen["reference"] == "Bonjour."

"""Live end-to-end check of the Faz 3 wiring against a running server."""

import json
import time

import httpx

BASE = "http://127.0.0.1:8021"
client = httpx.Client(base_url=BASE, timeout=180)

print("health:", client.get("/api/health").json())


def check(item_id, answer, tries=3):
    for attempt in range(tries):
        response = client.post(
            "/api/curriculum/check",
            json={"item_id": item_id, "answer": answer, "record": False},
        )
        body = response.json()
        if not body.get("grading_error"):
            return body
        print(f"  attempt {attempt + 1} grading_error: {body['grading_error'][:60]}")
        time.sleep(2)
    return body


print("\n== write_free (day 145, practice) ==")
body = check(
    "d145-p12",
    "L'annee prochaine, je partirai en France. Je te promets que je t'aiderai samedi. "
    "J'apprendrai l'espagnol l'annee prochaine.",
)
print("pending:", body.get("pending"), "| correct:", body.get("correct"), "| graded_by:", body.get("graded_by"))
print("score:", (body.get("details") or {}).get("score"), "| rubric:", body.get("rubric"))
print("feedback:", body.get("feedback"))
print("criteria:", (body.get("details") or {}).get("criteria"))

print("\n== exam submit (day 160, PE + PO graded) ==")
exam = client.get("/api/curriculum/exam/160").json()
answers = {}
for section in exam["sections"]:
    for item in section["items"]:
        if item["type"] in {"write_free", "speak_read"}:
            answers[item["id"]] = (
                "Bonjour Julie, merci beaucoup pour ton invitation ! Malheureusement, je ne pourrai pas venir "
                "samedi : je serai a Ankara pour le mariage de mon cousin. J'aimerais beaucoup feter tes 30 ans "
                "avec toi. Es-tu libre le week-end suivant ? On pourrait dejeuner ensemble et je t'apporterai ton cadeau. Bises, Selim"
            )
            continue
        expected = item.get("answer")
        answers[item["id"]] = expected[0] if isinstance(expected, list) and expected else expected

result = client.post(
    "/api/curriculum/exam/submit", json={"day": 160, "answers": answers, "record": False}
).json()
print("completed:", result["completed"], "| passed:", result["passed"])
print("earned:", result["earned_points"], "/", result["total_points"], "| pending:", result["pending_points"])
for section in result["sections"]:
    print(f"  {section['code']}: earned={section['earned']} pending={section['pending']}")
print("grading_error:", result.get("grading_error"))

print("\n== homework submit (v3-d141) ==")
hw = client.post(
    "/api/homework/submit",
    json={
        "lesson_id": "v3-d141",
        "homework_text": "La semaine prochaine, je partirai a Lyon avec ma famille. Nous visiterons le vieux "
        "quartier et nous mangerons dans un bon restaurant. Je prendrai beaucoup de photos.",
        "user_id": 1,
    },
).json()
print("status:", hw["status"], "| pending:", hw["feedback"].get("pending"))
print("score:", hw["feedback"].get("text_score"), "| passed:", hw["feedback"].get("passed"))
print("overall:", hw["feedback"].get("overall_feedback"))

print("\n== role-play turn ==")
rp = client.post(
    "/api/speaking/roleplay",
    json={
        "scenario": "Time capsule: your life in five years",
        "ai_role": "Marie, a friend recording a time-capsule video",
        "message": "J'habiterai a Istanbul et je travaillerai dans une banque.",
        "level": "A2",
    },
)
print("status:", rp.status_code, "| reply:", (rp.json().get("reply") or "")[:160])

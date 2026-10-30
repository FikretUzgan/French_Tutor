"""Retry the exam submission until the gateway grades PE/PO (bounded)."""

import time

import httpx

BASE = "http://127.0.0.1:8021"
client = httpx.Client(base_url=BASE, timeout=240)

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

for attempt in range(1, 4):
    result = client.post(
        "/api/curriculum/exam/submit", json={"day": 160, "answers": answers, "record": False}
    ).json()
    print(f"attempt {attempt}: completed={result['completed']} passed={result['passed']} "
          f"earned={result['earned_points']} pending={result['pending_points']}")
    for section in result["sections"]:
        print(f"   {section['code']}: earned={section['earned']} pending={section['pending']}")
    if result["completed"]:
        break
    time.sleep(3)

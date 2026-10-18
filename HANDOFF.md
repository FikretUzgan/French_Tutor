# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 12. Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing) in the v3 format: **weeks 1–48 written** (blocks 1–12 complete, the whole A2 stage included).
- Active vocabulary: **1200 course words** (`v0001–v1200`); the next free id is **v1201**. Block 13 owns `v1201–v1300`.
- Last commit: `git log -1` (this file is committed with the current state).
- Quality gate: `python tools/validate_curriculum.py` → **48 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Day payloads for days 1–240 and the exams on days 20/40/60/80/100/120/140/160/180/200/220/240 load through `services.curriculum_service` without errors (100 points, CO/CE/PE/PO, 12 items).
- Level gate: A1.1, A1.2 and A2.1 lessons are complete; **A2.1 has an authored exam**, A2.2 lessons are complete but `Level_A22.yaml` does not exist yet. Missing exam files: `Level_A11.yaml`, `Level_A12.yaml`, `Level_A22.yaml` (+ their `data/` folders).

## Paused at

Block 12 is complete: week 45 (passé composé vs imparfait in narration), week 46 (futur simple vs futur proche, conditionnel and pronouns in conversation), week 47 (the four DELF A2 papers) and week 48 (revision method, block review, **DELF A2 mock on day 240**).

## Next work

1. **Block 13 (weeks 49–52, days 241–260)** — plus-que-parfait (form and use); story connectors (`au moment où`, `pendant que`, `alors`, `finalement`, `avant de` + infinitive, `après avoir` + participle); `dont`, `ce qui` / `ce que`; integrated detailed narration + block review (day 259) + exam (day 260).
2. **Block 14 (weeks 53–56)** — `si + imparfait → conditionnel`, imagining and advice; demonstrative pronouns (`celui de/qui/que`, `-ci/-là`) and possessive pronouns (`le mien`…); block review + exam (day 280).
3. **Blocks 15–16 (weeks 57–64)** — subjunctive present (formation, irregulars, `vouloir/souhaiter que`, feelings, doubt, opinion with subjunctive), cause and consequence, opinion essay; block exams on days 300 and 320.
4. Missing level exams: `Level_A11.yaml`, `Level_A12.yaml`, `Level_A22.yaml` (+ `curriculum/exams/data/…`). The gate binds automatically once a file exists.

## Known deviations accepted in review

- **Week 46 anticipates `si + imparfait → conditionnel`**, which the framework assigns to week 53. Both tenses are already taught (imparfait week 21, conditionnel week 31) and the polite-hypothesis formula is standard at late A2, so it stays; week 53 will re-teach it systematically together with `si + il → s'il`. Vocabulary and ids are unaffected.
- Week 48 day 240 is labelled "DELF A2 mock" (the framework's name for the level's real mock) while blocks 9–11 use "DELF A2 mini".

## Rules that keep continuity

- **5 active words per day**, ids sequential and block-based: block N → `v{(N-1)*100+1}`…`v{N*100}` (the validator enforces the exact ids per day). 1–3 `role: receptive` entries per day are allowed after the active ones.
- **Never reuse** a word that is already active anywhere in the corpus (the validator reports duplicates as warnings). The earlier week always keeps the word; the later week swaps.
- Each lesson day's PRACTICE starts with **2 `recall: true`** items from the previous day.
- Block-end week: days 1–3 `lesson`, day 4 `review` (block review), day 5 `exam` (100 pts, CO/CE/PE/PO, 12 items). Weeks 1–3 of a block: 4 `lesson` + `review`.
- **Exam section types:** CO = `listen_mcq`/`listen_write`, CE = `mcq`/`true_false`/`read_answer`, PE = `write_free`, **PO = `speak_read` only** (a `write_free` there puts a writing box in the speaking section; this was fixed corpus-wide for weeks 4/8/12/16/32).
- **Do not use grammar before it is taught**: plus-que-parfait, `dont`, `ce qui/ce que` and `lequel` from week 49/51, subjunctive from week 57, `si + imparfait → conditionnel` from week 53.
- Section order is fixed by the validator: DIALOGUE, GRAMMAR, TR NOTE, VOCABULARY, PRACTICE, QUIZ, HOMEWORK, CULTURE (review days: REVIEW, VOCABULARY, PRACTICE, SPEAKING, QUIZ, CULTURE).
- After each block: validator 0/0, `pytest -q`, payload smoke test. Commit every one or two blocks.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # state snapshot (weeks, vocab, levels)
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```

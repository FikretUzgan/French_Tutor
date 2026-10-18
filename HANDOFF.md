# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 32 (weeks 1–128). Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing), v3 format: **weeks 1–128 written** (blocks 1–32: A1, A2, B1 complete; B2 through week 128).
- B1 closes with the **DELF B1 mock on day 520**; B2 runs weeks 105–156 and closes with the **DELF B2 mock on day 780**.
- Active vocabulary: **3200 course words** (`v0001–v3200`); next free id **v3201**. Block 33 owns `v3201–v3300`.
- Quality gate: `python tools/validate_curriculum.py` → **128 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Days 1–640 and all 32 block exams load through `services.curriculum_service`: 100 points, CO/CE/PE/PO 25 each, 12 items, PO `speak_read`, PE `write_free`.
- Level status: A1.1 / A1.2 / A2.1 / A2.2 / B1.1 / B1.2 lessons complete. Only `Level_A21.yaml` exists as a level exam; missing `Level_A11`, `Level_A12`, `Level_A22`, `Level_B11`, `Level_B12`, `Level_B21`, `Level_B22` (+ `data/` folders).

## Paused at

Block 32 is complete: week 125 (letter anatomy, register ladder, enclosures), week 126 (complaint, relance, mise en demeure, refund), week 127 (motivation letter, skills vocabulary), week 128 (administration, paper trail, contracts, review, DELF B2 mini on day 640).

## Next work — batches of four blocks, one agent each

1. **Block 33 (weeks 129–132, days 641–660)** — summary and mediation: what a summary keeps and drops, reported speech at B2, mediating a French document for another audience, a written synthesis from two sources; exam day 660.
2. **Block 34 (weeks 133–136)** — radio and television: news flashes, debates on air, documentaries and note-taking, audiovisual comprehension; exam day 680.
3. **Block 35 (weeks 137–140)** — the written and the literary: explétif `ne` (`avant que … ne`, `à moins que … ne`), imperfect subjunctive and literary tenses at **recognition only**, reading literature; exam day 700.
4. **Block 36 (weeks 141–144)** — specialization theme 1, work and professional life: recruitment, meetings and conflict, career change, pitching a project; exam day 720.
5. Then blocks 37–39 (weeks 145–156): theme 2 (culture and society: environment, health, inequality, debating), theme 3 (literature and language: history of French, francophonie, arts and criticism), and the closing block: two consolidation weeks, exam strategy, and the **DELF B2 mock on day 780** (`Level_B22.yaml`).

## Known deviations accepted in review

- **Week 46 anticipates `si + imparfait → conditionnel`**; week 53 re-teaches it. **Week 52** keeps "on aurait dit que". **Week 79** shows `futur antérieur` receptively before block 22.
- **Week 108 previews contrast connectors** (`certes / néanmoins / toutefois / or`); block 29 installs the full set at week 113. Accepted spiral.
- **Words used incidentally before their lesson** (reading texts, model answers) are allowed; only *teaching points* are scope-checked. `en revanche` was replaced by `par contre` in weeks 106–107 for that reason.
- Model answers for 110–130-word tasks sometimes run 10–30% long; the genuine 250-word essays and all B2 exam models sit inside range.
- Exam formats follow the app's 100-point / 12-item shape, not real DELF timing: `DELF A1 mini` (1–4), `DELF A2 mini` (6–11), `DELF B1 mini` (13–18, 20–25), `B1 mid-check` (380), `DELF B1 mock` (520), `DELF B2 mini` (27–38), `DELF B2 mock` (780).

## Rules that keep continuity

- **5 active words per day**, ids sequential per block: block N → `v{(N-1)*100+1}`…`v{N*100}`; 1–3 `role: receptive` entries after them.
- **Never reuse** an active word: the earlier week keeps it, the later week swaps (keep id and slot, use the new word in that day's text).
- Lesson days: PRACTICE starts with **2 `recall: true`** items. QUIZ: 7 (lesson) / 8 (review) with **≥2 production items** (`fill_blank`, `translate`, `reorder`, `write_free`, `listen_write`, `dictation`).
- Block-end week: lesson ×3, block review, exam. Other weeks: lesson ×4 + review.
- Section order: DIALOGUE, GRAMMAR, TR NOTE, VOCABULARY, PRACTICE, SPEAKING, QUIZ, HOMEWORK, CULTURE; review days: REVIEW, VOCABULARY, PRACTICE, SPEAKING, QUIZ, CULTURE. Tier 3 SPEAKING needs `mode`, `scenario`, `ai_role`, `goals`, `starter`.
- **Exam sections:** CO = `listen_mcq`/`listen_write`, CE = `mcq`/`true_false`/`read_answer`, PE = `write_free`, **PO = `speak_read` only**. 100 points, 12 items `dNNN-q01…q12`. B2 CE texts 200–250 words, B2 PE 200–250 words.
- After each batch: validator 0/0, `pytest -q`, payload smoke, HANDOFF + IS_PLANI update, one commit.

## Commands

```powershell
.\.venv\Scripts\python.exe tools\session_status.py        # weeks, vocab, levels, validator summary
.\.venv\Scripts\python.exe tools\validate_curriculum.py   # 0 errors / 0 warnings before any commit
.\.venv\Scripts\python.exe -m pytest -q                   # full suite
```

# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 36 (weeks 1–144). Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing), v3 format: **weeks 1–144 written** (blocks 1–36: A1, A2, B1 complete; B2 through week 144).
- B1 closes with the **DELF B1 mock on day 520**; B2 runs weeks 105–156 and closes with the **DELF B2 mock on day 780**.
- Active vocabulary: **3600 course words** (`v0001–v3600`); next free id **v3601**. Block 37 owns `v3601–v3700`.
- Quality gate: `python tools/validate_curriculum.py` → **144 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Days 1–720 and all 36 block exams load through `services.curriculum_service`: 100 points, CO/CE/PE/PO 25 each, 12 items, PO `speak_read`, PE `write_free`.
- Level status: A1.1 / A1.2 / A2.1 / A2.2 / B1.1 / B1.2 lessons complete. Only `Level_A21.yaml` exists as a level exam; missing `Level_A11`, `Level_A12`, `Level_A22`, `Level_B11`, `Level_B12`, `Level_B21`, `Level_B22` (+ `data/` folders).

## Paused at

Block 36 is complete: week 141 (recruitment: ads, screening, interview, salary), week 142 (meetings, email, hierarchy and conflict), week 143 (career change, training, unemployment benefit, internal mobility), week 144 (pitching a project, defending a budget, answering objections, review, DELF B2 mini on day 720).

## Next work — batches of four blocks, one agent each

1. **Block 37 (weeks 145–148, days 721–740)** — specialization theme 2, culture and society: environment, health, inequality, debating society; exam day 740.
2. **Block 38 (weeks 149–152)** — specialization theme 3, literature, language and the arts: history of French and francophonie, genres and criticism, arts reviews; exam day 760.
3. **Block 39 (weeks 153–156, the closing block)** — two consolidation weeks (grammar spiral; the four written genres and the three oral tasks), exam strategy, then the **DELF B2 mock on day 780** (format `DELF B2 mock`, `Level_B22.yaml`) and the course closing.
4. **After that**: the seven missing level exams (`Level_A11`, `Level_A12`, `Level_A22`, `Level_B11`, `Level_B12`, `Level_B21`, `Level_B22`) referenced by `curriculum/levels.yaml`, and a final `Curriculum_Framework.md` / `IS_PLANI.md` status update.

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

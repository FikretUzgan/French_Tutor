# Handoff — French Tutor curriculum

_Last updated: 2026-10-18, end of block 28 (weeks 1–112). Read this first after a context compaction or in a new session._

## Where we are

- Phase 6 (curriculum writing), v3 format: **weeks 1–112 written** (blocks 1–28: all of A1, A2 and B1; B2 started).
- B1 is complete and closes with the **DELF B1 mock on day 520** (`Week_104.md`). B2 runs from week 105 to 156 and closes with the **DELF B2 mock on day 780**.
- Active vocabulary: **2800 course words** (`v0001–v2800`); next free id **v2801**. Block 29 owns `v2801–v2900`.
- Quality gate: `python tools/validate_curriculum.py` → **112 files, 0 errors, 0 warnings**; `python -m pytest -q` → **300 passed, 4 skipped**.
- Days 1–560 and all 28 block exams load through `services.curriculum_service`: 100 points, CO/CE/PE/PO 25 each, 12 items, PO `speak_read`, PE `write_free`.
- Level status: A1.1 / A1.2 / A2.1 / A2.2 / B1.1 / B1.2 lessons complete. Only `Level_A21.yaml` exists as a level exam; missing `Level_A11`, `Level_A12`, `Level_A22`, `Level_B11`, `Level_B12`, `Level_B21`, `Level_B22` (+ `data/` folders).

## Paused at

Block 28 is complete: week 109 (`faire` + infinitive, pronoun order, invariable `fait`), week 110 (`laisser` vs `faire`, `se faire` + infinitive with a passive meaning), week 111 (perception verbs + infinitive, participle agreement), week 112 (integration: service call, dispute, four points of view, review, exam on day 560).

## Next work — batches of four blocks, one agent each

1. **Block 29 (weeks 113–116, days 561–580)** — advanced connectors: `en revanche / néanmoins / toutefois / or / par contre`, `dans la mesure où / étant donné que / vu que / sous prétexte que`, `par ailleurs / en outre / de plus / quant à / en ce qui concerne`; exam day 580.
2. **Block 30 (weeks 117–120)** — nominalisation and written style: verb → noun families, replacing clauses with noun phrases, report style, exam day 600.
3. **Block 31 (weeks 121–124)** — the argumentative essay: thesis / antithesis / synthesis, conceding and answering, concluding, a timed 250-word essay; exam day 620.
4. **Block 32 (weeks 125–128)** — formal letters: layout and formulas, complaint and claim, motivation letter, exam day 640.
5. Then blocks 33–39 (weeks 129–156): summary and mediation, radio/TV listening, `ne` explétif and literary tenses (receptive), the three specialization themes (work, culture and society, literature and language), and the **DELF B2 mock on day 780** (`Level_B22.yaml`).

## Known deviations accepted in review

- **Week 46 anticipates `si + imparfait → conditionnel`** (framework week 53); kept, and week 53 re-teaches it.
- **Week 52** keeps the idiom "on aurait dit que"; **week 79** shows `futur antérieur` receptively before block 22 teaches it.
- **Week 108 anticipates contrast connectors** (`certes / néanmoins / toutefois / or`) in an argument lesson; block 29 (week 113) installs the full set. Accepted spiral, not re-taught from zero.
- **Words used incidentally before their lesson** are allowed (reading texts, model answers); only *teaching points* are scope-checked. `en revanche` was replaced by `par contre` in weeks 106–107 model answers for that reason.
- Exam formats use the app's 100-point / 12-item shape, not real DELF timing: `DELF A1 mini` (blocks 1–4), `DELF A2 mini` (6–11), `DELF B1 mini` (13–18, 20–25), `B1 mid-check` (380), **`DELF B1 mock` (520)**, `DELF B2 mini` (27–38), **`DELF B2 mock` (780)**.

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

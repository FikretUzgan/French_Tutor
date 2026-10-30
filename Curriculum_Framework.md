# French Tutor — Curriculum Framework v3.0

**Version:** 3.1
**Last updated:** 2026-10-19
**Status:** Active. This file is the single source of truth for curriculum design and authoring.
**Supersedes:** Curriculum Framework v2.0 (36 weeks, A1.1→B2.2) and `Research/Phase_2_Detailed_12Month_Plan.md` (52 weeks).
**Related:** `IS_PLANI.md` (work plan), `curriculum/_TEMPLATE_WEEK.md` (file template), `tools/validate_curriculum.py` (format checker), `curriculum/LEGACY_QA.md` (known errors in the legacy files).

> **TR özet**
> - Tempo gerçekçi hale getirildi: **çekirdek kurs 104 hafta (2 yıl) = A1 → B1**, isteğe bağlı **3. yıl (Hafta 105–156) = B2**. 52 haftada B2 hedefi, haftada ~4 saatle ulaşılabilir değildi.
> - 4 haftalık **bloklar**: A1 = Hafta 1–20 (Blok 1–5), A2 = Hafta 21–48 (Blok 6–12), B1 = Hafta 49–104 (Blok 13–26). Her aşamanın sonunda DELF tarzı deneme sınavı var.
> - Günde 5 kelime korunuyor → Hafta 20'de 500, 48'de 1.200, 104'te 2.600 aktif kelime; seviyelerle uyumlu.
> - Eski 1–23. haftaların içeriği kaybolmuyor; yeni sıralamada kaynak olarak kullanılıyor (§5 "Source" sütunu). Eksik kalan temel konular (pouvoir/vouloir/devoir, partitif, nesne zamirleri, 70–100 sayıları, saat, venir de…) A1'e yerleştirildi.
> - Anlatım dili **İngilizce** (Fransızca–İngilizce yakınlığı: ortak kelimeler, benzer yapılar). Türkçe yalnızca kısa "TR NOTE" kutularında, Türkçeden gelen tipik tuzaklar için kullanılır; Türkçe kelime karşılığı isteğe bağlı.
> - Yeni dosya formatı makinece okunabilir: sabit başlıklar + YAML blokları. Her hafta `tools/validate_curriculum.py` ile doğrulanmadan "ready" sayılmaz.
> - **Durum:** 156 haftanın tamamı yeni formatta yazıldı ve doğrulayıcıdan geçiyor; hepsi `status: draft` — G2 (ikinci model ile Fransızca okuması) tamamlanınca `ready` olacak.
> - **v3.1 (öğretmen eleştirisi sonrası):** gün süresi dürüstçe ~40–45 dk olarak yazıldı; TR NOTE'lar Türkçe; sınavların sözlü bölümü (PO) artık sesli okuma değil, konuşma görevi; diyalog uzunluğu seviyeye göre; doğrulayıcıya yeni kontroller eklendi.

---

## 1. Learner profile and time budget

| Item | Value |
|------|-------|
| Learner | One adult, native Turkish speaker, comfortable with English |
| Explanation language | **English** for all teaching (French is closer to English than to Turkish); Turkish only in short TR NOTEs about Turkish-specific traps; Turkish glosses optional |
| Core lesson | ≈40–45 minutes per lesson day when every section is done (planning figure; a day may be split across sittings); 5 lesson days make a week |
| Daily SRS review | ~10 minutes, 7 days a week (vocabulary + missed quiz items) |
| Optional input | ~15 minutes listening/reading on lesson days (suggested per block) |
| Planning figure | **~4–5 hours per week ≈ 200–250 hours per year** |
| Goal | Functional everyday and work French: B1 after two years, B2 optional in year 3 |

Teaching style preferences (from the learner, still valid):

- **Favour Babbel/Busuu:** scene or dialogue first, then explicit grammar; 5-part teacher-style explanations with tables; cultural notes; pronunciation help for every new word; practical real-world scenarios; ~30–45-minute structured lessons.
- **Avoid Duolingo style:** no 2–5 minute micro-lessons, no streaks/XP/leagues, no implicit "figure it out" grammar, no image-matching games.

The pace is set by content, not by the calendar: a learner with more time can do two days in one sitting; a learner with less time simply takes longer. Level claims always come from checkpoint exams, never from the week number.

**Weeks and days are units of the lesson sequence, not calendar dates.** A "week" is five lesson days; "104 weeks" and "4 hours per week" are planning figures for authors, not a schedule the learner must keep. A learner may skip a calendar day, do several lesson days in one sitting, move quickly through easy material and slowly through hard material, open the lesson days of an unlocked level in any order, and repeat any lesson. Completion is permanent (repeating adds attempts, never removes progress) and the only gates are the level exams. Nothing in the app may depend on dates: no daily limits, deadlines, streak penalties or "lesson of the day".

## 2. Level targets and pacing

Commonly cited estimates of guided learning hours (approximate, cumulative): A1 ≈ 60–100 h, A2 ≈ 160–200 h, B1 ≈ 350–400 h, B2 ≈ 550–650 h. At ~4 hours a week:

| Stage | Weeks | Blocks | Days | ≈ Cumulative hours | Active words at end | Checkpoint |
|-------|-------|--------|------|--------------------|---------------------|------------|
| **A1** | 1–20 | 1–5 | 1–100 | ~80 | 500 | DELF-style A1 mock (week 20) |
| **A2** | 21–48 | 6–12 | 101–240 | ~190 | 1,200 | DELF-style A2 mock (week 48) |
| **B1** | 49–104 | 13–26 | 241–520 | ~400 | 2,600 | B1 mid-check (week 76), DELF-style B1 mock (week 104) |
| **B2** (optional, year 3) | 105–156 | 27–39 | 521–780 | ~600 | 3,900 | DELF-style B2 mock (week 156) |

Pacing rules:

- **A1:** at most one new structure per lesson day; every block ends with a consolidation week or skills days.
- **A2 and B1:** a major structure (imparfait, futur, subjonctif, pronoun system…) gets **1–2 weeks** plus later spiral reuse. Never a whole tense system in one day.
- **Consolidation:** the last block of each stage (blocks 5, 12, 19, 26) is spiral review and DELF task practice — no new tense or major structure. At most one small new contrast is allowed and must be named in the week notes (week 17: *savoir* vs *connaître*).
- **Receptive-only items** (passé simple, mixed conditionals, double pronouns, participe présent vs adjectif verbal) are taught for recognition, not production, and only in B1.

## 3. Design principles

1. **Scene first, then explicit grammar.** Every lesson opens with a short dialogue that uses the target structure; the 5-part explanation follows.
2. **Communication over complexity.** Prefer high-frequency, natural structures. If a structure is correct but rare or "puzzle-like" (e.g. *J'y en achète*), skip it or mark it receptive only.
3. **Frequency first.** Core verbs (*aller, faire, prendre, pouvoir, vouloir, devoir, venir*), articles, partitives, object pronouns and numbers come before low-frequency grammar such as the passé simple or *lequel/duquel*.
4. **Spiral, not one-shot.** Every major structure returns at least twice later in a new context. Same structure, new lens: rotate contexts (personal → social → professional → public), intents (ask → explain → justify → compare → persuade) and lexical fields.
5. **Comprehensible input.** At least ~90–95% of the words in dialogues and examples are already taught or glossed on the spot.
6. **English as the bridge, Turkish-aware.** Explanations are in English, because French and English share cognates, word order and auxiliaries (*have/be*). Use those parallels and flag English–French false friends. A short TR NOTE (written in Turkish) warns about traps that come from Turkish (§13).
7. **Fixed content must be correct.** Lessons are not corrected by AI at runtime, so every French sentence must be grammatical and natural. Placeholders are forbidden.
8. **Measure, don't assume.** Progress comes from quiz, speaking, writing and exam results, not from coverage.

## 4. Course architecture

- **Core course: 104 weeks × 5 days = 520 days**, grouped into **26 blocks of 4 weeks**. Optional B2 year: weeks 105–156 (blocks 27–39).
- **Normal week:** days 1–4 = `lesson`, day 5 = `review`.
- **Block-end week** (weeks 4, 8, 12, …): days 1–3 = `lesson`, day 4 = `review` (block review), day 5 = `exam`.
- Per block: 15 lesson days, 3 weekly reviews, 1 block review, 1 exam.
- **Every day has 5 active vocabulary words** (review and exam days use useful phrases and function words).
- **Lesson days can be "skills days"**: the grammar section then explains the functional language of a task (e.g. how to accept or decline an invitation) instead of a new structure.
- **Parallel tracks:** daily SRS review; optional input suggestions per block (§12).

## 5. Course outline

Legend for **Source**: `L-Wn Dd` = legacy file `Research/NEW_CURRICULUM_REDESIGNED/Week_n_*.md`, day d. 🆕 = new content. R = weekly review day. Block-end weeks also contain the block review and the block exam.

**Status:** all 156 weeks are written in v3 format (`curriculum/weeks/`) and pass the validator; every file is `status: draft` until gate G2 (French review by a second model, §9) has been run on it. The tables below are the outline the files follow.

### Stage A1 — weeks 1–20 · speaking tier 1

| Week | Days | Theme | Grammar and functions | Source |
|------|------|-------|-----------------------|--------|
| **Block 1 — Hello! Me and my world** |||||
| 1 | 1–5 | Who are you? | être (singular, plural), nationalities and jobs, avoir + age, il y a + c'est; R | L-W1 D1–D3 |
| 2 | 6–10 | People and things | -ER verbs, articles + gender, ne…pas, questions (intonation, est-ce que); R | L-W1 D4–D5, L-W2 D8–D9 |
| 3 | 11–15 | Describing | numbers 0–20, plural + agreement, adjectives (agreement, placement, colours), question words; R | L-W2 D10, L-W3 D11–D14, L-W4 D16 |
| 4 | 16–20 | Around town | aller + à/au/aux, stressed pronouns + c'est vs il est, numbers 21–69; block review + exam | 🆕 |
| **Block 2 — Daily life** |||||
| 5 | 21–25 | What do you do? | faire (activities, weather), prendre + transport, pouvoir/vouloir + infinitive, devoir / il faut + infinitive; R | 🆕 |
| 6 | 26–30 | Food and shopping | partitive articles + pas de, quantities, numbers 70–100 + prices, ordering (je voudrais as a chunk); R | 🆕 |
| 7 | 31–35 | My day | telling the time, days/months/dates, -IR and -RE verbs, reflexive verbs (present) + routine; R | L-W2 D6–D7, L-W4 D19 + 🆕 |
| 8 | 36–40 | My family | imperative, venir + venir de, possessive adjectives; block review + exam | L-W4 D18, L-W8 D36 + 🆕 |
| **Block 3 — What did you do?** |||||
| 9 | 41–45 | Yesterday | passé composé with avoir (regular, irregular participles ×2), past time markers; R | L-W5 |
| 10 | 46–50 | A trip | passé composé with être (+ agreement), negation and questions in the passé composé, depuis vs il y a; R | L-W6 D26–D28 + 🆕 |
| 11 | 51–55 | My weekend | reflexive verbs in the passé composé, demonstrative adjectives, prepositions with cities and countries, integrated skills; R | L-W6 D29, L-W8 D37 + 🆕 |
| 12 | 56–60 | Plans | futur proche + future time words, ne…plus/jamais/rien/personne; block review + exam | L-W7, L-W4 D17, L-W8 D38 |
| **Block 4 — People and places** |||||
| 13 | 61–65 | Talking about people | direct object pronouns le/la/les, indirect lui/leur (+ me/te/nous/vous), pronouns with infinitives, describing people; R | 🆕 |
| 14 | 66–70 | Shopping | comparatives with adjectives, bon/meilleur, bien/mieux, frequency adverbs, clothes and sizes; R | L-W11 D51 + 🆕 |
| 15 | 71–75 | Home and city | prepositions of place, giving directions, asking for help, invitations (accept/refuse); R | 🆕 |
| 16 | 76–80 | Messages | A1 reading and writing tasks (signs, notes, a 40–60-word message); block review + exam | 🆕 |
| **Block 5 — A1 consolidation** |||||
| 17 | 81–85 | Present tense review | irregular verbs review + savoir vs connaître; R | 🆕 |
| 18 | 86–90 | Past and future | passé composé and futur proche in short narratives; R | 🆕 |
| 19 | 91–95 | DELF A1 tasks | pronouns and questions in conversation; DELF A1 task practice; R | 🆕 |
| 20 | 96–100 | **DELF A1 mock** | integrated review; block review + DELF A1 mock | 🆕 |

### Stage A2 — weeks 21–48 · speaking tier 2

| Week | Days | Theme | Grammar and functions | Source |
|------|------|-------|-----------------------|--------|
| **Block 6 — When I was a child** |||||
| 21 | 101–105 | Childhood | imparfait (formation incl. -ger/-cer, être), descriptions and habits, weather/age/time in the past; R | L-W9 |
| 22 | 106–110 | It happened when… | passé composé vs imparfait (choice, interruptions, être en train de); R | L-W10 D46–D48 |
| 23 | 111–115 | A short story | narration with connectors (d'abord, puis, ensuite, enfin), object pronouns in the passé composé; R | L-W10 D49 + 🆕 |
| 24 | 116–120 | Telling a past event | integrated skills (oral and written story); block review + exam | 🆕 |
| **Block 7 — Comparing and describing** |||||
| 25 | 121–125 | Better or worse? | comparatives with nouns and verbs, superlatives (+ de), le meilleur / le mieux; R | L-W11 |
| 26 | 126–130 | The place where… | relative pronouns qui, que, où; R | L-W12 D56–D58 |
| 27 | 131–135 | Travelling | adverbs in -ment (form, placement), transport and accommodation, problems while travelling; R | 🆕 |
| 28 | 136–140 | Reviews | writing a short review or recommendation; block review + exam | 🆕 |
| **Block 8 — Plans and wishes** (pilot) |||||
| 29 | 141–145 | Plans for the future | futur simple (regular, irregular stems ×2), predictions and promises; R | L-W13 D61–D64 |
| 30 | 146–150 | When I'm in Paris… | futur simple vs futur proche, quand/dès que + futur, si + présent → futur, talking about projects; R | L-W13 D64 + 🆕 |
| 31 | 151–155 | Politeness and advice | conditionnel présent (formation, polite requests, advice, wishes); R | L-W14 D66–D68 |
| 32 | 156–160 | Invitations | -rai vs -rais, invitation e-mails, announcements and voicemail; block review + exam | 🆕 |
| **Block 9 — Places, quantities, needs** |||||
| 33 | 161–165 | There and some | pronouns y and en (places, quantities, with passé composé and imperative, vas-y, il y en a); R | L-W15 |
| 34 | 166–170 | At the doctor's | il faut / avoir besoin de / il vaut mieux, time (pendant, depuis, il y a, dans, en), body and health (avoir mal à la tête); R | 🆕 |
| 35 | 171–175 | Relationships | reflexive and reciprocal verbs revisited, object pronoun system review (placement); R | L-W16 D76 + 🆕 |
| 36 | 176–180 | Appointments | forms, instructions, appointments (integrated skills); block review + exam | 🆕 |
| **Block 10 — Saying and thinking** |||||
| 37 | 181–185 | He says that… | indirect speech in the present (que, si, ce que, où), il me dit de + infinitive; R | L-W16 D77–D78 |
| 38 | 186–190 | In my opinion | opinions with the indicative (je pense que, je trouve que, à mon avis), agreeing and disagreeing, cause (parce que, car, comme, puisque, grâce à, à cause de); R | L-W22 D106 + 🆕 |
| 39 | 191–195 | Everyday speech | on = nous, ça, tout/tous/toute(s), quantities (assez, trop, plusieurs, quelques); R | 🆕 |
| 40 | 196–200 | A forum post | writing an opinion message; block review + exam | 🆕 |
| **Block 11 — Everyday situations** |||||
| 41 | 201–205 | Trying and deciding | verbs + à/de + infinitive (commencer à, essayer de, décider de), ne…que, apologizing and complaining; R | 🆕 |
| 42 | 206–210 | Work and studies | describing a job and experience (depuis, passé composé, imparfait), inversion questions, a job ad; R | 🆕 |
| 43 | 211–215 | Services | phone calls, bank, post office, pharmacy, tu/vous register; R | 🆕 |
| 44 | 216–220 | Everyday tasks | integrated skills; block review + exam | 🆕 |
| **Block 12 — A2 consolidation** |||||
| 45 | 221–225 | Past tenses review | passé composé / imparfait in stories; R | 🆕 |
| 46 | 226–230 | Future and pronouns review | futur, conditionnel and pronouns in conversation; R | 🆕 |
| 47 | 231–235 | DELF A2 tasks | DELF A2 task practice (CO, CE, PE, PO); R | 🆕 |
| 48 | 236–240 | **DELF A2 mock** | integrated review; block review + DELF A2 mock | 🆕 |

### Stage B1 — weeks 49–104 · speaking tier 2 until week 64, tier 3 from week 65

| Week | Days | Theme | Grammar and functions | Source |
|------|------|-------|-----------------------|--------|
| **Block 13 — Telling stories** |||||
| 49 | 241–245 | Before that… | plus-que-parfait (form and use); R | L-W17 D83–D84 |
| 50 | 246–250 | Story connectors | au moment où, pendant que, alors, finalement; avant de + infinitive, après avoir + participle; R | 🆕 |
| 51 | 251–255 | Linking ideas | dont (basic), ce qui / ce que; R | L-W20 D96 + 🆕 |
| 52 | 256–260 | A detailed story | integrated narration; block review + exam | 🆕 |
| **Block 14 — Hypotheses and pronouns** |||||
| 53 | 261–265 | What if…? | si + imparfait → conditionnel; si + il → s'il; R | L-W14 D69, L-W23 D111 |
| 54 | 266–270 | Imagining | si j'étais…, dreams, advice with the conditionnel; R | 🆕 |
| 55 | 271–275 | This one, mine | demonstrative pronouns (celui de/qui/que/-ci/-là), possessive pronouns (le mien…); R | L-W19 D93 + 🆕 |
| 56 | 276–280 | Choices | integrated skills; block review + exam | 🆕 |
| **Block 15 — Subjunctive (1)** |||||
| 57 | 281–285 | It's necessary that… | subjonctif présent: formation (ils stem + -e, -es, -e, -ent; nous/vous = imparfait forms), il faut que; R | L-W18 D86–D88 |
| 58 | 286–290 | Irregular subjunctives | être, avoir, aller, faire, pouvoir, savoir, vouloir; il est important que…; R | L-W18 D87 |
| 59 | 291–295 | I want you to… | vouloir/souhaiter/préférer que; same subject → infinitive; R | L-W18 D88 |
| 60 | 296–300 | Requests and needs | integrated skills; block review + exam | 🆕 |
| **Block 16 — Subjunctive (2) and opinions** |||||
| 61 | 301–305 | Feelings | content que, avoir peur que, regretter que, c'est dommage que; R | L-W18 D89 |
| 62 | 306–310 | Doubt and opinion | je pense que (indicative) vs je ne pense pas que (subjunctive), douter que, possible vs probable; R | L-W18 D89 + 🆕 |
| 63 | 311–315 | Cause and consequence | donc, alors, du coup, c'est pourquoi, si bien que, tellement… que; R | L-W22 D106–D107 |
| 64 | 316–320 | An opinion essay | 120–160-word opinion text; block review + exam | 🆕 |
| **Block 17 — Contrast and emphasis** (tier 3 starts) |||||
| 65 | 321–325 | However… | opposition (mais, pourtant, cependant, alors que, tandis que, au contraire); R | L-W22 D108 |
| 66 | 326–330 | Although… | concession (bien que + subjunctive, malgré, même si, quand même, avoir beau); R | L-W22 D109 |
| 67 | 331–335 | It's him who… | mise en relief (c'est… qui / que, ce qui… c'est); R | L-W19 D94 |
| 68 | 336–340 | A friendly debate | integrated skills; block review + exam | 🆕 |
| **Block 18 — Work and formal French** |||||
| 69 | 341–345 | Writing to an office | formal register, formal e-mails, polite conditional revisited; R | 🆕 |
| 70 | 346–350 | Formal requests | complaints, requests, job-interview language; R | 🆕 |
| 71 | 351–355 | Verbs with prepositions | penser à/de, s'intéresser à, se souvenir de, y/en with these verbs; R | L-W15 (parts) + 🆕 |
| 72 | 356–360 | At work | integrated skills; block review + exam | 🆕 |
| **Block 19 — B1 mid-point** |||||
| 73 | 361–365 | Narration review | passé composé / imparfait / plus-que-parfait; R | 🆕 |
| 74 | 366–370 | Mood review | subjunctive vs indicative; R | 🆕 |
| 75 | 371–375 | B1 tasks | pronouns and relatives incl. dont; B1 task practice; R | 🆕 |
| 76 | 376–380 | **B1 mid-check** | integrated review; block review + B1 mid-check exam | 🆕 |
| **Block 20 — Facts and reports** |||||
| 77 | 381–385 | It was built in… | passive voice (present, passé composé, future; par / de); R | L-W21 D101 |
| 78 | 386–390 | It's done like this | alternatives to the passive (on, se faire, pronominal passive); R | L-W21 D102 |
| 79 | 391–395 | She told me that… | reported speech in the past (concordance des temps); R | L-W20 D97–D98 |
| 80 | 396–400 | Reporting | integrated skills; block review + exam | 🆕 |
| **Block 21 — Media and regret** |||||
| 81 | 401–405 | In the news | nominalization, headlines, conditionnel journalistique (receptive); R | L-W23 D112 (part) + 🆕 |
| 82 | 406–410 | If I had known… | the three si-clause types, conditionnel passé (regret, reproach); R | L-W23 D111–D112 |
| 83 | 411–415 | If only… | mixed conditionals (receptive), si seulement, j'aurais aimé; R | L-W23 D113–D114 |
| 84 | 416–420 | News and views | integrated skills; block review + exam | 🆕 |
| **Block 22 — Time and manner** |||||
| 85 | 421–425 | While doing… | gérondif (simultaneity, manner, condition); R | L-W21 D104 |
| 86 | 426–430 | Participles | participe présent and adjectif verbal (receptive); R | L-W21 D103 |
| 87 | 431–435 | When I've finished… | futur antérieur, time clauses (quand, dès que, après que + indicative); R | 🆕 |
| 88 | 436–440 | A project plan | integrated skills; block review + exam | 🆕 |
| **Block 23 — Purpose and precision** |||||
| 89 | 441–445 | So that… | subjonctif after pour que, avant que, jusqu'à ce que, sans que, à condition que, à moins que vs infinitive; R | 🆕 |
| 90 | 446–450 | Which one? | lequel / auquel / duquel (receptive, light productive); R | L-W19 D91–D92 |
| 91 | 451–455 | Everyone, no one | indefinites (chaque/chacun, quelques-uns, aucun, n'importe…); R | 🆕 |
| 92 | 456–460 | Precise writing | integrated skills; block review + exam | 🆕 |
| **Block 24 — Real spoken French** |||||
| 93 | 461–465 | How people talk | dropping ne, ça, on, t'as, y a; intonation questions; R | 🆕 |
| 94 | 466–470 | Discourse markers | en fait, du coup, bref, d'ailleurs, en tout cas; R | 🆕 |
| 95 | 471–475 | Idioms and register | common idioms; familier / courant / soutenu; R | 🆕 |
| 96 | 476–480 | Authentic listening | podcasts and videos; block review + exam | 🆕 |
| **Block 25 — Reading French** |||||
| 97 | 481–485 | Stories | passé simple (receptive); R | L-W17 D81–D82 |
| 98 | 486–490 | Literature | subjonctif passé (receptive, light productive), literary extracts; R | 🆕 |
| 99 | 491–495 | Articles | news and opinion articles (e.g. RFI *Journal en français facile*); R | 🆕 |
| 100 | 496–500 | Reading strategies | integrated skills; block review + exam | 🆕 |
| **Block 26 — DELF B1** |||||
| 101 | 501–505 | Listening and reading | DELF B1 CO and CE strategies; R | 🆕 |
| 102 | 506–510 | Writing | 160–180-word letter or essay; R | 🆕 |
| 103 | 511–515 | Speaking | monologue, interaction, point of view; R | 🆕 |
| 104 | 516–520 | **DELF B1 mock** | integrated review; block review + DELF B1 mock | 🆕 |

### Stage B2 (optional year 3) — weeks 105–156 · speaking tier 3

**Written and validated** (weeks 105–156, blocks 27–39, days 521–780). The stage runs as thirteen blocks of four weeks, each closing with an exam:

| Blocks | Weeks | Focus | Closing exam |
|---|---|---|---|
| 27 | 105–108 | subjunctive in relatives and after superlatives, *quoi que / qui que / où que / quel que soit*, *le fait que*, modalisation | day 540, DELF B2 mini |
| 28 | 109–112 | causative *faire / laisser / se faire* + infinitive, perception verbs + infinitive, participle agreement | day 560 |
| 29 | 113–116 | connectors: opposition (*en revanche, or*), cause and limit (*dans la mesure où, sous prétexte que*), addition and topic fronting (*en outre, quant à*) | day 580 |
| 30 | 117–120 | nominalisation, the clause-to-noun rewrite, report style | day 600 |
| 31 | 121–124 | the 250-word argumentative essay: thesis, concession, conclusion, timing | day 620 |
| 32 | 125–128 | formal letters: layout, complaint and claim, motivation letter | day 640 |
| 33 | 129–132 | summary and mediation, reported speech, a written synthesis from two sources | day 660 |
| 34 | 133–136 | radio and television: news, debates, documentaries, note-taking | day 680 |
| 35 | 137–140 | explétif *ne* (productive), imperfect subjunctive and literary tenses (recognition only), reading literature | day 700 |
| 36 | 141–144 | specialization theme 1 — work: recruitment, meetings and conflict, career change, project pitch | day 720 |
| 37 | 145–148 | specialization theme 2 — society: environment, health, inequality, public debate | day 740 |
| 38 | 149–152 | specialization theme 3 — culture: history of French and francophonie, literature, arts and criticism | day 760 |
| 39 | 153–156 | two consolidation weeks, exam strategy, the final mock | **day 780, DELF B2 mock** |

Vocabulary reaches 3,900 active words (5 per day, ids `v0001–v3900`). The whole course is gated by `tools/validate_curriculum.py` (156 files, 0 errors, 0 warnings) and `pytest -q` (300 passed, 4 skipped).

## 6. Daily lesson anatomy (≈40 minutes)

| Step | Section | Time | Content |
|------|---------|------|---------|
| 1 | `DIALOGUE` | 5 min | A short scene (two voices) that uses the target structure: A1 4–8 lines, A2 6–10, B1–B2 8–12. A dialogue is a conversation, not a lecture: explanations belong in `GRAMMAR` |
| 2 | `GRAMMAR` | 8 min | 5-part explanation: 1. What & why · 2. Form · 3. Use · 4. More examples · 5. Common mistakes & tips |
| 3 | `TR NOTE` | 1 min | One concrete Turkish contrast or transfer tip |
| 4 | `VOCABULARY` | 5 min | 5 active words with IPA, gender, EN + TR glosses, example sentence |
| 5 | `PRACTICE` | 10 min | 8–12 items, controlled → meaningful; the first 2 items recycle earlier days |
| 6 | `SPEAKING` | 5 min | Tier-specific task (read aloud / guided role-play / free talk) |
| 7 | `QUIZ` | 5 min | 6–8 items across at least 3 skills |
| — | `HOMEWORK` | optional | Short writing or speaking task with rubric and model answer |
| — | `CULTURE` | optional | 2–5 sentences, recommended at least once a week |

Review days: `REVIEW` (summary of the week) + `VOCABULARY` + `PRACTICE` (mixed, spaced) + `SPEAKING` + `QUIZ`.
Exam days: `EXAM` (four DELF-style sections) + `VOCABULARY`. A mock exam takes as long as the real DELF (see §10); like every day, an exam day is a step in the sequence, not a calendar day, so it may take one long sitting or two.

## 7. File format (canonical, machine-readable)

- **Location:** `curriculum/weeks/Week_NN.md` (two-digit week number, three digits from week 100: `Week_104.md`). The level is in the metadata, not in the file name.
- **Template:** `curriculum/_TEMPLATE_WEEK.md`. Files starting with `_` are not validated.
- **Structure:** YAML front matter for the week, then one `## Day NNN — Title` block per day. Each day starts with a fenced `yaml` metadata block, followed by the sections below using these exact headings.

```
---                                  <- week front matter (YAML)
week: 29
block: 8                             # = (week - 1) // 4 + 1
title: "Plans for the future"
syllabus_level: A2
target_proficiency: "A2 (partial)"
speaking_tier: 2
days: [141, 142, 143, 144, 145]
status: ready                        # draft | ready
---

## Day 141 — Futur simple: regular verbs
```yaml                              <- day metadata (first block after the heading)
day: 141
type: lesson                         # lesson | review | exam
title: "Futur simple: regular verbs"
grammar_topic: "futur simple — regular formation"
can_do: "I can say what I will do next year."
tags: [futur_simple, future]
```
### DIALOGUE        (yaml block)
### GRAMMAR         (markdown with #### 1. … #### 5.)
### TR NOTE         (markdown, 1–4 sentences)
### VOCABULARY      (yaml block)
### PRACTICE        (yaml block)
### SPEAKING        (yaml block)
### QUIZ            (yaml block)
### HOMEWORK        (yaml block, optional)
### CULTURE         (markdown, optional)
```

### 7.1 Section schemas

**DIALOGUE**

```yaml
scene: "At a café in Lyon"
lines:
  - {speaker: "Marie", voice: f, fr: "Bonjour ! Je suis Marie. Et toi ?", en: "Hello! I'm Marie. And you?"}
  - {speaker: "Selim", voice: m, fr: "Bonjour ! Moi, c'est Selim.", en: "Hello! I'm Selim."}
```

`voice` is `f` or `m`; the audio pipeline maps it to a female or male French voice.

**VOCABULARY** — exactly 5 items with `role: active`; extra `role: receptive` items are allowed. IDs are fixed by the day: day *d* uses `v(5d−4)` … `v(5d)` (day 1 → v0001–v0005, day 141 → v0701–v0705).

```yaml
- id: v0001
  fr: "bonjour"
  ipa: "bɔ̃.ʒuʁ"
  tr_hint: "bonjur (j = Türkçe j)"   # optional Turkish-friendly hint
  pos: interjection                   # noun|verb|adj|adv|prep|pron|conj|det|num|interjection|phrase
  gender: null                        # m | f | m/f | null — required for nouns
  en: "hello, good morning"
  tr: "merhaba, günaydın"             # optional Turkish gloss
  example: "Bonjour ! Je suis Marie."
  example_en: "Hello! I'm Marie."
  role: active
```

**PRACTICE and QUIZ items**

```yaml
- id: d001-q01                 # dNNN-pNN for practice, dNNN-qNN for quiz and exam
  type: mcq                    # see the type list below
  skill: grammar               # grammar|vocabulary|listening|reading|writing|speaking
  prompt: "Je ____ Marie."
  options: ["suis", "es", "est", "être"]
  answer: "suis"               # a string, or a list of accepted answers
  explanation: "je → suis"
  audio: null                  # French text to voice (listen_* and dictation items)
  translation: "I am Marie."   # optional
```

| `type` | Required fields | Notes |
|--------|-----------------|-------|
| `mcq` | options (3–4), answer ∈ options | exactly one option may be correct |
| `true_false` | answer: "vrai" or "faux" | |
| `fill_blank` | answer | prompt contains `____`; give the base verb in brackets for conjugation |
| `translate` | answer (list of accepted variants) | EN→FR or TR→FR |
| `reorder` | tokens, answer | |
| `match` | pairs | list of [left, right] |
| `listen_mcq` | audio, options, answer | |
| `listen_write` | audio, answer | |
| `dictation` | audio, answer | |
| `read_answer` | text, answer | short reading passage in `text` |
| `write_free` | rubric, model_answer | graded by the LLM rubric |
| `speak_read` | audio, answer | spoken answer, recorded and transcribed. Read-aloud: `audio` = `answer` = the text. Speaking task (exam PO): `audio` = what the examiner says, `answer` = a model answer (the grading reference), plus `rubric` |
| `rule` | answer | metalinguistic question — at most 1 per quiz |

**SPEAKING**

```yaml
tier: 2                       # 1 | 2 | 3 (see §11)
mode: guided_roleplay         # read_aloud | repeat | guided_roleplay | free_talk | monologue
scenario: "Planning a weekend in Lyon with a friend"
reference: ["Samedi, nous visiterons le Vieux-Lyon."]   # required for tier 1, optional otherwise
ai_role: "A friend from Lyon; speaks at a natural but clear pace; A2 vocabulary"
goals: ["Propose two activities", "Use the futur simple twice", "Agree on a time"]
starter: "Alors, qu'est-ce qu'on fera samedi ?"
```

**HOMEWORK**

```yaml
type: writing                 # writing | speaking
prompt: "Write 5–6 sentences about your plans for next year."
min_words: 50
max_words: 90
rubric: [task, grammar, vocabulary]
model_answer: "L'année prochaine, je changerai de travail…"
```

**EXAM** (day type `exam`)

```yaml
format: "DELF-style A2 mini"
total_points: 100
pass: {overall: 50, per_section_min: 5}
sections:
  - code: CO                  # compréhension orale
    points: 25
    items: [ ...items with a `points` field... ]
  - code: CE                  # compréhension écrite
    points: 25
    items: [ ... ]
  - code: PE                  # production écrite
    points: 25
    items: [ ... ]
  - code: PO                  # production orale
    points: 25
    items:
      - {id: d240-q12, type: speak_read, skill: speaking, points: 12,
         prompt: "Entretien dirigé : répondez aux questions de l'examinateur (2 minutes).",
         audio: "Bonjour. Vous pouvez vous présenter ? Qu'est-ce que vous faites le week-end ?",
         answer: ["Bonjour, je m'appelle Selim…"],          # model answer = grading reference
         rubric: [task, coherence, range, accuracy]}
      - { ...part 2: interaction or point of view, 13 points... }
```

The PO section is a **speaking task, never reading aloud**: `audio` holds what the examiner says (question, situation, counter-argument or a short document read aloud) and must not be the model answer; `answer` holds the model answer; `rubric` lists the criteria. Optional `min_words`/`max_words` on HOMEWORK are checked against the model answer.

## 8. Authoring rules (for people and AI agents)

1. Start from `curriculum/_TEMPLATE_WEEK.md`. Use the exact headings and section order. YAML blocks must parse.
2. **No placeholders.** Never write "(40 more examples in database…)", "TBD", "TODO" or similar. If something is unfinished, the week stays `status: draft`.
3. **No developer notes inside learner content.** Put notes for developers in the week front matter under `notes:`.
4. **No raw HTML and no `<` or `>` characters** in any text — the app injects text into the page.
5. In markdown prose, a listenable example is written as `"French text" (English text)` on **one line**. Do not split the pair across lines and do not put another `)` later on the same line.
6. **Vocabulary:** 5 active words per day, frequent and useful for the level (check Lexique or FLELex, §12). Nouns always have a gender. IPA is required. Never repeat an earlier active word (the validator warns about duplicates across files).
7. **Examples and dialogues:** at least ~90% of the words must be known or glossed. Recycle at least 3 earlier active words per lesson.
8. **Practice:** 8–12 items; the first two are recall items from earlier days (`recall: true`).
9. **Quiz:** 6–8 items, at least 3 skills, at least 2 production items (fill_blank, translate, reorder, write_free, listen_write, dictation), at most 1 `rule` item. **Exactly one option may be correct** in an mcq — add a context cue (time word, person, situation) whenever two forms would be grammatical. List every acceptable variant for open answers.
10. **Speaking:** tier from §11. Tier 1 always has `reference` sentences for pronunciation scoring.
11. **Pronunciation:** IPA plus an optional Turkish-friendly `tr_hint`. Do not use English-style respellings such as "bon-zhoor".
12. **TR NOTE:** written in Turkish (the box is about Turkish, for a Turkish speaker); one concrete trap or transfer tip that comes from Turkish (§13), not generic encouragement. French examples stay in French.
13. **English–French false friends:** point them out where they occur (e.g. *actuellement* = currently, not "actually"; *librairie* = bookshop; *assister à* = attend).
14. **Register:** *tu* between friends and peers, *vous* in shops, services and formal scenes. Make the choice visible in the dialogue.
15. **Names and places:** mix French and Turkish names (Marie, Léa, Thomas, Selim, Elif, Can…) and places (Lyon, Paris, İzmir, Ankara…).
16. **Rules must be true.** Avoid "always/never" unless the rule really has no exceptions at this level; if a simplification is used, say so ("at this level, use…").
17. **Elision and typography:** *si + il → s'il*, *que + voyelle → qu'*, *je + voyelle → j'*. French typography: a space before `?` `!` `:` `;` in French strings.

## 9. Quality gates (definition of done for a week)

| Gate | Check | How |
|------|-------|-----|
| G1 | Format | `python tools/validate_curriculum.py curriculum/weeks/Week_NN.md` → 0 errors, 0 warnings. Besides the format it checks: model answers inside their word band, ❌ only on wrong sentences (no identical ❌/✅ pairs, no "❌ … is correct"), PO items graded as speaking tasks, `tags` that YAML would read as booleans, one voice per character |
| G2 | French accuracy | Review by a second model from a different family than the author model; fix every definite error; settle disagreements with a reference (Le Robert, Larousse, Bescherelle) |
| G3 | Pedagogy | Checklist: scene first, pacing (§2), recycling, skill mix, can-do reached, comprehensible input |
| G4 | Audio | Audio pre-render job succeeds for every French string (work plan, phase 2) |
| G5 | Release | Set `status: ready` and update the "Ready" line in §5 |

## 10. Assessment

- **Daily quiz:** 6–8 items, pass ≥ 70%. Wrong answers create weakness tags and SRS cards.
- **Weekly review (day 5):** mixed retrieval from the whole week and earlier weeks, plus one mini task.
- **Block exam:** four DELF-style sections — CO (listening), CE (reading), PE (writing), PO (speaking) — 25 points each. Pass: ≥ 50/100 overall **and** ≥ 5/25 in every section (the DELF-style rule). Format by stage: "DELF-style A1 mini" (blocks 1–4), "DELF-style A2 mini" (blocks 6–11), "DELF-style B1 mini" (blocks 13–18, 20–25), "DELF-style B2 mini" (blocks 27–38). A block exam that tests a task type outside the DELF level (e.g. the block-33 synthesis, a DALF C1 task) says so in its `format`.
- **Checkpoints:** DELF-style A1 mock (week 20), DELF-style A2 mock (week 48), B1 mid-check (week 76), DELF-style B1 mock (week 104), DELF-style B2 mock (week 156).
- **Reference figures (DELF tout public)** — durations: A1 CO ~20, CE 30, PE 30, PO 5–7 min (+10 prep); A2 CO ~25, CE 30, PE 45, PO 6–8 (+10); B1 CO ~25, CE 35, PE 45, PO ~15 (+10); B2 CO ~30, CE 60, PE 60, PO 20 (+30). Writing bands used in this course: A1 40–60 words, A2 60–80, B1 160–180, B2 250. A block mini exam asks for the band its block practises; mocks use the stage band. Lesson text that quotes these figures must use the same numbers.
- **PO by stage:** A1 — guided interview + information exchange or simulated dialogue (no monologue); A2 — guided interview or short monologue + interaction; B1 — monologue / point of view + interaction; B2 — point of view on a short document + answer to the examiner's counter-argument.
- **A failed block exam** does not lock the course: the app proposes the weak tags as review and a retake with different items.
- **Speaking scores:** pronunciation (accuracy, fluency, completeness from the pronunciation assessment service) + LLM rubric (task, range, accuracy, coherence).
- **Writing scores:** LLM rubric returning strict JSON; every error mapped to a tag for weakness tracking.

## 11. Speaking tiers

| Weeks | Tier | Modes | AI behaviour | Feedback |
|-------|------|-------|--------------|----------|
| 1–20 (A1) | 1 | read_aloud, repeat, scripted Q&A — `guided_roleplay` and `monologue` only in scripted form, with `reference` lines | Slow, scripted, only known words | Pronunciation scores + 1–2 tips |
| 21–64 (A2, early B1) | 2 | guided_roleplay with goals (free_talk allowed once a block's functions are in place) | Adapts to answers, level vocabulary | After the exchange, at most 3 corrections |
| 65–156 (B1, B2) | 3 | free_talk, monologue, light debate | Peer-like conversation partner | Summary + top recurring errors |

In the app the `reference` list decides the screen: with `reference` the learner gets one read-aloud recorder per sentence (pronunciation scoring); without it, one free recording. `mode` is a label for the learner and the author. Tier 1 always has `reference`.

## 12. Vocabulary and input

- **Active words:** 5 per day → 500 (week 20), 1,200 (week 48), 2,600 (week 104). **Receptive words:** glossed words from dialogues and readings, optionally added to SRS as recognition-only cards.
- **Frequency sources:** Lexique 3 (open French lexical database with film-subtitle and book frequencies, lexique.org) and FLELex (CEFR-graded lexicon for learners of French). The printed reference *A Frequency Dictionary of French* is by Lonsdale & Le Bras (Routledge, 2009) — the author names in `Research/Grammar_Resources.md` are wrong.
- **SRS:** every active word and every missed quiz item becomes a card. Cards are taken from the `VOCABULARY` blocks, so IDs must stay stable once a week is `ready`.
- **Optional input by stage:** A1 — TV5Monde *Apprendre le français* (A1 exercises); A2 — slow-speech podcasts and video series, TV5Monde A2; B1 — RFI *Journal en français facile*, B1 podcasts.

## 13. Turkish contrast notes (TR NOTE themes)

| Theme | Turkish | French | Tip for the TR NOTE |
|-------|---------|--------|---------------------|
| Grammatical gender | none | every noun is m/f | Learn each noun with its article; colour-code m/f |
| Articles | only *bir* | le/la/les, un/une/des, du/de la | An article is (almost) always needed; *pas de* after negation |
| "To have" | *var / yok*, possessive suffix | avoir; il y a | *il y a* ≈ *var*; age uses avoir: *j'ai 30 ans* vs *30 yaşındayım* |
| Body parts | possessive (*başım ağrıyor*) | definite article | *J'ai mal à la tête*, not *à ma tête* |
| Auxiliaries | tense suffixes | avoir/être + participle | Choosing être vs avoir has no Turkish model — learn verbs in groups |
| Word order | SOV; adverb before the verb | SVO; adverb after the conjugated verb | *Je finirai certainement*, not *je certainement finirai* |
| Object pronouns | object before the verb | object pronouns before the verb | *Je le vois* ≈ "onu görüyorum": the order feels familiar |
| Relative clauses | participles before the noun (*gördüğüm adam*) | qui/que/dont after the noun | *l'homme que je vois* = "gördüğüm adam": the order is reversed |
| Tenses | -iyordu / -(ı)rdı, -dı, -ecek, -se…-irdi | imparfait, passé composé, futur, si + imparfait → conditionnel | Map them as starting points, then note the differences |
| tu / vous | sen / siz | tu / vous | Direct transfer — use the same instinct |
| Subjunctive | -sin / -meli forms | subjonctif after wishes and necessity | *qu'il vienne* ≈ "gelmesini (istiyorum)" |
| Reported information | -miş | conditionnel journalistique | *il aurait quitté Paris* ≈ "Paris'ten ayrılmış" |
| Prepositions | case suffixes | à / de / en / dans | à ≈ -e/-de, de ≈ -den / possession, en ≈ -de (countries, months) |
| Loanwords | müze, otel, restoran, aktüel | musée, hôtel, restaurant, actuel | Many French words are already known through Turkish |
| Sounds that exist in Turkish | ü, ö, j, ş | u [y], eu [ø]/[œ], j/g [ʒ], ch [ʃ] | Positive transfer — say it "the Turkish way" |
| Sounds that don't | — | nasal vowels, uvular r [ʁ], silent letters, liaison | Extra drills; read-aloud tasks |

## 14. Pronunciation guide (Turkish-friendly)

| Spelling | IPA | Closest Turkish | Example |
|----------|-----|-----------------|---------|
| u | [y] | ü | tu, rue, vendu |
| eu, œu | [ø] / [œ] | ö | deux, sœur |
| ou | [u] | u | vous, rouge |
| j, g + e/i | [ʒ] | j (jandarma) | je, jour, rouge |
| ch | [ʃ] | ş | chat, chercher |
| gn | [ɲ] | "ny" | montagne |
| oi | [wa] | "va" | moi, trois |
| é / è, ê | [e] / [ɛ] | closed e / open e | été, mère |
| e (unstressed) | [ə] | between ı and ö; often dropped | je, petit |
| r | [ʁ] | no equivalent — a soft sound from the back of the throat | rue, Paris |
| on / an, en / in / un | [ɔ̃] / [ɑ̃] / [ɛ̃] / [œ̃] | no equivalent — nasalize, do not pronounce the n | bon, enfant, vin, un |
| final consonants | — | usually silent (except c, r, f, l — "CaReFuL") | petit, grand, sac, bonjour |
| -rai / -rais | [ʁe] / [ʁɛ] | closed e / open e | je parlerai (future) / je parlerais (conditional) |

Liaison (*les‿amis*) and enchaînement are introduced in week 2 and practised in read-aloud tasks.

## 15. Legacy content and migration

- **`Research/NEW_CURRICULUM_REDESIGNED/` (weeks 1–23, v2 format):** read-only source material, mapped to v3 weeks in the Source column of §5. Legacy week 13 was rewritten as v3 week 29 on 2026-10-18; v3 week 32 is new content; legacy weeks 13–14 remain the sources for v3 weeks 30–31. Every definite error found in the other legacy files is listed in `curriculum/LEGACY_QA.md` with line numbers; fix them while adapting.
- **`New_Curriculum/wk*.md` (v1 outlines):** obsolete. Used only by the deprecated AI lesson-generation endpoint; to be removed with it.
- The app still reads the legacy folder until the new loader is built (work plan, phase 1).

## 16. Change log

| Version | Date | Change |
|---------|------|--------|
| 3.1 | 2026-10-19 | After the teacher critique (`curriculum_weeks_critique.md`): honest day length (≈40–45 min), TR NOTEs in Turkish, level-graded dialogue length, consolidation blocks may hold one named new contrast, exam PO as speaking tasks with model answer and rubric, DELF reference durations and word bands, tier 1 scripted modes, new validator checks; content fixes across the 156 weeks |
| 3.0 | 2026-10-17 | Realistic pacing: 104-week core course A1→B1 (+ optional B2 year); 4-week blocks with DELF-style checkpoints; new outline reusing all legacy weeks and filling core A1/A2 gaps; machine-readable format + validator; Turkish contrast layer and pronunciation guide; pilot block 8 (weeks 29–32) in v3 format |
| 2.0 | 2026-02 | 36-week framework, A1.1→B2.2, three speaking tiers |

# Legacy curriculum QA — weeks 1–23

**Date:** 2026-10-17
**Scope:** `Research/NEW_CURRICULUM_REDESIGNED/Week_1_A1.1.md` … `Week_23_B1.2.md` (v2 format), reviewed in full.
**How to use:** when you adapt a legacy week into a v3 file (see the Source column in `Curriculum_Framework.md` §5), fix every item listed for that week. Line numbers refer to the legacy files as of 2026-10-17. `W6:1215` = `Week_6_A1.2.md`, line 1215.

Severity: **critical** = teaches a wrong rule or form · **major** = wrong sentence, translation or answer key · **minor** = typo, accent, unnatural wording, respelling.

| Legacy weeks | Definite errors (critical / major / minor) | Used in v3 weeks |
|--------------|--------------------------------------------|------------------|
| 1–5 | 8 / 17 / 21 (some items cover several lines) | 1–11 |
| 6–9 | 3 / 16 / 22 | 7–23 |
| 10–16 | 7 / 26 / 42 | 22–37 (13–14: applied in the pilot, weeks 29–31) |
| 17–23 | 6 / 19 / 27 | 23–97 |

---

## 1. Problems that affect every legacy week

- **Pacing and level labels.** 23 weeks × ~2.5 h ≈ 58 hours, but the files claim B1.2. Weeks 17–23 pack nearly all of B1 plus several B2 items into ~17 hours. Weeks 17–23 carry 50 example sentences per day, which cannot fit a 30-minute lesson. → Solved in v3 by the 104-week outline.
- **Missing core A1/A2 topics.** Never taught: present tense of pouvoir, vouloir, devoir, prendre; numbers 70–99; direct/indirect object pronouns; au/du contractions; partitive articles (only touched in W4); possessives arrive in W8 although used from W1; reflexive verbs used in W4 before being taught. → Placed in v3 weeks 4–13.
- **Vocabulary inflation.** ~474 unique headwords through week 23 against 575 claimed (97 repeats; e.g. *choix* taught four times). W7 has only 20 of 25 words; numbering jumps (471 → 476, 191 reused).
- **Quizzes.** Roughly a quarter to a third are "name the rule" questions; many MCQs have two correct answers; ✅ marks inside options give answers away; open answers accept only one variant; from week 13 on there is no typed production. Neither parser reads `### QUIZ`, so none of these quizzes reach the learner.
- **Skills balance.** Weeks 10–16 have no dialogue, listening task or reading text at all; weeks 17–23 have one 95-word reading text in seven weeks. Homework exists only in weeks 8–12, and has no answer keys.
- **Pronunciation.** English-style respellings only, inconsistent (French [y] written as "oo", "ew", "yoo" or "u"; nasal vowels merged; "eu" written "uh"). No IPA, no liaison. For a Turkish speaker the exact equivalents exist: u = ü, eu = ö, ou = u, j = j, ch = ş.
- **Turkish notes:** one in 115 days (W1:205).
- **Placeholders and developer text visible to the learner:** "(40 more examples in database…)" ~64 times, "50-Question Bank (8 random shown)", "(42 more questions…)", "Part of learned_vocabulary ✅" on every word, "AI Feedback Focus" promises, `## IMPLEMENTATION NOTES FOR DEVELOPERS` with SQL (W13:1252–1325), author working notes inside quiz items (W8:348–358, W18:232–241).
- **Format drift.** At least four heading/exercise/quiz formats (W1–2, W3–9, W10–12, W13+). Review and exam days use ad-hoc headings, so the parser returns no grammar, no examples and no quiz for days 15, 20, 25, 30, 35, 39, 40, 45, 65, 70, 75, 79, 80, 85, 90, 95, 99, 100, 105, 110, 115. `-&gt;` arrows (W13–19) are not recognised by `app.js`. French/English pairs split across lines (W5 speaking blocks, W10:73–74, W10:543–544, W22:82–85).

---

## 2. Weeks 1–5 (→ v3 weeks 1–11)

**Critical**
- W1:431, 459–460, 1316 — "Nous sommes content" → "contents" (MCQ stem, repeat script and exam key).
- W2:851 — "Est-ce qu'vous habitez…" → "Est-ce que vous…" (que elides only before a vowel; this is in the rule table).
- W2:323 — "Pattern for ALL -RE verbs" → regular -re verbs only; prendre, mettre, faire, dire, être do not follow it.
- W3:587–589, 605, 607, 1138 — "General → indefinite" → general statements take the definite article (*J'aime le café*).
- W4:1133 — "Tu es tard !" → "Tu es en retard !"
- W5:122, 436 — "-RE → U (sounds like 'oo')" → the sound is [y] (Turkish ü): *vendu*.
- W5:818 — "eu sounds like 'uh'" → participle *eu* is [y]: *j'ai eu*.
- W5:823, 1141–1148 — mnemonics "Boo/Loo/Poo/Voo-loo/Soo/Doo" → bü/lü/pü/vu-lü/sü/dü (several produce real words: bout, loup, pou, sou, doux); "Deet" (*dit*), "Meese" (*mis*) → silent final consonant.

**Major**
- [y] written "oo": W1:374 étudiant, W1:618 and 1129 une, W2:125 réussir, W2:405 bus, W3:411 bureau, W3:1179 voiture, W4:958 une heure (*tu/tout*, *du/doux* are minimal pairs).
- W2:582–592, 786 — negative *de* taught as "a special rule with avoir" → applies to the direct object of any verb, except after être.
- W2:713 — key "ne…pas" for "Elle ___ habite ___" gives *Elle ne habite pas* → "n'…pas".
- W2:1155 — "ans is plural, even for 1: 'un an'" → *un an* is singular.
- W3:244–251 — "Je cherche ___ café" accepts only "un"; "le" is also correct.
- W4:914 — "Quel est la forme ?" → "Quelle est la forme ?"
- W4:868–870 — *Ouvre* explained by "-ER verbs drop -s"; ouvrir is an irregular -ir verb.
- W4:1208–1215 — options a and d both correct.
- W4:408 — "Use ONLY ONE negative word" contradicts W4:595–596 (*ne… plus jamais*); the rule is "never add pas".
- W4:417 — "Je ne fume jamais (I've never smoked)" → "I never smoke"; W4:511–513 contradicts itself.
- W5:1604 — "visiter mes parents" → "rendre visite à mes parents".
- W5:1736 — "J'ai commandé l'addition" → "J'ai demandé l'addition".
- W5:1720 — "Nous ___ puvoir venir." typo and broken blank.
- W5:1133 — "J'ai dû 20 euros (I owed 20 euros)" → "Je devais 20 euros".

**Minor**
- W1:1056 "always use an article with nouns" (contradicted by *Je suis étudiant*); W1:815 "ALL -ER verbs" (except aller); W1:290 plural *vous* is not only formal.
- English glosses: W1:637, W2:267, W3:327–328 (sirs/madams → gentlemen/ladies), W5:383.
- Respellings of nasals and syllables: W2:144, 649, 667, 1179; W4:803, 1113; W5:184.
- W3:133 rouge is not invariable (*rouges*); W3:51 "-eur is masculine" (couleur, fleur, peur, erreur are feminine); W3:1086–1092 contradicts the BANGS rule; W3:496–501 duplicate option; W3:1480 total is 47 not 46; W3:462, 745, 1036, 1276, 1291 comma before "et"; W3:1055–1059 "Un stylo stylo rouge".
- W4:376, 413 personne/rien notes; W4:971 "moins" from about :35.
- W5:796–797, 965, 1592 "Comment a été ton week-end / Il a été super" → "s'est passé / C'était super"; W5:1289; W5:1119–1121 savoir in the passé composé glossed "I knew".
- Debatable but worth fixing: *des* before a preposed adjective (W3:865 ff.) → "de grandes chaises"; W1:43 "On est contents"; ordering "Je voudrais / Je vais prendre" instead of "Je choisis"; sequence of tenses in W5 reported speech; "weekend" vs "week-end".

## 3. Weeks 6–9 (→ v3 weeks 7–23)

**Critical**
- W6:1215 (+1095, 1134) — "The reflexive pronoun doesn't affect agreement – only the subject does" → agreement only when the pronoun is the direct object (*elle s'est brossé les dents, elles se sont parlé*).
- W8:127 — "J'ai mal à ma tête" taught as correct → "J'ai mal à la tête" (definite article with body parts; a typical Turkish transfer error).
- W9:1116, 1120, 1148, 1170, 1507, 1513, 1517 (+1423) — weather, age and time "ALWAYS imparfait" → false (*Il a fait beau tout le week-end*, *J'ai eu 30 ans en mars*); W10 itself uses *il a plu*.

**Major**
- W6:827 — "ends in a consonant (mort, né…)" → *né* ends in a vowel.
- W6:1010 — "Nous sommes allées au parc toute la famille" → "Nous sommes allés au parc en famille".
- W6:1728/1731 — 7 avoir verbs, total 17 (not 8 / 18).
- W6:1945 — "amusésexcited" corrupted key.
- W7:302 — "Peut-être je vais cuisiner" → "Je vais peut-être cuisiner" / "Peut-être que je vais…".
- W7:1333 — "pas faire du sport" → "pas faire de sport".
- W7:1333, W7:1530, W8:1782 — "visiter mes parents" → "rendre visite à / aller voir".
- W7:557 (+554, 589, 640, 677, 1001) — *rencontrer* vs planned meet-ups reversed → *rencontrer* = first time/by chance; planned = *retrouver / voir*.
- W8:348–352 — Q6 keyed "son" for "___ famille" → *sa*; delete the duplicate Q6 and the "I made error…" note.
- W8:361–363 — "Paul says '___ sœur'… His sister" → logic broken (*ma sœur*).
- W8:1040 — key gives *Je ne ai* → *n'ai*.
- W8:1467 — key gives *je ai mangé* → prompt needs "j'___".
- W8:1270 — "je ne suis jamais sorti je suis resté(e)" → "je ne suis pas sorti(e), je suis resté(e)".
- W9:86–87 — -GER example wrong ("nous mangions (not mangons)") → contrast *je mangeais / nous mangions*; add -CER (*je commençais*).

**Minor**
- Adverb placement: W6:1350, W6:1768, W7:653 → "beaucoup amusées", "j'ai beaucoup travaillé".
- W7:634, 1006 "semaine occupée" → "chargée"; W7:568 *nous commençons* as the ç example; W6:464 "I had a good day"; W6:1202; W6:794 "Paul, Marie et moi"; W8:238 "grands-parents"; W8:874 "jamais de la vie" = "no way!"; W9:1199, 1403, 1634 "il y a → il y avait"; W8:1594, 1614, 1723 garbled prompts.
- Respellings: W7:201, 916, 1244; W8:881/997, W9:1021, W9:1233 (one syllable); W8:148.
- Debatable: W6:748/1496 "with avoir the participle never changes"; W6:422, 292–293, 965, 1293; W7:152–155, 479, 1280; W8:481, 1773; W9:540, 1272, 895.
- Structure: W7:1491 five words missing; W8:1241 "Word 191: Review" bogus card; W6:66 announces the wrong verbs; W6:670, W8:1130 counts.

## 4. Weeks 10–16 (→ v3 weeks 22–37; weeks 13–14 applied in the pilot)

**Critical**
- W13:486, W14:789, W14:868 — "Si il…" → "S'il…" *(fixed in pilot)*.
- W13:527, 536, 545, 554 — "Je certainement finirai", "Il probablement pleuvra", "Nous sans doute réussirons", "Elle sûrement viendra" → adverb after the conjugated verb *(fixed in pilot)*.

**Major**
- W10:900 — "s'est terminé ton histoire" → "s'est terminée".
- W10:368–373, 500 (+425, 431, 440, 1112) — "chargé = crowded" → *bondé / plein de monde*.
- W13:542 (+968) — "sans doute = without a doubt" → "probably" *(fixed in pilot)*.
- W13:155 — "Qui visiteras-tu ?" → "À qui rendras-tu visite ?" *(fixed in pilot)*.
- W14:762 — "Mange, sinon tu aurais faim" → "tu auras faim".
- W15:771 — "Non, je ne m'en moque pas" → "je ne me moque pas de toi".
- W16:883 — "Tu aimes la France ? → Je m'y intéresse" → "Oui, je l'aime".
- Keys rejecting correct French: W15:425–428 ("I think so" = "Je pense que oui"); W11:949, 1197; W11:1192; W12:1163; W13:203, 209, 221, 434, 440, 638, 650, 1169 *(pilot)*; W13:856 "vais manger manger"; W13:868 "after quand → futur simple" without qualifier; W14:220, 641, 1001; W16:213–217.

**Minor**
- Rules: W10:555 pendant que; W10:589–591 éteindre/s'éteindre; W11:760 verb + autant; W14:703 "you never hear an R after si" (false); W15:266 lui/leur are not disjunctive; W15:893 vs W15:957 (en for people).
- Wording: W11:1043 "moins élevé"; W11:655 "Cet endroit"; W12:991 "où"; W12:631 "sœur"; W15:561 "des Français"; W14:108, W16:323, W16:283, W16:340 English glosses.
- Respellings: W10:97, 335, 694; W11:112, 326, 344, 829, 1078; W12:303, 537, 573, 792, 1013, 1022, 1031, 1049; W13:553, 993; W16:322, 517, 527.
- English typos: "Hypothethical" (W14:743), "PROGESS UPDATE" (W14:1033, W15:1017, W16:890), "Connectord" (W16:468), "Infinitve" (W16:647).
- Gaps to cover when adapting: que → qu' elision; participle agreement after que; "de" after a superlative; *j'irai* (never *j'y irai*); y/en in the imperative (*vas-y*) and negation; tense back-shift in reported speech; default superlative placement (*la plus belle ville*).
- Structure: W13:1252–1325 developer notes; W16:844–870 exam lists 15 of 30 items, prints answers, broken numbered lists; W13:1212 raw `&lt;`; 62 lines with `-&gt;`; 33 example lines ending with "[tags]".

## 5. Weeks 17–23 (→ v3 weeks 23–97)

**Critical**
- W23:40, 129, 142, 157, 164, 168, 189, 206, 231, 526, 611, 615, 619, 624, 634, 639, 644, 649, 672, 705, 1067 — "Si il…" → "S'il…" (21 times); W22:774, 869 "Même si il" → "Même s'il".
- W19:613, 614, 648–653 — "celui rouge", "celle jaune" → "le rouge", "la jaune" (celui needs de / qui / que / -ci / -là).
- W18:47–49 (+159, 160, 165; W20:745) — "take the ils stem for every person" → nous/vous take the nous stem (*buvions, croyiez, venions*).
- W18:232–241 — Q5 contains the author's working notes and two option lists.
- W21:933–938 — "Which is INCORRECT?" with ✅ on all four options.

**Major**
- W23:58 — "NEVER future/conditional after SI" → only for si = "if" (*Il a demandé si nous viendrions* is correct).
- W23:705–710 — Q4 key reverses the meaning ("s'il n'était pas moins timide").
- W23:669 — "je l'aurais dit" → "dite" (agreement with *la vérité*).
- W23:192 — labelled type 3, but it is a mixed conditional.
- W23:787 — quote misattributed: "Si j'aurais su, j'aurais pas v'nu" is P'tit Gibus in *La Guerre des boutons* (1962).
- W22:169, 188 — sentence-initial *car* → *comme*.
- W22:1107–1112 — option *tant* is also correct.
- W21:853, 856, 871, 877 — gérondif examples break the same-subject rule; "En résumant" → "En résumé".
- W20:1016–1019 — exam key forces "C'est nous qui décide" → "décidons".
- W20:383 — "la Terre était ronde" next to a note saying universal truths stay present → "est ronde".
- W20:100 — *fier* respelled like *se fier*.
- W19:556 — "Ponds celui-ci" → "Prends celui-ci".
- W19:594 — invented proverb mixing *pêcher/pécher* → delete.
- W19:359–360 — "Le chien duquel j'ai peur" (marked incorrect) sits in the example list → delete.
- W18:888–893 — "J'espère qu'il ___ (venir)": *vient* is also correct.
- W18:828 — "les vacances" translated "obligations".
- W18:411 — "Il faut qu'ils aient faim" glossed "They must be hungry" (that is *Ils doivent avoir faim*).
- W18:169 — nonsense sentence with a note left in → delete.

**Minor**
- Respellings: W17:731, W17:78, W18:345, W18:564, W20:804, W21:997, W22:823, W22:843.
- Spelling: W19:53 "Lequels" → *lesquels*; W20:153 "raffolle" → *raffole*.
- Glosses/labels: W19:553, W18:383, W18:821, W22:889, W23:419, W20:639.
- Unnatural French: W19:366, W19:791, W19:581, W21:893, W17:828.
- Rule wording: W21:505–506, W21:324 (*vous interdisez*), W22:766, W18:531, W18:744; W22:475 quiz lost its blanks.
- Debatable: W17:335 "Il était une fois"; W20:365, 388, 632 *nier que* + subjunctive; W19:783 "Ce sont elles"; W19:53, 580, 344, 378, 380; W21:624 "Étant donné"; W21:230; W22:398, W23:398 "en grève"; W17:809 "réaliser que"; W18:970; W23:809 "nostalgie de"; second valid answers at W22:722, W22:1114, W23:691, W23:1095.
- Structure: W20:599–648 have labels instead of English translations; W22:82–85 split pair + `---` turns the cultural note into a heading; non-model sentences inside example lists (W17:392, 397, 828; W18:169, 175; W19:153, 347, 358–360, 367, 371, 594; W20:410; W21:393–397, 614–623, 877); Day 100 exam sections worth 23 (+3) and 24 points; W23:726 promises "Plût à Dieu", never taught.

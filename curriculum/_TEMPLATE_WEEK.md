---
# Copy this file to curriculum/weeks/Week_NN.md and replace every {{...}} placeholder.
# Rules: Curriculum_Framework.md sections 6-9. Check with: python tools/validate_curriculum.py curriculum/weeks/Week_NN.md
week: {{N}}                       # 1-104 core course, 105-156 optional B2
block: {{B}}                      # = (week - 1) // 4 + 1
title: "{{Week theme in English}}"
syllabus_level: {{A1|A2|B1}}
target_proficiency: "{{from framework section 2, e.g. A1+}}"
speaking_tier: {{1|2|3}}          # framework section 11
days: [{{d1}}, {{d2}}, {{d3}}, {{d4}}, {{d5}}]   # (week-1)*5+1 ... week*5
status: draft                     # draft -> ready after quality gates G1-G5
notes: ""                         # developer notes go here, never in learner content
---

# Week {{N}} — {{Week theme}}

## Day {{NNN}} — {{Lesson title}}

```yaml
day: {{NNN}}
type: lesson                      # normal week: days 1-4 lesson, day 5 review; month-end week: days 1-3 lesson, 4 review, 5 exam
title: "{{Lesson title}}"
grammar_topic: "{{grammar point}}"
can_do: "{{I can ... (one CEFR-style sentence)}}"
tags: [{{tag1}}, {{tag2}}]        # used for weakness tracking
recycles: [{{earlier tag}}]       # earlier structures reused today
```

### DIALOGUE

```yaml
scene: "{{Where and who, one line}}"
lines:                            # 4-8 lines, two voices, uses today's structure
  - {speaker: "{{Name}}", voice: f, fr: "{{French}}", en: "{{English}}"}
  - {speaker: "{{Name}}", voice: m, fr: "{{French}}", en: "{{English}}"}
  - {speaker: "{{Name}}", voice: f, fr: "{{French}}", en: "{{English}}"}
  - {speaker: "{{Name}}", voice: m, fr: "{{French}}", en: "{{English}}"}
```

### GRAMMAR

#### 1. What & why

{{2-4 sentences: what the structure is and when a speaker needs it.}}

#### 2. Form

| {{col}} | {{col}} | {{col}} |
|---|---|---|
| {{...}} | {{...}} | {{...}} |

#### 3. Use

- {{use 1}}: "{{French example}}" ({{English}})
- {{use 2}}: "{{French example}}" ({{English}})

#### 4. More examples

- "{{French example}}" ({{English}})
- "{{French example}}" ({{English}})

#### 5. Common mistakes & tips

- ❌ {{wrong}} → ✅ "{{right}}" ({{why}})
- ❌ {{wrong}} → ✅ "{{right}}" ({{why}})

### TR NOTE

{{1-4 sentences in Turkish: one concrete trap or transfer tip that comes from Turkish (framework section 13). French examples stay in French.}}

### VOCABULARY

```yaml
# exactly 5 active words; ids are fixed by the day: v(5*day-4) ... v(5*day)
- id: v{{0001}}
  fr: "{{word with article for nouns, e.g. la gare}}"
  ipa: "{{IPA without slashes}}"
  tr_hint: "{{optional Turkish-friendly reading}}"
  pos: {{noun|verb|adj|adv|prep|pron|conj|det|num|interjection|phrase}}
  gender: {{m|f|m/f|null}}
  en: "{{English}}"
  tr: "{{optional Turkish gloss}}"
  example: "{{French sentence using the word}}"
  example_en: "{{English}}"
  role: active
# ... four more active words ...
# optional receptive (recognition-only) words from the dialogue:
- {fr: "{{word}}", en: "{{English}}", tr: "{{Türkçe}}", role: receptive}
```

### PRACTICE

```yaml
# 8-12 items, controlled -> meaningful; the first two recycle earlier days (recall: true)
- id: d{{NNN}}-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "{{sentence with ____ and the base verb in brackets}}"
  answer: ["{{accepted answer}}"]
  explanation: "{{short feedback}}"
- id: d{{NNN}}-p02
  type: translate
  skill: writing
  recall: true
  prompt: "{{English or Turkish sentence to translate}}"
  answer: ["{{accepted French 1}}", "{{accepted French 2}}"]
- id: d{{NNN}}-p03
  type: mcq
  skill: grammar
  prompt: "{{...}}"
  options: ["{{a}}", "{{b}}", "{{c}}"]
  answer: "{{b}}"
  explanation: "{{...}}"
- id: d{{NNN}}-p04
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "{{French sentence to be voiced}}"
  answer: ["{{same sentence}}"]
# other types: true_false, reorder (tokens), match (pairs), listen_mcq, dictation,
#              read_answer (text), write_free (rubric, model_answer), speak_read (audio), rule (max 1 per quiz)
```

### SPEAKING

```yaml
tier: {{1|2|3}}
mode: {{read_aloud|repeat|guided_roleplay|free_talk|monologue}}
scenario: "{{situation}}"
reference: ["{{tier 1: sentences to read aloud and score}}"]
ai_role: "{{tier 2/3: who the AI plays, how it speaks}}"
goals: ["{{goal 1}}", "{{goal 2}}", "{{goal 3}}"]
starter: "{{first AI line in French}}"
```

### QUIZ

```yaml
# 6-8 items, at least 3 skills, at least 2 production items, at most 1 'rule' item
- id: d{{NNN}}-q01
  type: mcq
  skill: grammar
  prompt: "{{...}}"
  options: ["{{a}}", "{{b}}", "{{c}}", "{{d}}"]
  answer: "{{a}}"
  explanation: "{{...}}"
- id: d{{NNN}}-q02
  type: fill_blank
  skill: grammar
  prompt: "{{... ____ ... (base verb)}}"
  answer: ["{{...}}"]
```

### HOMEWORK

```yaml
type: writing
prompt: "{{task}}"
min_words: {{40}}
max_words: {{80}}
rubric: [task, grammar, vocabulary]
model_answer: "{{a correct model answer}}"
```

### CULTURE

{{Optional, 2-5 sentences of real cultural information related to the scene.}}

---

## Day {{NNN}} — {{Week N review}}

```yaml
day: {{NNN}}
type: review
title: "{{Week N review}}"
tags: [review]
```

### REVIEW

{{Short summary of the week: one table or list per structure, with one "French" (English) example each.}}

### VOCABULARY

```yaml
# 5 active words: useful phrases or function words that fit the review theme
- id: v{{....}}
  fr: "{{...}}"
  ipa: "{{...}}"
  pos: phrase
  gender: null
  en: "{{...}}"
  tr: "{{...}}"
  example: "{{...}}"
  example_en: "{{...}}"
  role: active
```

### PRACTICE

```yaml
# 10-12 mixed items covering every lesson of the week plus 2 items from earlier weeks
- id: d{{NNN}}-p01
  type: fill_blank
  skill: grammar
  prompt: "{{...}}"
  answer: ["{{...}}"]
```

### SPEAKING

```yaml
tier: {{1|2|3}}
mode: {{...}}
scenario: "{{a scene that needs all of the week's structures}}"
reference: ["{{...}}"]
ai_role: "{{...}}"
goals: ["{{...}}"]
```

### QUIZ

```yaml
- id: d{{NNN}}-q01
  type: mcq
  skill: grammar
  prompt: "{{...}}"
  options: ["{{a}}", "{{b}}", "{{c}}"]
  answer: "{{a}}"
```

---

## Day {{NNN}} — {{Month M exam}}

```yaml
day: {{NNN}}
type: exam                        # only on day 5 of weeks 4, 8, 12, ... 52
title: "{{Month M exam}}"
tags: [exam]
```

### EXAM

```yaml
format: "{{DELF-style A1 mini | DELF-style A2 mini | DELF-style B1 mini}}"
total_points: 100
pass: {overall: 50, per_section_min: 5}
sections:
  - code: CO                      # listening
    points: 25
    items:
      - {id: d{{NNN}}-q01, type: listen_mcq, skill: listening, points: 5, prompt: "{{...}}", audio: "{{...}}", options: ["{{a}}", "{{b}}", "{{c}}"], answer: "{{a}}"}
  - code: CE                      # reading
    points: 25
    items:
      - {id: d{{NNN}}-q06, type: read_answer, skill: reading, points: 5, text: "{{short text}}", prompt: "{{question}}", answer: ["{{...}}"]}
  - code: PE                      # writing
    points: 25
    items:
      - {id: d{{NNN}}-q11, type: write_free, skill: writing, points: 25, prompt: "{{task}}", rubric: [task, grammar, vocabulary, coherence], model_answer: "{{...}}"}
  - code: PO                      # speaking
    points: 25
    items:
      - {id: d{{NNN}}-q12, type: speak_read, skill: speaking, points: 12, prompt: "{{part 1 task, with time}}", audio: "{{what the examiner says — never the model answer}}", answer: ["{{model answer}}"], rubric: [task, coherence, range, accuracy]}
      - {id: d{{NNN}}-q13, type: speak_read, skill: speaking, points: 13, prompt: "{{part 2: interaction or point of view}}", audio: "{{examiner's situation, question or counter-argument}}", answer: ["{{model answer}}"], rubric: [task, interaction, range, accuracy]}
```

### VOCABULARY

```yaml
- id: v{{....}}
  fr: "{{...}}"
  ipa: "{{...}}"
  pos: phrase
  gender: null
  en: "{{...}}"
  tr: "{{...}}"
  example: "{{...}}"
  example_en: "{{...}}"
  role: active
```

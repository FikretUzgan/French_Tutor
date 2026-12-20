---
week: 5
block: 2
title: "What do you do?"
syllabus_level: A1
target_proficiency: "A1"
speaking_tier: 1
days: [21, 22, 23, 24, 25]
status: draft
notes: "First week of block 2. faire is introduced with activity chunks (du sport, de la musique); the partitive is analysed in week 6. Weather uses the impersonal il fait."
---

# Week 5 — What do you do?

## Day 021 — Qu'est-ce que tu fais ?

```yaml
day: 21
type: lesson
title: "Qu'est-ce que tu fais ?"
grammar_topic: "faire, activities and the weather"
can_do: "I can say what I do and describe the weather."
tags: [faire, activites, meteo]
recycles: [questions, verbes_er, aller]
```

### DIALOGUE

```yaml
scene: "In the school courtyard on Friday. Léa and Serdar talk about the weekend."
lines:
  - {speaker: "Léa", voice: f, fr: "Qu'est-ce que tu fais le week-end ?", en: "What do you do at the weekend?"}
  - {speaker: "Serdar", voice: m, fr: "Je fais du sport le matin et je fais de la musique l'après-midi.", en: "I do sport in the morning and I play music in the afternoon."}
  - {speaker: "Léa", voice: f, fr: "Il fait beau demain ?", en: "Is the weather nice tomorrow?"}
  - {speaker: "Serdar", voice: m, fr: "Oui, il fait beau et il fait chaud.", en: "Yes, it is nice and it is hot."}
  - {speaker: "Léa", voice: f, fr: "Alors, je fais du vélo avec Thomas.", en: "Then I am going cycling with Thomas."}
  - {speaker: "Serdar", voice: m, fr: "Vous faites du vélo au parc ?", en: "Are you cycling in the park?"}
  - {speaker: "Léa", voice: f, fr: "Oui, nous faisons du vélo et nous faisons une pause café.", en: "Yes, we cycle and we take a coffee break."}
```

### GRAMMAR

#### 1. What & why

*Faire* means "to do" or "to make". It is irregular, and it is the verb French uses for activities (*faire du sport*, *faire de la musique*) and for the weather (*il fait beau*).

#### 2. Form

| Person | Faire | English |
|---|---|---|
| je | fais | I do |
| tu | fais | you do |
| il / elle / on | fait | he / she does |
| nous | faisons | we do |
| vous | faites | you do |
| ils / elles | font | they do |

Activities: *faire du sport*, *faire de la musique*, *faire du vélo*, *faire de la danse*. Treat these as fixed chunks for now; week 6 explains *du / de la*.

Weather: *il fait beau / mauvais / chaud / froid*.

#### 3. Use

- Activity: "Je fais du sport." (I do sport.)
- Weather: "Il fait beau aujourd'hui." (The weather is nice today.)
- Question: "Qu'est-ce que tu fais ?" (What are you doing?)
- Negative: "Je ne fais pas de sport." (I do not do sport.)

#### 4. More examples

- "Nous faisons du vélo le samedi." (We cycle on Saturdays.)
- "Vous faites de la musique ?" (Do you play music?)
- "Il fait froid en hiver." (It is cold in winter.)
- "Ils font du sport à l'école." (They do sport at school.)
- "Qu'est-ce que vous faites ce soir ?" (What are you doing tonight?)
- "Elle fait de la danse." (She does dance.)

#### 5. Common mistakes & tips

- ❌ "je fait" → ✅ "je fais." (*faire* is irregular.)
- ❌ "vous faisez" → ✅ "vous faites."
- ❌ "il est chaud" for the weather → ✅ "il fait chaud." (Weather uses *faire*.)
- ❌ "je fais le sport" → ✅ "je fais du sport." (Fixed chunk with *du*.)
- ❌ "nous faisons de le vélo" → ✅ "nous faisons du vélo."

### TR NOTE

Türkçe "spor yapıyorum" ve "hava sıcak" der. Fransızca ikisi için de tek bir fiil kullanır: *faire*. *Il fait chaud* ifadesinin gerçek bir öznesi yoktur; *il* burada kişisizdir, *il y a*'daki *il* gibi. Bunu "o yapıyor" diye çevirmeyin.

### VOCABULARY

```yaml
- id: v0101
  fr: "faire"
  ipa: "fɛʁ"
  tr_hint: "fer"
  pos: verb
  gender: null
  en: "to do, to make"
  tr: "yapmak"
  example: "Qu'est-ce que tu fais ?"
  example_en: "What are you doing?"
  role: active
- id: v0102
  fr: "le sport"
  ipa: "lə spɔʁ"
  tr_hint: "lö spor"
  pos: noun
  gender: m
  en: "sport"
  tr: "spor"
  example: "Je fais du sport le matin."
  example_en: "I do sport in the morning."
  role: active
- id: v0103
  fr: "la musique"
  ipa: "la myzik"
  tr_hint: "la mü-zik"
  pos: noun
  gender: f
  en: "music"
  tr: "müzik"
  example: "Elle fait de la musique."
  example_en: "She plays music."
  role: active
- id: v0104
  fr: "le temps"
  ipa: "lə tɑ̃"
  tr_hint: "lö tan (burundan)"
  pos: noun
  gender: m
  en: "the weather"
  tr: "hava"
  example: "Il fait beau, le temps est agréable."
  example_en: "The weather is nice, it is pleasant."
  role: active
- id: v0105
  fr: "il fait beau"
  ipa: "il fɛ bo"
  tr_hint: "il fe bo"
  pos: phrase
  gender: null
  en: "the weather is nice"
  tr: "hava güzel"
  example: "Il fait beau aujourd'hui."
  example_en: "The weather is nice today."
  role: active
```

### PRACTICE

```yaml
- id: d021-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ à la gare. (aller)"
  answer: ["vais"]
  explanation: "Recall from week 4: je vais."
- id: d021-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Deux billets ____ trente euros. (coûter)"
  answer: ["coûtent"]
  explanation: "Recall from week 4: ils coûtent."
- id: d021-p03
  type: fill_blank
  skill: grammar
  prompt: "Je ____ du sport. (faire)"
  answer: ["fais"]
  explanation: "je fais."
- id: d021-p04
  type: fill_blank
  skill: grammar
  prompt: "Vous ____ de la musique. (faire)"
  answer: ["faites"]
  explanation: "vous faites."
- id: d021-p05
  type: mcq
  skill: grammar
  prompt: "Il ____ beau aujourd'hui."
  options: ["fait", "est", "a"]
  answer: "fait"
  explanation: "Weather uses faire: il fait beau."
- id: d021-p06
  type: mcq
  skill: grammar
  prompt: "Nous ____ du vélo."
  options: ["faisons", "faites", "font"]
  answer: "faisons"
  explanation: "nous faisons."
- id: d021-p07
  type: translate
  skill: writing
  prompt: "I do sport."
  answer: ["Je fais du sport."]
  explanation: "faire du sport."
- id: d021-p08
  type: translate
  skill: writing
  prompt: "The weather is cold."
  answer: ["Il fait froid."]
  explanation: "il fait + froid."
- id: d021-p09
  type: listen_mcq
  skill: listening
  prompt: "Quel temps fait-il ?"
  audio: "Il fait beau et il fait chaud."
  options: ["beau et chaud", "mauvais et froid", "beau et froid"]
  answer: "beau et chaud"
  explanation: "il fait beau et il fait chaud."
- id: d021-p10
  type: true_false
  skill: grammar
  prompt: "« Il est chaud » is the normal way to say that the weather is hot."
  answer: "faux"
  explanation: "Weather: il fait chaud."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You tell a friend what you do at the weekend and what the weather is like."
reference: ["Je fais du sport le matin.", "Il fait beau aujourd'hui.", "Nous faisons du vélo au parc."]
goals: ["Conjugate faire", "Use activity chunks", "Describe the weather"]
starter: "Qu'est-ce que tu fais le week-end ?"
```

### QUIZ

```yaml
- id: d021-q01
  type: mcq
  skill: grammar
  prompt: "Tu ____ quoi ?"
  options: ["fais", "fait", "faisons"]
  answer: "fais"
  explanation: "tu fais."
- id: d021-q02
  type: fill_blank
  skill: grammar
  prompt: "Il ____ froid en hiver. (faire)"
  answer: ["fait"]
  explanation: "il fait froid."
- id: d021-q03
  type: translate
  skill: writing
  prompt: "We do sport."
  answer: ["Nous faisons du sport."]
  explanation: "nous faisons du sport."
- id: d021-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Je fais de la musique l'après-midi. » — The person plays music in the afternoon."
  answer: "vrai"
  explanation: "l'après-midi = in the afternoon."
- id: d021-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Il fait beau et nous faisons du vélo."
  answer: ["Il fait beau et nous faisons du vélo."]
  explanation: "weather + activity."
- id: d021-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Qu'est-ce", "que", "tu", "fais", "le", "week-end"]
  answer: "Qu'est-ce que tu fais le week-end ?"
  explanation: "Question with qu'est-ce que."
- id: d021-q07
  type: write_free
  skill: writing
  prompt: "Say what you do on Saturday and Sunday, and what the weather is like."
  rubric: [task, grammar, vocabulary]
  model_answer: "Le samedi, je fais du sport le matin. L'après-midi, je fais de la musique. Le dimanche, il fait beau et je fais du vélo avec un ami."
```

### HOMEWORK

```yaml
type: writing
prompt: "Write 40-60 words about your weekend: three activities with faire, the weather on both days, and one thing you do not do."
min_words: 40
max_words: 60
rubric: [task, grammar, vocabulary]
model_answer: "Le samedi matin, je fais du sport. Il fait beau et il fait chaud. L'après-midi, je fais de la musique avec ma sœur. Le dimanche, il fait mauvais et je ne fais pas de vélo. Je fais une pause café à la maison."
```

### CULTURE

*Faire* covers a huge range of everyday actions: *faire les courses* (to do the shopping), *faire la cuisine* (to cook), *faire un voyage* (to take a trip), *faire la queue* (to queue). Weather phrases are impersonal: *il fait beau*, *il fait froid*, *il pleut* (it is raining), *il neige* (it is snowing).

---

## Day 022 — Je prends le bus

```yaml
day: 22
type: lesson
title: "Je prends le bus"
grammar_topic: "prendre and transport"
can_do: "I can say how I get to school or work."
tags: [prendre, transport, ville]
recycles: [aller, faire, questions]
```

### DIALOGUE

```yaml
scene: "In front of the school. Léa and Serdar talk about how they get to school."
lines:
  - {speaker: "Léa", voice: f, fr: "Tu vas à l'école en bus ?", en: "Do you go to school by bus?"}
  - {speaker: "Serdar", voice: m, fr: "Oui, je prends le bus le matin.", en: "Yes, I take the bus in the morning."}
  - {speaker: "Léa", voice: f, fr: "Moi, je prends le métro. Et Thomas ?", en: "Me, I take the metro. And Thomas?"}
  - {speaker: "Serdar", voice: m, fr: "Il prend le train, puis il va à pied.", en: "He takes the train, then he walks."}
  - {speaker: "Léa", voice: f, fr: "Thomas et moi, nous prenons le bus ensemble le soir.", en: "Thomas and I take the bus together in the evening."}
  - {speaker: "Serdar", voice: m, fr: "Ah, vous prenez le bus ensemble ? C'est pratique.", en: "Ah, you take the bus together? That is handy."}
```

### GRAMMAR

#### 1. What & why

*Prendre* means "to take". With transport it replaces the English "to take / to catch": *je prends le bus*. For walking and cycling French uses *à pied* and *à vélo* with *aller*, not *prendre*.

#### 2. Form

| Person | Prendre | English |
|---|---|---|
| je | prends | I take |
| tu | prends | you take |
| il / elle / on | prend | he / she takes |
| nous | prenons | we take |
| vous | prenez | you take |
| ils / elles | prennent | they take |

| Transport | Expression |
|---|---|
| bus | prendre le bus |
| metro | prendre le métro |
| train | prendre le train |
| plane | prendre l'avion |
| on foot | aller à pied |
| by bike | aller à vélo |

#### 3. Use

- Transport: "Je prends le bus le matin." (I take the bus in the morning.)
- Walking: "Je vais à l'école à pied." (I walk to school.)
- Question: "Tu prends le métro ?" (Do you take the metro?)
- Two steps: "Il prend le train, puis il va à pied." (He takes the train, then he walks.)

#### 4. More examples

- "Nous prenons le métro à la gare." (We take the metro at the station.)
- "Elles prennent le train pour Paris." (They take the train to Paris.)
- "Vous prenez le bus ?" (Do you take the bus?)
- "Je vais au marché à vélo." (I go to the market by bike.)
- "Il prend le bus et il va à pied après." (He takes the bus and then walks.)
- "C'est pratique, le métro." (The metro is handy.)

#### 5. Common mistakes & tips

- ❌ "je prend" → ✅ "je prends."
- ❌ "ils prendent" → ✅ "ils prennent." (Double n.)
- ❌ "je prends à vélo" → ✅ "je vais à vélo." (No *prendre* with *à vélo*.)
- ❌ "je prends à pied" → ✅ "je vais à pied."
- ❌ "je prends le pied" → ✅ "je vais à pied." (*le pied* is the body part.)

### TR NOTE

Türkçe *otobüse binmek* der. Fransızca *prendre* (almak) kullanır: biçim olarak "otobüsü almak"a yakındır ama anlam aynıdır. Yürüyerek gitmek için *aller à pied* denir, içinde "yürümek" fiili yoktur; *marcher* de vardır, ama "nasıl gidiyorsun?" sorusunun standart yanıtı *je vais à pied*'dir.

### VOCABULARY

```yaml
- id: v0106
  fr: "prendre"
  ipa: "pʁɑ̃dʁ"
  tr_hint: "prandr"
  pos: verb
  gender: null
  en: "to take"
  tr: "binmek, almak"
  example: "Je prends le bus."
  example_en: "I take the bus."
  role: active
- id: v0107
  fr: "le bus"
  ipa: "lə bys"
  tr_hint: "lö büs"
  pos: noun
  gender: m
  en: "the bus"
  tr: "otobüs"
  example: "Le bus est pratique."
  example_en: "The bus is handy."
  role: active
- id: v0108
  fr: "le métro"
  ipa: "lə metʁo"
  tr_hint: "lö met-ro"
  pos: noun
  gender: m
  en: "the metro"
  tr: "metro"
  example: "Je prends le métro le matin."
  example_en: "I take the metro in the morning."
  role: active
- id: v0109
  fr: "le train"
  ipa: "lə tʁɛ̃"
  tr_hint: "lö tren (burundan)"
  pos: noun
  gender: m
  en: "the train"
  tr: "tren"
  example: "Elle prend le train pour Paris."
  example_en: "She takes the train to Paris."
  role: active
- id: v0110
  fr: "le vélo"
  ipa: "lə velo"
  tr_hint: "lö ve-lo"
  pos: noun
  gender: m
  en: "the bike"
  tr: "bisiklet"
  example: "Je vais au marché à vélo."
  example_en: "I go to the market by bike."
  role: active
```

### PRACTICE

```yaml
- id: d022-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ du sport. (faire)"
  answer: ["fais"]
  explanation: "Recall from day 21: je fais."
- id: d022-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Il ____ beau aujourd'hui. (faire)"
  answer: ["fait"]
  explanation: "Recall from day 21: il fait beau."
- id: d022-p03
  type: fill_blank
  skill: grammar
  prompt: "Je ____ le bus. (prendre)"
  answer: ["prends"]
  explanation: "je prends."
- id: d022-p04
  type: fill_blank
  skill: grammar
  prompt: "Elle ____ le métro. (prendre)"
  answer: ["prend"]
  explanation: "elle prend."
- id: d022-p05
  type: mcq
  skill: grammar
  prompt: "Ils ____ le train."
  options: ["prennent", "prendent", "prend"]
  answer: "prennent"
  explanation: "ils prennent (double n)."
- id: d022-p06
  type: mcq
  skill: grammar
  prompt: "Je vais à l'école ____ pied."
  options: ["à", "en", "au"]
  answer: "à"
  explanation: "à pied = on foot."
- id: d022-p07
  type: translate
  skill: writing
  prompt: "I take the bus."
  answer: ["Je prends le bus."]
  explanation: "prendre + le bus."
- id: d022-p08
  type: translate
  skill: writing
  prompt: "We go on foot."
  answer: ["Nous allons à pied."]
  explanation: "aller à pied."
- id: d022-p09
  type: listen_mcq
  skill: listening
  prompt: "Quel transport est-ce que la personne prend ?"
  audio: "Je prends le métro le matin."
  options: ["le métro", "le bus", "le train"]
  answer: "le métro"
  explanation: "le métro."
- id: d022-p10
  type: true_false
  skill: grammar
  prompt: "« je prends à vélo » is correct."
  answer: "faux"
  explanation: "je vais à vélo."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You explain how you and two friends get to school."
reference: ["Je prends le bus le matin.", "Elle prend le métro.", "Nous allons à l'école à pied."]
goals: ["Conjugate prendre", "Use transport expressions", "Contrast prendre and aller à"]
starter: "Tu vas à l'école en bus ?"
```

### QUIZ

```yaml
- id: d022-q01
  type: mcq
  skill: grammar
  prompt: "Tu ____ le bus ?"
  options: ["prends", "prend", "prenez"]
  answer: "prends"
  explanation: "tu prends."
- id: d022-q02
  type: fill_blank
  skill: grammar
  prompt: "Nous ____ le train. (prendre)"
  answer: ["prenons"]
  explanation: "nous prenons."
- id: d022-q03
  type: translate
  skill: writing
  prompt: "She takes the metro."
  answer: ["Elle prend le métro."]
  explanation: "elle prend."
- id: d022-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Il prend le train, puis il va à pied. » — He walks after the train."
  answer: "vrai"
  explanation: "il va à pied = he walks."
- id: d022-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Nous allons à l'école à vélo."
  answer: ["Nous allons à l'école à vélo."]
  explanation: "aller + à vélo."
- id: d022-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Je", "prends", "le", "bus", "le", "matin"]
  answer: "Je prends le bus le matin."
  explanation: "prendre le bus + time."
- id: d022-q07
  type: write_free
  skill: writing
  prompt: "Explain how you get to school or work in three sentences, with one transport and one walking or cycling phrase."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je prends le bus le matin. Le bus est pratique et il est près de chez moi. Le soir, je vais à pied quand il fait beau."
```

### HOMEWORK

```yaml
type: writing
prompt: "Write 40-60 words about transport: how you get to school, how a friend gets to work, and what you do when the weather is nice."
min_words: 40
max_words: 60
rubric: [task, grammar, vocabulary]
model_answer: "Je prends le métro le matin, parce que c'est rapide. Mon ami Thomas prend le train et il va à pied après la gare. Quand il fait beau, nous allons au parc à vélo. Le soir, je rentre à pied."
```

### CULTURE

In Paris the metro is the fastest way across the city; in Lyon, Lille and Toulouse the metro and tram network is also called *le métro* or *le tram*. A ticket is *un ticket* or, on a card, *un titre de transport*. Many French people walk short distances (*à pied*) and use *le vélo* in cities with bike lanes.

---

## Day 023 — Je peux, je veux

```yaml
day: 23
type: lesson
title: "Je peux, je veux"
grammar_topic: "pouvoir and vouloir + infinitive"
can_do: "I can say what I can, cannot and want to do."
tags: [pouvoir, vouloir, infinitif]
recycles: [faire, prendre, questions]
```

### DIALOGUE

```yaml
scene: "In the school corridor. Serdar asks Léa about the afternoon."
lines:
  - {speaker: "Serdar", voice: m, fr: "Tu peux m'aider cet après-midi ?", en: "Can you help me this afternoon?"}
  - {speaker: "Léa", voice: f, fr: "Oui, je peux. Qu'est-ce que tu veux faire ?", en: "Yes, I can. What do you want to do?"}
  - {speaker: "Serdar", voice: m, fr: "Je veux aller au cinéma, mais je dois étudier.", en: "I want to go to the cinema, but I have to study."}
  - {speaker: "Léa", voice: f, fr: "Tu peux étudier le matin et aller au cinéma le soir.", en: "You can study in the morning and go to the cinema in the evening."}
  - {speaker: "Serdar", voice: m, fr: "Bonne idée ! Tu veux venir avec moi ?", en: "Good idea! Do you want to come with me?"}
  - {speaker: "Léa", voice: f, fr: "Oui, je veux bien. On peut prendre le bus.", en: "Yes, I'd love to. We can take the bus."}
```

### GRAMMAR

#### 1. What & why

*Pouvoir* (can, to be able to) and *vouloir* (to want) are followed by another verb in the infinitive: *je peux venir*, *je veux sortir*. The second verb never changes.

#### 2. Form

| Person | Pouvoir | Vouloir |
|---|---|---|
| je | peux | veux |
| tu | peux | veux |
| il / elle / on | peut | veut |
| nous | pouvons | voulons |
| vous | pouvez | voulez |
| ils / elles | peuvent | veulent |

#### 3. Use

- Ability: "Je peux nager." (I can swim.)
- Permission: "Est-ce que je peux sortir ?" (May I go out?)
- Desire: "Je veux aller au cinéma." (I want to go to the cinema.)
- Invitation: "Tu veux venir avec moi ?" (Do you want to come with me?)

#### 4. More examples

- "Tu peux m'aider ?" (Can you help me?)
- "Nous pouvons cuisiner ce soir." (We can cook tonight.)
- "Elle veut nager, mais il fait froid." (She wants to swim, but it is cold.)
- "Vous voulez prendre le train ?" (Do you want to take the train?)
- "Ils peuvent aller au marché à pied." (They can walk to the market.)
- "Je veux bien !" (I'd love to!)

#### 5. Common mistakes & tips

- ❌ "Je peux vais." → ✅ "Je peux aller." (Infinitive after *pouvoir*.)
- ❌ "Je veux vais." → ✅ "Je veux aller." (Same rule: the second verb stays in the infinitive.)
- ❌ "nous pouvont" → ✅ "nous pouvons."
- ❌ "ils voulent" → ✅ "ils veulent."
- ⚠️ "Je veux" sounds blunt in a polite request → ✅ "Je voudrais." (Softer; full form in week 6.)

### TR NOTE

Türkçe yeteneği fiilin içine *-ebil-* ile (*gidebilirim*), isteği *istemek* ile (*gitmek istiyorum*) kurar. Fransızca iki ayrı fiil kullanır, *pouvoir* ve *vouloir*; ikinci fiil mastar olarak kalır: *je peux aller*, *je veux aller*. İkinci fiili çekimlemeyin.

### VOCABULARY

```yaml
- id: v0111
  fr: "pouvoir"
  ipa: "puvwaʁ"
  tr_hint: "pu-vvar"
  pos: verb
  gender: null
  en: "can, to be able to"
  tr: "-ebilmek"
  example: "Je peux nager."
  example_en: "I can swim."
  role: active
- id: v0112
  fr: "vouloir"
  ipa: "vulwaʁ"
  tr_hint: "vu-lvar"
  pos: verb
  gender: null
  en: "to want"
  tr: "istemek"
  example: "Je veux aller au cinéma."
  example_en: "I want to go to the cinema."
  role: active
- id: v0113
  fr: "aider"
  ipa: "ede"
  tr_hint: "e-de"
  pos: verb
  gender: null
  en: "to help"
  tr: "yardım etmek"
  example: "Tu peux m'aider ?"
  example_en: "Can you help me?"
  role: active
- id: v0114
  fr: "nager"
  ipa: "naʒe"
  tr_hint: "na-je"
  pos: verb
  gender: null
  en: "to swim"
  tr: "yüzmek"
  example: "Elle veut nager."
  example_en: "She wants to swim."
  role: active
- id: v0115
  fr: "cuisiner"
  ipa: "kɥizine"
  tr_hint: "küi-zi-ne"
  pos: verb
  gender: null
  en: "to cook"
  tr: "yemek yapmak"
  example: "Nous pouvons cuisiner ce soir."
  example_en: "We can cook tonight."
  role: active
```

### PRACTICE

```yaml
- id: d023-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ le bus. (prendre)"
  answer: ["prends"]
  explanation: "Recall from day 22: je prends."
- id: d023-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Ils ____ le train. (prendre)"
  answer: ["prennent"]
  explanation: "Recall from day 22: ils prennent."
- id: d023-p03
  type: fill_blank
  skill: grammar
  prompt: "Je ____ venir. (pouvoir)"
  answer: ["peux"]
  explanation: "je peux + infinitive."
- id: d023-p04
  type: fill_blank
  skill: grammar
  prompt: "Elle ____ sortir. (vouloir)"
  answer: ["veut"]
  explanation: "elle veut."
- id: d023-p05
  type: mcq
  skill: grammar
  prompt: "Nous ____ aller au cinéma."
  options: ["pouvons", "pouvez", "peuvent"]
  answer: "pouvons"
  explanation: "nous pouvons."
- id: d023-p06
  type: mcq
  skill: grammar
  prompt: "Ils ____ étudier."
  options: ["veulent", "voulez", "voulons"]
  answer: "veulent"
  explanation: "ils veulent."
- id: d023-p07
  type: translate
  skill: writing
  prompt: "I can come."
  answer: ["Je peux venir."]
  explanation: "pouvoir + infinitive."
- id: d023-p08
  type: translate
  skill: writing
  prompt: "She wants to swim."
  answer: ["Elle veut nager."]
  explanation: "vouloir + infinitive."
- id: d023-p09
  type: listen_mcq
  skill: listening
  prompt: "Qu'est-ce que la personne veut faire ?"
  audio: "Je veux aller au cinéma."
  options: ["aller au cinéma", "aller au marché", "étudier"]
  answer: "aller au cinéma"
  explanation: "au cinéma."
- id: d023-p10
  type: true_false
  skill: grammar
  prompt: "« Je peux vais » is correct."
  answer: "faux"
  explanation: "je peux aller."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You tell a friend what you can and want to do this afternoon."
reference: ["Je peux venir cet après-midi.", "Je veux aller au cinéma.", "Nous pouvons prendre le bus."]
goals: ["Conjugate pouvoir and vouloir", "Use the infinitive after them", "Ask for permission"]
starter: "Tu peux m'aider cet après-midi ?"
```

### QUIZ

```yaml
- id: d023-q01
  type: mcq
  skill: grammar
  prompt: "Tu ____ nager ?"
  options: ["peux", "peut", "pouvez"]
  answer: "peux"
  explanation: "tu peux."
- id: d023-q02
  type: fill_blank
  skill: grammar
  prompt: "Nous ____ cuisiner. (vouloir)"
  answer: ["voulons"]
  explanation: "nous voulons."
- id: d023-q03
  type: translate
  skill: writing
  prompt: "I want to help."
  answer: ["Je veux aider."]
  explanation: "vouloir + infinitive."
- id: d023-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Elle veut nager, mais il fait froid. » — She wants to swim."
  answer: "vrai"
  explanation: "elle veut nager."
- id: d023-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Nous pouvons prendre le bus."
  answer: ["Nous pouvons prendre le bus."]
  explanation: "pouvoir + infinitive."
- id: d023-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Tu", "veux", "venir", "avec", "moi"]
  answer: "Tu veux venir avec moi ?"
  explanation: "vouloir + infinitive + avec moi."
- id: d023-q07
  type: write_free
  skill: writing
  prompt: "Write three sentences: one thing you can do, one you cannot do, and one you want to do this week."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je peux cuisiner, mais je ne peux pas nager. Je veux aller au cinéma samedi. Je veux aussi aider mon frère avec ses devoirs."
```

### HOMEWORK

```yaml
type: writing
prompt: "Write 40-60 words: three things you can do, one you cannot do, and two things you want to do this month."
min_words: 40
max_words: 60
rubric: [task, grammar, vocabulary]
model_answer: "Je peux nager et je peux cuisiner. Je peux aussi aider mes amis. Je ne peux pas jouer du piano. Ce mois-ci, je veux aller au cinéma et je veux faire du vélo avec Léa. Elle veut venir avec moi."
```

### CULTURE

To ask permission politely, French uses *Est-ce que je peux… ?* or, more formally, *Puis-je… ?*. *Je voudrais* (I would like) is the standard polite request in shops and cafés; *je veux* can sound abrupt with strangers. *On peut* (we can) is very common in speech and takes the same form as *il peut*.

---

## Day 024 — Je dois, il faut

```yaml
day: 24
type: lesson
title: "Je dois, il faut"
grammar_topic: "devoir and il faut + infinitive"
can_do: "I can talk about obligations and what is necessary."
tags: [devoir, obligation, infinitif]
recycles: [pouvoir, vouloir, prendre]
```

### DIALOGUE

```yaml
scene: "In the school library. Léa invites Serdar to the cinema."
lines:
  - {speaker: "Léa", voice: f, fr: "Tu veux venir au cinéma ce soir ?", en: "Do you want to come to the cinema tonight?"}
  - {speaker: "Serdar", voice: m, fr: "Je ne peux pas. Je dois étudier.", en: "I can't. I have to study."}
  - {speaker: "Léa", voice: f, fr: "Tu dois aussi travailler le week-end ?", en: "Do you also have to work at the weekend?"}
  - {speaker: "Serdar", voice: m, fr: "Oui, et il faut acheter un billet pour Paris.", en: "Yes, and I need to buy a ticket to Paris."}
  - {speaker: "Léa", voice: f, fr: "Il faut prendre le train tôt, alors.", en: "You need to take the train early, then."}
  - {speaker: "Serdar", voice: m, fr: "Oui, il faut partir à sept heures. Je suis fatigué !", en: "Yes, I have to leave at seven. I am tired!"}
```

### GRAMMAR

#### 1. What & why

*Devoir* means "must" or "to have to"; it is personal. *Il faut* also means "it is necessary", but it is impersonal: there is no subject doing the action. Both take an infinitive.

#### 2. Form

| Person | Devoir |
|---|---|
| je | dois |
| tu | dois |
| il / elle / on | doit |
| nous | devons |
| vous | devez |
| ils / elles | doivent |

*Il faut* never changes: *il faut partir*, *il faut acheter*, *il faut étudier*. It can also take a noun, with an article and no *de* of its own: *il faut de l'argent* (you need money), *il faut un billet* (you need a ticket).

#### 3. Use

- Personal obligation: "Je dois étudier." (I have to study.)
- General necessity: "Il faut prendre le train." (One has to take the train.)
- Negative: "Je ne dois pas sortir." (I must not go out.) / "Il ne faut pas fumer." (You must not smoke.)
- Question: "Est-ce que je dois partir ?" (Do I have to leave?)

#### 4. More examples

- "Tu dois travailler ce soir ?" (Do you have to work tonight?)
- "Nous devons acheter deux billets." (We have to buy two tickets.)
- "Il faut partir tôt le matin." (We have to leave early in the morning.)
- "Il ne faut pas oublier le billet." (You must not forget the ticket.)
- "Ils doivent étudier pour l'examen." (They have to study for the exam.)
- "Il faut de l'argent pour le train." (You need money for the train.)

#### 5. Common mistakes & tips

- ❌ "je doit" → ✅ "je dois."
- ❌ "il faut de partir" → ✅ "il faut partir." (No *de* before the infinitive.)
- ❌ "il faut que je pars" → ✅ "il faut que je parte" (subjunctive, later) or "je dois partir" now.
- ❌ "Je faut partir." → ✅ "Il faut partir." or "Je dois partir." (*il faut* never takes another person.)
- ✅ Both exist: *il ne faut pas partir* is general, *je ne dois pas partir* is personal.

### TR NOTE

Türkçe zorunluluğu *-meli / -malı* ekiyle (*gitmeliyim*) ya da *lazım / gerek* ile (*gitmem lazım*) anlatır. Fransızcanın iki ayrı aracı vardır: kişiye göre çekimlenen *devoir* ve sabit, kişisiz *il faut*. *Il faut partir*'de "ben" yoktur; başına özne zamiri eklemeyin.

### VOCABULARY

```yaml
- id: v0116
  fr: "devoir"
  ipa: "dəvwaʁ"
  tr_hint: "dö-vvar"
  pos: verb
  gender: null
  en: "must, to have to"
  tr: "-meli, mecbur olmak"
  example: "Je dois étudier."
  example_en: "I have to study."
  role: active
- id: v0117
  fr: "il faut"
  ipa: "il fo"
  tr_hint: "il fo"
  pos: phrase
  gender: null
  en: "it is necessary, one has to"
  tr: "gerek, lazım"
  example: "Il faut partir tôt."
  example_en: "We have to leave early."
  role: active
- id: v0118
  fr: "obligatoire"
  ipa: "ɔbliɡatwaʁ"
  tr_hint: "ob-li-ga-tvar"
  pos: adj
  gender: null
  en: "compulsory"
  tr: "zorunlu"
  example: "Le billet est obligatoire."
  example_en: "The ticket is compulsory."
  role: active
- id: v0119
  fr: "fatigué"
  ipa: "fatiɡe"
  tr_hint: "fa-ti-ge"
  pos: adj
  gender: null
  en: "tired"
  tr: "yorgun"
  example: "Je suis fatigué ce soir."
  example_en: "I am tired tonight."
  role: active
- id: v0120
  fr: "occupé"
  ipa: "ɔkype"
  tr_hint: "o-kü-pe"
  pos: adj
  gender: null
  en: "busy"
  tr: "meşgul"
  example: "Je suis occupé ce matin."
  example_en: "I am busy this morning."
  role: active
```

### PRACTICE

```yaml
- id: d024-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ venir. (pouvoir)"
  answer: ["peux"]
  explanation: "Recall from day 23: je peux."
- id: d024-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Elle ____ sortir. (vouloir)"
  answer: ["veut"]
  explanation: "Recall from day 23: elle veut."
- id: d024-p03
  type: fill_blank
  skill: grammar
  prompt: "Je ____ étudier. (devoir)"
  answer: ["dois"]
  explanation: "je dois."
- id: d024-p04
  type: fill_blank
  skill: grammar
  prompt: "Ils ____ travailler. (devoir)"
  answer: ["doivent"]
  explanation: "ils doivent."
- id: d024-p05
  type: mcq
  skill: grammar
  prompt: "____ faut partir."
  options: ["Il", "Elle", "On"]
  answer: "Il"
  explanation: "il faut is impersonal."
- id: d024-p06
  type: mcq
  skill: grammar
  prompt: "Il faut ____ un billet."
  options: ["acheter", "achète", "achètes"]
  answer: "acheter"
  explanation: "il faut + infinitive."
- id: d024-p07
  type: translate
  skill: writing
  prompt: "I have to study."
  answer: ["Je dois étudier."]
  explanation: "devoir + infinitive."
- id: d024-p08
  type: translate
  skill: writing
  prompt: "We have to take the train."
  answer: ["Nous devons prendre le train.", "Il faut prendre le train."]
  explanation: "devoir or il faut + infinitive."
- id: d024-p09
  type: listen_mcq
  skill: listening
  prompt: "Qu'est-ce que la personne doit faire ?"
  audio: "Je dois étudier ce soir."
  options: ["étudier", "sortir", "travailler"]
  answer: "étudier"
  explanation: "je dois étudier."
- id: d024-p10
  type: true_false
  skill: grammar
  prompt: "« Il faut de partir » is correct."
  answer: "faux"
  explanation: "il faut partir."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You explain why you cannot go out tonight and what you have to do."
reference: ["Je dois étudier ce soir.", "Il faut prendre le train tôt.", "Je ne peux pas sortir."]
goals: ["Conjugate devoir", "Use il faut + infinitive", "Refuse politely"]
starter: "Tu veux venir au cinéma ce soir ?"
```

### QUIZ

```yaml
- id: d024-q01
  type: mcq
  skill: grammar
  prompt: "Tu ____ travailler ?"
  options: ["dois", "doit", "devez"]
  answer: "dois"
  explanation: "tu dois."
- id: d024-q02
  type: fill_blank
  skill: grammar
  prompt: "Il ____ partir tôt. (falloir)"
  answer: ["faut"]
  explanation: "il faut."
- id: d024-q03
  type: translate
  skill: writing
  prompt: "You have to take the bus."
  answer: ["Tu dois prendre le bus.", "Il faut prendre le bus."]
  explanation: "devoir / il faut + infinitive."
- id: d024-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Il faut acheter un billet pour Paris. » — You need to buy a ticket."
  answer: "vrai"
  explanation: "il faut acheter = one has to buy."
- id: d024-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Je dois étudier et il faut partir tôt."
  answer: ["Je dois étudier et il faut partir tôt."]
  explanation: "devoir + il faut."
- id: d024-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Il", "faut", "prendre", "le", "train"]
  answer: "Il faut prendre le train."
  explanation: "il faut + infinitive + object."
- id: d024-q07
  type: write_free
  skill: writing
  prompt: "Write three obligations: one for you, one for a friend, and one general rule with il faut."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je dois étudier ce soir. Mon amie Léa doit travailler samedi. Il faut prendre le train tôt pour aller à Paris."
```

### HOMEWORK

```yaml
type: writing
prompt: "Write 40-60 words about your week: three obligations with devoir, one general rule with il faut, and one thing you are free to do."
min_words: 40
max_words: 60
rubric: [task, grammar, vocabulary]
model_answer: "Cette semaine, je dois étudier pour l'examen. Je dois aussi aider ma sœur et je dois travailler samedi. Il faut acheter un billet pour Paris. Dimanche, je ne travaille pas : je peux faire du vélo avec Léa et nous pouvons cuisiner le soir."
```

### CULTURE

*Il faut* is one of the most frequent phrases in spoken French: *il faut partir*, *il faut manger*, *il ne faut pas fumer*. Public signs often use it in the negative. *Bon courage* is the standard encouragement before work or an exam, and *je suis occupé* is the polite way to say you are busy.

---

## Day 025 — Week 5 review

```yaml
day: 25
type: review
title: "Week 5 review"
tags: [review]
```

### REVIEW

| Function | Structure | Example |
|---|---|---|
| Talk about activities | faire + du / de la | "Je fais du sport." (I do sport.) |
| Describe the weather | il fait + adjective | "Il fait beau et il fait chaud." |
| Say how you travel | prendre + transport | "Je prends le bus." (I take the bus.) |
| Walk or cycle | aller à pied / à vélo | "Je vais à l'école à pied." |
| Say what you can do | pouvoir + infinitive | "Je peux nager." (I can swim.) |
| Say what you want | vouloir + infinitive | "Je veux sortir." (I want to go out.) |
| Say what you must do | devoir + infinitive | "Je dois étudier." (I have to study.) |
| State a general rule | il faut + infinitive | "Il faut partir tôt." (One has to leave early.) |

Check yourself before the quiz:

- Conjugate *faire*, *prendre*, *pouvoir*, *vouloir* and *devoir* in all six persons.
- Describe the weather in three sentences.
- Say how you get to school and how a friend gets to work.
- Give two personal obligations and one general rule.

### VOCABULARY

```yaml
- id: v0121
  fr: "souvent"
  ipa: "suvɑ̃"
  tr_hint: "su-van (burundan)"
  pos: adv
  gender: null
  en: "often"
  tr: "sık sık"
  example: "Je fais souvent du sport."
  example_en: "I often do sport."
  role: active
- id: v0122
  fr: "toujours"
  ipa: "tuʒuʁ"
  tr_hint: "tu-jur"
  pos: adv
  gender: null
  en: "always"
  tr: "her zaman"
  example: "Il prend toujours le métro."
  example_en: "He always takes the metro."
  role: active
- id: v0123
  fr: "jamais"
  ipa: "ʒamɛ"
  tr_hint: "ja-me"
  pos: adv
  gender: null
  en: "never"
  tr: "hiçbir zaman"
  example: "Je ne sors jamais le lundi."
  example_en: "I never go out on Mondays."
  role: active
- id: v0124
  fr: "parfois"
  ipa: "paʁfwa"
  tr_hint: "par-fva"
  pos: adv
  gender: null
  en: "sometimes"
  tr: "bazen"
  example: "Parfois, je vais au marché à vélo."
  example_en: "Sometimes I go to the market by bike."
  role: active
- id: v0125
  fr: "d'abord"
  ipa: "dabɔʁ"
  tr_hint: "da-bor"
  pos: adv
  gender: null
  en: "first"
  tr: "önce"
  example: "D'abord, je prends le bus."
  example_en: "First, I take the bus."
  role: active
```

### PRACTICE

```yaml
- id: d025-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ du sport. (faire)"
  answer: ["fais"]
  explanation: "Recall from day 21: je fais."
- id: d025-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ le bus. (prendre)"
  answer: ["prends"]
  explanation: "Recall from day 22: je prends."
- id: d025-p03
  type: fill_blank
  skill: grammar
  prompt: "Je ____ venir. (pouvoir)"
  answer: ["peux"]
  explanation: "pouvoir + infinitive."
- id: d025-p04
  type: fill_blank
  skill: grammar
  prompt: "Elle ____ étudier. (devoir)"
  answer: ["doit"]
  explanation: "elle doit."
- id: d025-p05
  type: mcq
  skill: grammar
  prompt: "Tu ____ nager ?"
  options: ["peux", "peut", "pouvez"]
  answer: "peux"
  explanation: "tu peux."
- id: d025-p06
  type: mcq
  skill: grammar
  prompt: "____ faut partir tôt."
  options: ["Il", "Elle", "On"]
  answer: "Il"
  explanation: "il faut is impersonal."
- id: d025-p07
  type: translate
  skill: writing
  prompt: "I want to go to the cinema."
  answer: ["Je veux aller au cinéma."]
  explanation: "vouloir + infinitive + au cinéma."
- id: d025-p08
  type: translate
  skill: writing
  prompt: "We have to take the train."
  answer: ["Nous devons prendre le train.", "Il faut prendre le train."]
  explanation: "devoir / il faut + infinitive."
- id: d025-p09
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Nous", "pouvons", "faire", "du", "vélo"]
  answer: "Nous pouvons faire du vélo."
  explanation: "pouvoir + infinitive + activity."
- id: d025-p10
  type: listen_mcq
  skill: listening
  prompt: "Quel temps fait-il ?"
  audio: "Il fait beau et je prends le vélo."
  options: ["beau", "mauvais", "froid"]
  answer: "beau"
  explanation: "il fait beau."
- id: d025-p11
  type: true_false
  skill: grammar
  prompt: "« Je dois partir » means I have to leave."
  answer: "vrai"
  explanation: "devoir = to have to."
- id: d025-p12
  type: match
  skill: vocabulary
  prompt: "Associez le verbe à l'anglais."
  pairs: [["faire", "to do"], ["prendre", "to take"], ["pouvoir", "can"], ["devoir", "must"]]
  explanation: "Four verbs from this week."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "At the end of week 5 you describe your week: activities, transport, one ability and one obligation."
reference: ["Je fais du sport et je prends le bus.", "Il faut partir tôt.", "Je peux venir samedi."]
goals: ["Use faire and prendre", "Use a modal + infinitive", "State an obligation"]
starter: "Qu'est-ce que tu fais cette semaine ?"
```

### QUIZ

```yaml
- id: d025-q01
  type: mcq
  skill: grammar
  prompt: "Vous ____ le métro ?"
  options: ["prenez", "prends", "prennent"]
  answer: "prenez"
  explanation: "vous prenez."
- id: d025-q02
  type: fill_blank
  skill: grammar
  prompt: "Je ____ étudier. (devoir)"
  answer: ["dois"]
  explanation: "je dois."
- id: d025-q03
  type: translate
  skill: writing
  prompt: "She can swim."
  answer: ["Elle peut nager."]
  explanation: "pouvoir + infinitive."
- id: d025-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Il faut prendre le bus. » — You have to take the bus."
  answer: "vrai"
  explanation: "il faut prendre = one has to take."
- id: d025-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Je veux faire du sport et je dois étudier."
  answer: ["Je veux faire du sport et je dois étudier."]
  explanation: "vouloir + devoir."
- id: d025-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Il", "faut", "acheter", "un", "billet"]
  answer: "Il faut acheter un billet."
  explanation: "il faut + infinitive + object."
- id: d025-q07
  type: write_free
  skill: writing
  prompt: "Describe your week in four sentences: two activities, how you travel, one thing you can do and one obligation."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je fais du sport mardi et je fais de la musique jeudi. Je prends le bus pour aller à l'école. Je peux nager, mais je ne peux pas cuisiner. Je dois étudier ce week-end."
```

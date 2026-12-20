---
week: 3
block: 1
title: "Describing"
syllabus_level: A1
target_proficiency: "A1"
speaking_tier: 1
days: [11, 12, 13, 14, 15]
status: draft
notes: "Third week. Numbers 0-20 were introduced in week 1, so they are recycled here rather than re-taught; the new work is adjective agreement and placement. Assumes weeks 1-2."
---

# Week 3 — Describing

## Day 011 — Il est grand, elle est grande

```yaml
day: 11
type: lesson
title: "Il est grand, elle est grande"
grammar_topic: "adjective agreement in gender and number"
can_do: "I can describe people with the right adjective form."
tags: [adjectifs, accord]
recycles: [etre, articles, verbes_er]
```

### DIALOGUE

```yaml
scene: "In the school courtyard. Léa and Elif talk about their classmates."
lines:
  - {speaker: "Léa", voice: f, fr: "Regarde, c'est Thomas. Il est grand et gentil.", en: "Look, that is Thomas. He is tall and kind."}
  - {speaker: "Elif", voice: f, fr: "Oui, et Marie est grande et très gentille.", en: "Yes, and Marie is tall and very kind."}
  - {speaker: "Léa", voice: f, fr: "Ils sont contents aujourd'hui.", en: "They (Thomas and Marie) are happy today."}
  - {speaker: "Elif", voice: f, fr: "Nous sommes contentes aussi !", en: "We (two women) are happy too!"}
  - {speaker: "Léa", voice: f, fr: "Oui, nous sommes contentes toutes les deux !", en: "Yes, we are both happy!"}
```

### GRAMMAR

#### 1. What & why

A French adjective changes its form to match the person or thing it describes. This is called agreement. You already saw it with nationalities (*français / française*); the same principle applies to every adjective.

#### 2. Form

| | Masculine singular | Feminine singular | Masculine plural | Feminine plural |
|---|---|---|---|---|
| tall | grand | grande | grands | grandes |
| small | petit | petite | petits | petites |
| kind | gentil | gentille | gentils | gentilles |
| happy | content | contente | contents | contentes |
| sad | triste | triste | tristes | tristes |

The rule: add **-e** for the feminine and **-s** for the plural. If the masculine already ends in *-e*, the feminine does not change (*triste, timide, calme*).

#### 3. Use

- One man: "Thomas est grand." (Thomas is tall.)
- One woman: "Marie est grande." (Marie is tall.)
- Mixed or masculine group: "Ils sont grands." (They are tall.)
- All women: "Elles sont grandes." (They are tall.)
- With *être*, the adjective agrees with the subject, not with the speaker.

#### 4. More examples

- "Elle est petite et gentille." (She is small and kind.)
- "Ils sont contents." (They are happy — mixed group.)
- "Elles sont contentes." (They are happy — all women.)
- "Nous sommes tristes aujourd'hui." (We are sad today.)
- "Tu es grand ?" (Are you tall?)
- "Vous êtes très gentils." (You are very kind.)

#### 5. Common mistakes & tips

- ❌ "Elle est grand." → ✅ "Elle est grande." (Feminine -e.)
- ❌ "Ils sont grande." → ✅ "Ils sont grands." (Plural -s, masculine.)
- ❌ "Elles sont contents." → ✅ "Elles sont contentes." (Feminine plural -es.)
- ❌ "Marie est gentil." → ✅ "Marie est gentille." (*gentil* doubles the l.)
- ❌ "Elles sont triste." → ✅ "Elles sont tristes." (*triste* adds only -s.)

### TR NOTE

Türkçede sıfat hiç değişmez: "O uzun", "O uzun bir kadın", "Onlar uzun". Fransızca cinsiyeti ve sayıyı sıfatın kendisinde gösterir: *grand → grande → grands → grandes*. Yeni bir sıfat öğrendiğinizde dört biçimini küçük bir tablo olarak öğrenin.

### VOCABULARY

```yaml
- id: v0051
  fr: "grand"
  ipa: "ɡʁɑ̃"
  tr_hint: "gran (burundan)"
  pos: adj
  gender: null
  en: "tall, big"
  tr: "uzun, büyük"
  example: "Thomas est grand."
  example_en: "Thomas is tall."
  role: active
- id: v0052
  fr: "petit"
  ipa: "pəti"
  tr_hint: "pö-ti"
  pos: adj
  gender: null
  en: "small, short"
  tr: "küçük"
  example: "La classe est petite."
  example_en: "The class is small."
  role: active
- id: v0053
  fr: "gentil"
  ipa: "ʒɑ̃ti"
  tr_hint: "jan-ti"
  pos: adj
  gender: null
  en: "kind"
  tr: "kibar"
  example: "Thomas est gentil."
  example_en: "Thomas is kind."
  role: active
- id: v0054
  fr: "content"
  ipa: "kɔ̃tɑ̃"
  tr_hint: "kon-tan (burundan)"
  pos: adj
  gender: null
  en: "happy, pleased"
  tr: "memnun"
  example: "Elles sont contentes."
  example_en: "They are happy."
  role: active
- id: v0055
  fr: "triste"
  ipa: "tʁist"
  tr_hint: "trist"
  pos: adj
  gender: null
  en: "sad"
  tr: "üzgün"
  example: "Il est triste aujourd'hui."
  example_en: "He is sad today."
  role: active
```

### PRACTICE

```yaml
- id: d011-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Vous ____ français ? (parler)"
  answer: ["parlez"]
  explanation: "Recall from week 2: vous parlez."
- id: d011-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Il n'____ pas ici. (habiter)"
  answer: ["habite"]
  explanation: "Recall from week 2: n'habite pas."
- id: d011-p03
  type: fill_blank
  skill: grammar
  prompt: "Marie est ____. (grand)"
  answer: ["grande"]
  explanation: "Feminine adjective: grande."
- id: d011-p04
  type: fill_blank
  skill: grammar
  prompt: "Ils sont ____. (content)"
  answer: ["contents"]
  explanation: "Masculine plural: contents."
- id: d011-p05
  type: mcq
  skill: grammar
  prompt: "Elles sont ____."
  options: ["content", "contente", "contentes"]
  answer: "contentes"
  explanation: "Feminine plural: contentes."
- id: d011-p06
  type: mcq
  skill: grammar
  prompt: "Thomas est ____."
  options: ["gentil", "gentille", "gentils"]
  answer: "gentil"
  explanation: "One man: masculine singular."
- id: d011-p07
  type: translate
  skill: writing
  prompt: "She is tall and kind."
  answer: ["Elle est grande et gentille."]
  explanation: "Both adjectives take the feminine form."
- id: d011-p08
  type: match
  skill: vocabulary
  prompt: "Associez l'adjectif à l'anglais."
  pairs: [["grand", "tall"], ["petit", "small"], ["gentil", "kind"], ["triste", "sad"]]
  explanation: "Four adjectives for people."
- id: d011-p09
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Marie est grande et très gentille."
  answer: ["Marie est grande et très gentille."]
  explanation: "petite and gentille are feminine."
- id: d011-p10
  type: true_false
  skill: grammar
  prompt: "« Elles sont contents » is correct."
  answer: "faux"
  explanation: "Feminine plural: elles sont contentes."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You describe three classmates to a friend who does not know them."
reference: ["Thomas est grand et gentil.", "Marie est grande et très gentille.", "Nous sommes contents aujourd'hui."]
goals: ["Agree adjectives in gender", "Agree adjectives in number", "Use très and mais"]
starter: "Comment est Thomas ?"
```

### QUIZ

```yaml
- id: d011-q01
  type: mcq
  skill: grammar
  prompt: "Elle est ____."
  options: ["petit", "petite", "petits"]
  answer: "petite"
  explanation: "Feminine singular: petite."
- id: d011-q02
  type: fill_blank
  skill: grammar
  prompt: "Nous sommes ____. (content)"
  answer: ["contents"]
  explanation: "Masculine or mixed plural: contents."
- id: d011-q03
  type: translate
  skill: writing
  prompt: "They are happy. (all women)"
  answer: ["Elles sont contentes."]
  explanation: "All women: elles + contentes."
- id: d011-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Thomas est grand et gentil. » — Thomas is kind."
  answer: "vrai"
  explanation: "gentil = kind."
- id: d011-q05
  type: listen_mcq
  skill: listening
  prompt: "Comment est Marie ?"
  audio: "Marie est grande et gentille."
  options: ["grande et gentille", "petite et triste", "grande et triste"]
  answer: "grande et gentille"
  explanation: "grande and gentille are the feminine forms."
- id: d011-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Elle", "est", "très", "gentille"]
  answer: "Elle est très gentille."
  explanation: "Subject + être + très + adjective."
- id: d011-q07
  type: write_free
  skill: writing
  prompt: "Describe two classmates with four adjectives, using the correct gender and number."
  rubric: [task, grammar, vocabulary]
  model_answer: "Thomas est grand et gentil. Marie est grande et très gentille. Ils sont contents aujourd'hui."
```

### HOMEWORK

```yaml
type: writing
prompt: "Describe three people you know in 30-50 words: two adjectives each, with the correct agreement."
min_words: 30
max_words: 50
rubric: [task, grammar, vocabulary]
model_answer: "Ma sœur Elif est grande et gentille. Mon ami Serdar est petit et très content. Mes parents sont gentils, mais ils sont tristes aujourd'hui. Nous sommes une famille très contente."
```

### CULTURE

Physical descriptions are common in French, but some words carry judgement: *grand* and *petit* are neutral, *mince* (slim) is usually positive, while *gros* can be offensive. For personality, *gentil* and *sympathique* are the safest compliments. The adjective *grand* also means "great" in expressions such as *un grand écrivain*.

---

## Day 012 — Une voiture rouge

```yaml
day: 12
type: lesson
title: "Une voiture rouge"
grammar_topic: "adjective placement and colours"
can_do: "I can describe things with colours and put the adjective in the right place."
tags: [adjectifs, couleurs]
recycles: [accord, articles]
```

### DIALOGUE

```yaml
scene: "In the street. Léa and Elif look at the cars parked in front of the school."
lines:
  - {speaker: "Elif", voice: f, fr: "Regarde cette voiture rouge !", en: "Look at that red car!"}
  - {speaker: "Léa", voice: f, fr: "Elle est belle, mais j'aime la petite voiture blanche.", en: "It is beautiful, but I like the small white car."}
  - {speaker: "Elif", voice: f, fr: "La voiture de Thomas est noire, non ?", en: "Thomas's car is black, isn't it?"}
  - {speaker: "Léa", voice: f, fr: "Oui, et il a une nouvelle voiture bleue.", en: "Yes, and he has a new blue car."}
  - {speaker: "Elif", voice: f, fr: "Bleue ? Ce n'est pas une voiture verte ?", en: "Blue? Isn't it a green car?"}
  - {speaker: "Léa", voice: f, fr: "Non, verte, c'est la voiture de Marie.", en: "No, green is Marie's car."}
```

### GRAMMAR

#### 1. What & why

In French most adjectives come **after** the noun: *une voiture rouge*. A small group of very common, short adjectives come **before**: *une petite voiture*. Colours are adjectives too, so they agree with the noun.

#### 2. Form

| Position | Adjectives | Example |
|---|---|---|
| after the noun | colours, nationality, shape, long adjectives | une voiture rouge, un livre français |
| before the noun | grand, petit, beau, joli, jeune, vieux, nouveau, bon, mauvais | une petite voiture, un beau livre |

Colours:

| | Masculine | Feminine | Masculine plural | Feminine plural |
|---|---|---|---|---|
| red | rouge | rouge | rouges | rouges |
| blue | bleu | bleue | bleus | bleues |
| black | noir | noire | noirs | noires |
| white | blanc | blanche | blancs | blanches |
| green | vert | verte | verts | vertes |

#### 3. Use

- Colour after the noun: "une voiture rouge" (a red car).
- Short adjective before the noun: "une petite voiture" (a small car).
- Both: "une petite voiture noire" (a small black car).
- Colours from nouns (*orange*, *marron*) never change: "une voiture marron".

#### 4. More examples

- "C'est un livre français." (It is a French book.)
- "J'aime la chemise blanche." (I like the white shirt.)
- "Il a les yeux bleus." (He has blue eyes.)
- "Nous avons une vieille table." (We have an old table.)
- "Elles ont des sacs noirs." (They have black bags.)
- "C'est une jolie ville." (It is a pretty town.)

#### 5. Common mistakes & tips

- ❌ "une rouge voiture" → ✅ "une voiture rouge" (Colour after the noun.)
- ❌ "une chemise bleu" → ✅ "une chemise bleue" (Feminine -e.)
- ❌ "des yeux bleu" → ✅ "des yeux bleus" (Plural -s.)
- ❌ "une voiture blanc" → ✅ "une voiture blanche" (*blanc* has an irregular feminine.)
- ⚠️ Position changes the meaning: *un grand homme* = a great man, *un homme grand* = a tall man.

### TR NOTE

Türkçede sıfat adın önüne gelir ve hiç değişmez: "kırmızı araba". Fransızcada sıfat çoğunlukla adın arkasına gelir ve adla uyum yapar: *une voiture rouge*. Önde duran küçük grup (*petit, grand, beau, nouveau*) Türkçe konuşana tanıdık gelen kısımdır; bu listeyi istisna olarak ezberleyin.

### VOCABULARY

```yaml
- id: v0056
  fr: "rouge"
  ipa: "ʁuʒ"
  tr_hint: "ruj"
  pos: adj
  gender: null
  en: "red"
  tr: "kırmızı"
  example: "C'est une voiture rouge."
  example_en: "It is a red car."
  role: active
- id: v0057
  fr: "bleu"
  ipa: "blø"
  tr_hint: "blö"
  pos: adj
  gender: null
  en: "blue"
  tr: "mavi"
  example: "Il a les yeux bleus."
  example_en: "He has blue eyes."
  role: active
- id: v0058
  fr: "noir"
  ipa: "nwaʁ"
  tr_hint: "nvar"
  pos: adj
  gender: null
  en: "black"
  tr: "siyah"
  example: "La voiture de Thomas est noire."
  example_en: "Thomas's car is black."
  role: active
- id: v0059
  fr: "blanc"
  ipa: "blɑ̃"
  tr_hint: "blan (burundan)"
  pos: adj
  gender: null
  en: "white"
  tr: "beyaz"
  example: "J'aime la chemise blanche."
  example_en: "I like the white shirt."
  role: active
- id: v0060
  fr: "vert"
  ipa: "vɛʁ"
  tr_hint: "ver"
  pos: adj
  gender: null
  en: "green"
  tr: "yeşil"
  example: "La voiture de Marie est verte."
  example_en: "Marie's car is green."
  role: active
```

### PRACTICE

```yaml
- id: d012-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Marie est ____. (grand)"
  answer: ["grande"]
  explanation: "Recall from day 11: feminine -e."
- id: d012-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Ils sont ____. (content)"
  answer: ["contents"]
  explanation: "Recall from day 11: masculine plural."
- id: d012-p03
  type: mcq
  skill: vocabulary
  prompt: "C'est une voiture ____. (red)"
  options: ["rouge", "bleue", "verte"]
  answer: "rouge"
  explanation: "red = rouge; it ends in -e, so it does not change for une voiture."
- id: d012-p04
  type: mcq
  skill: grammar
  prompt: "C'est une chemise ____."
  options: ["bleu", "bleue", "bleus"]
  answer: "bleue"
  explanation: "chemise is feminine singular: bleue."
- id: d012-p05
  type: fill_blank
  skill: grammar
  prompt: "Les yeux de Marie sont ____. (bleu)"
  answer: ["bleus"]
  explanation: "yeux is plural: bleus."
- id: d012-p06
  type: fill_blank
  skill: grammar
  prompt: "La voiture est ____. (white)"
  answer: ["blanche"]
  explanation: "blanc has an irregular feminine: blanche."
- id: d012-p07
  type: translate
  skill: writing
  prompt: "a red car"
  answer: ["une voiture rouge"]
  explanation: "Colour after the noun."
- id: d012-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["C'est", "une", "petite", "voiture", "noire"]
  answer: "C'est une petite voiture noire."
  explanation: "petite before the noun, noire after it."
- id: d012-p09
  type: listen_mcq
  skill: listening
  prompt: "Quelle voiture est-ce que la personne aime ?"
  audio: "J'aime la petite voiture blanche."
  options: ["la petite voiture blanche", "la grande voiture rouge", "la voiture noire"]
  answer: "la petite voiture blanche"
  explanation: "petite and blanche are both feminine."
- id: d012-p10
  type: true_false
  skill: grammar
  prompt: "« une rouge voiture » is the normal order."
  answer: "faux"
  explanation: "Colours go after the noun: une voiture rouge."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You describe the cars and objects in your street to a friend."
reference: ["La voiture de Thomas est noire.", "J'aime la petite voiture blanche.", "C'est une voiture rouge."]
goals: ["Place colours after the noun", "Agree colours", "Use one short adjective before the noun"]
starter: "Regarde cette voiture rouge !"
```

### QUIZ

```yaml
- id: d012-q01
  type: mcq
  skill: grammar
  prompt: "C'est un ____ livre."
  options: ["petit", "petite", "petits"]
  answer: "petit"
  explanation: "livre is masculine singular: petit livre."
- id: d012-q02
  type: fill_blank
  skill: grammar
  prompt: "La voiture est ____. (black)"
  answer: ["noire"]
  explanation: "voiture is feminine: noire."
- id: d012-q03
  type: translate
  skill: writing
  prompt: "the blue car"
  answer: ["la voiture bleue"]
  explanation: "Colour after the noun, feminine -e."
- id: d012-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « La voiture de Marie est verte. » — Marie's car is green."
  answer: "vrai"
  explanation: "verte = green, feminine."
- id: d012-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Thomas a une nouvelle voiture bleue."
  answer: ["Thomas a une nouvelle voiture bleue."]
  explanation: "nouvelle before the noun, bleue after it."
- id: d012-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Il", "a", "une", "voiture", "rouge"]
  answer: "Il a une voiture rouge."
  explanation: "avoir + un/une + noun + colour."
- id: d012-q07
  type: write_free
  skill: writing
  prompt: "Describe your street in three sentences: three vehicles or objects with their colours."
  rubric: [task, grammar, vocabulary]
  model_answer: "Dans ma rue, il y a une petite voiture rouge et une grande voiture noire. J'aime la voiture blanche de Marie. La porte de mon immeuble est verte."
```

### HOMEWORK

```yaml
type: writing
prompt: "Describe five objects around you in 30-50 words, each with a colour and the correct agreement."
min_words: 30
max_words: 50
rubric: [task, grammar, vocabulary]
model_answer: "Dans ma chambre, il y a une table blanche et une chaise noire. Mon sac est bleu et mon livre est rouge. J'ai une petite lampe verte. J'aime ma chambre."
```

### CULTURE

Colours that come from nouns are invariable: *une voiture marron* (chestnut), *un pull orange*. Colours can also be nouns: *le rouge* and *le bleu* are the colours themselves. In French shops the size and colour usually come after the noun: *une chemise bleue, taille 40*.

---

## Day 013 — Les yeux, les cheveux

```yaml
day: 13
type: lesson
title: "Les yeux, les cheveux"
grammar_topic: "plural nouns and adjectives, avoir for body parts, quel / combien de"
can_do: "I can describe someone's hair, eyes and glasses."
tags: [pluriel, adjectifs, description]
recycles: [avoir, couleurs, accord]
```

### DIALOGUE

```yaml
scene: "In the classroom. Elif and Léa look at a photo of the new student."
lines:
  - {speaker: "Elif", voice: f, fr: "Regarde, c'est la nouvelle étudiante.", en: "Look, that is the new student."}
  - {speaker: "Léa", voice: f, fr: "Elle est comment ?", en: "What is she like?"}
  - {speaker: "Elif", voice: f, fr: "Elle est grande. Elle a les cheveux noirs et les yeux verts.", en: "She is tall. She has black hair and green eyes."}
  - {speaker: "Léa", voice: f, fr: "Quel âge est-ce qu'elle a ?", en: "How old is she?"}
  - {speaker: "Elif", voice: f, fr: "Peut-être vingt ans. Et elle a des lunettes noires.", en: "Maybe twenty. And she has black glasses."}
  - {speaker: "Léa", voice: f, fr: "Ah, c'est la fille à côté de la fenêtre !", en: "Ah, that is the girl next to the window!"}
```

### GRAMMAR

#### 1. What & why

To describe someone you need plurals: hair and eyes are plural in French, and the adjectives that go with them are plural too. French also uses *avoir* + a definite article for body parts, and two question words to ask about a description.

#### 2. Form

| | Singular | Plural |
|---|---|---|
| noun | un livre, une table | des livres, des tables |
| adjective | grand, grande | grands, grandes |
| noun in -al | un journal | des journaux |
| adjective in -eau | beau | beaux |

Body parts with *avoir* use *le / la / les*, not a possessive:

| | Example | English |
|---|---|---|
| hair | "Elle a les cheveux noirs." | She has black hair. |
| eyes | "Il a les yeux bleus." | He has blue eyes. |
| glasses | "Elle a des lunettes." | She wears glasses. |

Questions: *quel / quelle / quels / quelles* agree with the noun; *combien de* + noun.

#### 3. Use

- Describe: "Elle a les cheveux noirs et les yeux verts." (She has black hair and green eyes.)
- Ask which: "Quelle couleur est-ce que tu aimes ?" (Which colour do you like?)
- Ask age: "Quel âge est-ce qu'elle a ?" (How old is she?)
- Ask a quantity: "Combien d'étudiants est-ce qu'il y a ?" (How many students are there?)

#### 4. More examples

- "Il a les cheveux courts." (He has short hair.)
- "Elle a les yeux marron." (She has brown eyes — *marron* does not change.)
- "Quels livres est-ce que tu aimes ?" (Which books do you like?)
- "Quelles langues est-ce que tu parles ?" (Which languages do you speak?)
- "Combien de frères est-ce qu'il a ?" (How many brothers does he have?)
- "Ils ont des lunettes." (They wear glasses.)

#### 5. Common mistakes & tips

- ❌ "les cheveux noir" → ✅ "les cheveux noirs." (Plural adjective.)
- ⚠️ "Elle a des cheveux noirs." is possible, but the standard description is ✅ "Elle a les cheveux noirs." (French usually uses *les* for hair and eyes.)
- ❌ "Combien étudiants ?" → ✅ "Combien d'étudiants ?" (*de* after *combien*.)
- ❌ "Quel couleur ?" → ✅ "Quelle couleur ?" (*couleur* is feminine.)
- ❌ "des yeux bleu" → ✅ "des yeux bleus." (Plural -s.)

### TR NOTE

Türkçe vücut bölümlerinde iyelik kullanır ("siyah saçları var"); Fransızca bir kişiyi betimlerken genellikle belirli artikel kullanır: *elle a les cheveux noirs*, kelimesi kelimesine "siyah saçlara sahip". İyelikli *ses cheveux* betimleme kalıbı değildir; kişinin kendi saçını işaret eder. *Quel* de sıfat gibi uyum yapar (*quelle couleur*); Türkçedeki *hangi* ise hiç değişmez.

### VOCABULARY

```yaml
- id: v0061
  fr: "les yeux"
  ipa: "le zjø"
  tr_hint: "le zyö"
  pos: noun
  gender: m
  en: "the eyes"
  tr: "gözler"
  example: "Elle a les yeux verts."
  example_en: "She has green eyes."
  role: active
- id: v0062
  fr: "les cheveux"
  ipa: "le ʃəvø"
  tr_hint: "le şö-vö"
  pos: noun
  gender: m
  en: "the hair"
  tr: "saç"
  example: "Il a les cheveux noirs."
  example_en: "He has black hair."
  role: active
- id: v0063
  fr: "quel"
  ipa: "kɛl"
  tr_hint: "kel"
  pos: det
  gender: null
  en: "which (masculine)"
  tr: "hangi"
  example: "Quel âge est-ce qu'elle a ?"
  example_en: "How old is she?"
  role: active
- id: v0064
  fr: "quelle"
  ipa: "kɛl"
  tr_hint: "kel"
  pos: det
  gender: null
  en: "which (feminine)"
  tr: "hangi"
  example: "Quelle couleur est-ce que tu aimes ?"
  example_en: "Which colour do you like?"
  role: active
- id: v0065
  fr: "plusieurs"
  ipa: "plyzjœʁ"
  tr_hint: "plü-zyör"
  pos: det
  gender: null
  en: "several"
  tr: "birkaç"
  example: "Il y a plusieurs étudiants dans la classe."
  example_en: "There are several students in the class."
  role: active
```

### PRACTICE

```yaml
- id: d013-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "La voiture est ____. (black)"
  answer: ["noire"]
  explanation: "Recall from day 12: feminine noire."
- id: d013-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Les yeux de Marie sont ____. (bleu)"
  answer: ["bleus"]
  explanation: "Recall from day 12: plural bleus."
- id: d013-p03
  type: mcq
  skill: grammar
  prompt: "Elle a les cheveux ____."
  options: ["noir", "noirs", "noires"]
  answer: "noirs"
  explanation: "cheveux is masculine plural: noirs."
- id: d013-p04
  type: mcq
  skill: grammar
  prompt: "____ couleur est-ce que tu aimes ?"
  options: ["Quel", "Quelle", "Quels"]
  answer: "Quelle"
  explanation: "couleur is feminine: quelle."
- id: d013-p05
  type: fill_blank
  skill: grammar
  prompt: "____ âge est-ce qu'elle a ? (which)"
  answer: ["Quel"]
  explanation: "âge is masculine: quel."
- id: d013-p06
  type: fill_blank
  skill: grammar
  prompt: "Combien ____ étudiants est-ce qu'il y a ?"
  answer: ["d'"]
  explanation: "combien de + noun; de elides before a vowel."
- id: d013-p07
  type: translate
  skill: writing
  prompt: "She has blue eyes."
  answer: ["Elle a les yeux bleus.", "Elle a des yeux bleus."]
  explanation: "avoir + les yeux + adjective."
- id: d013-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Il", "a", "les", "cheveux", "noirs"]
  answer: "Il a les cheveux noirs."
  explanation: "avoir + les cheveux + colour."
- id: d013-p09
  type: listen_mcq
  skill: listening
  prompt: "Quelle est la couleur des yeux ?"
  audio: "Elle a les cheveux noirs et les yeux verts."
  options: ["verts", "noirs", "bleus"]
  answer: "verts"
  explanation: "les yeux verts = green eyes."
- id: d013-p10
  type: true_false
  skill: grammar
  prompt: "« Combien étudiants » is correct."
  answer: "faux"
  explanation: "combien de + noun: combien d'étudiants."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You describe a classmate from a photo: height, hair, eyes and glasses."
reference: ["Elle a les cheveux noirs.", "Il a les yeux bleus.", "Quel âge est-ce qu'elle a ?"]
goals: ["Use plural adjectives", "Describe with avoir + les", "Ask with quel / quelle"]
starter: "Elle est comment, la nouvelle étudiante ?"
```

### QUIZ

```yaml
- id: d013-q01
  type: mcq
  skill: grammar
  prompt: "Elle a les yeux ____."
  options: ["vert", "verts", "vertes"]
  answer: "verts"
  explanation: "yeux is masculine plural: verts."
- id: d013-q02
  type: fill_blank
  skill: grammar
  prompt: "____ âge est-ce qu'il a ? (which)"
  answer: ["Quel"]
  explanation: "âge is masculine: quel."
- id: d013-q03
  type: translate
  skill: writing
  prompt: "He has black hair."
  answer: ["Il a les cheveux noirs.", "Il a des cheveux noirs."]
  explanation: "avoir + les cheveux + noirs."
- id: d013-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Elle a les cheveux noirs et les yeux verts. » — Her eyes are green."
  answer: "vrai"
  explanation: "les yeux verts = green eyes."
- id: d013-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Il a les cheveux noirs et les yeux bleus."
  answer: ["Il a les cheveux noirs et les yeux bleus."]
  explanation: "noirs and bleus are masculine plural."
- id: d013-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Quelle", "couleur", "est-ce", "que", "tu", "aimes"]
  answer: "Quelle couleur est-ce que tu aimes ?"
  explanation: "quelle + noun + est-ce que + subject + verb."
- id: d013-q07
  type: write_free
  skill: writing
  prompt: "Describe a classmate in three sentences: height, hair, eyes and glasses."
  rubric: [task, grammar, vocabulary]
  model_answer: "Marie est grande. Elle a les cheveux noirs et les yeux verts. Elle a des lunettes noires."
```

### HOMEWORK

```yaml
type: writing
prompt: "Describe a friend in 30-50 words: height, hair, eyes, glasses, and two personality adjectives."
min_words: 30
max_words: 50
rubric: [task, grammar, vocabulary]
model_answer: "Mon amie Léa est grande et gentille. Elle a les cheveux noirs et les yeux bleus. Elle a des lunettes noires. Elle est très contente aujourd'hui. Léa est étudiante à Lyon. J'aime beaucoup Léa."
```

### CULTURE

*Les lunettes* (glasses) is always plural in French, even for one pair. Hair colour has its own words: *blond*, *brun*, *roux* (red-haired), *gris* for grey. When you describe someone, French prefers *elle a les cheveux…* to a possessive — the article signals that you are describing, not pointing at someone's own hair.

---

## Day 014 — Elle est comment ?

```yaml
day: 14
type: lesson
title: "Elle est comment ?"
grammar_topic: "personality adjectives, être + adjective vs c'est + noun, très / un peu"
can_do: "I can describe someone's personality and say what they are like."
tags: [adjectifs, description, personnalite]
recycles: [etre, c_est, accord]
```

### DIALOGUE

```yaml
scene: "In the school café. Léa and Elif talk about the new student and her brother."
lines:
  - {speaker: "Léa", voice: f, fr: "Tu parles avec la nouvelle étudiante ?", en: "Do you talk to the new student?"}
  - {speaker: "Elif", voice: f, fr: "Oui, elle est très sympathique.", en: "Yes, she is very friendly."}
  - {speaker: "Léa", voice: f, fr: "Elle est timide, non ?", en: "She is shy, isn't she?"}
  - {speaker: "Elif", voice: f, fr: "Un peu, mais elle est drôle aussi.", en: "A little, but she is funny too."}
  - {speaker: "Léa", voice: f, fr: "Et son frère ? Il est comment ?", en: "And her brother? What is he like?"}
  - {speaker: "Elif", voice: f, fr: "Il est calme et très gentil. C'est un ami de Thomas.", en: "He is calm and very kind. He is a friend of Thomas."}
```

### GRAMMAR

#### 1. What & why

*Être* + adjective describes a person; *c'est* + a noun identifies them. Personality adjectives follow the same agreement rules as *grand* and *content*, and two degree words (*très*, *un peu*) change the tone of the description.

#### 2. Form

| | Masculine | Feminine |
|---|---|---|
| friendly | sympathique | sympathique |
| shy | timide | timide |
| funny | drôle | drôle |
| calm | calme | calme |
| active | actif | active |
| serious | sérieux | sérieuse |

The *-eux* → *-euse* and *-if* → *-ive* patterns matter: *sérieux / sérieuse*, *actif / active*.

#### 3. Use

- Describe: "Elle est très sympathique." (She is very friendly.)
- Identify: "C'est une amie de Léa." (She is a friend of Léa.)
- Ask: "Il est comment ?" (What is he like?)
- Degree: "très gentil" (very kind), "un peu timide" (a little shy).

#### 4. More examples

- "Mon frère est calme et drôle." (My brother is calm and funny.)
- "Elle est un peu timide, mais très gentille." (She is a little shy but very kind.)
- "C'est un ami de Thomas." (He is a friend of Thomas.)
- "Ils sont actifs et sympathiques." (They are active and friendly.)
- "Vous êtes sérieux ?" (Are you serious?)
- "C'est une personne calme." (She is a calm person.)

#### 5. Common mistakes & tips

- ❌ "Elle est sérieux." → ✅ "Elle est sérieuse." (Feminine of *sérieux*.)
- ❌ "Il est actif et elle est actif." → ✅ "Il est actif et elle est active."
- ❌ "C'est sympathique." for a person → ✅ "Elle est sympathique." (*c'est* + adjective describes a situation, not a person.)
- ❌ "Il est un ami." → ✅ "C'est un ami." (Identify with *c'est* + noun.)
- ❌ "Elle est très un peu timide." → ✅ "Elle est un peu timide." (Choose one degree word.)

### TR NOTE

Türkçe doğrudan söyler: "O çok cana yakın" ya da "O biraz utangaç". Fransızca da *un peu* ile yumuşatır, ama dikkat: *un peu timide* nötrdür, *un peu bête* ise hakarettir. *Sympathique* konuşmada çoğu zaman *sympa* diye kısalır; *drôle* çoğunlukla "komik" demektir; *un drôle de type* gibi kalıplarda "tuhaf" anlamına da gelir. Yalnızca "tuhaf" demek için en yaygın sözcük *bizarre*'dır.

### VOCABULARY

```yaml
- id: v0066
  fr: "sympathique"
  ipa: "sɛ̃patik"
  tr_hint: "sen-pa-tik"
  pos: adj
  gender: null
  en: "friendly, nice"
  tr: "cana yakın"
  example: "Elle est très sympathique."
  example_en: "She is very friendly."
  role: active
- id: v0067
  fr: "timide"
  ipa: "timid"
  tr_hint: "ti-mid"
  pos: adj
  gender: null
  en: "shy"
  tr: "utangaç"
  example: "Il est un peu timide."
  example_en: "He is a little shy."
  role: active
- id: v0068
  fr: "drôle"
  ipa: "dʁol"
  tr_hint: "drol"
  pos: adj
  gender: null
  en: "funny"
  tr: "komik"
  example: "Elle est drôle aussi."
  example_en: "She is funny too."
  role: active
- id: v0069
  fr: "calme"
  ipa: "kalm"
  tr_hint: "kalm"
  pos: adj
  gender: null
  en: "calm"
  tr: "sakin"
  example: "Il est calme et très gentil."
  example_en: "He is calm and very kind."
  role: active
- id: v0070
  fr: "actif"
  ipa: "aktif"
  tr_hint: "ak-tif"
  pos: adj
  gender: null
  en: "active"
  tr: "aktif"
  example: "Elle est active et sympathique."
  example_en: "She is active and friendly."
  role: active
```

### PRACTICE

```yaml
- id: d014-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Elle a les cheveux ____. (black, plural)"
  answer: ["noirs"]
  explanation: "Recall from day 13: masculine plural noirs."
- id: d014-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "____ couleur est-ce que tu aimes ? (which, feminine)"
  answer: ["Quelle"]
  explanation: "Recall from day 13: quelle couleur."
- id: d014-p03
  type: fill_blank
  skill: grammar
  prompt: "Marie est ____. (sympathique)"
  answer: ["sympathique"]
  explanation: "sympathique ends in -e, so it does not change."
- id: d014-p04
  type: mcq
  skill: grammar
  prompt: "Il est ____."
  options: ["sérieux", "sérieuse", "sérieuses"]
  answer: "sérieux"
  explanation: "One man: sérieux."
- id: d014-p05
  type: mcq
  skill: grammar
  prompt: "Elle est ____."
  options: ["actif", "active", "actives"]
  answer: "active"
  explanation: "Feminine of actif is active."
- id: d014-p06
  type: fill_blank
  skill: grammar
  prompt: "C'____ un ami de Thomas."
  answer: ["est"]
  explanation: "c'est + noun."
- id: d014-p07
  type: translate
  skill: writing
  prompt: "She is very kind and a little shy."
  answer: ["Elle est très gentille et un peu timide."]
  explanation: "très + adjective, un peu + adjective."
- id: d014-p08
  type: match
  skill: vocabulary
  prompt: "Associez l'adjectif à l'anglais."
  pairs: [["sympathique", "friendly"], ["timide", "shy"], ["drôle", "funny"], ["calme", "calm"]]
  explanation: "Four personality adjectives."
- id: d014-p09
  type: listen_mcq
  skill: listening
  prompt: "Comment est-il ?"
  audio: "Il est calme et très gentil."
  options: ["calme et gentil", "timide et drôle", "actif et sérieux"]
  answer: "calme et gentil"
  explanation: "calme et très gentil."
- id: d014-p10
  type: true_false
  skill: grammar
  prompt: "« C'est sympathique » is the best way to describe a person."
  answer: "faux"
  explanation: "For a person: il est / elle est sympathique."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You describe two classmates to a friend: one friendly and active, one a little shy but funny."
reference: ["Elle est très sympathique et active.", "Il est un peu timide, mais il est drôle.", "C'est un ami de Thomas."]
goals: ["Use personality adjectives", "Agree -eux / -if forms", "Soften with un peu"]
starter: "Il est comment, le frère de Marie ?"
```

### QUIZ

```yaml
- id: d014-q01
  type: mcq
  skill: grammar
  prompt: "Elle est ____."
  options: ["sérieux", "sérieuse", "sérieuses"]
  answer: "sérieuse"
  explanation: "Feminine of sérieux is sérieuse."
- id: d014-q02
  type: fill_blank
  skill: grammar
  prompt: "Il est très ____. (calm)"
  answer: ["calme"]
  explanation: "calme does not change in the feminine."
- id: d014-q03
  type: translate
  skill: writing
  prompt: "He is funny."
  answer: ["Il est drôle."]
  explanation: "drôle is the same for both genders."
- id: d014-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Léa est timide, mais elle est drôle. » — Léa is funny."
  answer: "vrai"
  explanation: "drôle = funny."
- id: d014-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "C'est un ami très sympathique."
  answer: ["C'est un ami très sympathique."]
  explanation: "c'est + un + noun + adjective."
- id: d014-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Elle", "est", "un", "peu", "timide"]
  answer: "Elle est un peu timide."
  explanation: "un peu comes before the adjective."
- id: d014-q07
  type: write_free
  skill: writing
  prompt: "Describe a friend's personality in three sentences, with two adjectives and one degree word."
  rubric: [task, grammar, vocabulary]
  model_answer: "Mon ami Thomas est très sympathique. Il est actif et drôle. Sa sœur est un peu timide, mais elle est gentille."
```

### HOMEWORK

```yaml
type: writing
prompt: "Describe your best friend in 40-60 words: physical description, personality, and why you like them."
min_words: 40
max_words: 60
rubric: [task, grammar, vocabulary]
model_answer: "Mon meilleur ami s'appelle Serdar. Il est grand et il a les cheveux noirs et les yeux verts. Il est très sympathique et drôle, mais il est un peu timide avec les personnes nouvelles. Nous sommes contents quand nous sommes ensemble."
```

### CULTURE

*Sympathique* is one of the most common compliments in France, and *sympa* is its everyday short form. *Drôle* means funny; *marrant* is more informal. A French speaker may also say *il est gentil* to mean "he is nice" — but *gentil* is weaker than *sympathique*, which suggests you enjoy someone's company.

---

## Day 015 — Week 3 review

```yaml
day: 15
type: review
title: "Week 3 review"
tags: [review]
```

### REVIEW

| Function | Structure | Example |
|---|---|---|
| Describe a person | adjective agreement | "Elle est grande et gentille." (She is tall and kind.) |
| Describe an object | short adjective before, colour after | "une petite voiture rouge" (a small red car) |
| Talk about hair and eyes | avoir + les + plural adjective | "Il a les yeux bleus." (He has blue eyes.) |
| Ask about a description | quel / quelle, comment | "Quel âge est-ce qu'elle a ?" (How old is she?) |
| Adjust intensity | très / un peu | "très gentil, un peu timide" |
| Identify vs describe | c'est + noun / il est + adjective | "C'est un ami." / "Il est sympathique." |

Check yourself before the quiz:

- Give the four forms of *grand*, *content* and *petit*.
- Describe a classmate in three sentences (height, hair, personality).
- Name five colours with a noun each.
- Ask two questions about a person with *quel / quelle*.

### VOCABULARY

```yaml
- id: v0071
  fr: "voici"
  ipa: "vwasi"
  tr_hint: "vva-si"
  pos: interjection
  gender: null
  en: "here is"
  tr: "işte burada"
  example: "Voici Marie, une amie de Lyon."
  example_en: "Here is Marie, a friend from Lyon."
  role: active
- id: v0072
  fr: "très"
  ipa: "tʁɛ"
  tr_hint: "tre"
  pos: adv
  gender: null
  en: "very"
  tr: "çok"
  example: "Elle est très gentille."
  example_en: "She is very kind."
  role: active
- id: v0073
  fr: "vraiment"
  ipa: "vʁɛmɑ̃"
  tr_hint: "vre-man (burundan)"
  pos: adv
  gender: null
  en: "really"
  tr: "gerçekten"
  example: "Il est vraiment sympathique."
  example_en: "He is really friendly."
  role: active
- id: v0074
  fr: "ensemble"
  ipa: "ɑ̃sɑ̃bl"
  tr_hint: "an-sambl"
  pos: adv
  gender: null
  en: "together"
  tr: "birlikte"
  example: "Nous sommes ensemble dans la classe."
  example_en: "We are together in the class."
  role: active
- id: v0075
  fr: "surtout"
  ipa: "syʁtu"
  tr_hint: "sür-tu"
  pos: adv
  gender: null
  en: "especially"
  tr: "özellikle"
  example: "J'aime les langues, surtout le français."
  example_en: "I like languages, especially French."
  role: active
```

### PRACTICE

```yaml
- id: d015-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Elle est ____. (grand)"
  answer: ["grande"]
  explanation: "Recall from day 11: feminine singular, grande."
- id: d015-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "C'est une voiture ____. (red)"
  answer: ["rouge"]
  explanation: "Recall from day 12: colour after the noun; rouge does not change."
- id: d015-p03
  type: mcq
  skill: grammar
  prompt: "Elle a les yeux ____."
  options: ["vert", "verts", "vertes"]
  answer: "verts"
  explanation: "yeux is masculine plural."
- id: d015-p04
  type: mcq
  skill: grammar
  prompt: "____ âge est-ce qu'il a ?"
  options: ["Quel", "Quelle", "Quels"]
  answer: "Quel"
  explanation: "âge is masculine singular."
- id: d015-p05
  type: fill_blank
  skill: grammar
  prompt: "Il est un peu ____. (timid)"
  answer: ["timide"]
  explanation: "timide does not change."
- id: d015-p06
  type: translate
  skill: writing
  prompt: "She is tall and has black hair."
  answer: ["Elle est grande et elle a les cheveux noirs.", "Elle est grande et a les cheveux noirs.", "Elle est grande et elle a des cheveux noirs."]
  explanation: "adjective agreement + avoir les cheveux."
- id: d015-p07
  type: translate
  skill: writing
  prompt: "a small red car"
  answer: ["une petite voiture rouge"]
  explanation: "petite before the noun, rouge after it."
- id: d015-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["C'est", "une", "amie", "très", "sympathique"]
  answer: "C'est une amie très sympathique."
  explanation: "c'est + une + noun + très + adjective."
- id: d015-p09
  type: listen_mcq
  skill: listening
  prompt: "Comment est Marie ?"
  audio: "Marie est grande et elle a les cheveux noirs."
  options: ["grande avec les cheveux noirs", "petite avec les cheveux blonds", "grande avec les yeux verts"]
  answer: "grande avec les cheveux noirs"
  explanation: "grande + les cheveux noirs."
- id: d015-p10
  type: match
  skill: vocabulary
  prompt: "Associez le mot français à l'anglais."
  pairs: [["grand", "tall"], ["timide", "shy"], ["rouge", "red"], ["calme", "calm"]]
  explanation: "Adjectives from this week."
- id: d015-p11
  type: true_false
  skill: grammar
  prompt: "« Elles sont contentes » is correct for a group of women."
  answer: "vrai"
  explanation: "Feminine plural: contentes."
- id: d015-p12
  type: translate
  skill: writing
  prompt: "He is a little shy, but he is very funny."
  answer: ["Il est un peu timide, mais il est très drôle."]
  explanation: "un peu / très + adjectives."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "At the end of week 3 you describe two people: one classmate and one friend."
reference: ["Elle est grande et gentille.", "Il a les yeux bleus et les cheveux noirs.", "C'est une amie très sympathique."]
goals: ["Agree adjectives", "Describe hair and eyes", "Identify with c'est"]
starter: "Voici Marie. Elle est comment ?"
```

### QUIZ

```yaml
- id: d015-q01
  type: mcq
  skill: grammar
  prompt: "Elle est ____."
  options: ["petit", "petite", "petits"]
  answer: "petite"
  explanation: "Feminine singular."
- id: d015-q02
  type: fill_blank
  skill: grammar
  prompt: "Les yeux de Paul sont ____. (blue)"
  answer: ["bleus"]
  explanation: "Masculine plural: bleus."
- id: d015-q03
  type: translate
  skill: writing
  prompt: "He has black hair."
  answer: ["Il a les cheveux noirs.", "Il a des cheveux noirs."]
  explanation: "avoir + les cheveux + noirs."
- id: d015-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « C'est une petite voiture rouge. » — The car is red."
  answer: "vrai"
  explanation: "rouge = red."
- id: d015-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Elle est très sympathique et un peu timide."
  answer: ["Elle est très sympathique et un peu timide."]
  explanation: "très / un peu + adjectives."
- id: d015-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Quel", "âge", "est-ce", "qu'elle", "a"]
  answer: "Quel âge est-ce qu'elle a ?"
  explanation: "quel âge + est-ce que + subject + verb."
- id: d015-q07
  type: write_free
  skill: writing
  prompt: "Describe a person in four sentences: height, hair, eyes and personality."
  rubric: [task, grammar, vocabulary]
  model_answer: "Mon amie Léa est grande. Elle a les cheveux noirs et les yeux verts. Elle est très sympathique et active. Elle est un peu timide avec les personnes nouvelles."
```

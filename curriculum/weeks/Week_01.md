---
week: 1
block: 1
title: "Who are you?"
syllabus_level: A1
target_proficiency: "A1"
speaking_tier: 1
days: [1, 2, 3, 4, 5]
status: draft
notes: "First week of the course. Assumes no prior French. Day 1 has no earlier content to recycle; recall items start on day 2."
---

# Week 1 — Who are you?

## Day 001 — Bonjour ! Je m'appelle…

```yaml
day: 1
type: lesson
title: "Bonjour ! Je m'appelle…"
grammar_topic: "être (je, tu, il, elle) and c'est"
can_do: "I can greet someone, say my name and ask for theirs."
tags: [presentations, etre]
recycles: []
```

### DIALOGUE

```yaml
scene: "First day of a French class in Lyon. Marie, the teacher, meets Serdar."
lines:
  - {speaker: "Marie", voice: f, fr: "Bonjour ! Je m'appelle Marie. Et toi ?", en: "Hello! My name is Marie. And you?"}
  - {speaker: "Serdar", voice: m, fr: "Salut, je m'appelle Serdar.", en: "Hi, my name is Serdar."}
  - {speaker: "Marie", voice: f, fr: "Enchantée, Serdar. Tu es étudiant ?", en: "Nice to meet you, Serdar. Are you a student?"}
  - {speaker: "Serdar", voice: m, fr: "Oui, je suis étudiant. Et vous ?", en: "Yes, I am a student. And you?"}
  - {speaker: "Marie", voice: f, fr: "Moi, je suis professeur. Allez, on commence !", en: "Me, I am a teacher. Come on, let's start!"}
```

### GRAMMAR

#### 1. What & why

*Être* means "to be". It is the first verb you need: it lets you say who you are, where you are from and what you do. French uses it in almost every introduction.

#### 2. Form

| Person | Être | English |
|---|---|---|
| je | suis | I am |
| tu | es | you are (a friend) |
| il / elle / on | est | he / she / one is |
| nous | sommes | we are |
| vous | êtes | you are (polite or plural) |
| ils / elles | sont | they are |

#### 3. Use

- To give your name: "Je suis Serdar." (I am Serdar.)
- To say what someone is: "Elle est professeur." (She is a teacher.)
- To introduce a person: "C'est Marie." (This is Marie.)
- To ask a simple question: "Tu es étudiant ?" (Are you a student?)

#### 4. More examples

- "Bonjour, je suis Léa." (Hello, I am Léa.)
- "Tu es Marie ?" (Are you Marie?)
- "Il est turc." (He is Turkish.)
- "Nous sommes à Lyon." (We are in Lyon.)
- "Vous êtes professeur ?" (Are you a teacher?)
- "Ils sont étudiants." (They are students.)

#### 5. Common mistakes & tips

- ❌ "Je suis 25 ans." → ✅ "J'ai 25 ans." (Age uses *avoir*, not *être*.)
- ❌ "Je m'appelle est Serdar." → ✅ "Je m'appelle Serdar." (No extra verb here.)
- ⚠️ "Tu es professeur ?" is too familiar for an unknown adult → ✅ "Vous êtes professeur ?" (*vous* is the safe choice.)

### TR NOTE

Türkçe "Ben Serdar." ya da "Öğrenciyim." der; "-im" gibi ekler dışında "olmak" için ayrı bir sözcük yoktur. Kişi zaten ekin içindedir, bu yüzden Fransızcadaki *suis / es / est* kolayca unutulur. Zamiri ve fiili hep birlikte söyleyin: *je suis*, *tu es*. Ayrıca "öğretmenim" Fransızcada "je suis professeur" olur: *je suis* + meslek kalıbında *un/une* kullanılmaz.

### VOCABULARY

```yaml
- id: v0001
  fr: "bonjour"
  ipa: "bɔ̃ʒuʁ"
  tr_hint: "bon-jur (burundan)"
  pos: interjection
  gender: null
  en: "hello, good morning"
  tr: "merhaba, günaydın"
  example: "Bonjour, je m'appelle Marie."
  example_en: "Hello, my name is Marie."
  role: active
- id: v0002
  fr: "salut"
  ipa: "saly"
  tr_hint: "sa-lü"
  pos: interjection
  gender: null
  en: "hi, bye (informal)"
  tr: "selam"
  example: "Salut, je suis Serdar."
  example_en: "Hi, I am Serdar."
  role: active
- id: v0003
  fr: "au revoir"
  ipa: "o ʁəvwaʁ"
  tr_hint: "o rövgar"
  pos: phrase
  gender: null
  en: "goodbye"
  tr: "hoşça kal"
  example: "Au revoir, Marie !"
  example_en: "Goodbye, Marie!"
  role: active
- id: v0004
  fr: "merci"
  ipa: "mɛʁsi"
  tr_hint: "mer-si"
  pos: interjection
  gender: null
  en: "thank you"
  tr: "teşekkürler"
  example: "Merci, madame."
  example_en: "Thank you, madam."
  role: active
- id: v0005
  fr: "je m'appelle"
  ipa: "ʒə mapɛl"
  tr_hint: "jö ma-pel"
  pos: phrase
  gender: null
  en: "my name is"
  tr: "benim adım"
  example: "Je m'appelle Elif."
  example_en: "My name is Elif."
  role: active
```

### PRACTICE

```yaml
- id: d001-p01
  type: mcq
  skill: grammar
  prompt: "Bonjour, je ____ Marie."
  options: ["suis", "es", "est"]
  answer: "suis"
  explanation: "With je, être is suis."
- id: d001-p02
  type: fill_blank
  skill: grammar
  prompt: "Tu ____ étudiant ? (être)"
  answer: ["es"]
  explanation: "With tu, être is es."
- id: d001-p03
  type: fill_blank
  skill: grammar
  prompt: "Elle ____ professeur. (être)"
  answer: ["est"]
  explanation: "With elle, être is est."
- id: d001-p04
  type: translate
  skill: writing
  prompt: "Hello, my name is Serdar."
  answer: ["Bonjour, je m'appelle Serdar.", "Salut, je m'appelle Serdar."]
  explanation: "Both greetings work; bonjour is the safe one."
- id: d001-p05
  type: match
  skill: vocabulary
  prompt: "Associez le mot français à sa traduction anglaise."
  pairs: [["bonjour", "hello"], ["merci", "thank you"], ["au revoir", "goodbye"], ["salut", "hi"]]
  explanation: "Salut is informal; bonjour works in every situation."
- id: d001-p06
  type: true_false
  skill: vocabulary
  prompt: "« Salut » is more formal than « bonjour »."
  answer: "faux"
  explanation: "Salut is informal; use it with friends."
- id: d001-p07
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Je", "m'appelle", "Léa"]
  answer: "Je m'appelle Léa."
  explanation: "Je + m'appelle + name."
- id: d001-p08
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Bonjour, je m'appelle Marie."
  answer: ["Bonjour, je m'appelle Marie."]
  explanation: "Notice the elision: me becomes m' before a vowel (je m'appelle)."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "First day of a French class in Lyon: you meet your teacher and a classmate."
reference: ["Bonjour, je m'appelle Serdar.", "Je suis étudiant.", "Enchanté, madame !"]
goals: ["Greet clearly", "Say your name", "Say what you are"]
starter: "Bonjour ! Je m'appelle Marie. Et toi ?"
```

### QUIZ

```yaml
- id: d001-q01
  type: mcq
  skill: grammar
  prompt: "Vous ____ professeur ?"
  options: ["suis", "êtes", "sont"]
  answer: "êtes"
  explanation: "With vous, être is êtes."
- id: d001-q02
  type: fill_blank
  skill: grammar
  prompt: "Je ____ turc. (être)"
  answer: ["suis"]
  explanation: "With je, être is suis."
- id: d001-q03
  type: translate
  skill: writing
  prompt: "Hi, my name is Elif."
  answer: ["Salut, je m'appelle Elif.", "Bonjour, je m'appelle Elif."]
  explanation: "Salut is fine with a peer; bonjour is the safe greeting."
- id: d001-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Je suis Marie. Je suis professeur. » — Marie is a teacher."
  answer: "vrai"
  explanation: "Je suis professeur = I am a teacher."
- id: d001-q05
  type: listen_mcq
  skill: listening
  prompt: "Quel est le prénom de l'homme ?"
  audio: "Salut, je m'appelle Thomas."
  options: ["Thomas", "Marie", "Serdar"]
  answer: "Thomas"
  explanation: "Je m'appelle Thomas = my name is Thomas."
- id: d001-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Bonjour", "je", "suis", "Serdar"]
  answer: "Bonjour, je suis Serdar."
  explanation: "Greeting + subject + verb + name."
- id: d001-q07
  type: write_free
  skill: writing
  prompt: "Write two sentences: greet your teacher and say your name."
  rubric: [task, grammar]
  model_answer: "Bonjour, je m'appelle Serdar. Je suis étudiant."
```

### HOMEWORK

```yaml
type: writing
prompt: "Write a short self-introduction: greet, give your name, and say if you are a student or a teacher."
min_words: 20
max_words: 40
rubric: [task, grammar, vocabulary]
model_answer: "Bonjour ! Je m'appelle Serdar. Je suis turc et je suis étudiant à Lyon. Le professeur, c'est Marie. Et toi, tu es étudiant ou professeur ? Au revoir !"
```

### CULTURE

In France, *bonjour* is expected when you enter a shop, a lift or a waiting room, even from strangers. Use *vous* with adults you do not know and *tu* with friends, classmates and children. A handshake is common at work; *la bise* is for friends and family, not for a first meeting in a formal setting.

---

## Day 002 — Tu es français ?

```yaml
day: 2
type: lesson
title: "Tu es français ?"
grammar_topic: "être in the plural, nationalities, jobs and ne…pas"
can_do: "I can say my nationality, ask about someone's, and say what I am not."
tags: [etre, nationalites]
recycles: [presentations, etre]
```

### DIALOGUE

```yaml
scene: "Café of a language school in Lyon. Elif meets Thomas before class."
lines:
  - {speaker: "Elif", voice: f, fr: "Salut, je suis Elif. Tu es français ?", en: "Hi, I am Elif. Are you French?"}
  - {speaker: "Thomas", voice: m, fr: "Oui, je suis français, de Lyon. Et toi, tu es turque ?", en: "Yes, I am French, from Lyon. And you, are you Turkish?"}
  - {speaker: "Elif", voice: f, fr: "Oui, je suis turque, d'İzmir. Je ne suis pas française.", en: "Yes, I am Turkish, from İzmir. I am not French."}
  - {speaker: "Thomas", voice: m, fr: "Nous sommes dans le même cours. Marie et Léa sont françaises aussi.", en: "We are in the same class. Marie and Léa are French too."}
  - {speaker: "Elif", voice: f, fr: "Super ! Elles sont sympas ?", en: "Great! Are they nice?"}
```

### GRAMMAR

#### 1. What & why

You already know *je suis* and *tu es*, and day 1 showed the whole table. This lesson practises the plural persons, so you can talk about a group, and the negative form, so you can say what is not true. It also shows how nationalities and jobs behave after *être*.

#### 2. Form

| Person | Être | English |
|---|---|---|
| je | suis | I am |
| tu | es | you are |
| il / elle / on | est | he / she / one is |
| nous | sommes | we are |
| vous | êtes | you are (polite or plural) |
| ils / elles | sont | they are |

Nationality is an adjective and agrees with the person:

| | Masculine | Feminine | Masculine plural | Feminine plural |
|---|---|---|---|---|
| French | français | française | français | françaises |
| Turkish | turc | turque | turcs | turques |

#### 3. Use

- A group: "Nous sommes étudiants." (We are students.)
- Mixed group: "Ils sont turcs." (They are Turkish.) — *ils* is also used for a mixed group.
- Negation: **ne** + verb + **pas**: "Je ne suis pas français." (I am not French.)
- Jobs and status take no article after *être*: "Elle est professeur." (She is a teacher.)

#### 4. More examples

- "Vous êtes français, monsieur ?" (Are you French, sir?)
- "Nous ne sommes pas professeurs." (We are not teachers.)
- "Elles sont françaises." (They are French — all women.)
- "Il est étudiant à Lyon." (He is a student in Lyon.)
- "Je ne suis pas turque, je suis française." (I am not Turkish, I am French.)
- "Ils sont dans le même cours." (They are in the same class.)

#### 5. Common mistakes & tips

- ❌ "Elle est français." → ✅ "Elle est française." (The adjective agrees.)
- ❌ "Nous sommes turc." → ✅ "Nous sommes turcs." (Plural -s.)
- ❌ "Je ne suis français pas." → ✅ "Je ne suis pas français." (*ne* and *pas* wrap the verb.)
- ❌ "Je suis un étudiant." → ✅ "Je suis étudiant." (No article before a job or status.)

### TR NOTE

Türkçe olumsuzluğu ayrı bir sözcükle yapar (*değil*): "Fransız değilim". Fransızca ise fiili iki parçayla sarar: *je **ne** suis **pas** français*. Hızlı konuşmada *ne* çoğu zaman düşer (*j'suis pas français*), ama bu seviyede yazarken *ne*'yi koruyun. Ayrıca Türkçede "Türküm" bir ad gibi davranır; Fransızcada milliyet bir sıfattır ve cinsiyete ve sayıya göre değişir.

### VOCABULARY

```yaml
- id: v0006
  fr: "français"
  ipa: "fʁɑ̃sɛ"
  tr_hint: "fran-se"
  pos: adj
  gender: null
  en: "French (masculine)"
  tr: "Fransız"
  example: "Thomas est français."
  example_en: "Thomas is French."
  role: active
- id: v0007
  fr: "française"
  ipa: "fʁɑ̃sɛz"
  tr_hint: "fran-sez"
  pos: adj
  gender: null
  en: "French (feminine)"
  tr: "Fransız (kadın)"
  example: "Marie est française."
  example_en: "Marie is French."
  role: active
- id: v0008
  fr: "turc"
  ipa: "tyʁk"
  tr_hint: "türk"
  pos: adj
  gender: null
  en: "Turkish (masculine)"
  tr: "Türk"
  example: "Serdar est turc."
  example_en: "Serdar is Turkish."
  role: active
- id: v0009
  fr: "turque"
  ipa: "tyʁk"
  tr_hint: "türk"
  pos: adj
  gender: null
  en: "Turkish (feminine)"
  tr: "Türk (kadın)"
  example: "Elif est turque."
  example_en: "Elif is Turkish."
  role: active
- id: v0010
  fr: "étudiant"
  ipa: "etydjɑ̃"
  gender: m
  tr_hint: "e-tüd-yan"
  pos: noun
  en: "student (masculine)"
  tr: "öğrenci"
  example: "Je suis étudiant à Lyon."
  example_en: "I am a student in Lyon."
  role: active
```

### PRACTICE

```yaml
- id: d002-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Bonjour, je ____ Marie. (être)"
  answer: ["suis"]
  explanation: "Recall from day 1: je suis."
- id: d002-p02
  type: translate
  skill: writing
  recall: true
  prompt: "Hi, my name is Elif."
  answer: ["Salut, je m'appelle Elif.", "Bonjour, je m'appelle Elif."]
  explanation: "Recall from day 1."
- id: d002-p03
  type: fill_blank
  skill: grammar
  prompt: "Nous ____ étudiants. (être)"
  answer: ["sommes"]
  explanation: "With nous, être is sommes."
- id: d002-p04
  type: fill_blank
  skill: grammar
  prompt: "Ils ____ turcs. (être)"
  answer: ["sont"]
  explanation: "With ils, être is sont."
- id: d002-p05
  type: mcq
  skill: grammar
  prompt: "Marie est ____."
  options: ["français", "française", "françaises"]
  answer: "française"
  explanation: "Marie is one woman, so the adjective is feminine singular."
- id: d002-p06
  type: fill_blank
  skill: grammar
  prompt: "Je ne ____ pas professeur. (être)"
  answer: ["suis"]
  explanation: "ne + verb + pas: je ne suis pas."
- id: d002-p07
  type: translate
  skill: writing
  prompt: "We are Turkish. (a mixed group)"
  answer: ["Nous sommes turcs."]
  explanation: "A mixed group takes the masculine plural: turcs. Turques is only for a group of women."
- id: d002-p08
  type: match
  skill: vocabulary
  prompt: "Associez le français à l'anglais."
  pairs: [["français", "French (m)"], ["française", "French (f)"], ["turc", "Turkish (m)"], ["turque", "Turkish (f)"]]
  explanation: "The feminine forms end in -e."
- id: d002-p09
  type: listen_mcq
  skill: listening
  prompt: "Quelle est la nationalité de la personne ?"
  audio: "Je suis turque, je ne suis pas française."
  options: ["turque", "française", "anglaise"]
  answer: "turque"
  explanation: "Je suis turque = I am Turkish."
- id: d002-p10
  type: true_false
  skill: grammar
  prompt: "« Nous sommes turque. » is correct for a mixed group."
  answer: "faux"
  explanation: "A mixed or masculine group takes turcs."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "Before class you meet a new classmate. Say who you are, where you are from and what you are not."
reference: ["Je suis Elif, je suis turque.", "Je ne suis pas française.", "Et toi, tu es étudiant ?"]
goals: ["Give your nationality", "Use a negative sentence", "Ask a question"]
starter: "Salut ! Tu es français ?"
```

### QUIZ

```yaml
- id: d002-q01
  type: mcq
  skill: grammar
  prompt: "Vous ____ français ?"
  options: ["êtes", "sommes", "sont"]
  answer: "êtes"
  explanation: "With vous, être is êtes."
- id: d002-q02
  type: fill_blank
  skill: grammar
  prompt: "Elles ____ françaises. (être)"
  answer: ["sont"]
  explanation: "With elles, être is sont."
- id: d002-q03
  type: translate
  skill: writing
  prompt: "She is Turkish."
  answer: ["Elle est turque."]
  explanation: "Feminine subject, feminine adjective."
- id: d002-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Je m'appelle Cevdet. Je suis turc. Je ne suis pas français. » — Cevdet is French."
  answer: "faux"
  explanation: "Cevdet says je ne suis pas français."
- id: d002-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Nous sommes étudiants."
  answer: ["Nous sommes étudiants."]
  explanation: "nous sommes + plural adjective."
- id: d002-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Je", "ne", "suis", "pas", "français"]
  answer: "Je ne suis pas français."
  explanation: "ne + verb + pas."
- id: d002-q07
  type: write_free
  skill: writing
  prompt: "Write three sentences: your name, your nationality, and one thing you are not."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je m'appelle Serdar. Je suis turc. Je ne suis pas français."
```

### HOMEWORK

```yaml
type: writing
prompt: "Introduce yourself and a friend: names, nationalities, and student or teacher. Use one negative sentence."
min_words: 25
max_words: 45
rubric: [task, grammar, vocabulary]
model_answer: "Je m'appelle Serdar. Je suis turc, d'İzmir. Mon amie s'appelle Léa : elle est française et elle est étudiante. Nous ne sommes pas professeurs. Nous sommes étudiants à Lyon."
```

### CULTURE

Nationality adjectives are written with a small letter in French: *un étudiant français*, *une amie turque*. The country keeps its capital letter: *la France*, *la Turquie*. In a mixed group, French uses the masculine plural (*ils sont français*), even if there is only one man.

---

## Day 003 — J'ai vingt-deux ans

```yaml
day: 3
type: lesson
title: "J'ai vingt-deux ans"
grammar_topic: "avoir, age and numbers 0–20"
can_do: "I can give my age and ask someone's age."
tags: [avoir, nombres]
recycles: [etre, nationalites]
```

### DIALOGUE

```yaml
scene: "Reception desk of the language school. Serdar fills in a registration form."
lines:
  - {speaker: "Secrétaire", voice: f, fr: "Bonjour ! Vous avez quel âge ?", en: "Hello! How old are you?"}
  - {speaker: "Serdar", voice: m, fr: "J'ai vingt-deux ans.", en: "I am twenty-two."}
  - {speaker: "Secrétaire", voice: f, fr: "Vous avez un numéro de téléphone ?", en: "Do you have a phone number?"}
  - {speaker: "Serdar", voice: m, fr: "Oui, j'ai un numéro turc.", en: "Yes, I have a Turkish number."}
  - {speaker: "Secrétaire", voice: f, fr: "Merci. Vous êtes dans le cours A1, avec Marie.", en: "Thank you. You are in the A1 class, with Marie."}
```

### GRAMMAR

#### 1. What & why

*Avoir* means "to have". In French it is also the verb for age: you *have* years, you are not them. Numbers 0–20 are needed for age, phone numbers, prices and dates.

#### 2. Form

| Person | Avoir | English |
|---|---|---|
| j' | ai | I have |
| tu | as | you have |
| il / elle / on | a | he / she / one has |
| nous | avons | we have |
| vous | avez | you have |
| ils / elles | ont | they have |

*Je* becomes *j'* before a vowel: *j'ai*.

| 0–10 | | 11–20 | |
|---|---|---|---|
| 0 zéro | 6 six | 11 onze | 16 seize |
| 1 un | 7 sept | 12 douze | 17 dix-sept |
| 2 deux | 8 huit | 13 treize | 18 dix-huit |
| 3 trois | 9 neuf | 14 quatorze | 19 dix-neuf |
| 4 quatre | 10 dix | 15 quinze | 20 vingt |
| 5 cinq | | | |

#### 3. Use

- Age: "J'ai vingt-deux ans." (I am twenty-two.)
- Possession: "J'ai un numéro turc." (I have a Turkish number.)
- Asking: "Vous avez quel âge ?" or "Quel âge avez-vous ?" (How old are you?)
- 21 is *vingt et un*, with *et* and no hyphen before *un*.

#### 4. More examples

- "Tu as quel âge ?" (How old are you? — informal)
- "Elle a dix-huit ans." (She is eighteen.)
- "Nous avons vingt ans." (We are twenty.)
- "J'ai un ami français." (I have a French friend.)
- "Ils ont un cours à dix heures." (They have a class at ten.)
- "Vous avez un numéro ?" (Do you have a number?)

#### 5. Common mistakes & tips

- ❌ "Je suis vingt-deux ans." → ✅ "J'ai vingt-deux ans." (Age uses *avoir*.)
- ❌ "J'ai vingt-deux an." → ✅ "J'ai vingt-deux ans." (*ans* is plural.)
- ❌ "J'ai vingt deux ans." → ✅ "J'ai vingt-deux ans." (Compound numbers take a hyphen: *dix-sept*, *vingt-deux*.)
- ❌ "Je ai un numéro." → ✅ "J'ai un numéro." (Elision before a vowel.)

### TR NOTE

Türkçe "yirmi iki yaşındayım" der; Fransızca ise *avoir* (sahip olmak) fiilini kullanır: "j'ai vingt-deux ans", yani kelimesi kelimesine "yirmi iki yılım var". Türkçede genel bir "sahip olmak" fiili olmadığı için (*var* kullanılır) *j'ai* yadırganabilir; "j'ai … ans" kalıbını tek blok olarak öğrenin. İyi haber: 17–19 Türkçedeki gibi kurulur (*dix-sept* = "on yedi", on-yedi).

### VOCABULARY

```yaml
- id: v0011
  fr: "avoir"
  ipa: "avwaʁ"
  tr_hint: "av-var"
  pos: verb
  gender: null
  en: "to have"
  tr: "sahip olmak"
  example: "J'ai un numéro turc."
  example_en: "I have a Turkish number."
  role: active
- id: v0012
  fr: "l'âge"
  ipa: "lɑʒ"
  tr_hint: "laj"
  pos: noun
  gender: m
  en: "age"
  tr: "yaş"
  example: "Vous avez quel âge ?"
  example_en: "How old are you?"
  role: active
- id: v0013
  fr: "un an"
  ipa: "œ̃n ɑ̃"
  tr_hint: "ön an"
  pos: noun
  gender: m
  en: "year"
  tr: "yıl"
  example: "J'ai vingt ans."
  example_en: "I am twenty."
  role: active
- id: v0014
  fr: "le numéro"
  ipa: "lə nymeʁo"
  tr_hint: "lö nü-mero"
  pos: noun
  gender: m
  en: "number"
  tr: "numara"
  example: "J'ai un numéro de téléphone."
  example_en: "I have a phone number."
  role: active
- id: v0015
  fr: "le téléphone"
  ipa: "lə telefɔn"
  tr_hint: "lö te-le-fon"
  pos: noun
  gender: m
  en: "telephone"
  tr: "telefon"
  example: "Mon téléphone est dans mon sac."
  example_en: "My phone is in my bag."
  role: active
```

### PRACTICE

```yaml
- id: d003-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Nous ____ étudiants. (être)"
  answer: ["sommes"]
  explanation: "Recall from day 2: nous sommes."
- id: d003-p02
  type: translate
  skill: writing
  recall: true
  prompt: "She is Turkish."
  answer: ["Elle est turque."]
  explanation: "Recall from day 2."
- id: d003-p03
  type: fill_blank
  skill: grammar
  prompt: "J'____ vingt ans. (avoir)"
  answer: ["ai"]
  explanation: "J'ai = I have."
- id: d003-p04
  type: fill_blank
  skill: grammar
  prompt: "Tu ____ quel âge ? (avoir)"
  answer: ["as"]
  explanation: "With tu, avoir is as."
- id: d003-p05
  type: mcq
  skill: grammar
  prompt: "Elle ____ vingt-deux ans."
  options: ["a", "as", "ont"]
  answer: "a"
  explanation: "With elle, avoir is a."
- id: d003-p06
  type: mcq
  skill: vocabulary
  prompt: "17 = ____"
  options: ["dix-sept", "sept-dix", "soixante-dix"]
  answer: "dix-sept"
  explanation: "17 is dix-sept (ten-seven), like Turkish on yedi."
- id: d003-p07
  type: translate
  skill: writing
  prompt: "I am 20 years old."
  answer: ["J'ai vingt ans.", "J'ai 20 ans."]
  explanation: "Age uses avoir; vingt is 20."
- id: d003-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["J'ai", "vingt", "ans"]
  answer: "J'ai vingt ans."
  explanation: "j'ai + number + ans."
- id: d003-p09
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "J'ai dix-huit ans."
  answer: ["J'ai dix-huit ans."]
  explanation: "dix-huit = 18."
- id: d003-p10
  type: true_false
  skill: grammar
  prompt: "To give your age in French, use the verb être."
  answer: "faux"
  explanation: "French uses avoir: j'ai vingt ans."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You are at the reception desk of a language school. Answer the secretary's questions."
reference: ["J'ai vingt-deux ans.", "J'ai un numéro de téléphone.", "Je suis étudiant."]
goals: ["Give your age", "Say what you have", "Speak clearly with numbers"]
starter: "Bonjour ! Vous avez quel âge ?"
```

### QUIZ

```yaml
- id: d003-q01
  type: mcq
  skill: grammar
  prompt: "Vous ____ quel âge ?"
  options: ["avez", "avons", "ont"]
  answer: "avez"
  explanation: "With vous, avoir is avez."
- id: d003-q02
  type: fill_blank
  skill: grammar
  prompt: "Ils ____ vingt ans. (avoir)"
  answer: ["ont"]
  explanation: "With ils, avoir is ont."
- id: d003-q03
  type: translate
  skill: writing
  prompt: "She is 19 years old."
  answer: ["Elle a dix-neuf ans.", "Elle a 19 ans."]
  explanation: "avoir + number + ans."
- id: d003-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « J'ai vingt ans. » — The person is 20."
  answer: "vrai"
  explanation: "vingt = 20."
- id: d003-q05
  type: listen_mcq
  skill: listening
  prompt: "Quel âge a la personne ?"
  audio: "J'ai vingt et un ans."
  options: ["21 ans", "20 ans", "12 ans"]
  answer: "21 ans"
  explanation: "vingt et un = 21."
- id: d003-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Elle", "a", "dix", "ans"]
  answer: "Elle a dix ans."
  explanation: "subject + avoir + number + ans."
- id: d003-q07
  type: write_free
  skill: writing
  prompt: "Write three sentences: your name, your nationality and your age."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je m'appelle Elif. Je suis turque. J'ai vingt-deux ans."
```

### HOMEWORK

```yaml
type: writing
prompt: "Write a short profile for a class noticeboard: name, nationality, age, and student or teacher."
min_words: 25
max_words: 45
rubric: [task, grammar, vocabulary]
model_answer: "Bonjour ! Je m'appelle Serdar. Je suis turc, d'İzmir. J'ai vingt-deux ans. Je suis étudiant à Lyon. Mon amie Léa a vingt ans. J'ai un numéro de téléphone turc et un numéro français."
```

### CULTURE

Asking *Vous avez quel âge ?* is normal on a form, at a doctor's or in class, but it can be indiscreet in a casual conversation with an adult. French people often give their age with *avoir* and the number, and children answer with *J'ai sept ans* before they can write the number.

---

## Day 004 — C'est qui ?

```yaml
day: 4
type: lesson
title: "C'est qui ?"
grammar_topic: "c'est vs il est, il y a, question words qui / où / comment"
can_do: "I can identify people, say who they are and ask where they are."
tags: [presentations, questions]
recycles: [etre, avoir, nationalites]
```

### DIALOGUE

```yaml
scene: "In the classroom. Marie introduces the group to Serdar."
lines:
  - {speaker: "Marie", voice: f, fr: "Voici la classe. Il y a douze étudiants.", en: "Here is the class. There are twelve students."}
  - {speaker: "Serdar", voice: m, fr: "C'est qui, la personne à côté de la fenêtre ?", en: "Who is the person next to the window?"}
  - {speaker: "Marie", voice: f, fr: "C'est Léa. Elle est française, de Paris.", en: "That is Léa. She is French, from Paris."}
  - {speaker: "Serdar", voice: m, fr: "Et lui, c'est Thomas ?", en: "And he, is that Thomas?"}
  - {speaker: "Marie", voice: f, fr: "Oui. Il est étudiant aussi, et il est à Lyon depuis deux ans.", en: "Yes. He is a student too, and he has been in Lyon for two years."}
```

### GRAMMAR

#### 1. What & why

French has two ways to talk about a person: *c'est* identifies someone ("this is Marie"), while *il est / elle est* describes them ("she is French"). *Il y a* says that something exists ("there are twelve students"), and three question words cover most of what you need at the start.

#### 2. Form

| Structure | Use | Example |
|---|---|---|
| c'est + name / determiner + noun | identify | "C'est Marie." / "C'est une amie." |
| ce sont + plural noun | identify a group | "Ce sont mes amis." |
| il est / elle est + adjective or job | describe | "Elle est française." / "Il est étudiant." |
| il y a + noun | there is / there are | "Il y a douze étudiants." |

Questions:

| Question word | Meaning | Example |
|---|---|---|
| qui | who | "C'est qui ?" / "Qui est-ce ?" |
| où | where | "Où est Léa ?" / "Elle est où ?" |
| comment | how | "Comment ça va ?" / "Comment il s'appelle ?" |

#### 3. Use

- Identify: "C'est mon ami Thomas." (This is my friend Thomas.)
- Describe: "Il est turc et il est étudiant." (He is Turkish and he is a student.)
- Existence: "Il y a un professeur et douze étudiants." (There is one teacher and twelve students.)
- Ask about a person: "C'est qui, la personne à côté de la fenêtre ?" (Who is the person next to the window?)

#### 4. More examples

- "C'est Léa, elle est française." (This is Léa, she is French.)
- "Ce sont mes amis." (These are my friends.)
- "Il y a un café à côté de l'école." (There is a café next to the school.)
- "Où est la classe A1 ?" (Where is the A1 class?)
- "Comment s'appelle le professeur ?" (What is the teacher's name?)
- "Il est où, Thomas ?" (Where is Thomas? — spoken)

#### 5. Common mistakes & tips

- ❌ "Ce est Marie." → ✅ "C'est Marie." (Elision: *ce* + *est*.)
- ❌ "Il a douze étudiants dans la classe." → ✅ "Il y a douze étudiants dans la classe." (*il y a* = there are.)
- ❌ "C'est étudiant." → ✅ "Il est étudiant." (Description uses *il est*; *c'est* needs a name or a determiner.)
- ⚠️ "C'est qui, la personne ?" belongs to speech; in writing choose ✅ "Qui est cette personne ?"

### TR NOTE

Türkçe "Bu kim?" diye işaret sözcüğü + *kim* ile sorar; Fransızca *c'est* + ad yapısını tercih eder: günlük konuşmada "C'est qui ?", yazıda ve özenli dilde "Qui est-ce ?" kullanılır. Türkçedeki *var* hem varlığı hem sahipliği karşılar: "Sınıfta on iki öğrenci var" *il y a* ile, "Benim bir numaram var" ise *j'ai un numéro* ile söylenir. İkisini aynı fiille çevirmeyin.

### VOCABULARY

```yaml
- id: v0016
  fr: "c'est"
  ipa: "sɛ"
  tr_hint: "se"
  pos: phrase
  gender: null
  en: "this is, it is"
  tr: "bu …dır"
  example: "C'est mon ami Thomas."
  example_en: "This is my friend Thomas."
  role: active
- id: v0017
  fr: "il y a"
  ipa: "il i a"
  tr_hint: "il ya"
  pos: phrase
  gender: null
  en: "there is, there are"
  tr: "var"
  example: "Il y a douze étudiants dans la classe."
  example_en: "There are twelve students in the class."
  role: active
- id: v0018
  fr: "qui"
  ipa: "ki"
  tr_hint: "ki"
  pos: pron
  gender: null
  en: "who"
  tr: "kim"
  example: "C'est qui ?"
  example_en: "Who is it?"
  role: active
- id: v0019
  fr: "où"
  ipa: "u"
  tr_hint: "u"
  pos: adv
  gender: null
  en: "where"
  tr: "nerede"
  example: "Où est la classe A1 ?"
  example_en: "Where is the A1 class?"
  role: active
- id: v0020
  fr: "l'ami"
  ipa: "lami"
  tr_hint: "la-mi"
  pos: noun
  gender: m
  en: "friend (masculine)"
  tr: "arkadaş"
  example: "Thomas est mon ami."
  example_en: "Thomas is my friend."
  role: active
```

### PRACTICE

```yaml
- id: d004-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "J'____ dix-huit ans. (avoir)"
  answer: ["ai"]
  explanation: "Recall from day 3: j'ai."
- id: d004-p02
  type: translate
  skill: writing
  recall: true
  prompt: "She is 19 years old."
  answer: ["Elle a dix-neuf ans.", "Elle a 19 ans."]
  explanation: "Recall from day 3: avoir + number + ans."
- id: d004-p03
  type: mcq
  skill: grammar
  prompt: "____ mon amie Léa. (You introduce her: This is…)"
  options: ["C'est", "Elle est", "Il est"]
  answer: "C'est"
  explanation: "To identify a person, use c'est + name."
- id: d004-p04
  type: mcq
  skill: grammar
  prompt: "Léa est française. ____ est étudiante."
  options: ["Elle", "Il", "C'est"]
  answer: "Elle"
  explanation: "To describe a person, use il est / elle est."
- id: d004-p05
  type: fill_blank
  skill: grammar
  prompt: "Il y ____ douze étudiants."
  answer: ["a"]
  explanation: "il y a is a fixed block."
- id: d004-p06
  type: fill_blank
  skill: grammar
  prompt: "____ est la classe A1 ? (where)"
  answer: ["Où"]
  explanation: "Où = where; the accent changes the word, so keep it."
- id: d004-p07
  type: translate
  skill: writing
  prompt: "There are twelve students."
  answer: ["Il y a douze étudiants.", "Il y a 12 étudiants."]
  explanation: "There are = il y a."
- id: d004-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["C'est", "mon", "ami", "Thomas"]
  answer: "C'est mon ami Thomas."
  explanation: "c'est + possessive + noun + name."
- id: d004-p09
  type: listen_mcq
  skill: listening
  prompt: "Combien d'étudiants y a-t-il ?"
  audio: "Il y a douze étudiants dans la classe."
  options: ["douze", "deux", "vingt"]
  answer: "douze"
  explanation: "douze = 12."
- id: d004-p10
  type: true_false
  skill: vocabulary
  prompt: "« Il y a » means 'there is / there are'."
  answer: "vrai"
  explanation: "Il y a introduces something that exists."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You show a photo of your class to a friend and introduce the people in it."
reference: ["C'est Marie, elle est professeur.", "Il y a douze étudiants.", "C'est mon ami Thomas."]
goals: ["Identify people with c'est", "Describe with il est / elle est", "Say how many with il y a"]
starter: "C'est qui, sur la photo ?"
```

### QUIZ

```yaml
- id: d004-q01
  type: mcq
  skill: grammar
  prompt: "____ est Léa ? — Elle est à la fenêtre."
  options: ["Où", "Qui", "Comment"]
  answer: "Où"
  explanation: "The answer gives a place, so the question word is où."
- id: d004-q02
  type: fill_blank
  skill: grammar
  prompt: "C'____ mon ami Thomas."
  answer: ["est"]
  explanation: "c'est = ce + est."
- id: d004-q03
  type: translate
  skill: writing
  prompt: "This is my friend Elif."
  answer: ["C'est mon amie Elif.", "C'est mon amie, Elif."]
  explanation: "mon amie: the possessive is mon before a vowel, even for a woman."
- id: d004-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Il y a douze étudiants. » — There are twelve students."
  answer: "vrai"
  explanation: "il y a = there are."
- id: d004-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Il y a un professeur et douze étudiants."
  answer: ["Il y a un professeur et douze étudiants."]
  explanation: "il y a + a list of people."
- id: d004-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Il", "y", "a", "douze", "étudiants"]
  answer: "Il y a douze étudiants."
  explanation: "il y a + number + noun."
- id: d004-q07
  type: write_free
  skill: writing
  prompt: "Describe your class in three sentences: how many students, who the teacher is, and where a classmate is."
  rubric: [task, grammar, vocabulary]
  model_answer: "Il y a douze étudiants dans la classe. Notre professeur s'appelle Marie. Léa est à côté de la fenêtre."
```

### HOMEWORK

```yaml
type: writing
prompt: "Describe your class or your workplace: how many people, who the teacher or the boss is, and where two people are. Use c'est, il est / elle est and il y a."
min_words: 30
max_words: 50
rubric: [task, grammar, vocabulary]
model_answer: "Dans ma classe, il y a douze étudiants. C'est Marie, notre professeur : elle est française. Léa est à côté de la fenêtre et Thomas est derrière moi. Léa est française aussi, elle a vingt ans."
```

### CULTURE

At school and at work, French people address a teacher or a manager with *Monsieur* or *Madame* + the surname, and use *vous*. *La classe* is the group; *le cours* is the lesson itself, so a student says *J'ai un cours de français à dix heures*. The school year starts with *la rentrée* in early September.

---

## Day 005 — Week 1 review

```yaml
day: 5
type: review
title: "Week 1 review"
tags: [review]
```

### REVIEW

| Function | Structure | Example |
|---|---|---|
| Say who you are | être | "Je suis étudiant." (I am a student.) |
| Negate | ne … pas | "Je ne suis pas français." (I am not French.) |
| Give your age | avoir + number + ans | "J'ai vingt-deux ans." (I am 22.) |
| Identify a person | c'est | "C'est Marie." (This is Marie.) |
| Describe a person | il est / elle est | "Elle est française." (She is French.) |
| Say something exists | il y a | "Il y a douze étudiants." (There are 12 students.) |
| Ask a question | qui / où / comment | "C'est qui ?" (Who is it?) |

Check yourself before the quiz:

- Count from 0 to 20 without stopping.
- Give your name, nationality and age in three sentences.
- Say one thing you are not.
- Ask two questions about a classmate.

### VOCABULARY

```yaml
- id: v0021
  fr: "enchanté"
  ipa: "ɑ̃ʃɑ̃te"
  tr_hint: "an-şan-te"
  pos: interjection
  gender: null
  en: "nice to meet you (said by a man)"
  tr: "memnun oldum"
  example: "Enchanté, madame."
  example_en: "Nice to meet you, madam."
  role: active
- id: v0022
  fr: "madame"
  ipa: "madam"
  tr_hint: "ma-dam"
  pos: noun
  gender: f
  en: "madam, Mrs"
  tr: "hanımefendi"
  example: "Bonjour, madame."
  example_en: "Hello, madam."
  role: active
- id: v0023
  fr: "monsieur"
  ipa: "məsjø"
  tr_hint: "mös-yö"
  pos: noun
  gender: m
  en: "sir, Mr"
  tr: "beyefendi"
  example: "Merci, monsieur."
  example_en: "Thank you, sir."
  role: active
- id: v0024
  fr: "comment ça va ?"
  ipa: "kɔmɑ̃ sa va"
  tr_hint: "ko-man sa va"
  pos: phrase
  gender: null
  en: "how are you?"
  tr: "nasılsın?"
  example: "Bonjour Léa, comment ça va ?"
  example_en: "Hello Léa, how are you?"
  role: active
- id: v0025
  fr: "de rien"
  ipa: "də ʁjɛ̃"
  tr_hint: "dö ryen"
  pos: phrase
  gender: null
  en: "you're welcome"
  tr: "rica ederim"
  example: "Merci ! — De rien."
  example_en: "Thank you! — You're welcome."
  role: active
```

### PRACTICE

```yaml
- id: d005-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Bonjour, je ____ Léa. (être)"
  answer: ["suis"]
  explanation: "Recall from day 1: je suis."
- id: d005-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Vous ____ étudiants. (être)"
  answer: ["êtes"]
  explanation: "Recall from day 2: vous êtes."
- id: d005-p03
  type: fill_blank
  skill: grammar
  prompt: "J'____ vingt ans. (avoir)"
  answer: ["ai"]
  explanation: "j'ai."
- id: d005-p04
  type: mcq
  skill: grammar
  prompt: "Elif est ____."
  options: ["turc", "turque", "turques"]
  answer: "turque"
  explanation: "One woman: feminine singular."
- id: d005-p05
  type: translate
  skill: writing
  prompt: "My friend is 21 years old."
  answer: ["Mon ami a vingt et un ans.", "Mon amie a vingt et un ans.", "Mon ami a 21 ans.", "Mon amie a 21 ans."]
  explanation: "avoir + vingt et un + ans."
- id: d005-p06
  type: mcq
  skill: grammar
  prompt: "____ mon ami Thomas. (You introduce him: This is…)"
  options: ["C'est", "Il est", "Elle est"]
  answer: "C'est"
  explanation: "Identify with c'est + name."
- id: d005-p07
  type: fill_blank
  skill: vocabulary
  prompt: "Il y a douze ____ dans la classe. (students)"
  answer: ["étudiants"]
  explanation: "douze étudiants."
- id: d005-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Je", "ne", "suis", "pas", "professeur"]
  answer: "Je ne suis pas professeur."
  explanation: "ne + verb + pas."
- id: d005-p09
  type: listen_mcq
  skill: listening
  prompt: "Quel âge a Léa ?"
  audio: "Bonjour, je m'appelle Léa. J'ai vingt-deux ans."
  options: ["vingt-deux ans", "douze ans", "vingt ans"]
  answer: "vingt-deux ans"
  explanation: "vingt-deux = 22."
- id: d005-p10
  type: match
  skill: vocabulary
  prompt: "Associez le français à l'anglais."
  pairs: [["bonjour", "hello"], ["au revoir", "goodbye"], ["merci", "thank you"], ["enchanté", "nice to meet you"]]
  explanation: "Four useful greetings and politeness words."
- id: d005-p11
  type: true_false
  skill: grammar
  prompt: "« C'est mon amie » can be said about a woman."
  answer: "vrai"
  explanation: "amie is the feminine form; mon is used before a vowel."
- id: d005-p12
  type: translate
  skill: writing
  prompt: "Hello, I am Serdar. I am twenty-two years old."
  answer: ["Bonjour, je suis Serdar. J'ai vingt-deux ans.", "Salut, je suis Serdar. J'ai vingt-deux ans."]
  explanation: "être for identity, avoir for age."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "Introduce yourself and one classmate to the group at the end of the first week."
reference: ["Bonjour, je m'appelle Serdar.", "Je suis turc et j'ai vingt-deux ans.", "C'est mon amie Léa, elle est française."]
goals: ["Use être and avoir in the same turn", "Identify a person with c'est", "Speak in full sentences"]
starter: "Bonjour à tous ! Présentez-vous, s'il vous plaît."
```

### QUIZ

```yaml
- id: d005-q01
  type: mcq
  skill: grammar
  prompt: "____ est la classe A1 ?"
  options: ["Où", "Qui", "Comment"]
  answer: "Où"
  explanation: "A place answer needs où."
- id: d005-q02
  type: fill_blank
  skill: grammar
  prompt: "Elles ____ françaises. (être)"
  answer: ["sont"]
  explanation: "elles sont."
- id: d005-q03
  type: fill_blank
  skill: grammar
  prompt: "Tu ____ quel âge ? (avoir)"
  answer: ["as"]
  explanation: "tu as."
- id: d005-q04
  type: translate
  skill: writing
  prompt: "There are twelve students in the class."
  answer: ["Il y a douze étudiants dans la classe.", "Il y a 12 étudiants dans la classe."]
  explanation: "il y a + number + noun + place."
- id: d005-q05
  type: true_false
  skill: reading
  prompt: "Lisez : « Je suis turque. Je ne suis pas française. » — The person is French."
  answer: "faux"
  explanation: "The person says je ne suis pas française."
- id: d005-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["C'est", "mon", "ami", "Thomas"]
  answer: "C'est mon ami Thomas."
  explanation: "c'est + mon + noun + name."
- id: d005-q07
  type: write_free
  skill: writing
  prompt: "Introduce yourself and one classmate: names, nationalities, age, and student or teacher."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je m'appelle Serdar. Je suis turc et j'ai vingt-deux ans. Je suis étudiant. C'est mon amie Léa : elle est française et elle a vingt ans."
```

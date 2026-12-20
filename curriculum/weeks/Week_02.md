---
week: 2
block: 1
title: "People and things"
syllabus_level: A1
target_proficiency: "A1"
speaking_tier: 1
days: [6, 7, 8, 9, 10]
status: draft
notes: "Second week. Assumes week 1 (être, avoir, age, nationalities, c'est / il y a). Days 6-9 are lessons, day 10 is the weekly review."
---

# Week 2 — People and things

## Day 006 — Je parle français

```yaml
day: 6
type: lesson
title: "Je parle français"
grammar_topic: "regular -ER verbs in the present"
can_do: "I can talk about my languages, my city and my daily activities."
tags: [verbes_er, present]
recycles: [etre, nationalites, questions]
```

### DIALOGUE

```yaml
scene: "Corridor of the language school. Léa and Serdar talk about languages."
lines:
  - {speaker: "Léa", voice: f, fr: "Tu parles français ?", en: "Do you speak French?"}
  - {speaker: "Serdar", voice: m, fr: "Oui, je parle un peu français. J'habite à Lyon et je travaille ici.", en: "Yes, I speak a little French. I live in Lyon and I work here."}
  - {speaker: "Léa", voice: f, fr: "Moi, j'étudie l'italien. J'aime les langues.", en: "Me, I study Italian. I like languages."}
  - {speaker: "Serdar", voice: m, fr: "Tu écoutes la radio française ?", en: "Do you listen to French radio?"}
  - {speaker: "Léa", voice: f, fr: "Oui, j'écoute RFI le matin.", en: "Yes, I listen to RFI in the morning."}
```

### GRAMMAR

#### 1. What & why

Most French verbs end in *-er*. They all follow one pattern, so once you know it you can talk about what you do every day: where you live, what you study, what you like. The endings are silent, except in *nous* and *vous*.

#### 2. Form

Take the infinitive, drop *-er*, add the ending:

| Person | parler | English |
|---|---|---|
| je | parle | I speak |
| tu | parles | you speak |
| il / elle / on | parle | he / she / one speaks |
| nous | parlons | we speak |
| vous | parlez | you speak |
| ils / elles | parlent | they speak |

The same pattern: *habiter* → j'habite, *travailler* → je travaille, *aimer* → j'aime, *écouter* → j'écoute.

#### 3. Use

- Habits: "Je travaille à Lyon." (I work in Lyon.)
- Likes: "J'aime les langues." (I like languages.)
- Languages take no article: "Je parle français." (I speak French.)
- Before a vowel, *je* becomes *j'*: "J'habite à Lyon." (I live in Lyon.)

#### 4. More examples

- "Tu travailles ici ?" (Do you work here?)
- "Nous étudions le français." (We study French.)
- "Ils écoutent la radio." (They listen to the radio.)
- "Elle aime la musique italienne." (She likes Italian music.)
- "Vous habitez à Paris ?" (Do you live in Paris?)
- "J'écoute la radio le matin." (I listen to the radio in the morning.)

#### 5. Common mistakes & tips

- ❌ "Nous travaille." → ✅ "Nous travaillons." (*nous* takes -ons.)
- ❌ "Ils écoute." → ✅ "Ils écoutent." (*ils* takes -ent, which is silent.)
- ⚠️ "Je parle le français." is possible, but the everyday form is ✅ "Je parle français." (After *parler*, the language usually has no article.)
- ❌ "Je écoute." → ✅ "J'écoute." (Elision before a vowel.)
- ❌ "Tu parle." → ✅ "Tu parles." (The *-s* is silent but written.)

### TR NOTE

Türkçede kişi fiil ekindedir ve zamir isteğe bağlıdır ("konuşuyorum"); Fransızca hem zamiri hem çekim ekini ister: *je parle*, *tu parles*. Türkçedeki *-iyor* hem alışkanlığı hem şu anda olan eylemi anlatır; Fransızcadaki présent de tam böyledir. "Fransızca konuşuyorum"da artikel yoktur; Fransızcada da en doğal biçim artikelsizdir: *je parle français*.

### VOCABULARY

```yaml
- id: v0026
  fr: "parler"
  ipa: "paʁle"
  tr_hint: "par-le"
  pos: verb
  gender: null
  en: "to speak"
  tr: "konuşmak"
  example: "Je parle français et turc."
  example_en: "I speak French and Turkish."
  role: active
- id: v0027
  fr: "habiter"
  ipa: "abite"
  tr_hint: "a-bi-te"
  pos: verb
  gender: null
  en: "to live (somewhere)"
  tr: "oturmak, yaşamak"
  example: "J'habite à Lyon."
  example_en: "I live in Lyon."
  role: active
- id: v0028
  fr: "travailler"
  ipa: "tʁavaje"
  tr_hint: "tra-va-yé"
  pos: verb
  gender: null
  en: "to work"
  tr: "çalışmak"
  example: "Je travaille dans une école."
  example_en: "I work in a school."
  role: active
- id: v0029
  fr: "aimer"
  ipa: "eme"
  tr_hint: "e-mé"
  pos: verb
  gender: null
  en: "to like, to love"
  tr: "sevmek"
  example: "J'aime les langues."
  example_en: "I like languages."
  role: active
- id: v0030
  fr: "écouter"
  ipa: "ekute"
  tr_hint: "e-ku-te"
  pos: verb
  gender: null
  en: "to listen (to)"
  tr: "dinlemek"
  example: "J'écoute la radio le matin."
  example_en: "I listen to the radio in the morning."
  role: active
- {fr: "étudier", en: "to study", tr: "öğrenim görmek, ders çalışmak", role: receptive}
```

### PRACTICE

```yaml
- id: d006-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "J'____ vingt ans. (avoir)"
  answer: ["ai"]
  explanation: "Recall from week 1: j'ai."
- id: d006-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Il y ____ douze étudiants."
  answer: ["a"]
  explanation: "Recall from week 1: il y a."
- id: d006-p03
  type: fill_blank
  skill: grammar
  prompt: "Je ____ français. (parler)"
  answer: ["parle"]
  explanation: "je + stem + e."
- id: d006-p04
  type: fill_blank
  skill: grammar
  prompt: "Nous ____ à Lyon. (habiter)"
  answer: ["habitons"]
  explanation: "nous + stem + ons."
- id: d006-p05
  type: mcq
  skill: grammar
  prompt: "Elles ____ la radio."
  options: ["écoute", "écoutent", "écoutons"]
  answer: "écoutent"
  explanation: "elles + stem + ent (silent)."
- id: d006-p06
  type: translate
  skill: writing
  prompt: "I like languages."
  answer: ["J'aime les langues."]
  explanation: "aimer + les langues."
- id: d006-p07
  type: match
  skill: vocabulary
  prompt: "Associez le verbe à l'anglais."
  pairs: [["parler", "to speak"], ["habiter", "to live"], ["travailler", "to work"], ["aimer", "to like"]]
  explanation: "Four regular -ER verbs."
- id: d006-p08
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "J'habite à Lyon et je travaille à Paris."
  answer: ["J'habite à Lyon et je travaille à Paris."]
  explanation: "Two -ER verbs in the present."
- id: d006-p09
  type: true_false
  skill: grammar
  prompt: "« Nous travaille » is correct."
  answer: "faux"
  explanation: "With nous: nous travaillons."
- id: d006-p10
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["J'aime", "les", "langues"]
  answer: "J'aime les langues."
  explanation: "Subject + verb + object."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You meet a classmate in the corridor and talk about languages and daily life."
reference: ["J'habite à Lyon.", "Je parle français et turc.", "J'aime les langues."]
goals: ["Use three -ER verbs", "Say where you live", "Say what you like"]
starter: "Tu parles français ?"
```

### QUIZ

```yaml
- id: d006-q01
  type: mcq
  skill: grammar
  prompt: "Tu ____ français ?"
  options: ["parles", "parle", "parlons"]
  answer: "parles"
  explanation: "tu + stem + es."
- id: d006-q02
  type: fill_blank
  skill: grammar
  prompt: "Ils ____ à Paris. (travailler)"
  answer: ["travaillent"]
  explanation: "ils + stem + ent."
- id: d006-q03
  type: translate
  skill: writing
  prompt: "We live in Lyon."
  answer: ["Nous habitons à Lyon.", "On habite à Lyon."]
  explanation: "habiter + à + city."
- id: d006-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « J'étudie l'italien. » — The person studies Italian."
  answer: "vrai"
  explanation: "J'étudie l'italien = I study Italian."
- id: d006-q05
  type: listen_mcq
  skill: listening
  prompt: "Quand est-ce que la personne écoute la radio ?"
  audio: "J'écoute la radio le matin."
  options: ["le matin", "le soir", "l'après-midi"]
  answer: "le matin"
  explanation: "le matin = in the morning."
- id: d006-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Elle", "travaille", "à", "Lyon"]
  answer: "Elle travaille à Lyon."
  explanation: "Subject + verb + place."
- id: d006-q07
  type: write_free
  skill: writing
  prompt: "Write four sentences: the languages you speak, the city you live in, your work or studies, and one thing you like."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je parle turc et un peu français. J'habite à Lyon. Je travaille dans une école. J'aime les langues et la musique."
```

### HOMEWORK

```yaml
type: writing
prompt: "Write a short message to a new classmate: where you live, what you study or where you work, two things you like and two you listen to or watch."
min_words: 30
max_words: 50
rubric: [task, grammar, vocabulary]
model_answer: "Salut ! Je m'appelle Serdar. J'habite à Lyon et je travaille dans une école. J'étudie le français le soir. J'aime la musique et les films français. J'écoute la radio le matin."
```

### CULTURE

French is an official language in 29 countries and is spoken on five continents; *la francophonie* is the name of this community. RFI (*Radio France Internationale*) broadcasts a slow, clear news programme called *Journal en français facile*, which is a good place to hear the present tense you are learning.

---

## Day 007 — Un livre, une table

```yaml
day: 7
type: lesson
title: "Un livre, une table"
grammar_topic: "gender, indefinite and definite articles, plural nouns"
can_do: "I can name everyday objects with the right article."
tags: [articles, genre]
recycles: [verbes_er, c_est, il_y_a]
```

### DIALOGUE

```yaml
scene: "A bookshop in Lyon. Serdar looks for a French book; Léa works there part-time."
lines:
  - {speaker: "Serdar", voice: m, fr: "Bonjour, c'est un livre de français ?", en: "Hello, is this a French book?"}
  - {speaker: "Léa", voice: f, fr: "Oui, c'est un livre de français. Il est sur la table.", en: "Yes, it is a French book. It is on the table."}
  - {speaker: "Serdar", voice: m, fr: "Et les dictionnaires ?", en: "And the dictionaries?"}
  - {speaker: "Léa", voice: f, fr: "Les dictionnaires sont à côté de la caisse. Le petit livre rouge est à douze euros.", en: "The dictionaries are next to the till. The small red book is twelve euros."}
  - {speaker: "Serdar", voice: m, fr: "D'accord. Le livre rouge, s'il vous plaît.", en: "All right. The red book, please."}
```

### GRAMMAR

#### 1. What & why

Every French noun is masculine or feminine, and the article shows it. There is no neutral form, so the article is part of the word: *un livre*, *une table*. Learn them together from the first day, because gender controls adjectives and pronouns later.

#### 2. Form

| | Masculine | Feminine |
|---|---|---|
| a / an (indefinite) | un livre | une table |
| the (definite) | le livre | la table |
| before a vowel | l'ami | l'école |
| plural | les livres | les tables |

The plural of most nouns adds *-s*, which is silent: *un livre → des livres*.

#### 3. Use

- Introduce an object: "C'est un livre." (This is a book.)
- Point to a known object: "Le livre est sur la table." (The book is on the table.)
- A group: "Les dictionnaires sont à côté de la caisse." (The dictionaries are next to the till.)
- Before a vowel, *le* and *la* become *l'*: "l'école", "l'ami".

#### 4. More examples

- "C'est une chaise ?" (Is this a chair?)
- "La clé est dans le sac." (The key is in the bag.)
- "Les tables sont petites." (The tables are small.)
- "L'école est à côté de la gare." (The school is next to the station.)
- "J'aime le français." (I like French — the language, with an article.)
- "Je parle français." (I speak French — no article after *parler*.)

#### 5. Common mistakes & tips

- ❌ "un table" → ✅ "une table" (*table* is feminine.)
- ❌ "le école" → ✅ "l'école" (Elision before a vowel.)
- ❌ "les livre" → ✅ "les livres" (Plural -s.)
- ❌ "C'est une livre." → ✅ "C'est un livre." (*livre* is masculine; *une livre* is a pound.)
- ❌ "J'aime français." → ✅ "J'aime le français." (Languages take an article after *aimer*.)

### TR NOTE

Türkçede dilbilgisel cinsiyet yoktur ve *bir* hem *un* hem *une* karşılığıdır. Türkçe, Fransızcanın artikel istediği yerde çıplak ad da kullanır: "Kitap masada" Fransızcada "Le livre est sur la table" olur. Sözcük sözcük çevirmeyin: her adı artikeliyle birlikte ezberleyin, cümlenin geri kalanı arkasından gelir.

### VOCABULARY

```yaml
- id: v0031
  fr: "un livre"
  ipa: "œ̃ livʁ"
  tr_hint: "ön livr"
  pos: noun
  gender: m
  en: "a book"
  tr: "kitap"
  example: "Le livre est sur la table."
  example_en: "The book is on the table."
  role: active
- id: v0032
  fr: "une table"
  ipa: "yn tabl"
  tr_hint: "ün tabl"
  pos: noun
  gender: f
  en: "a table"
  tr: "masa"
  example: "Les clés sont sur la table."
  example_en: "The keys are on the table."
  role: active
- id: v0033
  fr: "une chaise"
  ipa: "yn ʃɛz"
  tr_hint: "ün şez"
  pos: noun
  gender: f
  en: "a chair"
  tr: "sandalye"
  example: "La chaise est à côté de la table."
  example_en: "The chair is next to the table."
  role: active
- id: v0034
  fr: "un sac"
  ipa: "œ̃ sak"
  tr_hint: "ön sak"
  pos: noun
  gender: m
  en: "a bag"
  tr: "çanta"
  example: "Mon sac est dans la classe."
  example_en: "My bag is in the classroom."
  role: active
- id: v0035
  fr: "une clé"
  ipa: "yn kle"
  tr_hint: "ün kle"
  pos: noun
  gender: f
  en: "a key"
  tr: "anahtar"
  example: "La clé est dans le sac."
  example_en: "The key is in the bag."
  role: active
```

### PRACTICE

```yaml
- id: d007-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ français. (parler)"
  answer: ["parle"]
  explanation: "Recall from day 6: je parle."
- id: d007-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Ils ____ la radio. (écouter)"
  answer: ["écoutent"]
  explanation: "Recall from day 6: ils écoutent."
- id: d007-p03
  type: mcq
  skill: grammar
  prompt: "C'est ____ table."
  options: ["un", "une", "des"]
  answer: "une"
  explanation: "table is feminine: une table."
- id: d007-p04
  type: mcq
  skill: grammar
  prompt: "____ livre est à Marie."
  options: ["Le", "La", "Les"]
  answer: "Le"
  explanation: "livre is masculine singular: le livre."
- id: d007-p05
  type: fill_blank
  skill: grammar
  prompt: "J'aime ____ langues. (the)"
  answer: ["les"]
  explanation: "Plural definite article: les langues."
- id: d007-p06
  type: fill_blank
  skill: grammar
  prompt: "C'est ____ école. (elision)"
  answer: ["l'"]
  explanation: "le/la + vowel becomes l'."
- id: d007-p07
  type: translate
  skill: writing
  prompt: "This is a chair."
  answer: ["C'est une chaise."]
  explanation: "chaise is feminine: une chaise."
- id: d007-p08
  type: match
  skill: vocabulary
  prompt: "Associez le mot français à l'anglais."
  pairs: [["un livre", "a book"], ["une table", "a table"], ["un sac", "a bag"], ["une clé", "a key"]]
  explanation: "Learn each noun with its article."
- id: d007-p09
  type: listen_mcq
  skill: listening
  prompt: "Où est le livre ?"
  audio: "Le livre est sur la table."
  options: ["sur la table", "sur la chaise", "dans le sac"]
  answer: "sur la table"
  explanation: "sur la table = on the table."
- id: d007-p10
  type: true_false
  skill: grammar
  prompt: "« une livre » is correct for a book."
  answer: "faux"
  explanation: "un livre = a book; une livre = a pound."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You are in a bookshop and describe the objects on the table."
reference: ["C'est un livre de français.", "La table est à côté de la caisse.", "Les clés sont dans le sac."]
goals: ["Use un / une correctly", "Use le / la / les", "Say where an object is"]
starter: "Bonjour ! C'est un livre de français ?"
```

### QUIZ

```yaml
- id: d007-q01
  type: mcq
  skill: grammar
  prompt: "C'est ____ sac."
  options: ["un", "une", "des"]
  answer: "un"
  explanation: "sac is masculine singular: un sac."
- id: d007-q02
  type: fill_blank
  skill: grammar
  prompt: "____ tables sont à Marie. (the, plural)"
  answer: ["Les"]
  explanation: "Plural definite article: les tables."
- id: d007-q03
  type: translate
  skill: writing
  prompt: "The key is in the bag."
  answer: ["La clé est dans le sac."]
  explanation: "clé is feminine, sac is masculine."
- id: d007-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Le livre est sur la table. » — The book is on the table."
  answer: "vrai"
  explanation: "sur la table = on the table."
- id: d007-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Les clés sont dans le sac."
  answer: ["Les clés sont dans le sac."]
  explanation: "les clés = the keys; sont = are."
- id: d007-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["C'est", "une", "chaise"]
  answer: "C'est une chaise."
  explanation: "c'est + une + feminine noun."
- id: d007-q07
  type: write_free
  skill: writing
  prompt: "Describe five objects around you with their article, and say where two of them are."
  rubric: [task, grammar, vocabulary]
  model_answer: "C'est un livre et une table. Il y a une chaise et un sac. La clé est sur la table et le sac est à côté de la chaise."
```

### HOMEWORK

```yaml
type: writing
prompt: "Describe your desk or your room in 30-50 words: five objects with un/une/le/la/les and where they are."
min_words: 30
max_words: 50
rubric: [task, grammar, vocabulary]
model_answer: "Dans ma chambre, il y a un lit, une table et une chaise. Le livre est sur la table. Les clés sont dans le sac, à côté de la porte. J'aime ma chambre."
```

### CULTURE

*Une librairie* is a bookshop, not a library — the library is *une bibliothèque* (a classic false friend). *Une livre* is also a pound, in weight or in money, which is why *un livre* (a book) must keep its masculine article. In French shops, the price is often written *12 €* and read *douze euros*.

---

## Day 008 — Je ne travaille pas

```yaml
day: 8
type: lesson
title: "Je ne travaille pas"
grammar_topic: "negation with ne … pas"
can_do: "I can say what I do not do and what something is not."
tags: [negation, verbes_er]
recycles: [articles, verbes_er]
```

### DIALOGUE

```yaml
scene: "In the school café. Léa asks Serdar about his week."
lines:
  - {speaker: "Léa", voice: f, fr: "Tu travailles le week-end ?", en: "Do you work at the weekend?"}
  - {speaker: "Serdar", voice: m, fr: "Non, je ne travaille pas le week-end. J'étudie.", en: "No, I don't work at the weekend. I study."}
  - {speaker: "Léa", voice: f, fr: "Marie n'habite pas à Paris, elle habite à Lyon.", en: "Marie doesn't live in Paris, she lives in Lyon."}
  - {speaker: "Serdar", voice: m, fr: "Ah bon ? Elle ne parle pas anglais ?", en: "Really? She doesn't speak English?"}
  - {speaker: "Léa", voice: f, fr: "Non, mais elle étudie l'anglais.", en: "No, but she studies English."}
```

### GRAMMAR

#### 1. What & why

To say that something is not true, French puts two words around the verb: **ne** before it and **pas** after it. It is the most common negative pattern and it works with every verb you know.

#### 2. Form

| Person | Negative | English |
|---|---|---|
| je | je ne parle pas | I don't speak |
| tu | tu ne parles pas | you don't speak |
| il / elle / on | il ne parle pas | he doesn't speak |
| nous | nous ne parlons pas | we don't speak |
| vous | vous ne parlez pas | you don't speak |
| ils / elles | elles ne parlent pas | they don't speak |

Before a vowel, *ne* becomes *n'*: *je n'habite pas*, *elle n'étudie pas*, *ce n'est pas*.

#### 3. Use

- A habit: "Je ne travaille pas le week-end." (I don't work at the weekend.)
- An identity: "Ce n'est pas un livre." (This is not a book.)
- A place: "Elle n'habite pas à Lyon." (She doesn't live in Lyon.)
- In speech the *ne* is often dropped: "Je travaille pas." Write it at this level.

#### 4. More examples

- "Tu ne parles pas français ?" (You don't speak French?)
- "Nous n'écoutons pas la radio." (We don't listen to the radio.)
- "Il n'aime pas le café." (He doesn't like coffee.)
- "Ce n'est pas une table." (This is not a table.)
- "Elles ne travaillent pas ici." (They don't work here.)

#### 5. Common mistakes & tips

- ❌ "Je ne pas parle." → ✅ "Je ne parle pas." (*ne* + verb + *pas*.)
- ❌ "Elle ne habite pas ici." → ✅ "Elle n'habite pas ici." (Elision before a vowel.)
- ❌ "Je n'parle pas." → ✅ "Je ne parle pas." (*n'* only before a vowel.)
- ❌ "C'est n'est pas un livre." → ✅ "Ce n'est pas un livre." (*c'est* → *ce n'est pas*.)
- ⚠️ "Je ne parle pas le français." is possible, but the everyday form is ✅ "Je ne parle pas français." (After *parler*, the language usually has no article.)

### TR NOTE

Türkçe olumsuzluğu fiilin içine koyar (*konuşmuyorum*), Fransızca ise fiilin iki yanına iki ayrı sözcük yerleştirir. Adlarla Türkçe *değil* kullanır: "Bu bir kitap değil" = "Ce n'est pas un livre"; yani *değil* bir fiil ekine değil, *ne … pas*'ya karşılık gelir. Türkçedeki *hiç* vurgu katar ("hiç sevmiyorum" = "je n'aime pas du tout"); bunu ileride göreceksiniz.

### VOCABULARY

```yaml
- id: v0036
  fr: "ne … pas"
  ipa: "nə pa"
  tr_hint: "nö pa"
  pos: phrase
  gender: null
  en: "not (negation)"
  tr: "değil, -me"
  example: "Je ne travaille pas le week-end."
  example_en: "I don't work at the weekend."
  role: active
- id: v0037
  fr: "beaucoup"
  ipa: "boku"
  tr_hint: "bo-ku"
  pos: adv
  gender: null
  en: "a lot, much"
  tr: "çok"
  example: "J'aime beaucoup Lyon."
  example_en: "I like Lyon a lot."
  role: active
- id: v0038
  fr: "un peu"
  ipa: "œ̃ pø"
  tr_hint: "ön pö"
  pos: phrase
  gender: null
  en: "a little"
  tr: "biraz"
  example: "Je parle un peu français."
  example_en: "I speak a little French."
  role: active
- id: v0039
  fr: "mais"
  ipa: "mɛ"
  tr_hint: "me"
  pos: conj
  gender: null
  en: "but"
  tr: "ama"
  example: "Je ne parle pas anglais, mais j'étudie l'anglais."
  example_en: "I don't speak English, but I study English."
  role: active
- id: v0040
  fr: "aussi"
  ipa: "osi"
  tr_hint: "o-si"
  pos: adv
  gender: null
  en: "too, also"
  tr: "de, da"
  example: "Marie est française, Léa aussi."
  example_en: "Marie is French, Léa too."
  role: active
```

### PRACTICE

```yaml
- id: d008-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "C'est ____ table. (a, feminine)"
  answer: ["une"]
  explanation: "Recall from day 7: une table."
- id: d008-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "J'aime ____ langues. (the)"
  answer: ["les"]
  explanation: "Recall from day 7: les langues."
- id: d008-p03
  type: fill_blank
  skill: grammar
  prompt: "Je ____ travaille pas."
  answer: ["ne"]
  explanation: "ne comes before the verb."
- id: d008-p04
  type: fill_blank
  skill: grammar
  prompt: "Elle n'____ pas à Paris. (habiter)"
  answer: ["habite"]
  explanation: "n' + habite + pas."
- id: d008-p05
  type: mcq
  skill: grammar
  prompt: "Ce n'____ pas un livre."
  options: ["est", "es", "sont"]
  answer: "est"
  explanation: "c'est becomes ce n'est pas."
- id: d008-p06
  type: translate
  skill: writing
  prompt: "I don't speak English."
  answer: ["Je ne parle pas anglais.", "Je ne parle pas l'anglais."]
  explanation: "ne + parle + pas; no article after parler."
- id: d008-p07
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Elle", "ne", "travaille", "pas", "ici"]
  answer: "Elle ne travaille pas ici."
  explanation: "ne + verb + pas."
- id: d008-p08
  type: listen_mcq
  skill: listening
  prompt: "Est-ce que la personne travaille le week-end ?"
  audio: "Je ne travaille pas le week-end."
  options: ["Non", "Oui", "Le samedi"]
  answer: "Non"
  explanation: "Je ne travaille pas = I don't work."
- id: d008-p09
  type: true_false
  skill: grammar
  prompt: "« Elle ne habite pas à Lyon » is correct."
  answer: "faux"
  explanation: "Before a vowel: elle n'habite pas."
- id: d008-p10
  type: match
  skill: vocabulary
  prompt: "Associez le mot français à l'anglais."
  pairs: [["beaucoup", "a lot"], ["un peu", "a little"], ["mais", "but"], ["aussi", "also"]]
  explanation: "Four useful connectors and quantifiers."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "A classmate asks about your week. Answer with three negative sentences."
reference: ["Je ne travaille pas le week-end.", "Elle n'habite pas à Paris.", "Ce n'est pas un livre."]
goals: ["Place ne and pas correctly", "Use n' before a vowel", "Say what something is not"]
starter: "Tu travailles le week-end ?"
```

### QUIZ

```yaml
- id: d008-q01
  type: mcq
  skill: grammar
  prompt: "Je ____ parle pas anglais."
  options: ["ne", "n'", "pas"]
  answer: "ne"
  explanation: "Before a consonant: je ne parle pas."
- id: d008-q02
  type: fill_blank
  skill: grammar
  prompt: "Il n'____ pas à Lyon. (habiter)"
  answer: ["habite"]
  explanation: "n' + habite + pas."
- id: d008-q03
  type: translate
  skill: writing
  prompt: "She doesn't work here."
  answer: ["Elle ne travaille pas ici."]
  explanation: "ne + travaille + pas."
- id: d008-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Je ne travaille pas le week-end. » — The person works on weekends."
  answer: "faux"
  explanation: "ne … pas makes the sentence negative."
- id: d008-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la phrase."
  audio: "Ce n'est pas un livre, c'est un sac."
  answer: ["Ce n'est pas un livre, c'est un sac."]
  explanation: "ce n'est pas + c'est."
- id: d008-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Ce", "n'est", "pas", "une", "table"]
  answer: "Ce n'est pas une table."
  explanation: "ce n'est pas + une + noun."
- id: d008-q07
  type: write_free
  skill: writing
  prompt: "Write four sentences: three things you don't do and one thing you do."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je ne travaille pas le week-end. Je ne parle pas espagnol. Je n'habite pas à Paris. J'étudie le français à Lyon."
```

### HOMEWORK

```yaml
type: writing
prompt: "Describe your week in 30-50 words: three things you do and three things you don't do. Use ne … pas and at least one n'."
min_words: 30
max_words: 50
rubric: [task, grammar, vocabulary]
model_answer: "Je travaille du lundi au vendredi. J'étudie le français le soir. J'écoute la radio le matin. Je ne travaille pas le week-end. Je n'habite pas à Paris. Je ne parle pas espagnol."
```

### CULTURE

In everyday speech the *ne* is usually dropped: *Je travaille pas*, *C'est pas grave*. Written French keeps it, and so does careful speech. Understanding both forms matters: a learner who only knows the written pattern may not recognise the fast spoken one.

---

## Day 009 — Est-ce que tu parles français ?

```yaml
day: 9
type: lesson
title: "Est-ce que tu parles français ?"
grammar_topic: "questions: intonation, est-ce que, question words"
can_do: "I can ask simple questions about people, places and habits."
tags: [questions, verbes_er]
recycles: [negation, articles, verbes_er]
```

### DIALOGUE

```yaml
scene: "Café near the school. Thomas asks Elif about her life in Lyon."
lines:
  - {speaker: "Thomas", voice: m, fr: "Est-ce que tu parles français ?", en: "Do you speak French?"}
  - {speaker: "Elif", voice: f, fr: "Oui, un peu. Pourquoi ?", en: "Yes, a little. Why?"}
  - {speaker: "Thomas", voice: m, fr: "Tu habites où ?", en: "Where do you live?"}
  - {speaker: "Elif", voice: f, fr: "J'habite à Lyon, près de l'école. Et toi ?", en: "I live in Lyon, near the school. And you?"}
  - {speaker: "Thomas", voice: m, fr: "Moi aussi, j'habite à Lyon. Est-ce que tu aimes Lyon ?", en: "Me too, I live in Lyon. Do you like Lyon?"}
  - {speaker: "Elif", voice: f, fr: "Oui, beaucoup !", en: "Yes, a lot!"}
```

### GRAMMAR

#### 1. What & why

There are three ways to ask a question in French, and they all mean the same thing. Intonation is the easiest for speaking, *est-ce que* is the safest for writing, and inversion is the formal one you will mostly read.

#### 2. Form

| Way | Example | Register |
|---|---|---|
| intonation | "Tu parles français ?" | casual speech |
| est-ce que | "Est-ce que tu parles français ?" | neutral, safe |
| inversion | "Parles-tu français ?" | formal, written |

Question words go at the start, followed by *est-ce que*:

| Word | Meaning | Example |
|---|---|---|
| où | where | "Où est-ce que tu habites ?" |
| quand | when | "Quand est-ce que tu travailles ?" |
| comment | how | "Comment est-ce que tu vas à l'école ?" |
| pourquoi | why | "Pourquoi est-ce que tu étudies le français ?" |
| combien | how much / how many | "Combien est-ce que tu payes ?" |
| qu'est-ce que | what | "Qu'est-ce que tu aimes ?" |

#### 3. Use

- Yes/no question in speech: "Tu habites à Lyon ?" (You live in Lyon?)
- Neutral question: "Est-ce que tu aimes Lyon ?" (Do you like Lyon?)
- Information question: "Où est-ce que tu habites ?" (Where do you live?)
- *Que* elides only before a vowel: "Est-ce **que** vous parlez français ?" but "Est-ce **qu'**il parle français ?"

#### 4. More examples

- "Est-ce que tu travailles ici ?" (Do you work here?)
- "Quand est-ce que tu écoutes la radio ?" (When do you listen to the radio?)
- "Pourquoi est-ce que tu étudies l'italien ?" (Why do you study Italian?)
- "Qu'est-ce que tu aimes ?" (What do you like?)
- "Combien d'étudiants est-ce qu'il y a ?" (How many students are there?)
- "Comment est-ce que tu vas au travail ?" (How do you get to work?)

#### 5. Common mistakes & tips

- ❌ "Est-ce qu'vous parlez français ?" → ✅ "Est-ce que vous parlez français ?" (*que* elides only before a vowel.)
- ❌ "Est-ce que tu habites où ?" → ✅ "Où est-ce que tu habites ?" (Question word first.)
- ❌ "Est-ce que tu es où ?" → ✅ "Où est-ce que tu es ?" (One question pattern at a time.)
- ❌ "Qu'est-ce que tu habites ?" → ✅ "Où est-ce que tu habites ?" (*habiter* asks for a place.)

### TR NOTE

Türkçe evet/hayır sorularını *mi* ekiyle ("Fransızca konuşuyor musun?") ya da tonlamayla sorar. Fransızcada *mi* yoktur: konuşmada tonlama, yazıda *est-ce que* en güvenli yoldur. Türkçede soru sözcüğü cümlenin ortasında kalabilir ("Nerede oturuyorsun?"); Fransızcada *est-ce que* ile kurulan soruda soru sözcüğü başa gelir: *Où est-ce que tu habites ?*

### VOCABULARY

```yaml
- id: v0041
  fr: "est-ce que"
  ipa: "ɛs kə"
  tr_hint: "es kö"
  pos: phrase
  gender: null
  en: "question opener (yes/no)"
  tr: "… mı / mi"
  example: "Est-ce que tu parles français ?"
  example_en: "Do you speak French?"
  role: active
- id: v0042
  fr: "qu'est-ce que"
  ipa: "kɛs kə"
  tr_hint: "kes kö"
  pos: phrase
  gender: null
  en: "what (in a question)"
  tr: "ne"
  example: "Qu'est-ce que tu aimes ?"
  example_en: "What do you like?"
  role: active
- id: v0043
  fr: "pourquoi"
  ipa: "puʁkwa"
  tr_hint: "pur-kva"
  pos: adv
  gender: null
  en: "why"
  tr: "neden"
  example: "Pourquoi est-ce que tu étudies le français ?"
  example_en: "Why do you study French?"
  role: active
- id: v0044
  fr: "quand"
  ipa: "kɑ̃"
  tr_hint: "kan (burundan)"
  pos: adv
  gender: null
  en: "when"
  tr: "ne zaman"
  example: "Quand est-ce que tu travailles ?"
  example_en: "When do you work?"
  role: active
- id: v0045
  fr: "combien"
  ipa: "kɔ̃bjɛ̃"
  tr_hint: "kon-byen (burundan)"
  pos: adv
  gender: null
  en: "how much, how many"
  tr: "ne kadar, kaç"
  example: "Combien d'étudiants est-ce qu'il y a ?"
  example_en: "How many students are there?"
  role: active
```

### PRACTICE

```yaml
- id: d009-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Je ____ travaille pas. (negation)"
  answer: ["ne"]
  explanation: "Recall from day 8: je ne travaille pas."
- id: d009-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "C'est ____ sac. (a, masculine)"
  answer: ["un"]
  explanation: "Recall from day 7: un sac."
- id: d009-p03
  type: mcq
  skill: grammar
  prompt: "____ est-ce que tu habites ?"
  options: ["Où", "Qui", "Combien"]
  answer: "Où"
  explanation: "habiter asks for a place: où."
- id: d009-p04
  type: fill_blank
  skill: grammar
  prompt: "Est-ce que tu ____ français ? (parler)"
  answer: ["parles"]
  explanation: "Est-ce que + tu parles."
- id: d009-p05
  type: fill_blank
  skill: grammar
  prompt: "Est-ce qu'____ est étudiant ? (he)"
  answer: ["il"]
  explanation: "que + il becomes qu'il."
- id: d009-p06
  type: mcq
  skill: grammar
  prompt: "____ est-ce que tu travailles ? — À Lyon."
  options: ["Où", "Quand", "Pourquoi"]
  answer: "Où"
  explanation: "The answer is a place, so the question word is où."
- id: d009-p07
  type: translate
  skill: writing
  prompt: "Do you speak French?"
  answer: ["Est-ce que tu parles français ?", "Tu parles français ?", "Est-ce que vous parlez français ?", "Vous parlez français ?"]
  explanation: "Est-ce que is the neutral form; intonation is casual."
- id: d009-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Est-ce", "que", "tu", "aimes", "Lyon"]
  answer: "Est-ce que tu aimes Lyon ?"
  explanation: "est-ce que + subject + verb + object."
- id: d009-p09
  type: listen_mcq
  skill: listening
  prompt: "Est-ce que la personne travaille le samedi ?"
  audio: "Est-ce que tu travailles le samedi ? — Non, je ne travaille pas le samedi."
  options: ["Non", "Oui", "Parfois"]
  answer: "Non"
  explanation: "The answer starts with Non and ne … pas."
- id: d009-p10
  type: true_false
  skill: grammar
  prompt: "« Est-ce qu'vous parlez français ? » is correct."
  answer: "faux"
  explanation: "que elides only before a vowel: Est-ce que vous parlez."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "You interview a new classmate for the class blog."
reference: ["Est-ce que tu parles français ?", "Où est-ce que tu habites ?", "Pourquoi est-ce que tu étudies le français ?"]
goals: ["Ask three questions", "Use est-ce que", "Keep the question word first"]
starter: "Bonjour ! Trois questions pour le blog, d'accord ?"
```

### QUIZ

```yaml
- id: d009-q01
  type: mcq
  skill: grammar
  prompt: "____ est-ce que tu habites ?"
  options: ["Où", "Qui", "Combien"]
  answer: "Où"
  explanation: "A place answer needs où."
- id: d009-q02
  type: fill_blank
  skill: grammar
  prompt: "Est-ce qu'____ parle français ? (elle)"
  answer: ["elle"]
  explanation: "que + elle becomes qu'elle."
- id: d009-q03
  type: translate
  skill: writing
  prompt: "Do you like Lyon?"
  answer: ["Est-ce que tu aimes Lyon ?", "Tu aimes Lyon ?", "Est-ce que vous aimez Lyon ?", "Vous aimez Lyon ?"]
  explanation: "Both forms are correct; est-ce que is neutral."
- id: d009-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « Est-ce que tu parles anglais ? — Non, je parle français. » — The person speaks English."
  answer: "faux"
  explanation: "The answer is non, je parle français."
- id: d009-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la question."
  audio: "Pourquoi est-ce que tu étudies le français ?"
  answer: ["Pourquoi est-ce que tu étudies le français ?"]
  explanation: "pourquoi + est-ce que + subject + verb."
- id: d009-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Qu'est-ce", "que", "tu", "aimes"]
  answer: "Qu'est-ce que tu aimes ?"
  explanation: "qu'est-ce que + subject + verb."
- id: d009-q07
  type: write_free
  skill: writing
  prompt: "Write three questions to a new classmate: where they live, what they like and why they study French."
  rubric: [task, grammar, vocabulary]
  model_answer: "Où est-ce que tu habites ? Qu'est-ce que tu aimes ? Pourquoi est-ce que tu étudies le français ?"
```

### HOMEWORK

```yaml
type: writing
prompt: "Write a short interview with a classmate: six questions with est-ce que and their answers."
min_words: 40
max_words: 60
rubric: [task, grammar, vocabulary]
model_answer: "Est-ce que tu parles français ? Oui, un peu. Où est-ce que tu habites ? J'habite à Lyon. Qu'est-ce que tu aimes ? J'aime la musique. Quand est-ce que tu étudies ? Le soir. Pourquoi est-ce que tu étudies le français ? Pour mon travail. Est-ce que tu travailles le week-end ? Non, je ne travaille pas le week-end."
```

### CULTURE

The three question patterns are not equally common. In a bakery you will hear *Vous avez des baguettes ?* (intonation), in a form or an e-mail you will read *Est-ce que vous avez…*, and inversion (*Avez-vous…*) sounds formal or literary. When in doubt, *est-ce que* is never wrong in writing.

---

## Day 010 — Week 2 review

```yaml
day: 10
type: review
title: "Week 2 review"
tags: [review]
```

### REVIEW

| Function | Structure | Example |
|---|---|---|
| Talk about actions | -ER verbs | "J'habite à Lyon et je travaille ici." (I live in Lyon and I work here.) |
| Name things | un / une / le / la / les | "un livre, une table, les clés" |
| Say what you don't do | ne … pas | "Je ne travaille pas le week-end." (I don't work at the weekend.) |
| Ask a yes/no question | intonation / est-ce que | "Est-ce que tu parles français ?" (Do you speak French?) |
| Ask for information | question word + est-ce que | "Où est-ce que tu habites ?" (Where do you live?) |
| Link ideas | mais, aussi, un peu, beaucoup | "Je parle un peu français, mais j'étudie." (I speak a little French, but I study.) |

Check yourself before the quiz:

- Conjugate *parler* in all six persons.
- Name three objects with the right article.
- Say two things you do not do.
- Ask three questions with *est-ce que*.

### VOCABULARY

```yaml
- id: v0046
  fr: "d'accord"
  ipa: "dakɔʁ"
  tr_hint: "da-kor"
  pos: interjection
  gender: null
  en: "all right, OK"
  tr: "tamam"
  example: "D'accord, à demain !"
  example_en: "All right, see you tomorrow!"
  role: active
- id: v0047
  fr: "bien sûr"
  ipa: "bjɛ̃ syʁ"
  tr_hint: "byen sür"
  pos: phrase
  gender: null
  en: "of course"
  tr: "elbette"
  example: "Bien sûr, c'est un livre français."
  example_en: "Of course, it is a French book."
  role: active
- id: v0048
  fr: "voilà"
  ipa: "vwala"
  tr_hint: "vva-la"
  pos: interjection
  gender: null
  en: "here is, there you go"
  tr: "işte"
  example: "Voilà le livre de français."
  example_en: "Here is the French book."
  role: active
- id: v0049
  fr: "alors"
  ipa: "alɔʁ"
  tr_hint: "a-lor"
  pos: adv
  gender: null
  en: "so, then"
  tr: "o zaman, ee"
  example: "Alors, tu habites à Lyon ?"
  example_en: "So, do you live in Lyon?"
  role: active
- id: v0050
  fr: "peut-être"
  ipa: "pøtɛtʁ"
  tr_hint: "pö-tetr"
  pos: adv
  gender: null
  en: "maybe"
  tr: "belki"
  example: "Peut-être demain."
  example_en: "Maybe tomorrow."
  role: active
```

### PRACTICE

```yaml
- id: d010-p01
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "Nous ____ français. (parler)"
  answer: ["parlons"]
  explanation: "Recall from day 6: nous parlons."
- id: d010-p02
  type: fill_blank
  skill: grammar
  recall: true
  prompt: "C'est ____ clé. (a, feminine)"
  answer: ["une"]
  explanation: "Recall from day 7: clé is feminine, une clé."
- id: d010-p03
  type: mcq
  skill: grammar
  prompt: "____ livre est sur la table."
  options: ["Le", "La", "Les"]
  answer: "Le"
  explanation: "livre is masculine singular."
- id: d010-p04
  type: fill_blank
  skill: grammar
  prompt: "Il n'____ pas ici. (habiter)"
  answer: ["habite"]
  explanation: "n'habite pas."
- id: d010-p05
  type: translate
  skill: writing
  prompt: "I like languages."
  answer: ["J'aime les langues."]
  explanation: "-ER verb + les langues."
- id: d010-p06
  type: translate
  skill: writing
  prompt: "Do you live in Lyon?"
  answer: ["Est-ce que tu habites à Lyon ?", "Tu habites à Lyon ?", "Est-ce que vous habitez à Lyon ?", "Vous habitez à Lyon ?"]
  explanation: "est-ce que + tu habites."
- id: d010-p07
  type: mcq
  skill: grammar
  prompt: "____ est-ce que tu étudies le français ? — Parce que j'aime la langue."
  options: ["Pourquoi", "Où", "Quand"]
  answer: "Pourquoi"
  explanation: "The answer with parce que gives a reason: pourquoi."
- id: d010-p08
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["Je", "ne", "parle", "pas", "anglais"]
  answer: "Je ne parle pas anglais."
  explanation: "ne + verb + pas."
- id: d010-p09
  type: listen_mcq
  skill: listening
  prompt: "Où est-ce que la personne travaille ?"
  audio: "J'habite à Lyon et je travaille dans une école."
  options: ["dans une école", "à Lyon", "à Paris"]
  answer: "dans une école"
  explanation: "je travaille dans une école."
- id: d010-p10
  type: match
  skill: vocabulary
  prompt: "Associez le mot français à l'anglais."
  pairs: [["beaucoup", "a lot"], ["un peu", "a little"], ["pourquoi", "why"], ["quand", "when"]]
  explanation: "Quantifiers and question words from this week."
- id: d010-p11
  type: true_false
  skill: grammar
  prompt: "« Est-ce que tu parles français ? » is a question."
  answer: "vrai"
  explanation: "est-ce que opens a yes/no question."
- id: d010-p12
  type: translate
  skill: writing
  prompt: "I don't work on Saturday. I study French."
  answer: ["Je ne travaille pas le samedi. J'étudie le français.", "Je ne travaille pas samedi. J'étudie le français."]
  explanation: "Negation + -ER verb."
```

### SPEAKING

```yaml
tier: 1
mode: read_aloud
scenario: "At the end of week 2 you introduce yourself and interview a classmate."
reference: ["J'habite à Lyon et je parle un peu français.", "Je ne travaille pas le samedi.", "Est-ce que tu aimes Lyon ?"]
goals: ["Use -ER verbs", "Use one negative sentence", "Ask a question"]
starter: "Bonjour ! Tu habites à Lyon ?"
```

### QUIZ

```yaml
- id: d010-q01
  type: mcq
  skill: grammar
  prompt: "____ est-ce que tu habites ?"
  options: ["Où", "Pourquoi", "Combien"]
  answer: "Où"
  explanation: "habiter asks for a place."
- id: d010-q02
  type: fill_blank
  skill: grammar
  prompt: "Vous ____ français ? (parler)"
  answer: ["parlez"]
  explanation: "vous parlez."
- id: d010-q03
  type: translate
  skill: writing
  prompt: "I don't speak English."
  answer: ["Je ne parle pas anglais.", "Je ne parle pas l'anglais."]
  explanation: "ne + verbe + pas; no article after parler."
- id: d010-q04
  type: true_false
  skill: reading
  prompt: "Lisez : « J'habite à Lyon, mais je ne travaille pas à Lyon. » — The person works in Lyon."
  answer: "faux"
  explanation: "je ne travaille pas à Lyon."
- id: d010-q05
  type: listen_write
  skill: listening
  prompt: "Écoutez et écrivez la question."
  audio: "Est-ce que tu étudies le français ?"
  answer: ["Est-ce que tu étudies le français ?"]
  explanation: "est-ce que + tu étudies."
- id: d010-q06
  type: reorder
  skill: writing
  prompt: "Remettez les mots dans l'ordre."
  tokens: ["C'est", "un", "livre", "français"]
  answer: "C'est un livre français."
  explanation: "c'est + un + noun + adjective."
- id: d010-q07
  type: write_free
  skill: writing
  prompt: "Introduce yourself in three sentences and ask a classmate three questions."
  rubric: [task, grammar, vocabulary]
  model_answer: "Je m'appelle Serdar. J'habite à Lyon et je parle un peu français. Je ne travaille pas le samedi. Où est-ce que tu habites ? Qu'est-ce que tu aimes ? Pourquoi est-ce que tu étudies le français ?"
```

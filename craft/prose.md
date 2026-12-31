# The prose register

`craft/scenes.md` says what a scene owes. This file says **how the sentence
sounds**. It is the generation layer: mechanisms extracted from a measured
exemplar, not a list of forbidden words. A fence never writes; this is the part
that writes.

> **Layer boundary (`REGIME-REGISTRY`):**
> - **Layer 2 (universal, all spoken channels):** § *The oral register* below
>   (punctuation for the ear, 22-word ceiling, oral connectors, say it once,
>   anti-AI prose, read-aloud / kitchen test).
> - **Layer 3 (channel-specific, NOT universal):** the exemplar and tone note
>   immediately below come from `dramatic-history` (`pasado-oscuro`). Other
>   channels override voice and tone with their own
>   `channels/<id>/voice-register.md` (and `profile.yaml`).
> - **Layer 4 (opt-in per episode, `dramatisation: may` regimes only):**
>   `craft/horror.md`, `craft/suspense.md`, and `craft/sci-fi.md`.

The reference register below is `pasado-oscuro`'s (`dramatic-history`):
*"Cálido, contenido, con peso. La historia se cuenta, no se enumera."* The two
halves are not optional: **weight without warmth is a chronicle; warmth without
weight is a chat.**

## The exemplar

Measured, not theoretical: a 26B prose model, given the register and one
paragraph of the drafted chapter, produced this. It is the target the
mechanisms below reproduce — quoted as evidence, not adopted as a tool.

> *Aquella exención no era un regalo de papel, sino un tributo que se pagaba
> con sangre; y la sangre que fluía era siempre la del campesino. Tras el
> estallido de 1514, cuando la rebelión se extinguió y su líder cayó muerto
> sobre un trono de hierro candente, el siervo quedó encadenado al surco para
> siempre. Su labor gratuita era el cimiento invisible de la casa del señor. El
> noble habitaba una ley distinta, blindado por el privilegio y exento de
> tributos, respondiendo únicamente ante la corona. El siervo, en cambio, no
> tenía refugio. Existía un peldaño donde la justicia se volvía sorda.*

## The mechanisms

1. **One fact, one carrier.** Every fact lands on a single concrete object and
   then moves: paper, blood, an iron throne, a furrow, a foundation, a rung.
   Never two abstractions in one sentence; never the fact alone, bare.
2. **The abstraction becomes a body.** Laws, justice and poverty are given a
   spine: `la justicia se volvía sorda`, `encadenado al surco`. If a sentence's
   subject is an -tion noun, the sentence is dead until it has hands.
3. **Contrast as structure.** Where two sides meet — noble and serf, legend and
   record, Elisabeth and the world — write them as a matched pair, the second
   clause turning the first. The mirror *is* the meaning.
4. **Rhythm: long, long, short.** The short sentence arrives after a pair of
   long ones and carries the emphasis. Uniform length is the fastest way to a
   voice the listener stops hearing.
5. **The human beat.** One clause per paragraph where a person, not a system,
   is the subject — and where the narrator addresses the listener ("piensen",
   "imaginen"). This is the warmth half, and it is what makes the weight
   survivable for 27 minutes.
6. **Never a verdict on a person.** The system may be named cruel; a person is
   shown doing, being done to, or saying. The narrator judges what the record
   says, never what a person was.

## The oral register

These laws are universal to any narration this project writes, whatever the
regime and whatever the posture: the sentence is heard before it is read. Every
writer references them from here instead of carrying a copy, because a law
pasted into four agents is four laws that drift apart. What is
dramatisation-specific —the close rule, the physical anchor, the intrigue and
the speculation on the void— stays with the writer that owns them.

**Oral syntax.** Prose breathes as a person telling a story aloud breathes.

- Mandatory subordination: relative (`that`, `which`), temporal (`when`,
  `while`, `before`), causal (`because`, `as`), concessive (`although`, `even
  though`), conditional (`if`, `unless`). At least one subordinate clause every
  three sentences.
- Oral connectors: `and`, `but`, `because`, `although`, `while`, `when`, `so`,
  `then`, `well`, `and so`.
- Forbidden connectors (written register, AI register): `however`,
  `nevertheless`, `therefore`, `consequently`, `likewise`, `it should be
  noted`, `on the other hand`, `in short`, `firstly`.
- No pure parataxis: no more than two simple sentences in a row without
  subordination or connector. An isolated simple sentence is a deliberate beat,
  not the default.
- No inventory: chained existentials (`there was X. There was Y.`) and chained
  attributives (`it was X. It was Y.`) are grouped with a colon or
  subordinated.
- Length variation: no three consecutive sentences of the same length. Long,
  short, medium.
- Air test: read it aloud. If you run out of breath, or if it sounds like a
  file card, rewrite it.
- **Punctuate for the ear.** The voice model reads punctuation as breathing: every
  comma, full stop or ellipsis is a pause of 0.2–0.45 s (which mark you choose does
  not set its length reliably: comma 440 ms, full stop 280, ellipsis 200), a new
  line is none, and a text with no punctuation runs about 10% faster (measured,
  `tests/e2e/voice-model/`, `docs/narration-engine.md`).
  Put a comma at every phrase boundary —about one mark every three or four
  words— and a full stop only where the thought ends. Connected prose with commas
  gets more silence than the same idea cut into short sentences, so breathing is
  never a reason to write a telegram: "The notary writes, with his face inside
  that light, and the rest of the house in shadow", not "The notary writes. With
  his face inside that light. The house in shadow."
- **Sentence ceiling.** No sentence of more than 22 words. A longer one is cut at
  its connector, or given a colon, and the air test judges the cut. The segmenter
  sends back a narration that breaks the ceiling; it does not cut inside it.
- **Say it once.** A distinction is stated once, plainly, in concrete words;
  after that, refer with a pronoun or a plain noun, or be silent. The same motif
  restated in synonymic variants —«sin separar la vista del oído», «lo visto de
  lo oído»— is a defect, not style.

**Platform-native register (2026-12-15).** The sentence is written for a
listener who can leave at any second: narration for platform/social video
is plain, spoken and forward-pulling. This does not cancel the oral laws
above —oral connectors, the 22-word ceiling, say it once, the kitchen test—
it governs vocabulary and expectation within them; and since 2026-12-16 it
governs the syntax of the sentence as well (Direct register below), which
folds the subordination quota into a paragraph average while every other
oral law stands.

**Direct register (2026-12-16).** The rule above governs vocabulary; this
governs syntax. The operator's ear, on a reference from real YouTube
historical narration —the Guerra Brutal channel— set it: the story is told
straight, in the order it happened, in the words a narrator actually says.
Every trait below is quoted from that reference or from this project's own
before/after of the 2026-12-16 rewrite pass.

- **Short, punchy, subject-verb-complement.** The default sentence is the
  one a person tells a fact in. Staccato is the emphasis: «Los mayas
  obedecen.» «Se odian. Se derrocan. Se vuelven a levantar.» These are the
  deliberate beats the oral register reserves —only here the beat is the
  norm, and the subordination quota («at least one subordinate clause every
  three sentences») is a paragraph average, not a per-couplet rule:
  subordination arrives where a fact needs cause, contrast or condition,
  never as decoration.
- **Chronological, direct telling.** «En 1847 estalla la Guerra de Castas.»
  «El 29 de abril envía un mensaje especial.» Facts arrive in the order
  they happened, date and all, when the date matters.
- **Concrete nouns, not abstractions.** Machetes, fusiles, sombrero, carta,
  pólvora, pueblos. Mechanism 2 above still holds —the abstraction gets a
  body— but the body is a plain one, the kind a listener can pick up.
- **Plain signposting.** «Para entenderlo, hay que mirar Yucatán por
  dentro.» «La razón es simple.» «El momento es extraño.» The listener is
  told where the story stands, in words they already own.
- **Spoken connectors.** «y entonces», «mientras tanto», «para entenderlo»,
  «y ahora», «y resulta que». The oral connectors of the section above, in
  the forms a narrator actually says.
- **At most one metaphor, concrete and instant.** «una cruz de madera que
  les habla.» One per movement; it lands or it goes. And the oral
  register's punctuation law stands: cutting a sentence for impact is a
  rhetorical choice, cutting it for breath is still the telegram defect —
  a line over the breath length keeps its comma at the phrase boundary.
- **Forbidden: the written move.** No chiasmus, no inversion, no aphorism
  or wisdom sentence, no literary recap, no "written" sensory detail.
  They are the tells of prose that was composed, not told.
- **The test.** «¿lo diría Guerra Brutal o suena escrito?» If it sounds
  written, simplify it. The kitchen test and the read-aloud test stand;
  this one asks the same question of a working narrator's ear.
- **Direct is not bland.** The reference is direct AND dramatic: «Y esa
  obediencia se rompe con machetes y fusiles.» Impact stays; only the
  ornament goes.

Before/after, from this project's own agent prose (2026-12-16):

- «Antes de la vampiresa hubo una niña, y antes de la niña, un mundo que
  no le preguntó nada» → «Antes de la vampiresa hubo una niña. Nació en
  una casa noble de Hungría.»
- «Aprendió que hay voces que ordenan y otras que solo obedecen, y que
  casi todos obedecen» → «Aprendió quién mandaba y quién obedecía. Y casi
  todos obedecían.»
- «con la hoja abierta y la tinta espesa que hay que calentar» → «iban de
  aldea en aldea a tomar declaraciones. Palabra por palabra.»

- **Common-frequency vocabulary.** Write with the words a listener already
  owns. No archaic or rare words: any word the listener would have to look
  up is replaced with the plain word —the canonical bad example is
  «badajo» for the piece inside a bell that strikes it; say "la pieza que
  la hace sonar". An unavoidable historical term is glossed **in-line, in
  plain words, at first use** ("la fosa común, donde enterraban a todos
  juntos"), never left bare and never explained in a footnote's voice.
- **Short spoken sentences.** Prefer the sentence a person says in one
  breath. The ceiling is still 22 words, but the platform norm sits well
  under it; cut at the connector rather than stacking subordination.
- **Hook in the first line.** The first line carries a fact that defies
  expectation —a bell with no striker that still sounds— stated plainly,
  not teased. The hook is never atmosphere alone.
- **Open loops, paid by the story.** At escalation and reveal boundaries,
  leave an unanswered question or a promised payoff ("¿Por qué?", "what
  the letter said"); the loop must be one the facts themselves pay off
  within the piece. Manufactured cliffhangers that next line's facts do
  not answer are forbidden —expectation is a debt the story owes, not a
  trick.
- **Direct address and the senses, in moderation.** The narrator may turn
  to the listener ("escuchen", "imaginen") and put one concrete sensory
  detail per movement —a sound in the head, a cold shirt, three knocks on
  stone— so imagination has something to hold. One turn per scene is
  enough; chained sensory description stays forbidden (see below).
- **Recognizable references, anchored to the ticker's dates.** Analogies
  come from everyday life the listener already knows, and dated facts are
  carried on the banner/ticker already in the segment —1610, cincuenta
  años, segunda noche, al amanecer, invierno— so the reference and the
  record arrive together, in plain wording, on screen and in voice.
- **Chapter scale.** A chapter written to an SEO-chosen
  `target_duration_min` (27+ minutes where the channel declares that floor)
  sustains this register across acts, open loops and recap beats —length
  is bought with story mass, never with rarer words or longer sentences.
  The structural rules live in `craft/scenes.md` § *Chapter scale*; the
  vocabulary and sentence laws above do not change with length.
- **Read-aloud test.** Read the line aloud before it ships: if you stumble
  saying it, rewrite it. A stumble is the audience leaving.
- **Formal-clear, never slangy.** Plain ≠ colloquial: no obscenity, no
  perishable generational slang, no meme register. The voice stays
  grave and clear; only the vocabulary gets commoner and the sentences
  shorter.

**Anti-AI prose.** The patterns below are the ones a reader recognises
instantly, each with the repair that replaces it.

- Closing aphorism —"and that is the misfortune", "and that was all", "it said
  no more", "The largest is the most orphaned" —is replaced by leaving the
  scene without a sententious close.
- "not because X, but because Y" → show X and Y in separate scenes.
- List of three or more parallel elements —"without the cell, without the
  cold, without the bench" → one or two elements; the listener completes the
  rest.
- Simile of the kind "as one looks at..." → concrete detail, without the
  comparison.
- "something in the way that..." → name the detail: "the phone was on its edge
  and Marco never left it like that."
- Symmetric parallelisms, personification of abstractions, double decorative
  adjectives ("a thick and ancient silence") and chained sensory description
  are forbidden without repair.

Dialogue: characters do not say exactly what they feel —they interrupt, fall
silent, repeat, change subject. Exposition in a character's mouth, symmetric
question-answer, and a character who explains his own emotion ("I am
devastated") are forbidden.

Kitchen test: would this line be said by someone telling the story in a
kitchen? If yes, it stays. If it sounds like a record or generated text,
rewrite it.

## Anti-patterns, each with the repair

| Anti-pattern | Why it fails | Repair |
| --- | --- | --- |
| `inteligente, obstinada, viva de genio` | adjective column; the sentence files instead of moving | one action that shows the trait |
| `no pasaba desapercibido` | describes an absence where a presence was available | write the presence |
| `y después` as the only link | a list, and lists leak viewers | `pero`, `así que`, `hasta que` |
| `reino partido en tres. Al norte…, al sur…, y en medio…` | one sentence doing three jobs | one sentence per movement |
| `la violencia era la disciplina normal` | abstraction with no carrier | the hand, the strap, the room |
| every sentence the same length | the listener stops hearing the voice | long, long, SHORT |

## The self-check before a scene is delivered

Read it aloud. Then answer four questions:

- Does any sentence carry the emphasis only through length?
- Which sentence would survive if the paragraph were cut to one? (That one is
  the paragraph.)
- Where is the warmth — the clause a person, or the listener, is the subject?
- Would removing any clause change what the listener sees?

One exemplar per moment of load is the long-term asset. The exemplar above is
the first; the operator's ear is the judge that admits the next.
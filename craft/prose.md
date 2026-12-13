# The prose register

`craft/scenes.md` says what a scene owes. This file says **how the sentence
sounds**. It is the generation layer: mechanisms extracted from a measured
exemplar, not a list of forbidden words. A fence never writes; this is the part
that writes.

The register is declared by the channel, and this file only makes it operable:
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
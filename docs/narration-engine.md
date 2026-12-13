# The narration engine — the honest record

This is the record of an experiment: how to make a model write in the register
a channel declares. It is written to show the work, not the result: the
passages that were measured, the scores they got, and what the measurements
showed. The runs that failed are in this file. Nothing here was cleaned up
afterwards.

## The problem

A channel needs one thing no catalog can hold: a voice that sounds like the
channel, chapter after chapter. The channel declares a register
(*"cálido, contenido, con peso. La historia se cuenta, no se enumera"*) and
that declaration is not executable. The question was how to make it executable
without turning narration into a checklist.

## First measurement: the voice (closed)

The narrator's throat is not the prose. The pipeline measured and ratified:

```
Ming 3.0 (freeform, temperature 1.0, seed 1895) → Chatterbox VC → super-m5 timbre
```

- Ming acting a whole paragraph, segmented: f0 drifts 92.8 → 107.2 Hz. The
  voice conversion repairs it to 84–89 Hz.
- VC preserves duration to 20 ms over 107 s: same actor, different throat.
- Ming's own controls measured and mostly dead: `speed` inert (21.30 vs 21.40
  s), `pitch` 3.2 Hz, `emotion` raises the register, `volume` the only real
  knob. The performance comes from the instruct and the authored silences,
  and those are written, not requested.
- Punctuation does not control pause *length* (comma 440 ms, period 280 ms,
  ellipsis 200 ms: no ordering to rely on). That was read as "punctuation buys no
  pause", and it is wrong: each of those marks is a pause of 0.2–0.45 s, and a text
  with none runs about 10% faster (re-measured 2026-12-07, `tests/e2e/voice-model/`).
  The long silences are authored in the script; the breathing comes from the marks.

The ratified take: `test/voz/chatterbox/vc-t10-a-m5.wav`, 84.1 Hz, 24.0 s.

## The prose experiment

### Phase 1 — the reactive prompt (retired)

The first instrument was built by reaction: each failure produced a ban. After
five rounds it held thirteen prohibitions —no lists, no metaphors, no verdicts,
no colon-announced lists, sentence bands, matched pairs, and so on.

What it produced was correct, compliant, and dead. The measurements:

| Round | What the run showed | Score |
|---|---|---|
| 1 | Fails on the sentence level: adjective columns, a colon announcing a list, negations where a presence was available | 60% |
| 2 | Long sentences with no shape: the register is not "longer" | 75% |
| 3 | Carriers and rhythm land; the human clause is thin | 80% |
| 4 | The turn now closes on things, the pair holds, warmth arrives | 85% |
| 5 | Every paragraph identical: two long sentences, a human sentence, a short close —the register became a **template with a grave voice** | 85% |

The operator's verdict after round 5 —*"ha perdido mucho la prosa"*— is the
correct diagnosis of that phase: the instrument knew everything it could not do
and nothing about what it must give. The file `craft/prose-prompt.md` was
rewritten from zero.

### Phase 2 — the reset: positive-first

The new prompt is built from what a prose engine does well, measured on a
stronger model (Gemma 4 StyleTune, `gemma4-styletune-v2`, served locally by
llama.cpp). Four operations, one architecture, one completeness contract,
four guards.

**The exemplar the operations were read from** (the model's own output, given
the register and one paragraph of drafted chapter):

> Aquella exención no era un regalo de papel, sino un tributo que se pagaba
> con sangre; y la sangre que fluía era siempre la del campesino. Tras el
> estallido de 1514, cuando la rebelión se extinguió y su líder cayó muerto
> sobre un trono de hierro candente, el siervo quedó encadenado al surco para
> siempre. Su labor gratuita era el cimiento invisible de la casa del señor.
> El noble habitaba una ley distinta, blindado por el privilegio y exento de
> tributos, respondiendo únicamente ante la corona. El siervo, en cambio, no
> tenía refugio. Existía un peldaño donde la justicia se volvía sorda.

**The four operations that make the prose:**

1. every abstraction gets a body (`una mole de papel y tinta`, `la cifra quedó
   huérfana`);
2. the turn has a hinge — two facts joined by *por tanto / así que / sino
   que*, the second resting on the first;
3. every paragraph closes on something felt (`el frío del papel húmedo
   impregnaba las actas`);
4. one figure carries the chapter and returns wearing different clothes.

**The paragraph's architecture:** two melody sentences of 30–40 words (each
carrying two or three facts), one support of 15–20, one short of 4–8. ~110
words per paragraph.

### The runs, without makeup

Same brief (chapter 2's material), same engine, five runs:

| Run | Prompt state | Words | What appeared |
|---|---|---|---|
| A | brief with holes | 283 | Length halved. Invented "en un descuido" (the sighting's circumstances —a hole in the brief, filled by the model) and "la taberna" (an invented place). |
| B | complete brief | 516 | Both inventions gone. The DESCONOCIDO state delivered exactly. But overwriting: two decorative sentences in a row, and the short sentences missing. |
| C | + the melody operation | 311 | The melody landed (30–40 words, three facts, hinges). Length fell to ~310: the model obeyed the one measurable rule and starved the architecture. |
| D | + the paragraph architecture | 307 | Architecture partially taken, the **word corruption returned**: `fueron detenimos` (a corruption of *detenidos*, which also reads as "we detained"). Status shift: the brief's *"no consta una sola queja"* became *"no hubo una sola queja"* —unknown turned into documented. |

The corruption, the invented circumstance, the length collapse and the status
shift are four of the six defects the engine's own catalog documented
**before** any of this work: it corrupts nouns and propagates them, adds names
the source does not carry, deforms figures, needs continuation on long
stretches, switches language, and has a weak length control. Each run surfaced
a different one.

### The example, kept whole

Run D's chapter (the StyleTune decoration of the complete brief), the
corruption left visible because that is the finding:

> En 1610, el palatino György Thurzó abrió la investigación por orden del rey
> de Hungría; los notarios recorrieron los pueblos alrededor de las
> propiedades de Elisabeth Báthory para recoger casi trescientas
> declaraciones. La mayoría de los testimonios no aportaba una visión real,
> sino que repetía el rumor que ya habitaba en el aire. No hubo una sola
> queja formal antes de aquel año. Solo el eco de lo dicho.
>
> Cuatro criados de su casa fueron **detenimos** e interrogados bajo tortura;
> aquella era la forma habitual para arrancar una confesión en aquel siglo.
> De sus confesiones salieron entre 36 y 51 muertes. El dolor se volvió
> cifra. El veredicto se escribió con sangre.
>
> El tribunal juzgó a los criados en Bytča los días 2 y 7 de enero de 1611;
> tres fueron ejecutados y una quedó en prisión. El tribunal cargó sobre el
> caso 80 muertes, pero Elisabeth nunca compareció ante ese tribunal. La
> ausencia pesaba. El silencio era absoluto.
>
> Una testigo declaró que Elisabeth llevaba un registro con 650 víctimas; el
> dato era de segunda boca, lo que un funcionario del tribunal supuestamente
> había visto. El funcionario nunca declaró y el registro nunca fue producido;
> la cifra quedó en el expediente sin el objeto que la sostenía. Un fantasma
> de tinta. Un rastro sin cuerpo.
>
> Ese número salió del expediente y empezó a circular por el polvo del camino.
> La cifra que hoy se repite no salió de las confesiones ni del juicio: salió
> de una testigo que dijo haber visto un libro que nadie más vio. Solo queda
> el rastro.

Good prose, and it cannot be trusted: it says `detenimos`, it asserts an
unknown, and the length is not what was asked.

### What the instrument (the other author) produced

For comparison, the same channel's chapter 1, scene 2, written by the strong
model through the retired prompt —the one the operator read and did not like:

> Las manos que araban esa tierra del señor no veían una moneda.

That is the best sentence the session produced, and it came from the
rule-heavy instrument, not the prose engine. The honest conclusion is that
neither instrument is the writer: the strong model holds structure and
discipline, the prose engine holds the sound, and each fails where it holds
nothing.

## The conclusion the measurements force

The prompt engineering reached its ceiling: **the prompt can raise the quality
of the decoration, but it cannot make the engine verify its own invariables.**
A model cannot see the word it corrupted. The four invariables that survived
every attempt —

- names and figures exact (the diff against the brief's exact block);
- statuses (a DESCONOCIDO never stated as documented);
- nothing outside the brief;
- the complete script's measured duration (the sum of all its chapters) —

are a **verification** problem, not a generation problem. The architecture the
project already uses for montage (`tools/gate.sh`: a composition that fails
the law does not render) has no sibling for prose yet. Building it was
proposed and is not built. See `docs/roadmap.md`, debt `PROSE-LINT`.

**Duration scope (2026-12-12).** A duration figure belongs to the COMPLETE
script —the sum of all its chapters, measured at the channel's reading rate
with the silences included— never to a single chapter. A chapter's length is
an outcome of its material: a short chapter is declared at its measured
length, not padded to a figure. A script-level total, when a complete script
declares one, constrains how much material is commissioned; it never obliges
prose inside a chapter to stretch. The runs above were judged against an
unscoped "length in range" and per-chapter targets; that reading is
superseded (see `docs/changelog.md`, 2026-12-12), and the runs themselves
stand as record.

**Repetition guard (2026-12-12, T10).** `tools/narration_lint.py` gained a
fourth check, counted in its summary as `repetition`, for the law
`craft/prose.md` now states as **Say it once**: a distinction is stated once,
plainly, then referred to or dropped; restating one motif in synonymic
variants is a defect, not style. The guard is lexical, not semantic:
accent-folded, crudely stemmed content words (vista/visto and oído/oídas
collapse; stopwords as closed classes, numeral words and digits, and proper
names attested capitalized mid-sentence are excluded; identical-stem
distributives like «aldea por aldea» are excluded) refuse when a stem pair
shares at least max(4, sentences/12) sentences or an ordered content phrase
repeats at least max(3, sentences/14) times, once per motif. The density
scaling is the honest limit: tuned on cap2/T7/T9, it refuses the pre-rewrite
T9 chapter twice (the vista/oído stems sharing 5 of 42 sentences; «misma
mano» ×3) and passes the rewritten chapter clean, flags the untouched T7
specimen once («misma mano» ×3), and stays silent on the 166-sentence cap2
segmentation — where cap2's own «misma mano» ×3 falls below the scaled
threshold, a known false negative in long texts by design; a lexical counter
cannot tell elegant variation from two topic words that legitimately share
sentences, and it does not pretend to.

## Registry of the files this record refers to

| File | What it is |
|---|---|
| `craft/prose.md` | the register: the exemplar and the mechanisms |
| `craft/prose-prompt.md` | the engine prompt, positive-first (replaced the retired reactive version) |
| `craft/platform.md` | the YouTube line, with the quoted tiers |
| `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md` | the complete brief —the material with statuses, and the list of what does not exist |
| `channels/pasado-oscuro/assets/guion/guion-cap1.yaml` | chapter 1, 18 lines, 798 words, hooks + instrument scene + escalation |
| `docs/changelog.md` | the dated log of everything above |
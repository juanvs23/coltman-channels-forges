# Brief — prueba-capitulo: Báthory chapter, Acts 1–3 + Epilogue (stage S1)

**Feature:** `bathory-chapter-video` · **Stage:** S1 (scripts only — no audio,
images, or render) · **Date:** 2026-12-16
**Channel:** `pasado-oscuro` · **Narrator:** `storyteller_grave` → slug
`storyteller-grave` · **Articulation:** 152 wpm (the segmenter formula's rate).
**Emotion policy:** `max_step` 0.25, caps angry ≤ 0.4 / sad ≤ 0.3, axis-family
switches bridged through neutral/low (profile `narrator.emotion_policy`).
**Branch:** `feat/bathory-chapter-video` (local commits only, no push).

All narration is fresh prose written for this pass in neutral professional
Spanish (the channel's declared language). No line was copy-edited from the
deleted full-chapter script or from `prueba-actos`. Artifacts (this brief, the
`source_index` locators) are in English per the project's language policy; the
episode lines are Spanish.

## What this stage produced

Four act scripts completing the five-act chapter. The prologue
(`tests/e2e/prueba-prologo/`) is reused as-is (approved); it is **not**
rewritten here.

| Act | Segmented file | Lines file | Lines | Words | Estimate |
|---|---|---|---|---|---|
| Prologue (existing, reused) | `../prueba-prologo/segmented.yaml` | `../prueba-prologo/lines.yaml` | 23 | 417 | 3.05 min |
| Act 1 — context | `segmented-acto1.yaml` | `lines-acto1.yaml` | 51 | 832 | 6.18 min |
| Act 2 — runway | `segmented-acto2.yaml` | `lines-acto2.yaml` | 51 | 822 | 6.12 min |
| Act 3 — conflict / payoff | `segmented-acto3.yaml` | `lines-acto3.yaml` | 50 | 779 | 5.83 min |
| Epilogue — consequences | `segmented-epilogo.yaml` | `lines-epilogo.yaml` | 51 | 862 | 6.41 min |
| **Chapter total** | | | **226** | **3,712** | **27.60 min** |

Each `lines-<act>.yaml` is a plain line index of its segmented file (same
texts, same order) for review; the segmented file is the source of truth.
`stage_checks.py` is a read-only analyst (size math, ramp check, repetition
margin, digit/English sweep) — a helper, **not** a unittest; the scripts are
evidence, not fixtures (suite stays at 223).

## Locator recovery

Every record fact is cited by claim id. Locators were recovered **read-only**
from git history:

```
git log --all --oneline -- tests/e2e/full-chapter-bathory/segmented.yaml
git show 09ca857:tests/e2e/full-chapter-bathory/segmented.yaml   # source_index
```

That `source_index` holds **32 claims**. The prologue's `source_index` (13
claims, a subset) was also used. **The union of claims cited across the four
acts is all 32 recovered locators** — full coverage of the recovered record;
nothing invented, nothing dropped. Per-act `source_index` blocks contain
exactly the claims each act cites (verified: no missing citations, no unused
entries). Legend / atmosphere lines (the myth sold straight, scene material)
carry `claims: []`; every located record fact carries its claim id.

Sensitivity law preserved (profile `seo.brand_limits` + representation
instruments): documented violence is narrated **aftermath-not-act** — no
method, no instrument, no wound detail. The raid's living girl "found alive and
could speak" (`c-viva`); the injured girl in Beckov/Újhely "being treated for
her hands, afterwards" (`c-testigo-herida`); the executions are stated as
consequence, plainly, without gore.

## Story arc (the operator's universal act treatment)

- **Prologue (existing):** the myth sold strong — the vampiresa, the castle,
  the night corridor — capture in the first seconds, no per-line hedges, ends
  on an unresolved button over her sealed letters. Pays no core mystery.
- **Act 1 — context:** who Elizabeth was as a girl, her family and standing,
  how servants were treated inside those walls, the era's cruelty to serfs, her
  position on the Ottoman frontier. Empathy = comprehension, never
  justification. Irony aimed at the powerful (the law, the manorial court),
  never at victims.
- **Act 2 — runway:** the husband's death (1604) and her sole rule, how she
  treated her servants, the post-war situation of Hungary, the palatine Thurzó's
  position. Each act opens a loop a later act pays.
- **Act 3 — conflict / payoff:** the 1610 raid, the ~300 declarations with no
  prior complaint, the confessions 36–51 as torture-contents, Bytča 1611 (80
  charged, 3 executed, 1 imprisoned, she absent/untried), and the PAYOFF: the
  palatine's move, the conspiracy hypothesis (attributed + disputed both ways),
  the false data named false (the 650 register never produced; the bath absent
  from the 1610–11 papers, first printed 1729). Just punishment stated plainly.
- **Epilogue — consequences:** her untried imprisonment and death (1614), the
  successor to her lands (a located absence — the record does not name it), how
  an act of expropriation became the hunt for a cruel vampira. Ends on the
  genuinely-open question (vampira or not — the viewer decides); settled facts
  stated firmly, no fake ambiguity.

## Act map and loop ledger

| Act | Opens | Pays | Escalates |
|---|---|---|---|
| Prologue (existing) | the core question (how many entered / left alive) + the letters tease | — (premise loop) | — |
| Act 1 | the machine: what absolute power inside walls does to a person; the era's cruelty | (teases) the prologue's "no complaint could travel" by showing the machinery (the manorial court) | the prologue's frontier/serf setup, at depth |
| Act 2 | the guardian who becomes the accuser (Thurzó: encargo → the order); "what happened to the girls who did not return?"; the threshold of the order | — | Act 1's machine (sole rule intensifies it) |
| Act 3 | the motive / conspiracy (left disputed) → epilogue; the open residue | Act 2's guardian loop (the raid, the palatine's move); "the girls who did not return" (declarations, confessions, Bytča); the prologue's myth-sell (the 650 and the bath named false) | Act 2's pressure (the case breaks) |
| Epilogue | the open question (vampira or not) — the viewer decides (terminal, declared) | the death, the lands, the legend's birth, the conversion; the settled facts stated firmly | — |

The 650 loop ("where did the biggest number come from?") and the bath loop ("is
the bath true?") are opened **and paid within Act 3** (Susannah → Szilvásy →
the register never produced; the bath absent from 1610–11, first printed 1729).
The prologue's core question (how many) is never answerable from the record and
is **declared open** in the epilogue (the premise residue), per craft/scenes.md
§ *The premise, not the question*. The letters tease is partly paid (Act 1/2
show her surviving letters — a literate commander, `c-cartas`) and the deeper
"what was she" stays open.

## Size math (segmenter formula at articulation_wpm 152)

`speech_s = words / 152 × 60`; `estimate = speech_s + Σ pause_after_ms / 1000`.

| Act | Lines | Words | Speech s | Pauses s | Estimate |
|---|---|---|---|---|---|
| Act 1 | 51 | 832 | 328.4 | 42.3 | 6.18 min |
| Act 2 | 51 | 822 | 324.5 | 43.0 | 6.12 min |
| Act 3 | 50 | 779 | 307.5 | 42.5 | 5.83 min |
| Epilogue | 51 | 862 | 340.3 | 44.6 | 6.41 min |
| **4 acts** | **203** | **3,295** | **1,300.7** | **172.4** | **24.55 min** |
| **+ prologue** | 226 | 3,712 | | | **27.60 min** |

Pauses run 700–1200 ms (ordinary 700–900, act-boundary and section-open lines
1000–1200). Zero digits in any narration text — every number is spelled as
Spanish words; dates live in banner/ticker fields only. **The material is not
padded to the figure** (craft/scenes.md § *Chapter scale*): 27.60 min is what
the recovered record honestly carries at this register. S2 merges the five acts
and floor-checks the chapter; if a delivered render measures short, S2/S7
adjust spacing/CTA rather than the prose being stretched here.

## Per-act structure map (scene functions + emotion arc)

Scene functions are the seven of craft/scenes.md. Emotion is the per-line arc
the segmenter validates; `null` = neutral (counts as 0). Caps: angry ≤ 0.4,
sad ≤ 0.3; every family switch passes through a neutral/low bridge.

**Act 1 — context** (scenes: context 32, escalation 19). Neutral open (the
recap, the girl, the family) → angry ramp on the serf system and the manorial
court (0.14 → 0.34, "la costumbre de todo un tiempo") → a low sad victim stroke
(0.08 → 0.12 → 0.08, the serfs as people) → neutral frontier/her-position →
angry ramp on the house-as-machine (0.16 → **0.38 peak**, "una ley que no miraba
hacia afuera") → descend → the act-boundary question (0.12). Angry max 0.38,
sad max 0.12, max adjacent Δ 0.24.

**Act 2 — runway** (scenes: context 35, escalation 16). Neutral open (recap,
the death) → sad at the husband's death and the sole rule (0.08 → 0.12) →
neutral (Thurzó's encargo, the post-war calm) → angry ramp on the machine under
sole rule (0.16 → **0.38 peak** at the wounded-girl testimony, the cost made
visible) → descend → a low sad victim stroke (0.10 → 0.14 → 0.10, the girls as
people, not a number) → neutral (her letters) → angry on the threshold / the
guardian loop (0.12 → 0.22) → the act-boundary question (0.16). Angry max 0.38,
sad max 0.14, max adjacent Δ 0.16.

**Act 3 — conflict / payoff** (scenes: context 8, escalation 16, reveal 6,
turn 20). Neutral recap → angry ramp on the investigation/declarations (0.12 →
0.28) → angry on the raid (**0.38 peak**, the house entered and documented) →
descend → angry on the four/torture/confessions (0.14 → 0.26, "una confesión
arrancada bajo tortura no es una muerte probada") → neutral bridge → **sad
reveal on Bytča** (0.12 → **0.28 peak** at the executions, stated plainly →
0.14, the victims' names absent from the acta) → neutral bridge → angry on the
disputed conspiracy (0.14 → 0.18, asserted on neither side) → neutral
transition → angry on the 650 payoff (0.12 → **0.36 peak**, "el registro nunca
fue puesto sobre la mesa") → the bath payoff, ending firm on "El baño nació en
la imprenta, no en el castillo; eso es un hecho, no una opinión" (0.22). Angry
max 0.38, sad max 0.28, max adjacent Δ 0.18. The payoff order follows the task:
palatine's move (raid) → conspiracy (disputed) → false data named false (last).

**Epilogue — consequences** (scenes: context 23, escalation 13, closure 15).
Neutral recap → **sad on the untried imprisonment and death** (0.10 → **0.26
peak**, "Murió encerrada y sin juicio") → neutral on the lands (the successor a
located absence) → angry on the legend's birth and the conversion (0.12 → 0.30
peak → 0.16, the number that traveled, the procedure that became a vampire
hunt) → a sad victim stroke (0.10 → 0.20 → 0.14, the names that deserved to be
read) → neutral on the settled facts (firm, no fake ambiguity) → low sad on the
open residue (0.08) → neutral on the open question (the invitation). Angry max
0.30, sad max 0.26, max adjacent Δ 0.20.

## Tone examples (quoted from the fresh prose)

- **Irony against the powerful (Act 1):** «Un siervo no tenía dónde pedir
  justicia, porque la justicia tenía la dirección del señor.» · «El mismo señor
  que los juzgaba debía también defenderlos; esa era la soga con dos vueltas.»
- **Irony against the powerful / the myth (Act 2):** «Ese encargo le daba sobre
  la casa un ojo que no parpadeaba, y derecho a entrar.»
- **Irony against the powerful (Act 3):** «Y falta lo principal: ella, la gran
  acusada, no compareció jamás ante ese tribunal.»
- **Just punishment, plain (Act 3):** «Tres fueron ejecutados, y a Katarina
  Benická la encerraron de por vida.» (stated as consequence, no gore)
- **Victim stroke — pity/respect in one clean line, never irony:**
  - Act 1: «A esos de abajo la leyenda nunca les dio nombre, y merecen al menos
    uno de los que quedan.»
  - Act 2: «Merecen algo que el expediente les negó: que alguien las nombrara
    como personas, y no como número.»
  - Act 3: «Y las muchachas, cuyos nombres casi nadie anotó, ni siquiera caben
    en el acta.»
  - Epilogue: «Sus nombres merecían ser leídos, y no lo fueron; ese peso se
    queda con la historia.»
- **False data named plainly (Act 3 payoff):** «Dicho sin rodeos: el registro de
  las seiscientas cincuenta no está en el expediente.» · «Es un dato falso
  viajando como verdad, sin objeto, sin acta, sin testigo presente.» · «El baño
  nació en la imprenta, no en el castillo; eso es un hecho, no una opinión.»
- **Epic close / act-boundary hooks:**
  - Act 1: «¿Qué se vuelve una persona que lo puede todo, y no tiene por encima
    a nadie que la frene?»
  - Act 2: «¿Qué pasaría el día en que ese guardián decidiera entrar en la
    casa, y mirar dentro?»
  - Act 3: closes on the firm payoff line above (the epic close is the false
    data named false; the disputed motive is left open, per the record).
  - Epilogue (open question, invitational not contemptuous): «¿Vampira de las
    historias, o mujer de su mundo y de sus papeles? O algo entre las dos.» →
    «Los papeles ya hablaron; ahora sigue el resto, y ese resto lo pones tú.»

## Emotion ramp (script-validated)

`stage_checks.py` re-implements the segmenter's ramp validation (agents/
segmenter SKILL.md § ramp validation): adjacent |Δ| ≤ 0.25 (null = 0), caps
angry ≤ 0.4 / sad ≤ 0.3, and every axis-family switch (non-null → different
non-null) bridged with min side ≤ 0.15. Result per act — **Act 1:** max Δ 0.24,
violations []; **Act 2:** max Δ 0.16, violations []; **Act 3:** max Δ 0.18,
violations []; **Epilogue:** max Δ 0.20, violations []. Every angry↔sad switch
passes through a null or ≤0.15 bridge; peaks stay under the caps; no step
switches between distant values on adjacent lines.

## Verification at write time (observed)

- `python3 tools/guion.py segmented-acto1.yaml pasado-oscuro` → **exit 0** (and
  identically for acto2, acto3, epilogo; voice `storyteller-grave` on every
  line; emotion/music/visual forwarded; no digits to normalise).
- `python3 tools/narration_lint.py segmented-actoN.yaml` → **0 violations**
  each (ceiling 0, breath 0, hook 0, repetition 0). Run **without** `--channel`:
  the per-act files are acts, not chapters, so the 27-min `chapter_floor_min`
  check (which `--channel` applies) is an S2 merged-chapter gate, not an S1
  per-act one — the same interface the approved prologue used. The chapter
  estimate (27.60 min) clears the floor on the segmenter formula.
- Ramp scripted check (`stage_checks.py`) → max adjacent Δ and `violations []`
  per act (above).
- Digits/English sweep → 0 digits in any narration text; 0 stray non-Spanish
  tokens; 0 empty banner dates (guion refuses those).
- Claims integrity → every cited claim is in that act's `source_index`; no
  unused entries; the union across the four acts = all 32 recovered locators.
- `python3 -m unittest discover -s tests` → **Ran 223 tests, OK** (unchanged;
  the scripts are evidence, not fixtures).

## Declared gaps (the `gap:` fields)

- `gap-queja` (Act 1, Act 3) — no complaint filed with any authority before
  1610 is recorded (DESCONOCIDO; cap2 lock, Bledsaw/Kardoss).
- `gap-nombres` (Act 1, Act 2, Epilogue) — the victims' names mostly unrecorded
  (ATRIBUIDO testimony; Craft).
- `gap-juicio-ella` (Act 3, Epilogue) — why she was never tried: no single
  record closes it (DESCONOCIDO motives).
- `gap-conspiracion` (Act 3, Epilogue) — the money/land motive DISPUTADO; the
  script asserts neither side.
- `gap-registro` (Act 3, Epilogue) — the 650 register never produced, Szilvásy
  never confirmed (DESCONOCIDO).
- `gap-herencia` (Epilogue) — **the successor to her lands is not named in the
  recovered record**; stated as a located absence («El expediente no dice quién
  heredó las tierras»), not invented.
- `gap-veredicto` (Epilogue) — the open question (vampira or not), **left open
  to the viewer by design**.

## Risks declared

- **Estimate vs delivered:** 27.60 min is the segmenter-formula estimate at 152
  wpm. The prologue precedent delivered ~3% under its estimate; if the full
  chapter renders short of 27, S2/S7 adjust spacing/CTA — the prose is not
  padded here (forbidden by craft/scenes.md § *Chapter scale*).
- **Act 3 is the shortest act (5.83 min)** because its material is the densest
  (the case + the payoff); it is inside the 5–7 min band and is not thinned.
- **The successor to the lands** is a declared absence, not a fact — the record
  recovered does not name who ended with her lands; the epilogue says so rather
  than invent an heir.
- **Empathy balance:** Act 1/2 build her world (comprehension, never
  justification) and give the victims one clean respect stroke each; the
  monster label arrives only at the epilogue's open question, damaged by the
  record. The risk is a listener hearing comprehension of *her* as softening the
  record; the script guards it by keeping every exculpatory reading inside
  attributed/disputed marks.
- **DESCONOCIDO residue is the point, not a defect:** the names, the total toll,
  her motives, the register, and the successor stay open on purpose; any future
  pass that "completes" them would break the record contract.

skill_resolution: none (honest — no catalog craft was loaded through the door
for this stage; the task supplied the contract, the prologue template, and the
recovered locators directly).
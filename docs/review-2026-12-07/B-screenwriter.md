# Review B - screenwriter craft and its dependencies (read-only)

Line numbers: agent = output of `tools/load.py oficio screenwriter` (A:n); craft files = their own lines (prose.md, scenes.md = S, dramatisation.md = D, rubric.md = R, prose-prompt.md = PP); brief = channels/pasado-oscuro/assets/guion/cap2-brief-completo.md (B:n). E2E evidence = tests/e2e/brief-corregido-cap2/evidence/writer-cap2.json (W).
Facts measured on W: scene s1 (hook) has `"claims": []` (0 claims), 481 words (about 17% of the chapter); s2..s6 carry 3,2,3,2,6 claims. Hook planned intrigue: "¿qué espera el hombre del sombrero, de pie...?" connected to "la ley de la declaración" (an invention, not a brief fact). `measurements: []`.

## (1) Rules that push toward atmosphere or make a fact impossible to say in the hook

**1.1 BLOCKER - D:20-21 "dramatisation wins the scene and loses the fact."**
Quote: "In `dramatic-history`, dramatisation wins the scene and loses the fact." Hierarchy stated in A:193: "brief > regime > these crafts > this file", and dramatic-history is the regime of this chapter. It is an explicit tie-break in favour of scene over fact, with no carve-out for the hook's "number" (S:84, S:119).
Contradicts: S:84 hook "Must contain ... an image, a number, a contradiction".
Fix: replace with "loses the invented fact, never the documented one; a DOCUMENTADO fact the brief assigns to a scene is staged, not dropped".

**1.2 BLOCKER - D:43 "A figure enters only through a hand that writes it or a mouth that says it. A figure with no body holding it stays out."** (also D:38 "Never literalise a figure")
This is the rule that makes "casi trescientas declaraciones" / "1610" unsayable as narrator fact in the hook: they need a hand or mouth, so the writer invents a notary and a queue (W s1: "El notario escribe...", "La fila se mueve despacio") and the number never appears; only "1610" slips in as a date inside atmosphere ("en 1610, alguien apoyó en la mesa un pliego").
Contradicts: S:119 "It **may** state: an image, a number, an attribution, an absence."
Fix: allow a number voiced by the narrator when the brief marks it DOCUMENTADO; the "body" rule applies to invented figures only.

**1.3 MAJOR - S:36-38 rule 5 "No thesis in a scene that opens a question. Naming what the episode will prove, or how it will prove it, spends the debt".**
Ambiguous enough that "no one complained before 1610" and "most declarations were hearsay" (the brief's own central facts) can be classed as "what the episode will prove". The brief repeats it: B:23 "No hay tesis". No rule says what is a fact versus a thesis; the test in S:123 ("does the hook already contain the closure's conclusion") would flag the hearsay/no-complaint pair, because B:125-128 says the closure IS "no salió de las confesiones... salió de una testigo...". The writer's safe move is to say none of it.
Contradicts: S:15-17 rule 7 "two numbers that cannot both be right — that is an enigma" (an enigma IS a fact pair).
Fix: define thesis as "a sentence about what the episode proves" and say explicitly that a documented fact, a number and an attribution are never a thesis.

**1.4 MAJOR - S:38 rule 6 and S:48 rule 8 versus the brief's DESCONOCIDO.**
Quotes: rule 6 "never a tally of what did not happen"; rule 8 "Absence is dramatised, never declared. `No hubo juicio` is a verdict on what did not happen."
The hook's best contradiction is an absence ("no consta una sola queja ... antes de 1610", B:33-34). The writer may not declare it in the hook and cannot dramatise it either without affirming, because B:41 "Prohibido afirmar: ... que hubo una queja previa" and B:112-114 "No está". Result: the fact is placed in s2 as an author line ("No consta ninguna", W s2).
Fix: add the exception "an absence the brief marks DESCONOCIDO may be stated once, in attribution form ('el expediente no registra...')".

**1.5 MAJOR - S:64-69 hook filter 1, "Which time does the line live in?"**
Quote: "Author time (... `No hubo juicio` as a retrospective summary) pays the future and is cut." Every documentary fact in B P1 ("en 1610 el palatino abrió la investigación...; los notarios tomaron casi trescientas declaraciones") is a retrospective, author-time statement. Nothing teaches how to put a documented fact into scene time. The writer's only legal mode in the hook is scene time = invented stage business.
Same effect: A:105-106 "he does not anticipate a future fact, does not reveal what the listener does not know" (the total count of ~300 is known only from the end of the process).
Fix: add a worked example of a fact in scene time ("Hoy es 1610 y el palatino acaba de recibir la orden del rey") and state that DOCUMENTADO facts located in the hook's moment are scene time.

**1.6 MAJOR - prose.md:30-31 mechanism 1 "Every fact lands on a single concrete object and then moves ... never the fact alone, bare."**
The fact needs a carrier first; the hook writer builds carriers (table, candle, hat) and runs out of runway before the fact. Exemplar (prose.md:19-26) itself carries a located fact in its first lines ("estallido de 1514", "su líder cayó muerto"); nothing in the hook rules says the hook should imitate that ratio.
Also prose.md:141 self-check "Would removing any clause change what the listener **sees**?" measures image, not information. The 37%-versus-8% (2/24) gap is exactly what this check rewards.
Fix: change to "...what the listener sees or learns" and add "the hook keeps its fact in the first two sentences".

**1.7 MAJOR - A:150-153 intrigue examples are all atmospheric.**
Quote: "an out-of-place detail, a line that does not fit, an absence, an object that should not be there, an unexplained gesture." No number, no attribution, no contradiction between documented facts. The agent then says "Intrigue is sought in the brief —strange details, consequences that do not fit, silences". W planning does exactly this: s1 question = the standing hat man (a brief "material permitido" item, B:38-40), not P1's facts. Guard A:317-318 only asks "one open question per scene".
Contradicts: S:84 hook "an image, a number, a contradiction"; S:15-17 rule 7.
Fix: in A "Intrigue", add "in the hook, the open question is a documented fact pair or number; atmosphere may carry it, never replace it".

**1.8 MAJOR - B:19 and A:21 frame the input as atmosphere.**
B:19-21 "El material permitido es atmósfera, no afirmación... El narrador lo convierte en escena; no lo convierte en hecho." B:12-14 "La escena la construye el narrador, no este brief." A:21 "The theme is the detonator, not the content." PP:311 "Atmosphere ... may be invented, but only from the materials the brief permits." The brief gives five documented facts but only a list of props with an instruction to build a scene, and never says which facts open the chapter. The writer builds the scene out of the props list and uses the facts later (s2, as W shows: s2 claims = P1-desc-queja, P1-doc-apertura, P1-doc-declaraciones, the exact five facts of the hook).
Fix: the brief needs a `GANCHO` field naming the facts the opening must carry (see section 5).

**1.9 MINOR - D:30 "Place, hour, weather, posture and object are atmosphere. Invent them generically, never as a particular historical assertion."**
Plus A:93 / PP:20-27 `scene_sheet` supplies "place, hour, body, object and stake" and PP:25-26 "come from the sheet, never from you". The sheet template (not read) has eight fields; per D:34-36 only `Facts admitted` is fact. A writer rendering a sheet "in each paragraph" gives every paragraph an object and a body but not necessarily a fact. UNVERIFIED: whether `assets/scene-sheet-template.md` requires a Facts field per block (outside the folders I was told to read).

**1.10 MINOR - PP:140-143 "Do not automatically begin with a date" and "Avoid ... generic historical context".**
Together with PP:36-38 "Each paragraph closes one movement" it discourages opening with 1610 + Thurzó (a date and a biography). It is the pole opposite of S:15-17 where "A dated room, a named witness" is the model enigma. Fix: "Do not begin with a date as a label; begin with it as the event".

## (2) Conflicting pairs (writer must break one)

**2.1 MAJOR - A:150-153 + A:317 "Each scene carries at least one element that opens a question" / Guard "one open question per scene" versus S:19-20 "a quiet scene with no question is not a failed scene, and a narration is not a promise machine."** Writer cannot satisfy both; the stricter one (agent) wins, so even the "context" scene s2 must carry intrigue (W planned_intrigues covers s1,s4,s5 only; s2/s3/s6 have none, so the guard was not met).

**2.2 MAJOR - S:119 "It may state: ... an absence" versus S:48 "Absence is dramatised, never declared" and S:38 "never a tally of what did not happen".** Same file, same hook; see 1.4.

**2.3 MAJOR - S:15-17 rule 7 ("two numbers that cannot both be right", "a named witness") versus D:43 (figures only through a hand/mouth) and B:41/B:113 (the notary has no name; "Prohibido afirmar ... que el notario tiene nombre").** The craft's model enigmas need named bodies the brief forbids.

**2.4 MAJOR - prose.md:19-26 and PP:76-83 exemplar versus prose.md:91 ceiling and prose.md:101 / A:94-96 bans.** The exemplar is presented as "the target the mechanisms below reproduce" but its sentences run 26, 29, 12 and 19 words (measured here) so two of four break the 22-word ceiling, it contains the banned "no era X, sino Y" construction ("no era un regalo de papel, sino un tributo"), and it shows the act ("su líder cayó muerto sobre un trono de hierro candente"), banned by D:32 "The act is never staged" and PP:344-347 "no instrument, no wound". A writer imitating the exemplar breaks three rules. Fix: re-measure and replace the exemplar with a 22-word-compliant one, or label it explicitly "pre-ceiling".

**2.5 MINOR - A:160-163 versus PP:313-316.** Speculation requires "marked (modalizer, attribution...)" while PP: "**Never hedge inside a sentence**: a `quizá`, a `podría haber sido`, a `tal vez` is not honesty, it is a failure of nerve". One agent mandates the modalizer, the other forbids it. Fix: allow attribution/distance, forbid only the bare adverb hedge.

**2.6 MINOR - A:15-16 "a spoken narration of twenty to twenty-seven minutes" versus A:277-279 / PP:36-39 "no word count ... is a target" / "Nothing here is counted".** A floor of 20 min is a target. README brief-corregido-cap2 L26-27 records `shortfall: "2.7 min short of the declared target"`; the pressure to fill is real and atmosphere is the cheapest filler (hook = 481 words in W). Fix: state that length is a consequence of material and a short chapter is declared, not padded (the run did this, but A does not say it).

**2.7 MINOR - three different bounds on invention.** A:133-137 "Every invented element derives from [brief, world, situation]"; PP:311-312 "only from the materials the brief permits"; D:30-31 "Invent them generically". The writer picks the widest (A). W s2 invents "Thurzó, hombre ancho de espaldas, mandaba sin levantar la voz; la orden salió de su mano con su firma" (not in the brief, a physical anchor allowed by A:74-75 but contradicted by B:112+ "No está" style closure and PP:307 "Never invent ... specific actions"). Fix: one bound, in one file.

**2.8 MINOR - A:73-75 physical anchor for every character (and Guard A:314-315 "each character has one physical anchor") versus PP:307-309 and D:60-61 "Never invent ... private thoughts, undocumented motives or specific actions".** Anchor demands invention about real historical persons (Thurzó "ancho de espaldas").

## (3) Rules that cannot be checked

- **MAJOR - S:46 / R:28 "Every clause pays rent."** No operational test; the only test supplied (prose.md:141) counts what the listener "sees", so it is circular with 1.6. Retention scores `economy` at 0.6 with no definition of rent.
- **MAJOR - A:156-157 "decorative intrigue is noise" / "every intrigue connects to a path, a character, or the major conflict".** The W s1 intrigue "connects_to: la ley de la declaración" is a phrase invented by the writer, and the guard accepted it; nothing says what a valid connection is.
- **MAJOR - A:164-176 ten speculation conditions and eight validation gates.** "does not exceed the authorised detail" (authorised by whom? not stated), "preserves amplitude", "quality over category" are judgment calls; the guard (A:302-304) reduces all of them to one yes/no with no evidence format. W `planned_speculations` content not verified here (UNVERIFIED how the gate was answered).
- **MAJOR - prose.md:61-69 oral syntax lists English connectors only** (`that, which, although, however, therefore`) for a Spanish narration. "At least one subordinate clause every three sentences" and "forbidden connectors" cannot be checked mechanically on `es`; the screenwriter-cap2 README L40-41 says a regex was run "English and Spanish", but the Spanish list is not in the craft. Fix: add the es list.
- **MINOR - prose.md:76-77 "no three consecutive sentences of the same length" and A:313 "no uniform length".** "Same" is undefined (exact words? within 3?).
- **MINOR - S:123 "Can the viewer state the open question in one sentence, and still be unable to answer it?" and R:23 hook floor 0.7.** Checkable only by a model reader; the rubric R:23 asks "does the first scene open a question that is still open", which an atmosphere question (the hat man) satisfies. No check counts facts in the hook.
- **MINOR - A:320 "Listener's test: if the listener ends believing he knows what happened, the script failed."** Conflicts in effect with S:55 / S:249 "The narration still reaches its conclusion" and the brief's CIERRE (B:125-128) which states the conclusion; no way to decide.
- **MINOR - A:313-318 Guard "traceability" checks only that narrated facts are in the brief.** Nothing checks the converse (that the brief's documented facts are narrated, or where). A hook with `claims: []` passes. See section 5.

## (4) Stale or wrong statements about the voice stage

Measured (per assignment): about 194 wpm; each comma/full stop/ellipsis 0.2-0.45 s; a newline adds none; speed control barely works; a time-stretch tempo exists.

- **MAJOR - the duration is declared at 150 wpm and the chapter length is judged on it.** Evidence: tests/e2e/brief-corregido-cap2/README.md:22 "Target 22 min at 150 wpm" and L26-27 "2.7 min short"; W planning `estimated_duration: "19.1 min — 2868 palabras habladas a 150 wpm"`. At 194 wpm (my arithmetic on W scenes: ~3,176 words in all scenes) it is about 16.4 min, so the real shortfall against 22 min is nearer 5-6 min, and against A:15-16 "twenty to twenty-seven minutes" the chapter fails. screenwriter-cap2 README L77-79 even says "18.5 min at the 163 wpm this project measured on its own TTS". Three different rates in the repo; none is 194. The profile's own value was not read (UNVERIFIED what profile.yaml says now). Fix: duration formula = words / measured wpm + punctuation pauses; read wpm from the profile only if the profile holds the measured value.
- **MINOR - A:277-279 "measured from the written prose at the profile's words-per-minute"** ignores the pause budget: prose.md:80-90 asks for a mark every 3-4 words, each 0.2-0.45 s, so wpm for a comma-dense text is lower than for the text 194 was measured on (UNVERIFIED which text 194 was measured on). Duration cannot be one number per text.
- **MINOR - prose.md:80-83 is internally uneven:** "which mark you choose does not set its length reliably (comma 440 ms, full stop 280, ellipsis 200)". It says unreliable and lists a fixed order (comma > full stop > ellipsis) that is the reverse of what a writer expects; the same figures are quoted in the 0.2-0.45 s range. Not stale, but it invites the writer to prefer commas over stops for silence, which is what produced 38-word comma chains (user's finding, already fixed by the ceiling).
- **MINOR - PP:20-23 and PP:279 "no ellipses standing in for silence ... silences between lines belong to the next pass"** versus prose.md:80 which treats the ellipsis as a pause mark. Consistent only if "for silence" means long silences; say so.
- **MINOR - nothing in any of the five crafts mentions pace/speed control or the time-stretch tempo.** The writer cannot use "pace" as a lever; if the stage now offers a tempo, the craft is silent about it. Fix: one line in prose.md ("speed is set downstream; do not write for speed").
- **UNVERIFIED** that "a new line adds none" holds for all voices: prose.md:82 states it; the audio-hook-v2.yaml uses `pause_after_ms: 900` (explicit silence) so the stage does support authorial pauses, which agent A never mentions as a lever for hook pacing.

## (5) What is missing so the hook carries its facts

1. **A hook-specific obligation in the writer.** A has none; it delegates (A:184-185 "the hook's unit — read `craft/scenes.md`"). Add to A (Guard) and S:84: "the hook states at least two of the facts the brief lists for the opening, in the first 60 words; one is a number or an attribution".
2. **A coverage check in Guard.** Guard A:300 "every fact narrated as true is pointed to in the brief" (brief -> narration only). Needed: "every DOCUMENTADO/ATRIBUIDO fact the brief assigns to the opening is narrated there, or declared as a gap". W s1 has `claims: []`: a schema rule "hook.claims non-empty" is mechanical.
3. **A `GANCHO` (or `opening_facts`) field in the brief.** B P1-P5 are paragraphs of facts plus props; B:19-21 "no es hecho" says nothing about which facts open the chapter. The brief asks the narrator to decide, the craft asks the narrator to hide, so nobody decides.
4. **A fact-density metric in the rubric.** R:23 hook scores only "open question"; add `located_fact_ratio` (lines with a located fact / hook lines, compared with the chapter's) and a floor. The assignment's 2/24 versus 37% is measurable but no file defines it.
5. **A retention run on the hook.** W `measurements: []`; neither README (brief-corregido-cap2, screenwriter-cap2) records a retention pass or a rubric score. UNVERIFIED whether one was run elsewhere; none is in the evidence I was pointed to.
6. **A sentence-level example of a fact in scene time** (see 1.5) and an example of a hook that carries a number plus an absence. The only exemplar (prose.md:19) is a mid-chapter paragraph, not a hook.
7. **A rule distinguishing "thesis" from "fact"** (1.3).
8. **The prior run already found it**: tests/e2e/screenwriter-cap2/README.md:81-85 "The hook carries no number and no contradiction ... The episode's real enigma — three hundred declarations and no prior complaint — sits in `s2`, as `context`" was recorded under "Failures found, not repaired" on 2026-12-02 and the 2026-12-04 corrected brief run reproduced it (W s1 claims []). The failure was known and not turned into a rule.

## Why the hook came out empty (ranked by weight)

1. **The chain of permissions makes atmosphere the only legal hook material (D:20-21 + D:43 + B:19).** "dramatisation wins the scene and loses the fact", "A figure with no body holding it stays out", and "El material permitido es atmósfera". The facts were never forbidden outright, but every rule that could admit them in the hook points the other way.
2. **The hook's own rules ban the form the facts come in (S:38, S:48, S:64-69, S:36-38).** Facts of P1 are retrospective summary (author time), an absence ("no consta", a "tally of what did not happen"), or a thesis candidate ("no thesis"). The only form left is scene time with invented bodies.
3. **No obligation to carry facts, and no check that detects their absence (A:317-318, R:23, W s1 claims []).** The guard checks "one open question per scene" and traceability one way; the hat man satisfies intrigue; the rubric hook dimension is about question openness, not content.
4. **Intrigue defined only as atmospheric oddity (A:150-153)** and the brief supplying props as the intrigue seed (B:38-40): the writer plans "¿qué espera el hombre del sombrero?" and fills the hook around it.
5. **Prose craft rewards carriers over facts (prose.md:30-31, prose.md:141, PP:140-143).** "never the fact alone, bare", "what the listener sees", "do not automatically begin with a date".
6. **Length pressure with a wrong rate (A:15-16, README L22/L26-27, 150 wpm vs 194 measured).** The chapter is judged 2.7 min short on a rate that is 29% too slow; the real shortfall is larger and atmosphere is cheap filler. Weight is low for the hook specifically, but it explains why a 481-word hook (17% of the chapter) was acceptable.
7. **Known failure not converted into a rule (screenwriter-cap2 README L81-85).** The same defect was observed on 2026-12-02 and not fixed before the 2026-12-04 run.

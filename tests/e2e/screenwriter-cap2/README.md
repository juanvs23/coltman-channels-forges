# E2E · the screenwriter agent, chapter 2

## What this run proves

Whether the screenwriter agent contract (`agents/screenwriter/SKILL.md`),
carrying a complete 4-state brief, produces narration that passes its own
`## Guard` — and whether it avoids the prose patterns the previous prose
instrument produced. The screenwriter's prose hygiene was subsequently moved to
`craft/prose.md` § *The oral register*, so this record is of the pre-split
contract.

## Date

2026-12-02.

## Inputs

| Input | How it was taken | Identity |
| --- | --- | --- |
| the agent contract | `python3 tools/load.py oficio screenwriter` | `agents/screenwriter/SKILL.md` · 344 lines · sha256 `8e0a2213…` |
| the brief | by path | `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md` · sha256 `d275343a…` |
| the regime | `python3 tools/load.py research dramatic-history` | `catalogs/research/dramatic-history.yaml` |
| the crafts | by path — **`craft/*.md` has no door kind in this project** | `scenes.md`, `prose.md`, `dramatisation.md`, `rubric.md` |

Channel `pasado-oscuro`, language `es`, narration in Spanish.

## Configuration

- Model: `stepfun-ai/step-5-preview` (NVIDIA NIM). The same model that produced
  the previous contract's output, so the contract is the only variable.
- Seed 1614, temperature 0.7.

## Results, measured on the written deliverable

- JSON parses; keys `agent, stage, language, planning, scenes, visual_sheets,
  gaps, measurements`.
- 8 scenes: `hook, context, escalation, reveal, reveal, turn, closure, cta`.
- Narration: **3,021 words**, inside the 2,900–4,100 range. Declared
  `20 min — 3021 palabras de narración a 150 ppm`.
- Forbidden connectors (the contract's oral-syntax list, English and Spanish):
  **zero**.
- Anti-AI patterns (closing aphorism, "not because X but because Y", list of
  three, naming simile, "something in the way that", symmetric parallelism,
  personified abstraction, double decorative adjective): **zero** by regex on
  the narration.
- Visual sheets: style declared, 5 character sheets, 7 scene sheets, 7 prompts
  in the declared pipe format.
- Intrigue: 7 of 8 scenes carry an open question; 2 unanswered at the end.
- Close: *"En el estante donde el registro debería estar no hay más que polvo."*
  — passes the close test (dust on an empty shelf).

## Comparison with the previous contract

Same model, same brief. The previous output (the DeepSeek XML contract)
contained, by direct quotation:

- the closing aphorism *"La más grande es la más huérfana"* — the exact
  construction this contract names as the canonical failure;
- naming similes: *"como se mira un campo desde una loma"*,
  *"como se deja pasar un carro en una calle estrecha"*;
- a personified abstraction: *"La ausencia se porta como una persona anchísima"*;
- a list of five parallel elements: *"sin la celda, sin el frío, sin el banco,
  sin el hacha en el patio, sin la testiga…"*.

The previous artifact was written to `/tmp` and has since been wiped, so those
four items are quoted from the printed copy, not re-measured. **That loss is a
defect of this run's own procedure**: the project's rule 11 requires run
evidence inside the repo, and it was not followed until after the fact.

## Failures found, not repaired

1. **The instruction-to-the-listener appears 4 times** (*fíjense*, *miren*,
   *conviene mirar*). `craft/prose.md` mechanism 5 endorses it as the warmth
   half, so this is not a violation; it is also the nearest thing to the
   expository essay the contract forbids. Unresolved: the two laws pull in
   opposite directions at this exact point.
2. **Duration is at the floor and depends on the assumed rate.** 3,021 words is
   18.5 min at the 163 wpm this project measured on its own TTS, and 20.0 min at
   the 150 wpm the contract declares. The profile was not among the inputs, so
   the rate was assumed, not read.
3. **The hook carries no number and no contradiction.** `craft/scenes.md`
   requires the hook to be "one concrete unresolved particular: an image, a
   number, a contradiction". This one is an image only. The episode's real
   enigma — three hundred declarations and no prior complaint — sits in `s2`,
   as `context`.
4. **Two consecutive `reveal` functions** (`s4`, `s5`) with no `escalation`
   between them.
5. **Elisabeth has no character sheet.** Correctly declared as a gap: the brief
   gives no physical trait and she never appears.
6. **The axe was excluded** although the brief's palette offers it, because the
   brief forbids execution detail. This is the right resolution of the defect
   the scene-sheet pass failed twice on M2; recorded here as evidence that the
   law now holds.

## Evidence

Gitignored, per rule 11. Regenerate by re-running the same inputs.

- `evidence/prueba-screenwriter-cap2.json` — the deliverable.
- `evidence/narracion-prueba-screenwriter.md` — the narration, extracted.
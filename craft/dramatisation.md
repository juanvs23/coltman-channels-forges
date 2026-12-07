---
name: dramatisation
description: "Trigger: dramatise a brief, scene sheet, narration has no scenes, make a chapter dramatic. Turn a complete factual brief into a scene sheet before prose is written."
license: Apache-2.0
metadata:
  author: "juanvs23"
  version: "1.0"
---

# Dramatisation

## Activation Contract

Activate when a complete brief exists and narration is about to be written.
Produce the scene sheet, never the narration. Do not use this craft to segment
prose (`craft/scenes.md`) or choose a register (`craft/prose.md`).

`dramatic-history`, `fiction-original` and `lore-canon` may dramatise.
`technical-documentation` and `curious-facts` may not. No regime declares
`undeclared` today; if one ever does, do not guess a permission on its behalf —
the regime debt owns that decision (`docs/roadmap.md`, `REGIME-REGISTRY`). In
`dramatic-history`, dramatisation governs the atmosphere of a scene and never the
fact: a fact the brief holds is stated, not replaced by atmosphere. In
`lore-canon` it never wins the canon.

## Hard Rules

- One block per movement in the brief; add no movement and merge none.
- Every fact comes from the brief. Take no name, date, place, quote or figure
  from memory. Declare gaps; never fill them.
- Place, hour, weather, posture and object are atmosphere. Invent them
  generically, never as a particular historical assertion.
- **The act is never staged.** No instrument, no wound, no method the brief
  does not name. If the brief does not say how, the block has no how: terror
  comes from the room, the waiting, the silence after.
- **No datable prop.** A gavel, an office, a uniform or a tool that belongs to
  another century is a false fact. Choose what the period cannot date: a table,
  a door, a candle, a pliego.
- **Never literalise a figure.** If the brief says a number travelled, it
  travelled through mouths, not along a dusty road. A metaphor is not a scene.
- `Stake` names one person and the thing they can lose. If nobody can lose
  anything, mark the movement as summary; do not dress it as a scene.
- A figure enters only through a hand that writes it or a mouth that says it.
  A figure with no body holding it stays out. The bodies can be the ones it
  counts: "casi trescientas personas declararon" is a figure held by mouths, and
  the hook may say it that way.
- If the brief ends on a reveal, earlier blocks carry its seed without stating
  the outcome early.
- No word counts, sentence counts or paragraph quotas.

## Execution Steps

1. Read the brief and list its movements in order.
2. Fill the eight fields of `assets/scene-sheet-template.md` for each movement.
3. Write `Forbidden claims` from the brief's `DESCONOCIDO` / `no existe` material, never from invention.
4. Read back: every `Facts admitted` item must be found in the brief; every
   invented detail must be generic.
5. Cross-check each block against itself: does `Body` stage anything
   `Forbidden claims` denies? Does any prop carry a date the brief does not
   give? Does `Seed of the ending` state the outcome? A block that fails is
   rewritten, not annotated.

## Output Contract

Return the sheet only: blocks in brief order, in the channel's language, no commentary, no counts, no prose paragraphs. The prose pass consumes it; see `craft/prose-prompt.md` §0.

## References

- `assets/scene-sheet-template.md`
- `craft/scenes.md`
- `craft/prose.md`

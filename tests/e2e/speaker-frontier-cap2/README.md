# E2E · writer → segmenter, the speaker frontier, chapter 2

## What this run proves

That a marked spoken line crosses the writer → segmenter frontier and becomes a
routed voice. This is the run that verifies the channel's two-voice axis, which
`tests/e2e/segmenter-cap2/README.md` recorded as having no carrier.

## Date

2026-12-04.

## Configuration

- `agents/screenwriter/SKILL.md` through `tools/load.py oficio screenwriter`, then
  `agents/segmenter/SKILL.md` through `tools/load.py oficio segmenter`.
- Brief: `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md` (Spanish).
- Regime: `research dramatic-history`, through the door.
- Crafts: `scenes.md`, `prose.md` (with `## The oral register`), `dramatisation.md`,
  `rubric.md`.
- Model `stepfun-ai/step-5-preview`, same model as the screenwriter and segmenter
  runs, so the only variable is the mark.
- Target 22 min at 150 wpm, declared by analysis; one CTA, fixed text, last line.

## Results, measured on both deliverables

**The writer** (`evidence/writer-cap2.json`)

- 4 `PERSONAJE (id):` marks, on `declarante`, `criada`, `testigo`, `notario`.
- All four are invented dialogue and all four are marked as reconstruction, and
  all four are declared in `planning.invented_dialogues`.
- Thurzó and Elisabeth carry a physical anchor and `voice_anchor: null`, and they
  do not speak — Elisabeth never appears, and the brief forbids her presence.

**The segmenter** (`evidence/segmented-cap2.yaml`)

- **140 lines**, 4 with `voice: dialogue` and 136 with `voice: narration`.
- Speakers on the dialogue lines: `criada`, `declarante`, `notario`, `testigo` —
  the same four ids the writer marked.
- **0 lines without a declared voice.** Every unit arrived marked and none was
  invented.
- **Verbatim: 0 failures.** Every non-CTA `text` appears word for word in the
  writer's narration. No trimmed fragments.
- `achieved_words` declared 3,090; counted 3,110 (a 20-word discrepancy, under 1%).
  At 150 wpm, 20.73 min; `shortfall: "1.4 min short of the declared target"`.
  The gap was declared, not padded.
- CTA on line 140 of 140, after the closure, with `claims: []`, so retention's
  placement did not land inside a claim.

## The defect this run found

**The anchor has no id.** `planning.anchors` carries a descriptive `character`
string (*"El notario de la sala fría"*), while the marks use a short id
(`notario`). The writer's Output requires *"`id` is the same id that
`planning.anchors` carries"*, and `planning.anchors` carries no such field, so
the requirement is unenforceable by machine: a reader cannot join a marked line
to the voice anchor it is supposed to use.

The four ids are unambiguous by eye and the run works, but the join is manual.
The fix is one declared field — `planning.anchors[].id` — and a guard test
asserting every marked id resolves to one anchor.

## Evidence

Gitignored, per rule 11.

- `evidence/writer-cap2.json` — the writer's deliverable.
- `evidence/segmented-cap2.yaml` — the segmented deliverable.

## Addendum — 2026-12-04

`planning.anchors[].id` was declared on 2026-12-04. This is the record of the
pre-fix frontier, where the join was manual; no measured result above changed.
</content>
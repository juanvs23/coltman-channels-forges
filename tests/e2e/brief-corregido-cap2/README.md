# E2E · the chain with the corrected brief, chapter 2

## What this run proves

That the corrected brief — sourced facts with their four states, permitted
material, no prescribed scene and **no thesis** — produces dramatisation instead
of a report. The brief is the only variable against
`tests/e2e/speaker-frontier-cap2/`.

## Date

2026-12-04.

## Configuration

- `agents/screenwriter` → `agents/segmenter`, both through the door.
- Brief: `channels/pasado-oscuro/assets/guion/cap2-brief-completo.md`, rewritten
  on 2026-12-04 (commit `438c472`) to inform rather than to prescribe.
- Regime `dramatic-history`; crafts `scenes.md`, `prose.md` (with `## The oral
  register`), `dramatisation.md`, `rubric.md`.
- Model `stepfun-ai/step-5-preview`, same as the previous chain.
- Target 22 min at 150 wpm; one CTA, fixed text, last line.

## Results, verified on the deliverables

- **155 lines**, `achieved_words: 2888`, `shortfall: "2.7 min short of the
  declared target"` — declared, not padded.
- **4 `PERSONAJE (id):` marks** (`thurzo`, `notario`, `criado`, `testigo`), and
  **4 lines with `voice: dialogue`** with those same speakers.
- **0 lines without a declared voice**, **0 verbatim failures** of 154 non-CTA
  lines, **0 trimmed fragments**.
- Every marked id resolves to exactly one `planning.anchors[].id`. Elisabeth is
  anchored with `voice_anchor: null` and does not speak.
- The close is *"La silla que había junto a la mesa estaba vacía."* — a thing
  seen, not a verdict. The previous brief's thesis produced an aphorism instead.

## Scene, not report

Four distinct places (the declaration house, the cell behind its muro, the Bytča
courtroom, the same table again) plus the kitchen and the road. Bodies act: the
notario warms the ink between his palms, the queued villagers cough, the four sit
with hands on knees, the kneader works the masa. Objects held: the pliego and dry
pen, the sombrero in the fist, the cuaderno closed with its correa, the acta with
its seal. Everyone has something to lose.

Strongest dramatisation, quoted: *"La puerta al patio se abrió tres veces; la
puerta a los presos, una."* — three executions and one imprisonment as two
door-openings, with no instrument and no gore, which is exactly what the brief's
`Material prohibido` asks for.

## What changed against the previous chain

Same model, same contracts. The previous brief handed the writer its conclusion;
this one hands it material. The result is scene rather than report, and a close
that can be seen rather than a sentence that explains.

## Evidence

Gitignored, per rule 11.

- `evidence/writer-cap2.json`
- `evidence/segmented-cap2.yaml`
</content>
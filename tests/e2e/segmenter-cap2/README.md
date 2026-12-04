# E2E · the segmenter agent, chapter 2

## What this run proves

Whether the segmenter contract (`agents/segmenter/SKILL.md`), given one finished
narration and one retention CTA, produces the line/silence/voice structure the
audio and video models consume without inventing a single word.

## Date

2026-12-04.

## Inputs

| Input | Identity |
| --- | --- |
| the contract | `python3 tools/load.py oficio segmenter` → `agents/segmenter/SKILL.md`, 165 lines |
| the narration | `tests/e2e/screenwriter-cap2/evidence/narracion-prueba-screenwriter.md` — 3,021 words, the chapter-2 prose from the screenwriter run, scenes labelled `s1`…`s8` |
| the CTA | simulated retention output: `cta1`, fixed text, placed as the last line after `closure` |
| the target | 22 min at 150 wpm, declared by analysis (not by the agent) |
| the crafts | `craft/scenes.md`, `craft/prose.md` |

Model `stepfun-ai/step-5-preview` — the same model that ran the screenwriter, so
the only variable between the two runs is the agent.

## Results, measured on the written deliverable

`tests/e2e/segmenter-cap2/evidence/segmented-cap2.yaml`

- **166 lines** (165 narration beats + 1 CTA), every key the contract declares.
- `achieved_words: 3021` — the whole narration, **nothing cut**. The contract
  permits cutting; it chose not to, and reported the gap instead of stretching
  the read. That is the duration law working.
- `shortfall: "1.86 min short of the declared target"` — 20.14 min at 150 wpm
  against the 22-min target. No silence was widened to close it; the longest
  silence in the episode is 2,200 ms.
- **Verbatim: 0 failures.** Every non-CTA `text` appears word for word in the
  narration. The batch-rejection rule did not fire.
- **No trimmed fragments: 0.** Every non-CTA match starts at a line boundary
  and ends on terminal punctuation. The writer's one embedded dialogue turn
  travels whole, not cut into quote plus tag.
- **Silences: 140,400 ms total** (2.3 min, ~11% of runtime). Every line carries
  an explicit `pause_after_ms`.
- **CTA on line 166 of 166, scene `cta`**, after `closure`, retention's text
  unedited. Its placement did not fall inside a claim, so nothing was sent back.
- **Scene order identical to the writer's `s1…s8`**, no deviation declared.
- Line sizes are beats, not paragraphs: median 17 words, max 41, none over 150.
- **61 lines carry `claims`, 24 carry `gap`** — the evidence link survived the cut.

## The defect this run exposes, and it is not the segmenter's

**The writer → segmenter frontier loses the speaker.** The screenwriter's output
shape is `scenes[].{id, function, narration, claims, gap}` — no speaker field —
and its chapter-2 narration contains **zero** `PERSONAJE` tags; the dialogue is
embedded in narration prose with a tag (*"—Eso dicen por los pueblos —dijo al fin"*).

The reference output shape has the same hole: `guion-cap1.yaml` carries only
`text` and `pause_after_ms`. So the segmenter's `voice`/`speaker` fields have
nothing to read from, **0 lines were routed to a second voice**, and the
channel's declared two-voice axis —narration voice plus a second voice for
dialogue, framed by narration— has no carrier between prose and render.

The source contract this project ported from had it: its `PERSONAJE (X):` mark.
`script.json` dropped it. Restoring it is a one-field change in the writers'
Output section, and without it the second voice is decorative.

## Evidence

Gitignored, per rule 11.

- `evidence/segmented-cap2.yaml` — the deliverable.

## Addendum — 2026-12-04: the speaker frontier restored

The speaker frontier was restored on 2026-12-04: the writers' Output now marks
`NARRADOR (VO):` / `PERSONAJE (id):`, and the segmenter maps that mark to a
voice. This record is of the pre-fix frontier; every measured result above is
unchanged. The two-voice axis needs a fresh run to be verified.
</content>
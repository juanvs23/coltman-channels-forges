# Chapter brief — pasado-oscuro, first full chapter (chapter-scale-seo T3)

Episode: `pasado-oscuro/full-chapter-la-campana`
Date: 2026-12-15 · Script pass only — **no renders this pass** (next pass).

## SEO chapter-length decision (recorded before drafting)

Per `agents/seo/SKILL.md` (chapter-length analysis in `topic_options`) and
`craft/scenes.md` § *Chapter scale*, this brief carries the length decision
the writer drafted to:

- **Range:** 27–32 min (binding estimate = segmenter formula, below).
- **Chosen target:** `target_duration_min: 28`.
- **Decision state:** PROPOSED by seo feedback in this governance pass. Per
  the `docs/contracts.md` decision flow (operator topic → `topic_options`
  feedback → `human_choice`), this 28 stands as the seo recommendation
  pending operator confirmation or custom edit at production time; the
  script was drafted to it for this proof.
- **Rationale:**
  - Operator floor (2026-12-15, recorded in `channels/pasado-oscuro/profile.yaml`
    as `seo.chapter_floor_min: 27`): a chapter runs 27 minutes and up,
    governed by the SEO analysis at the moment; the 1:43 test pieces were
    proofs, not chapters.
  - Topic type: a single-premise mystery (the bell that sounds without its
    striker piece) expanded across eight movements — prologue, three acts,
    epilogue — with open-loop chains paid inside the span. 28 min is the
    low-middle of the range: enough mass for the act structure and recaps
    without stretching the continuity material past what it honestly carries.
  - Live verification **pending, declared**: the current top-video lengths in
    the niche/topic, platform long-form retention norms and channel
    analytics were not re-checked live in this script pass; oficio `seo`
    runs `topic_options` at production time and owns that check
    (`status: unknown` here, with the missing source named, per the seo
    guard). If the live norms move the range, the target is re-chosen there
    and this script is measured against the new figure —it is not padded.

## Size and estimate math (shown, not vibes)

Profile rates (`pasado-oscuro`): `reading_rate_wpm: 155`,
`articulation_wpm: 198`.

| Movement | Lines | Words | Speech s (words/198×60) | Pauses s (Σ pause_after_ms) | Movement min |
| --- | --- | --- | --- | --- | --- |
| Prologue — the sound returns | 1–23 | 516 | 156.4 | 18.0 | 2.91 |
| Act 1 — tower & archive | 24–49 | 669 | 202.7 | 20.2 | 3.72 |
| Act 1 — first night of sound | 50–71 | 576 | 174.5 | 17.1 | 3.19 |
| Act 2 — the second night | 72–93 | 589 | 178.5 | 17.2 | 3.26 |
| Act 2 — rope down, the old woman | 94–119 | 771 | 233.6 | 19.4 | 4.22 |
| Act 3 — dawn letter | 120–143 | 694 | 210.3 | 18.0 | 3.81 |
| Act 3 — burial & autumn | 144–167 | 710 | 215.2 | 18.5 | 3.89 |
| Epilogue — winter knocks | 168–182 | 449 | 136.1 | 10.5 | 2.44 |
| **Total** | **182** | **4,974** | **1,507.3** | **138.9** | **27.44** |

- **Binding estimate (segmenter formula):** speech_s = 4,974 / 198 × 60 =
  1,507.3 s; pauses Σ = 138.9 s; **total 1,646.2 s = 27.44 min** — inside the
  27–32 target range, above the floor.
- **Writer back-fill estimate (reading rate):** 4,974 / 155 = **32.09 min**.
  Shown for transparency; the two figures differ because the authored
  spacing above (ordinary pauses 700–800 ms, scene boundaries 1000 ms)
  closes only part of the gap to the 155 global rate — achieved global on
  this estimate is 181.3 wpm. Renders next pass measure the true pace; the
  floor is judged on the binding (lower) figure, which clears it.
- Word target note: the task's ≈3,800–4,600-word sketch assumed the
  reading-rate approximation; at the measured 198 wpm articulation with
  in-band pauses, ~4,970 words is what the segmenter formula needs to land
  a 27+ minute chapter. The precise formula governs.

## Act map and loop ledger

| # | Movement | Opens | Pays |
| --- | --- | --- | --- |
| 1 | Prologue: bell sounds after fifty years | Who rings a bell with no striker piece? | — (premise loop) |
| 2 | Act 1: tower, new bell-ringer, archive | Why is the 1610 name crossed out? | — |
| 3 | Act 1: first night of sound | The hollow in the beam; the door found open | — |
| 4 | Act 2: second night (lamps out, rope alone) | Prohibition: nobody climbs | The first night's sound, explained as pattern |
| 5 | Act 2: rope lowered, sound continues; the old woman remembers | What was the sound *for*? | The crossed-out name's era (1610 winter) |
| 6 | Act 3: dawn letter in the wood | — | Crossed-out name (the letter's author); the signal's meaning (common grave) |
| 7 | Act 3: letter read in the square, buried by the tower; quiet autumn | — | The prohibition's consequence; the signal buried, valley sleeps |
| 8 | Epilogue: winter knocks | Premise residue declared: who knocks is left open, on purpose | — |

Recap beat at line 144 (act 3 boundary, plain restatement of the debt state).
Premise may stand open; every thread opened is paid or declared in the table.

## Continuity lock (must not contradict `segmented-v3.yaml`)

Campana sin la pieza que la hace sonar · cincuenta años de silencio ·
archivo desde mil seiscientos diez con una sola línea tachada ·
segunda noche antes de la medianoche, lámparas apagadas sin viento ·
vecinos juraron que la cuerda se movía sola · camisa empapada de sudor frío ·
prohibieron subir a la torre · al amanecer, carta sellada en la madera,
misma tinta · la carta pedía no tocar nunca la campana sin esa pieza ·
señal acordada para abrir la fosa común, donde enterraban a todos juntos ·
enterraron la carta junto a la torre, sin oraciones ni ceremonia ·
cada noche de invierno, tres golpes lentos contra la piedra fría.
All locked lines from v3 are carried verbatim where their moment recurs;
locked facts are asserted by `tests/test_chapter_script.py`.

## Per-line intent

- Every line: `scene` function, `emotion` ramp-valid against
  `narrator.emotion_policy` (escalation angry ≤ 0.4, reveal/closure
  sad ≤ 0.3, `max_step` 0.25, axis switches via ≤0.15 bridge — validated
  mechanically at merge and in the test lock), `music: {type, mood}`
  grouped by scene (17 groups; neutral-bed 113 lines, tension 30,
  suspense-dark 17, calm-resolve 22), `visual: {shot, banner, ticker}` on
  every line with dates/facts from this script's own text (1610,
  cincuenta años, segunda noche, antes de la medianoche, al amanecer,
  invierno).
- Plain platform register (`craft/prose.md`): common words only, figures
  spelled out (0 digits in any line text), sentences ≤ 22 words.

## Verdicts at authoring

- `tools/narration_lint.py segmented.yaml --channel pasado-oscuro`:
  **0 violations** (ceiling 0, breath 0, hook 0, repetition 0, floor 0).
- `tools/guion.py segmented.yaml pasado-oscuro`: **exit 0** (182 lines,
  `storyteller-grave`, intents forwarded).
- Tests: `tests/test_chapter_script.py` (5 locks) green.

## Risks declared

- Single-pass authoring continuity across eight movements; the lock test
  guards facts/dates/ramp, but only listening (next pass) scores whether
  the long build breathes.
- Estimate vs rendered reality: the binding 27.44 min assumes the profile's
  measured 198 wpm articulation; the v4 render's delivered global pace ran
  brisker than the 155 declared rate, so the rendered chapter will
  likely land a few minutes above the binding estimate (and nearer the
  reading-rate figure). The floor check is honest either way: both
  estimates clear 27.

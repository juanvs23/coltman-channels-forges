# Production — Bathory + La Peste Negra (the first two videos)

**Feature:** `production-bathory-peste`
**Branch:** `feat/voice-music-catalog` (channel-studio local; nothing pushed)
**Status:** in progress — Bathory first
**Route:** direct inline for the script (creative core, operator's eye on the
prose); delegated workers for the bounded pipeline stages (narration, music,
images) as they come.

## Operator decisions (2026-12-17)

- Prologue + narrative form APPROVED (the v3 pure-myth prologue is the prose
  standard: «es ahora en el último prólogo que se llegó a lo que se desea»).
- Point 1 APPROVED: La Peste Negra expands to chapter length (~27+ min, the
  `chapter_floor_min`).
- Point 2 APPROVED: Bathory frame = aftermath-not-act, no gore, the vampire
  legend told AS legend (never depicted, never debunked line-by-line).
- Order: **Bathory first, then La Peste Negra.**
- **Save / redo rule (operator):** SAVE the intemporal — the brief, the marked
  claims (DOCUMENTADO/ATRIBUIDO/DISPUTADO/DESCONOCIDO), the locators
  (`source_index`), and the dramatic structure (act map, scene functions,
  emotion arcs, declared gaps). REDO the obsolete — the PROSE (the test-pass
  writing predates the v3 standard), the AUDIO (narration + music), the IMAGES.
  The test pieces were proofs of the tool; the tool is built and validated.

## The tool (validated, used as-is)

narrator `narrador-qw-a` (IndexTTS-2.5) · music three-layer (air+color+moment)
at bed rule v2 (`duck-db 6`, `music-gain-db -10.46`, attack 15 / release 600 /
ratio 5) · images (channel style) · composition + render (HyperFrames) ·
publish (yt-studio, private-first — auth live).

## Bathory — pipeline

Target ~28 min (floor 27; the recovered record honestly carries 27.60 min at
152 wpm — not padded). Chapter = prologue (v3, reused as-is) + Acts 1–3 +
epilogue (prose REWRITTEN in v3 style over the saved structure).

- [x] **B1 — Script (the creative core).** Acts 1-3 + epilogue rewritten in the
  v3 register (Act 1 by the orchestrator, Acts 2-3 + epilogue by a writer
  sub-agent, Act 1 as the voice anchor), over the SAVED brief/claims/locators/
  act-map/emotion-arcs; Act 1 re-homes the prologue-v3 dropped context. Chapter
  merged (production/bathory/segmented-capitulo.yaml, 227 lines, 32 claims).
  Floor fix: the v3 register trimmed ~127 words → 26.83 min (below the 27
  floor); a writer sub-agent added the only genuine depth the record carries
  (+29 words, Act 3 confession block: c-tortura unrecorded, c-confesiones
  contradictory) → **27.05 min, floor cleared, NO padding** — the writer
  honestly declared Act 2/epilogue saturated (every located claim already
  spoken; only proper names remain, which would be name-dropping).
- [x] **B2 — Segmenter validation.** Per act: guion.py exit 0 (narrador-qw-a),
  narration_lint 0, ramps valid (Δ ≤ 0.25, caps), claims integrity (acto1 8/8,
  acto2 11/11, acto3 17/17, epilogo 10/10, no missing/unused), 0 digits.
  Chapter: merge roundtrip byte-identical, narration_lint --channel 0
  violations, estimate 27.05 ≥ floor 27.
- [ ] **B3 — Narration.** IndexTTS (qw-a) fragments → join, −18 LUFS.
- [ ] **B4 — Music.** Three-layer cues (air epica-estridente + color Bathory +
  per-act moment), bed rule v2, per-act mixes.
- [ ] **B5 — Images.** Visual sheets → channel style, aftermath-not-act.
- [ ] **B6 — Composition + render.** HyperFrames → mp4 (private-first staging).

## La Peste Negra — pipeline (after Bathory)

- [ ] **P1 — Expand to ~27+ min.** The 82-line/12-min script expands to chapter
  length (point 1). Research/claims for the expansion: the existing script's
  record + new located claims as needed (the script was loved; expansion keeps
  its spine, deepens the acts). Prose in v3 style.
- [ ] **P2–P6 — same pipeline** (segmenter → narration qw-a → music rule v2 →
  images → composition → render).

## Constraints

- No test audio/images reused (operator rule). Prose matches prologue-v3.
- Claims/locators preserved (the record contract); gaps stay open (DESCONOCIDO
  residue is the point, not a defect).
- bathory-chapter-video brief + prueba-capitulo segmented acts = the SAVED
  research/structure source; their prose is NOT reused.
- Channel-studio stays local (no push) until the operator says otherwise.

## Progress log

- 2026-12-17: operator approved prologue/form + points 1–2 + order + save/redo
  rule. Read the Bathory brief (32 claims, act map, loop ledger, gaps, tone
  examples — tone = old prose, NOT reused) + prologue-v3 (style reference + the
  dropped-claims re-home note). Production plan set.
- B1 Act 1 (context): REWRITTEN in the v3 register → production/bathory/
  segmented-acto1.yaml. Verified: guion.py exit 0 (voice narrador-qw-a),
  narration_lint 0 violations, emotion ramp valid (max Δ 0.24, angry 0.38,
  sad 0.12), 0 digits, 51 lines, claims/locators/gaps/intents preserved,
  re-homes the prologue-v3 dropped context. Operator approved the voice
  («sigue con el guión y los vídeos»). Committed.
- B1 Acts 2-3 + epilogue: delegated to a writer sub-agent (Act 1 as the voice
  anchor; rewrite `text:` only, preserve structure/claims/locators/emotion/
  gaps; self-verify guion+lint). In progress — orchestrator verifies on return.
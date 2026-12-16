# Báthory chapter video — complete 5-act production

**Feature:** `bathory-chapter-video`
**Branch:** `feat/bathory-chapter-video` (channel-studio local only, no push)
**Status:** in progress — staged production
**Route:** delegated direct, staged (scripts → narration → music → images → composition → render), GPU-serial
**Delivery strategy:** `ask-on-risk`

## Operator decision (2026-12-16)

Complete chapter video, **5 acts**, ~27–30 min: prologue + Act 1 (context) +
Act 2 (runway) + Act 3 (conflict/payoff) + epilogue (consequences). The
prologue is already approved (narration `tests/e2e/prueba-prologo/`, music
direction G epic-strident-emotional at −4 dB bed gain). The other four acts
must be written fresh following the same rules, then produced.

## Rules in force (all previously approved)

- **Universal act treatment** (craft/scenes.md § Chapter scale): prologue
  sells the myth strong (no hedges), Act 1 context, Act 2 runway, Act 3
  conflict/payoff, epilogue consequences + genuinely-open question only.
- **Tone** (locutor-norms §12 + channel soul): raw, strong, irony on the
  surface (never at victims — pity/respect in one clean stroke), just
  punishment said plainly, epic not tragic, plain platform prose (common
  words, no rare/archaic vocabulary, no digits in narration text).
- **Emotion ramps** Δ≤0.25, caps angry ≤0.4 / sad ≤0.3, bridges through
  neutral/low. Music/visual intent per line.
- **Music direction G** (epic-strident-emotional, non-medieval), bed gain
  −4 dB (~30% lower) so the narration dominates; duck-db 8.
- **Video composition rules**: transient HTML only (banner/statement/
  question cards show→read→gone, one text at a time), NO timeline layer,
  marquee lower-left as the sole persistent top-strip element, infographics
  for numbers/dates, Ken Burns + crossfades on stills.

## Stages (GPU-serial; each verified before the next)

- [ ] **S1 — Scripts for Acts 1, 2, 3, epilogue.** Fresh prose, universal
  act structure, recovered Báthory locators (git history source_index),
  ~5–7 min each, ramps/intents valid, lint clean. Prologue reused as-is.
- [ ] **S2 — Segment + guion all 5 acts** into one chapter segmented/guion.
- [ ] **S3 — Narrate the full chapter** (IndexTTS wired; prologue fragments
  reusable where text identical).
- [ ] **S4 — Music per scene group** (ACE, direction G, −4 dB bed, duck 8).
- [ ] **S5 — Images per scene** (production image model, era-1610, intense,
  policy-edge-safe).
- [ ] **S6 — Composition** (HyperFrames, transient rules, infographics,
  marquee lower-left, no timeline).
- [ ] **S7 — Render full chapter** (~27–30 min) + measure + verdict.

## Verification evidence

- Pending per stage.

## Next step

Delegate S1 (script writing) first — no GPU, creative foundation. Then
coordinate S2–S7 sequentially.

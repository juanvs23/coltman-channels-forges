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

## Saved vs provisional (operator rule)

- **Saved (durable foundations):** briefs (`tests/e2e/prueba-capitulo/brief.md`
  for Bathory, `tests/e2e/prueba-actos-v2/brief.md` for La Peste Negra), marked
  claims (DOCUMENTADO/ATRIBUIDO/DISPUTADO/DESCONOCIDO), `source_index` locators,
  and script structure as structure-only extracts with line-level prose `text:`
  stripped — `production/bathory/guion-structure.yaml` (229 lines, from
  `production/bathory/segmented-capitulo.yaml`) and
  `production/peste-negra/guion-structure.yaml` (82 lines, from
  `tests/e2e/prueba-actos-v2/segmented.yaml`). Engram: #2519 (Bathory), #2520
  (Peste Negra), #2521 (save/redo correction superseding #2518's implied
  correctness).
- **Provisional (NOT canonical, NOT saved as correct):** prose `text:` fields,
  audio files, and image files. They are improving iterations only, pending
  redo against the prologue-v3 standard; only the latest prologue
  (`tests/e2e/prueba-prologue/segmented.yaml`) is the confirmed prose standard.
  Known defect example: `production/bathory/images/line-165.png` — must be
  redone, never shipped. No media deleted by this annotation.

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
- [x] **B3 — Narration.** IndexTTS (qw-a) fragments → join: 229 fragments,
  1436.8 s speech, `narracion-bathory.wav` 1632.14 s (27.2 min), −18.1 LUFS
  (target −18 ✓), F0 median 90.9 Hz (qw-a grave ✓). Act spans: prólogo 166.8 s,
  act1 357.7 s, act2 365.9 s, act3 375.0 s, epílogo 367.9 s.
  _Annotation (save/redo rule): done-as-generated only — audio is a provisional
  iteration, NOT canonical/saved as correct; redo pending prologue-standard
  review._
- [x] **B4 — Music.** Plan (`music-plan.md`): air epica-estridente (verbatim
  cue G) + color gótico-noble + 7 momentos (act 3 splits at the reveal block
  into escalada/revelación/giro). 7 cues generated (ACE-Step, seeds 5201-5207,
  each ≥ its span, −18.2 LUFS). Mix at bed rule v2 (`mix_cues.py`): 7 moment
  mixes + `bathory-musica.wav` 1632.14 s, −18.0 LUFS, TP −2.8 dBTP, no loop
  seam (cues ≥ spans). Smoke-tested the mix logic before generating.
  _Annotation (save/redo rule): done-as-generated only — music audio is a
  provisional iteration, NOT canonical/saved as correct; redo pending
  prologue-standard review._
- [~] **B5 — Images.** Visual plan (`visual-plan.md`): 229 stills, one per
  `visual{shot}`, style dark-fantasy-animated (anchor travels), model
  moss-dmd-int8 (8 steps, 1280×720, ~41 s). Spanish prompts VALIDATED by a
  3-still smoke batch (lines 1/100/200 read back: era-faithful, no gore,
  style-consistent — MOSS's Qwen encoder handles Spanish). Full batch
  (229 stills) running (background, ~2.6 h, GPU exclusive).
  _Annotation (save/redo rule): in-progress; images are provisional iterations,
  NOT canonical/saved as correct. Known defect: `line-165.png` must be redone,
  never shipped; redo pending prologue-standard review._
- [ ] **B6 — Composition + render.** HyperFrames → mp4 (private-first staging).

## La Peste Negra — pipeline (after Bathory)

- [x] **P1 — Expand to ~27+ min.** The 82-line/12-min script expanded to full
  chapter length (228 lines, 4,080 words, 29.99 min estimated duration):
  - Prólogo: 23 lines (approved v3 prologue, `c-mesina-1347`)
  - Acto 1 (context): 51 lines (`segmented-acto1.yaml`) — Caffa, las rutas genovesas, el asedio tártaro y el viaje de las galeras.
  - Acto 2 (runway): 51 lines (`segmented-acto2.yaml`) — 1348, Marsella, Aviñón (Clemente VI y Guy de Chauliac), Boccaccio en Florencia, y el nacimiento de la cuarentena en Venecia.
  - Acto 3 (conflict/payoff): 52 lines (`segmented-acto3.yaml`) — Inglaterra y París, los flagelantes, los pogromos y la revelación biológica de Yersinia pestis.
  - Epílogo (consequences): 51 lines (`segmented-epilogo.yaml`) — Saldo demográfico (30+ millones de muertos), la quiebra del feudalismo, la Danza Macabra y la pregunta abierta al espectador.
  - Verified: `narration_lint` passed with 0 violations across all checks; `guion.py` exit 0 (all 228 lines bound to `narrador-qw-a`); suite 233 OK.
- [x] **P2 — Narration.** IndexTTS qw-a: 228 fragments (all narrador-qw-a,
  indices contiguous), 1767.8 s speech + 189.0 s authored pauses → joined
  `narracion-peste-negra.wav` 1955.58 s (32.6 min), 48 kHz mono 16-bit,
  **−18.1 LUFS** (target −18 ✓), TP −1.5 dBFS, F0 median 87.6 Hz over a
  15-fragment sample (range 85.3–102.1; qw-a grave ✓ — Bathory's same recipe
  measured 90.9). The 29.99 min script estimate is word-based; the authored
  pauses add the same ~+9% Bathory showed (27.27 → 29.8). Act spans (speech +
  pauses): prólogo 201.2 s, acto1 411.8 s, acto2 432.3 s, acto3 458.2 s,
  epílogo 453.2 s. Engine down, VRAM freed, pipeline exit 0.
- [x] **P3 — Music.** 7 cues generated (ACE-Step, seeds 5701–5707, each ≥
  span + margin, −18 LUFS postprocess) + mixed at rule v2 (`--duck-db 6
  --music-gain-db -10.46`, attack 15 / release 600 / ratio 5.0) →
  `peste-musica.wav` 1955.58 s, **−18.0 LUFS integrated**, TP −3.2 dBFS,
  no loop seam (cues ≥ spans). Plan: AIR epica-estridente (verbatim cue G)
  + COLOR funereal dirge + 7 momentos; act 3 split at declared functions
  (escalation/reveal/turn). Per-moment mixes all −17.9…−18.0 LUFS. Scripts
  committed (wavs gitignored, Bathory precedent).
- [x] **P4 — Images.** Style DECIDED (operator): DESATURATED
  (dark-fantasy-animated desaturated/clean pass, catalog commit 2fcdb0f;
  operator validated test-stills). Full batch **228/228** stills generated
  (coltman `moss-dmd-int8`, 1280×720, 8 steps, seed 6100+n, one per
  visual.shot). Manifest `images/manifest.json` shows 228 entries, all `ok`.
  Generator committed earlier (`generate_images.py`, walk-up root). PNGs
  gitignored (Bathory precedent). Visual spot-check pending operator review
  (this model has no image vision); no known defect flagged by generation.
- [x] **P5 — Composition.** Built with `composition/build_composition.py`
  (adapted from Bathory, walk-up root). 228 lines/stills, 23 banners (0
  overlaps, 0 shifts), 5 act-boundary tickers+timeline windows. HyperFrames
  check: 0 errors, 0 warnings. Total 1956.785 s, audio 1955.581 s.
- [x] **P6 — Render.** `hyperframes@0.9.104 render --workers 2` completed.
  `peste-negra.mp4`: 32.6 min (1956.8 s), 1280x720 h264 30fps, aac 48kHz stereo,
  830 MB. 0 errors, 31 lint warnings (non-blocking).
- [~] **P7 — shorts cut/rendered; publish PENDING explicit operator authorization.**
  Shorts (1:3, long-form first) cut and rendered (1080x1920, 50.1/50.1/49.9s):
  - Short 1 `lines 001-006` (0.00-50.10s) "El barco que trajo la muerte" — Mesina hook + mecanismo.
  - Short 2 `lines 071-076` (577.28-627.42s) "Cuando Génova cerró las puertas" — Génova dispara, Marsella cae.
  - Short 3 `lines 095-100` (781.02-830.92s) "La gente abandonó a los suyos" — Boccaccio/Florencia colapso social.
  Assets: `shorts/cut-plan.md`, `shorts/build_shorts.py`, `shorts/audio/*`, `shorts/composition-short-{1,2,3}/`, `shorts/renders/short-{1,2,3}.mp4` (renders gitignored).
  Pointer: on-screen only (last ~6s) + Related video link at publish (no spoken CTA; no TTS). AI disclosure required.
  PUBLISH (NOT EXECUTED — needs explicit operator authorization per remote action):
  - Destination: Pasado Oscuro (UC5XoxEZfIXD2g43AUcztMYw, alias `pasado-oscuro`, channel-studio youtube-multi/yt-studio).
  - Proposed schedule (America/Bogota -05:00): long Sun 2026-12-27 19:00:00; Short 1 Mon 2026-12-28 19:00:00; Short 2 Wed 2026-12-30 19:00:00; Short 3 Fri 2027-01-01 19:00:00.
  - Pre-publish gates: operator visual spot-check of stills/render, metadata/description + AI declaration, privacy=schedule/unlisted per operator choice, synthetic-content toggle manual step.

## Constraints

- No test audio/images reused (operator rule). Prose matches prologue-v3.
- Claims/locators preserved (the record contract); gaps stay open (DESCONOCIDO
  residue is the point, not a defect).
- bathory-chapter-video brief + prueba-capitulo segmented acts = the SAVED
  research/structure source; their prose is NOT reused.
- Channel-studio stays local (no push) until the operator says otherwise.

## Progress log

- 2026-12-18 (peste P3 done): 7 cues generated (seeds 5701–5707, 2004 s
  total, all ≥ spans) and mixed at rule v2 → `peste-musica.wav` 1955.58 s,
  −18.0 LUFS integrated, TP −3.2 dBFS, per-moment −17.9…−18.0 LUFS.
  Scripts/results committed (wavs gitignored). Operator decided image style:
  DESATURATED (the dark-fantasy-animated look plus the desaturated/clean
  pass). GPU freed — P4 images next.
- 2026-12-18 (peste P3 launch): operator «hazlo» + «¿por que no proceed?».
  Wrote music-plan.md + generate_cues.py + mix_cues.py over the Bathory
  precedent (walk-up root resolution, depth-safe). Route note: P3 ran direct
  inline — the operator's momentum instruction supersedes the stale
  "delegated workers" route note for this bounded, fully-precedented stage.
  7 cues, 2004 s total, seeds 5701–5707. Generation launched in background
  (shell sh_28b09ebbb001OC3lGx7CZB4vco). Operator also asked where the image
  samples are — pointed to test-stills/ver-muestras.html in the channel.
- 2026-12-18 (placement fix): operator ruled the placement rule binds every
  asset, not only finished videos («cada video y sus assets deben quedar en el
  canal correspondiente»). Moved `production/peste-negra/` →
  `channels/pasado-oscuro/peste-negra/` (no date until publication; it takes
  the publication date then); `production/` removed. AGENTS.md §5 + README +
  context.md + changelog updated; merge_chapter.py usage comments converted on
  touch. Historical records (generated headers, earlier log entries) keep the
  old paths on purpose — bathory precedent. Canonical locator from now on:
  `channels/pasado-oscuro/peste-negra/`.
- 2026-12-18 (peste P2 done): narration verified. 228/228 fragments (all
  narrador-qw-a, contiguous indices), 1767.8 s speech + 189.0 s authored
  pauses → joined 1955.58 s (32.6 min) 48 kHz mono. −18.1 LUFS (target −18
  ✓), TP −1.5 dBFS. F0 median 87.6 Hz (15-fragment sample, range 85.3–102.1)
  — qw-a grave confirmed. Act spans: prólogo 201.2, acto1 411.8, acto2 432.3,
  acto3 458.2, epílogo 453.2 s. Engine down, VRAM freed, exit 0. Manifest
  committed (wavs gitignored *.wav — Bathory precedent). Next: P3 music
  (rule v2, spans above); P4 images gated on the style decision (test-stills
  await operator review).
- 2026-12-18 (peste P2 launch): operator said "lanza la narracion". Pipeline
  launched in background (shell sh_28ac543670013lwk2qzNZMJxoE): voice-forge
  up → warm → render guion.yaml (228 lines, narrador-qw-a, IndexTTS explicit
  engine) --fragments --trim → join --lufs -18 → down. GPU was free (0%,
  320 MiB). On completion verify: 228 fragments, joined duration vs the 29.99
  min estimate, −18 LUFS, F0 median ≈ 90.9 Hz; then commit + mark P2.
- 2026-12-18 (redo): operator ruled prose/audio/images are improving iterations,
  NOT correct — only the latest prologue meets the standard. Durable foundations
  persisted (briefs + claims + locators + guion-structure skeletons; engram
  #2519-#2521; commit 7ba5f6d). Then, on "procede": act prose REDONE against the
  prologue standard by one writer (text: only; 202/205 texts changed, 3 already
  met standard; structure/claims/emotion/visual identical to skeleton — parent
  verified: 0 non-text diff lines, 0 digits, structure == skeleton). Chapter:
  229 lines, 3654 words, narration_lint --channel 0, floor estimate 27.31 min
  (speech+pauses formula; words-only 24.04 — no padding added, +40 words net).
  guion.yaml regenerated (229 lines, all narrador-qw-a). Consequence: prior
  narration/music/images were generated from the superseded prose — all audio
  and images are now obsolete iterations to redo (music cues re-verified
  against new narration spans; regenerate any cue that falls short).
- 2026-12-18 (redo 2, operator decision "estructura salvada, prosa nueva"): the
  first redo kept 3 lines byte-identical — operator ruled the script must be
  NEW prose in full, written by a fresh writer agent. Narration launched on the
  first redo was CANCELLED (SIGTERM, engine down, GPU freed). A fresh-context
  writer rewrote all 205 act texts; parent verified programmatically: 0
  identical texts vs HEAD (dfc83d4) AND vs superseded (7ba5f6d), 0 non-text
  diff lines, structure == guion-structure skeleton, 0 digits,
  narration_lint --channel 0 (parent-run), chapter 229 lines / 3647 words /
  27.27 min estimate (no padding). guion.yaml regenerated (all narrador-qw-a).
  Narration relaunched on this prose; music spans re-verified after; images
  regenerated after (shots unchanged — visual intents are saved structure).
- 2026-12-18 (redo 2 audio): narration on the new prose DONE (first attempt hit
  the 30-min tool timeout — render_fragments writes all pieces to a temp dir
  before copying, so no partial output; relaunched with 60-min timeout):
  229 fragments, 1593.3 s speech, joined 1788.6 s (29.8 min), −18.1 LUFS,
  F0 median 90.9 Hz (qw-a ✓). New spans made 5/7 prior cues short → all 7 cues
  regenerated at ≥ new spans (durations 172/415/412/204/50/168/402 s; short
  cues re-seeded 5212-5217) and re-mixed at bed rule v2: bathory-musica.wav
  1788.61 s, −18.0 LUFS, TP −2.8 dBTP, no loop seam. Images regenerating with
  fresh seed base 5600+n (MOSS is seed-deterministic — old 5300 series would
  reproduce defects byte-for-byte, incl. line-165). Spot-check of the new
  batch's risk lines pending before composition.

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
- B2 chapter merge: 229 lines, 3614 words, 27.05 min (floor 27 cleared, no
  padding), narration_lint --channel 0, merge roundtrip byte-identical.
  Committed (46634df act 1, def73e3 chapter).
- B3 narration: IndexTTS qw-a, 229 fragments, 1632.14 s, −18.1 LUFS, F0 90.9 Hz
  (grave confirmed). Act spans computed from the fragments manifest.
- B4 music: plan + generator (7 cues, seeds 5201-5207) + mix script (smoke-
  tested with a silent cue: exit 0, correct duration, ducking applied). Cue
  generation running (background, GPU exclusive).
- B5 images: plan + generator ready (229 stills, MOSS, Spanish prompts, smoke
  batch first). Gated on music (GPU serial).
- B4 music DONE: 7 cues generated (≥ spans, −18.2 LUFS), mixed at rule v2 →
  `bathory-musica.wav` 1632.14 s, −18.0 LUFS, TP −2.8 dBTP, no loop seam.
- B5 images: smoke batch (lines 1/100/200) read back — Spanish prompts work on
  MOSS (Qwen encoder), era-faithful, no gore, style-consistent. Full 229-still
  batch running (background, ~2.6 h).
- B6 composition builder written (per-line granularity, 229 stills, banner
  exclusivity scheduling + audit, act-boundary tickers/timeline). Testing with
  placeholder images while the real batch renders.
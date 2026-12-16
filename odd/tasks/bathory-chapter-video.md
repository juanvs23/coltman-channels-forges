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

- [x] **S1 — Scripts for Acts 1, 2, 3, epilogue.** Fresh prose, universal
  act structure, recovered Báthory locators (git history source_index),
  ~5–7 min each, ramps/intents valid, lint clean. Prologue reused as-is.
  (Commits `b1c6626` + `f2bd027`; `tests/e2e/prueba-capitulo/brief.md`.)
- [x] **S2 — Segment + guion all 5 acts** into one chapter segmented/guion.
  (Commit `de90402`; `segmented-capitulo.yaml` — 226 lines, structural merge
  only, four 2000 ms act-boundary pauses; verified line-for-line against the
  prologue during S3.)
- [x] **S3 — Narrate the full chapter** (IndexTTS wired; prologue fragments
  reusable where text identical). **Delivered 2026-12-16:** prologue lines
  1–23 verified identical to the approved prologue (text/emotion/music;
  only line 23's pause differs, 2000 vs 600 — the authored boundary) →
  `prologo-limpio.wav` REUSED bit-identically; lines 24–226 (203 lines,
  4 act batches) rendered fresh via wired IndexTTS; joined with the authored
  pauses + the exact 2000 ms prologue→act 1 gap →
  `tests/e2e/prueba-capitulo/evidence/narration-capitulo.wav` (26.637 min,
  −18 LUFS). Full record: `tests/e2e/prueba-capitulo/README.md` § S3.
- [x] **S4 — Music per scene group** (ACE, direction G, −4 dB bed, duck 8).
  **Delivered 2026-12-16:** 88 groups (consecutive same-`music.type` runs;
  suspense-dark 37 / tension 23 / neutral-bed 18 / calm-resolve 10) → 88
  fresh direction-G cues (seeds 7901–7988, bpm 96 / D minor, instrumental,
  per-type emphasis: driving 60 / restrained 18 / act-reflective 6 /
  epilogue-soft 4 — the task's "calm-resolve (epilogue only)" note does not
  match the merged YAML's six act 1–3 calm-resolve groups, which stay
  intense-present per the soft-only-in-epilogue rule); −18 LUFS pre-duck
  match; `music_mix --duck-db 8 --music-gain-db -4 --duck-attack-ms 15
  --duck-release-ms 600` per group; 87×1 s acrossfade seams →
  `evidence/musica-capitulo.wav` 1598.191000 s (narration −0.000208 s),
  −18.09 LUFS / −2.34 dBTP; ASR spots (CPU int8, stated) 95.1% (act 3
  tension, lines 160–169) + 97.2% (epilogue, lines 193–205) ≥ 0.90. Full
  record: `tests/e2e/prueba-capitulo/README.md` § S4.
- [ ] **S5 — Images per scene** (production image model, era-1610, intense,
  policy-edge-safe).
- [ ] **S6 — Composition** (HyperFrames, transient rules, infographics,
  marquee lower-left, no timeline).
- [ ] **S7 — Render full chapter** (~27–30 min) + measure + verdict.

## Verification evidence

- **S3 (narration, 2026-12-16):** full record in
  `tests/e2e/prueba-capitulo/README.md` § S3. Headlines: 226 lines
  (23 reused bit-identical + 203 fresh); delivered
  `evidence/narration-capitulo.wav` 1598.191208 s (26.637 min) vs the 27.60
  min estimate (−3.5%, the ~3%-under prologue precedent; engine delivered
  158.6 wpm vs 152 assumed); −18.0 LUFS / −1.5 dBFS (no boundary step);
  prologue→act 1 gap exactly 2000.000 ms; ASR spots (faster-whisper small
  es, CPU int8, stated) 97.4% (lines 1–23) and 91.5% (lines 141–158) ≥ 0.90,
  all misses documented ASR artefacts, no TTS drops; per-act wpm 150.9–164.1;
  GPU restored to pre-run (325 MiB used), no unrelated process touched;
  suite 223 OK unchanged.
- **S4 (music, 2026-12-16):** full record in
  `tests/e2e/prueba-capitulo/README.md` § S4. Headlines: 88 groups → 88
  fresh ACE direction-G cues (seeds 7901–7988, 96 bpm / D minor,
  instrumental; emphasis driving 60 / restrained 18 / act-reflective 6 /
  epilogue-soft 4); cues loudness-matched to −18 LUFS pre-duck (gains
  −4.75…−0.64 dB); per-group `music_mix --duck-db 8 --music-gain-db -4
  --duck-attack-ms 15 --duck-release-ms 600`; 87×1 s acrossfade seams →
  `evidence/musica-capitulo.wav` 1598.191000 s = narration −0.000208 s,
  stereo pcm_s16le 48 kHz, −18.09 LUFS / TP −2.34 dBTP; ASR spots
  (faster-whisper small es, CPU int8, stated) 95.1% + 97.2% ≥ 0.90, all
  misses documented ASR artefacts (digit forms, proper names), no TTS
  drops; GPU serial, restored to pre-run 325 MiB, nothing killed; ACE-Step
  read-only. Bed sha256 `c1065ba0…4ae4`.
- S1/S2/S3: as committed (`b1c6626`, `f2bd027`, `de90402`, `fc778d7`) —
  see `brief.md` + READMEs.

## Next step

Operator listening pass on `musica-capitulo.wav` (direction-G bed under
the chapter at −4 dB; check the four act-boundary seams and the six
act 1–3 calm-resolve groups kept intense by the soft-only-in-epilogue
rule). On confirmation, delegate S5 (images per scene, era-1610, intense,
policy-edge-safe). Then S6–S7 sequentially.

# Prologue clean — only the prologue, fresh prose, verified anatomy

**Feature:** `prologo-clean`
**Branch:** `feat/prologo-clean` (channel-studio local only)
**Status:** T1–T4G delivered — prologue script + narration + music examples A–D + hybrid E + epic-tense non-medieval F + epic-strident-emotional G (no composition/video); verdict PENDING OPERATOR (operator's refined direction after F = G, listening pass pending)
**Route:** delegated direct, FRESH agent (no inherited session context; do not copy-edit any prior test scripts)
**Delivery strategy:** `ask-on-risk`

## Scope (operator, 2026-12-16)

Only the **complete prologue** as a standalone review piece, written from
zero following the previously marked rules. The prior test line
(`tests/e2e/prueba-actos/`, killed writer's T1 script commit `ffc b0f5`) is
NOT a base to retouch: facts/locators may be recovered from git history,
prose must be newly written. No peeking at deleted short-test scripts for
lines to reuse.

## Rules in force

- **Anatomy (verified research 2026-12-16):** 0–5s in-scene image + anchor
  fact · 5–15s question lock (statable, unanswerable) · 15–30s promise
  delivered + loop opened · 30–60s first local payoff + escalation ·
  60s→exit sell-straight escalation ending on unresolved button into
  Act 1. Total prologue ≈10% of a 27–30 min chapter = **2.7–3.2 min
  delivered**; hook beat carries first 30s, lock by ~15s (channel contract).
- **Sell the myth straight:** vampiresa/monster at full strength, no
  per-line «es un cuento» hedges, no victim-lament dilution, no core-mystery
  payoff (numbers truth, bath truth, conspiracy all reserved for later acts).
- **Tone:** raw, strong, irony on the surface (never toward victims —
  pity/respect in one clean stroke if a victim beat lands); epic, not
  tragic; just punishment said plainly where the legend already carries it.
- **Prose:** plain platform language, common-frequency words (no rare/
  archaic vocabulary; unavoidable term glossed in-line plainly), short
  spoken sentences, no digits in narration text (dates live in banners).

## Tasks

- [x] **T1 — Fresh prologue script.** `tests/e2e/prueba-prologo/segmented.yaml`
  + `lines.yaml` + `brief.md`: ~18–24 lines sized by segmenter formula at
  articulation 152 to land 2.7–3.2 min delivered (show math; words ≈400–480).
  Facts only from recovered locators (git history of the deleted
  full-chapter-bathory `source_index` — cite claim ids in brief; legend
  content needs no locator, record claims do). Every line: scene function
  (hook/escalation per scenes.md), ramp-valid emotion intent (Δ≤0.25, caps),
  music{type,mood}, visual{shot,banner,ticker} with the dictum dates
  (1610 etc.) as banner/ticker data. Opening hook: prologue hook `high`,
  first two sentences carry a located fact, no verdict/thesis/method.
- [x] **T2 — Narration only.** guion.py → wired IndexTTS fragments+join
  (env per P1 wiring; GPU snapshots; never kill; poll ≤15min if <2.5G free
  else report blocked) → `evidence/prologo-limpio.wav`. No music/images/render.
- [x] **T3 — Measure + close.** Duration vs estimate, ASR coverage whole
  (index venv faster-whisper small es), F0 spot (hook line vs bridge exit),
  pause stats. README in evidence dir: second-by-second anatomy map
  (which line sits in 0–5/5–15/15–30/30–60/exit), verdict PENDING OPERATOR.
  Suite green (no unit changes expected), validate OK, local commits only.
- [x] **T4 — Music examples (follow-up).** Regenerate 4 ACE cues at 90 s
  (operator spec ≥90 s; ACE duration range 10–600 s) under the same 90 s
  narration excerpt (`evidence/ejemplos/`); seamless (cue length =
  excerpt — one `-stream_loop` pass, no seam). Loudness-match each to
  −18 LUFS pre-duck, mix via `tools/music_mix.py --duck-db 8
  --duck-attack-ms 15 --duck-release-ms 600`; per-example integrated/TP +
  first-5 s RMS + duration; ASR spot on B; README addendum; verdict
  PENDING OPERATOR (A/B/C/D or hybrid).
- [x] **T4-E — Example E (operator hybrid follow-up).** Operator picked a
  HYBRID of B (epic medieval strong) + C (tension ostinato); one FRESH 90 s
  ACE cue (seed 5505) whose caption fuses both mechanisms (no amix of the
  B/C wavs — different structures produce mud). Same −18 LUFS pre-duck +
  `music_mix.py --duck-db 8` pipeline; ASR intelligibility spot on E; README
  addendum + cues.json.
- [x] **T4-F — Example F (operator epic-tense non-medieval follow-up).**
  After listening to E, the operator's new direction: EPIC but TENSE,
  explicitly NOT medieval — strip all medieval instrumentation (no
  hurdy-gurdy, no frame drums/taiko medieval, no wordless male-choir
  drone), keep the accelerating-pressure idea fused with epic orchestral
  tension. One FRESH 90 s ACE cue (seed 6606) with an explicit
  no-medieval/no-folk negative in the caption. Same pipeline as A–E; ASR
  intelligibility spot on F must stay ≥90% at duck 8; README addendum +
  cues.json (A–F). Supersedes medieval E/B per operator.
- [x] **T4-G — Example G (operator refined epic-strident-emotional
  follow-up).** After listening to F, the operator's refined direction: the
  songs must be **EPIC, STRIDENT, STRIKING — and must influence emotions**,
  not just tense background — music that pierces, grabs attention and moves
  the chest. Still non-medieval, building on F's orchestral-tension base.
  One FRESH 90 s ACE cue (seed 7707) whose caption adds piercing high-string
  accents + staccato swells, a crying solo cello/violin melodic motif that
  leads and soars (emotional lead), whisper-to-fortissimo dynamic swings,
  bold brass fanfare stabs, cinematic percussion and rising dissonant
  emotional tension, with F's no-medieval/no-folk negative. Same pipeline as
  A–F; ASR intelligibility spot on G must stay ≥90% at duck 8 (note if the
  louder/more present bed costs intelligibility vs F's 97.7%); README
  addendum + cues.json (A–G).

## Verification evidence

- T1 (fresh script): 23 lines, 417 words; estimate 417/152×60 + Σ18.4 s
  pauses = 183.0 s (3.05 min, window 2.7–3.2). `narration_lint` 0
  violations; ramp max Δ 0.15. Locators recovered from
  `09ca857:.../segmented.yaml` source_index only (13 claim ids cited in
  `tests/e2e/prueba-prologo/brief.md`); no prior prose reused.
- T2 (narration): guion exit 0 (`storyteller-grave`); voice-forge doctor
  verified indextts; up/warm (host 5258 MiB) → render --fragments --trim
  (23 fragments, 159.9 s speech) → join → `evidence/prologo-limpio.wav`
  177.7 s; down restored GPU to pre-run 422 MiB used. No unrelated
  process touched.
- T3 (measure + docs): ffprobe 177.694 s, pcm_s16le 48 kHz mono,
  17,058,730 bytes. ASR faster-whisper small es (CPU int8 via IndexTTS
  venv; CUDA failed on missing libcublas) coverage 407/417 = 97.6%,
  exit line heard verbatim. F0 pyin: hook 90.1 Hz, peak (line 19,
  angry 0.38) 120.3 Hz, exit 92.8 Hz. Pause stats: Σ18,400 ms,
  min 600 / max 1200 ms. Anatomy map + verdict PENDING OPERATOR in
  `tests/e2e/prueba-prologo/README.md`.
- Suite: `python3 -m unittest discover -s tests` → Ran 223 tests, OK —
  unchanged with and without this work (the brief's "234" predates the
  lock-retirement commit `b073465`; baseline verified by rerunning
  without the new directory). `tools/validate.py pasado-oscuro` OK.

## Next step

Operator reviews prologue script+voice and the seven music-bed directions
(`tests/e2e/prueba-prologo/`; music examples in `evidence/ejemplos/`, the
operator-chosen HYBRID delivered as example E — seed 5505, fusing B+C
mechanisms — the operator's epic-tense non-medieval direction as example F —
seed 6606, superseding the medieval beds E/B per operator — and the
operator's refined EPIC-STRIDENT-STRIKING-EMOTIONAL direction as example G —
seed 7707, building on F's base). Verdict PENDING OPERATOR: confirm G on the
listening pass (or send it back for a tweak); acts and any full composition
follow only on that confirmation.

## Music examples pass (2026-12-16, follow-up)

Operator verdict on T1–T3: narration improved and usable; missing piece
was background music. This pass delivers music examples only — no
composition/video.

Regeneration note: a parallel writer had left four cues at 60 s (the
reference pattern's default), which `tools/music_mix.py` hard-loops
(`-stream_loop`) so a third of the 90 s excerpt repeated with a seam at
60 s. ACE's duration range is 10–600 s, so this pass regenerates at the
operator-specified ≥90 s (= 90 s) — seamless, one pass.

- Excerpt: `evidence/ejemplos/narracion-90s.wav` = prologo-limpio.wav
  span 0.000–90.000 s (`ffmpeg -t 90`; 8,640,078 B; line 13 starts at
  89.4 s so its first ~0.6 s is the excerpt tail). Also re-derived
  byte-exact (90.000 s / 8,640,078 B) here after a cleanup glob caught it.
- Cues: 4 fresh ACE-Step 1.5 cues, 90 s each, instrumental
  (`[Instrumental]`; pt backend + offload, serial, seeds A 1101 / B 2202 /
  C 3303 / D 4404) via `tests/e2e/prueba-prologo/genera_ejemplos.py`
  (`duration=90`) — gen 10.7/9.2/9.2/9.2 s, peak VRAM 5.78 GB, GPU
  restored to the pre-run 424 MiB. Captions + seeds in
  `evidence/ejemplos/cues.json` and the README addendum. Raw cues kept in
  `evidence/ejemplos/cues/*-raw.wav`.
- Mixes: cues loudness-matched pre-duck to −18 LUFS (constant gain:
  A −3.93, B −4.36, C −2.02, D −0.97 dB), then `tools/music_mix.py
  --duck-db 8 --duck-attack-ms 15 --duck-release-ms 600` under the same
  90 s excerpt → `evidence/ejemplos/{A-terror,B-epica-medieval,
  C-tension-ostinato,D-ambient-oscuro}.wav`, all 90.000 s stereo, no
  seam. Integrated/TP: A −18.00/−4.08, B −18.01/−3.90, C −18.01/−3.52,
  D −17.99/−1.85.
- Intelligibility spot (B, 8 dB duck): faster-whisper `small` `es` CPU
  int8 ASR coverage 207/217 = 95.4% vs lines 1–12 (misses are ASR
  date-normalisation / proper-name artefacts, not masked words).
- Full stats table: `tests/e2e/prueba-prologo/README.md` § "Music
  examples (operator choice)". Verdict PENDING OPERATOR (A/B/C/D or
  hybrid); acts and any full composition follow only on that choice.
- Suite: `python3 -m unittest discover -s tests` → Ran 223 tests, OK —
  unchanged with this pass (no unit changes).

### Example E — operator hybrid B+C (2026-12-16, follow-up)

Operator chose a HYBRID of example B (epic medieval strong) + C (tension
ostinato) as the prologue's background-music direction. E is ONE fresh ACE
cue, not an amix of the B/C wavs (different structures → mud): the fused
mechanisms are baked into a single generation via a combined caption.

- Generator: `tests/e2e/prueba-prologo/genera_ejemplo_e.py` — same pipeline
  as A–D (pt backend + CPU offload, ACESTEP_CHECKPOINTS_DIR set, single cue
  generated serially). Gen 10.4 s; peak VRAM max 5.62 GB (offload held it
  under the 8 GB card); GPU back to the pre-run 424 MiB after the process
  exited; no unrelated process touched (kwin/plasmashell/mpv unchanged).
  Caption logged verbatim; cues.json updated (A–E), seed recorded 5505.
- Seed 5505 / 96 bpm / E minor / 90 s (ACE duration range 10–600 s, seamless —
  one `-stream_loop` pass, no seam).
- Raw cue `evidence/ejemplos/cues/E-hibrido-bc-raw.wav` (90.000 s, 17,280,078 B):
  integrated −13.44 LUFS / TP −0.95 dBTP; loudness-matched −4.56 dB to −18
  LUFS pre-duck; first-5 s RMS raw→after-gain −26.98→−31.54 dBFS (opens on
  the accelerating ostinato, drums/choir build on top — "building pressure").
- Mix `evidence/ejemplos/E-hibrido-bc.wav` (`tools/music_mix.py --duck-db 8
  --duck-attack-ms 15 --duck-release-ms 600`): mix exit 0, was −18.00 LUFS /
  TP −3.71 dBTP; final **−18.00 LUFS / −3.71 dBTP**, 90.000 s, stereo 48 kHz,
  17,280,078 B.
- Intelligibility spot (E, 8 dB duck): faster-whisper `small` `es` via the
  IndexTTS venv — CUDA attempted first, failed (`libcublas.so.12` missing),
  stated honestly as **CPU int8**. Whole 90 s excerpt scored vs lines 1–12
  (217 words): **214/217 = 98.6%** ≥ B's 95.4%, ≥ 90% floor. Misses are ASR
  artefacts (Csejte, «no saldrá»→«nos saldrá», Él→El), not masked speech —
  the ostinato+choir density under duck 8 does not cost intelligibility.
  Transcript `evidence/ejemplos/asr-E.txt`; measurements
  `evidence/ejemplos/measure_E.json`.
- Verdict: E = operator-selected HYBRID direction; **PENDING OPERATOR** on
  the listening pass (confirm E or send back for a tweak); no
  composition/video this pass.

### Example F — operator epic-tense NON-medieval direction (2026-12-16, follow-up)

After listening to E, the operator's new direction: **epic but tense, NOT
medieval** — strip ALL medieval instrumentation (no hurdy-gurdy, no frame
drums/taiko medieval, no wordless male-choir drone) and keep the
accelerating-pressure idea fused with epic orchestral tension. Per the
operator this direction supersedes the medieval beds (E, and B by
extension). F is ONE fresh ACE cue, not a re-edit of E.

- Generator: `tests/e2e/prueba-prologo/genera_ejemplo_f.py` — same pipeline
  as A–E (pt backend + CPU offload, ACESTEP_CHECKPOINTS_DIR set, single cue
  generated serially). Gen 12.0 s; peak VRAM max 5.62 GB (offload held it
  under the 8 GB card); GPU back to the pre-run 440 MiB after the process
  exited; no unrelated process touched (kwin/plasmashell/chrome/mpv
  unchanged). Caption logged verbatim in `evidence/ejemplos/gen-F.log`;
  cues.json updated (A–F), seed recorded 6606.
- Caption (verbatim, also in cues.json + README): "epic cinematic
  orchestral tension underscore, low string ostinato building and
  accelerating like a heartbeat pulse, deep brass swells, cinematic
  percussion hits, rising dissonant tension, sparse low piano notes, dark
  epic pressure, strong from the first second, instrumental background
  music, no lyrics, no vocals, no medieval instruments, no hurdy-gurdy, no
  folk instruments".
- Seed 6606 / 92 bpm / D minor / 90 s (ACE duration range 10–600 s,
  seamless — one `-stream_loop` pass, no seam).
- Raw cue `evidence/ejemplos/cues/F-epica-tensa-raw.wav` (90.000 s,
  17,280,078 B): integrated −15.67 LUFS / TP −1.00 dBTP; loudness-matched
  −2.33 dB to −18 LUFS pre-duck; first-5 s RMS raw→after-gain −23.98→−26.31
  dBFS (opens strong from second one — closest attack of the six after
  A/B; the ostinato is already driving under brass/percussion from the
  head, matching the "strong from the first second" intent).
- Mix `evidence/ejemplos/F-epica-tensa.wav` (`tools/music_mix.py --duck-db 8
  --duck-attack-ms 15 --duck-release-ms 600`): mix exit 0, was −17.87 LUFS /
  TP −3.96 dBTP; final **−18.00 LUFS / −4.09 dBTP**, 90.000 s, stereo
  48 kHz pcm_s16le, 17,280,078 B.
- Intelligibility spot (F, 8 dB duck): faster-whisper `small` `es` via the
  IndexTTS venv — CUDA attempted first, failed (`libcublas.so.12` missing),
  stated honestly as **CPU int8**. Whole 90 s excerpt scored vs lines 1–12
  (217 words): **212/217 = 97.7%** ≥ 90% floor (B 95.4%, E 98.6%). Misses
  are ASR artefacts (Csejte, «no saldrá»→«nos saldrá», Él→El, murió→murio,
  viuda lost to an alignment gap though it IS heard in the transcript), not
  masked speech — the orchestral-tension density under duck 8 does not cost
  intelligibility. Transcript `evidence/ejemplos/asr-F.txt`; measurements
  `evidence/ejemplos/measure_F.json`.
- Verdict: F = operator's NEW epic-tense non-medieval direction (supersedes
  medieval E/B per operator); **PENDING OPERATOR** on the listening pass
  (confirm F or send back for a tweak); no composition/video this pass.
- Suite: `python3 -m unittest discover -s tests` → Ran 223 tests, OK —
  unchanged (no unit changes).

### Example G — operator refined epic-strident-emotional direction (2026-12-16, follow-up)

After listening to F, the operator's refined direction: the songs must be
**EPIC, STRIDENT, STRIKING — and must influence EMOTIONS**, not just tense
background — music that pierces, grabs attention and moves the chest. Still
non-medieval, building on F's orchestral-tension base. G is ONE fresh ACE
cue, not a re-edit of F.

- Generator: `tests/e2e/prueba-prologo/genera_ejemplo_g.py` — same pipeline
  as A–F (pt backend + CPU offload, ACESTEP_CHECKPOINTS_DIR set, single cue
  generated serially). Gen 12.6 s; peak VRAM max 5.62 GB (offload held it
  under the 8 GB card); GPU back to the pre-run 424 MiB after the process
  exited (only kwin/plasmashell/mpv on the card, untouched); no unrelated
  process touched. Caption logged verbatim in
  `evidence/ejemplos/gen-G.log`; cues.json updated (A–G), seed recorded
  7707.
- Caption (verbatim, also in cues.json + README): "epic strident striking
  emotional cinematic underscore, piercing high string accents and staccato
  swells, a crying solo cello and violin melodic motif that leads and soars
  with raw emotion, dramatic dynamic swings from whisper quiet to huge
  fortissimo peaks, bold brass fanfare stabs, cinematic percussion hits,
  rising dissonant emotional tension, strong from the first second,
  instrumental background music, no lyrics, no vocals, no medieval
  instruments, no hurdy-gurdy, no folk instruments".
- Seed 7707 / 96 bpm / D minor / 90 s (ACE duration range 10–600 s,
  seamless — one `-stream_loop` pass, no seam).
- Raw cue `evidence/ejemplos/cues/G-epica-estridente-raw.wav` (90.000 s,
  17,280,078 B): integrated −12.78 LUFS / TP −1.00 dBTP (the loudest raw
  bed of the seven); loudness-matched −5.22 dB to −18 LUFS pre-duck;
  first-5 s RMS raw→after-gain −20.05→−25.27 dBFS (opens strong from second
  one — third-strongest head of the seven after A/B, ahead of F; the raw
  head is the second-loudest after A, matching "strong from the first
  second" + epic-strident intent).
- Mix `evidence/ejemplos/G-epica-estridente.wav` (`tools/music_mix.py
  --duck-db 8 --duck-attack-ms 15 --duck-release-ms 600`): mix exit 0, was
  −17.96 LUFS / TP −3.95 dBTP; final **−18.00 LUFS / −3.99 dBTP**, 90.000 s,
  stereo 48 kHz pcm_s16le, 17,280,078 B.
- Intelligibility spot (G, 8 dB duck): faster-whisper `small` `es` via the
  IndexTTS venv — CUDA attempted first, failed (`libcublas.so.12` missing),
  stated honestly as **CPU int8**. Whole 90 s excerpt scored vs lines 1–12
  (217 words): **207/217 = 95.4%** ≥ 90% floor (B 95.4%, E 98.6%, F 97.7%).
  The ten misses are ASR-side artefacts, not masked speech — six are the
  date digit-normalisation B also shows ("mil seiscientos diez"→«1610», "mil
  seiscientos cuatro"→«1604»), plus Csejte→«7», Él→`El`, «no saldrá»→«nos
  saldrá», and «Viuda»→«Vuda» at line 11's head (the word IS heard at line
  10: «quedó viuda»). G is the loudest/most present bed so far and lands 2.3
  points under F's 97.7% — at B's 95.4%, above the floor — so the strident
  peaks do not measurably cost intelligibility at duck 8; the delta vs F is
  noted for the ear (the whisper-to-fortissimo swings are what the listening
  pass must judge). Transcript `evidence/ejemplos/asr-G.txt`; measurements
  `evidence/ejemplos/measure_G.json`.
- Verdict: G = operator's refined EPIC-STRIDENT-STRIKING-EMOTIONAL direction
  (building on F, still non-medieval); **PENDING OPERATOR** on the listening
  pass (confirm G or send back for a tweak); the emotional-lead motif is
  caption intent — the ear verifies it; no composition/video this pass.
- Suite: `python3 -m unittest discover -s tests` → Ran 223 tests, OK —
  unchanged (no unit changes).

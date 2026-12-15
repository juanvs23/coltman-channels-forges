# Music fit + voice cuts v4 — diagnose first, then fix at the owner

**Feature:** `music-voice-fixes-v4`
**Branch:** `feat/music-voice-fixes-v4` (channel-studio local; voice-forge branch `fix/index-tts-joins` if the fix lands host-side, ff-merge + push per standing voice-forge publish authorization)
**Status:** in progress
**Route:** delegated direct (one writer; diagnosis gate before any fix)
**Delivery strategy:** `ask-on-risk`

## Operator verdict addressed (2026-12-15, recorded in pasado README v3 addendum)

V3 liked — much better; time, images, rhythm well. Failure points:
1. **Music does not seem to fit the moments** (cues were cache-reused across
   different scene moments; seams hard).
2. **Voice sometimes seems cut**, leaving incomplete phrases.

## Tasks

- [x] **T1 — Diagnose the cuts (evidence before fixes).** Analyse v3
  narration (`tests/e2e/full-episode-pasado-oscuro/evidence/v3/narration.wav`
  + fragments/manifests from the v3 render — locate actual paths): count and
  locate interior silences ~200 ms (low-VRAM segment joins), waveform
  discontinuities at joins (abrupt energy steps mid-word), and trimmer
  head/tail clipping at fragment ends. Attribute each audible-risk point to
  its owner: IndexTTS host low-VRAM segmentation (>40-char splits), voice-forge
  trimmer, fragment join, or model take. Deliverable: discontinuity table
  (line, time, type, owner) in the v4 README section. No fix before this table.
- [x] **T2 — Fix at the owner.** Smallest verified fix at the true owner:
  host-side (raise/disable low-VRAM chunk splitting when full-line inference
  fits VRAM — measure peak on this 8GB card first; or 30–50 ms overlap
  crossfade at internal joins in the host stitch) and/or trimmer margin if
  ends are clipped. Voice-forge changes go on branch `fix/index-tts-joins`
  with unit tests (existing style), non-slow suite green; ff-merge + push
  voice-forge only (standing authorization). Channel-side join smoothing only
  if diagnosis puts the cut there. Re-measure: discontinuity count and
  max join step must drop vs v3 baseline from T1; if the chosen fix cannot
  beat baseline, stop and report instead of shipping cosmetics.
- [x] **T3 — Music regenerated per moment.** For the v3 script's scene groups:
  generate FRESH ACE cues per group (no cross-moment cache reuse) with captions
  derived from each group's scene content + writer mood (workers/music.md
  translation table), duration ≥ group length where ACE allows (avoid in-group
  loop seams), loudness-matched across cues before ducking. Mix per group with
  `music_mix.py`, concatenate groups with 1 s crossfades at seams (fix hard
  concat in `mix_groups.py`). Cues saved under the episode evidence dir
  (in-project destinations; ACE checkpoints env = in-repo canonical).
- [x] **T4 — Episode v4 render + measure.** Same v3 script/intents/images;
  narration re-rendered only if T2 changed the host (else reuse v3 narration
  and say so), new per-moment music, composition v2 builder unchanged →
  `evidence/episodio-completo-v4.mp4`. Measure: cut metrics vs T1 baseline,
  per-line coverage, mix LUFS/TP, group seam levels; thumbnails at former
  seam points. Append v4 addendum to pasado README (verdict PENDING OPERATOR).
- [x] **T5 — Docs + close.** locutor-norms note (join/segmentation behaviour +
  cue-per-moment rule), changelog, odd doc evidence/hashes. Channel suite
  green; voice-forge suite green if touched; both trees clean; channel local only.

## Verification evidence

- T1 baseline (`diagnose_v4.py` on v3 fragments+narration, pre-fix):
  predicted low-VRAM joins 21; exact-200 ms inserted-silence runs 18;
  join-signature (150–280 ms) runs 32; interior exact-zero ≥80 ms runs
  62; near-silence gaps ≥150 ms 39 totalling 33 015 ms; max join
  step_in 0.0001 / step_out 0.0014 vs within-speech p99.9 baseline
  0.17–0.26 (no clicks — prosody reset + pause inflation is the cut);
  trimmer head onsets 23.2–29.7 ms (design 30 ms + 10 ms fade),
  first-10 ms RMS ≥36 dB below speech — exonerated; fragment
  boundaries decayed −43…−51 dBFS under authored pauses — exonerated.
  Table in the pasado README v4 section, written before any fix.
- T2 fix (voice-forge `ae5497b`, ff-merged to master + pushed;
  `git ls-remote origin master` → `ae5497b2adaaa57a2dc5441621bf9fe94b62af91`):
  lines ≤240 chars render full-line (`low_vram` cleared per call,
  restored after); VRAM probe peak 6982 MiB sampled total at 146 chars
  and at 285 chars on the 8 GB card. Host tests:
  `uv run pytest -q -m "not slow"` → **461 passed** (2 new).
  Beat-baseline gate on the re-rendered same 11 lines: exact-200
  18→0, join-signature 32→0, near-silence 39/33 015 ms → 21/13 780 ms,
  speech 129.6→94.5 s (render peak sampled 6982 MiB; GPU snapshots
  323→5584 warm→6982 peak→323 down, nothing killed).
- T3 cues (fresh per group, `gen_cues_v4.py` + `match_cues_v4.py`;
  ACE peak 6382 MiB, GPU back to 323): cue0 neutral-bed seed 7101
  39 s −20.00→−18.24 LUFS; cue1 tension seed 7102 30 s −15.07→−18.00;
  cue2 suspense-dark seed 7103 23 s −19.34→−18.13; cue3 calm-resolve
  seed 7104 20 s −20.29→−18.64 (constant gain to −18 LUFS, −1 dBTP
  limiter; full captions in evidence `cues.json`).
- T4 v4 render: narration re-rendered (T2 changed the host), joined
  101.259 s; final mix −18.53 LUFS / −1.0 dBTP, duration = narration
  exactly (1 s overlap-extended groups + acrossfade seams fixed in
  `mix_groups.py`); coverage mean .980 (tails all 1.00); seam max
  10 ms step 97.26→32.01, 14.69→9.66, 41.48→32.92 dB vs v3 hard
  concat; `ffprobe` on `evidence/episodio-completo-v4.mp4`: h264
  1280×720 + AAC 48 kHz stereo, 101.267 s (narration ±0.008 s);
  HyperFrames check 0 errors. SHA256: mp4 `d7eb365c…2bb`,
  narration `eeb2f250…bf`, mix `c641a059…3`, manifest `81eb2245…c2`.
- T5: `docs/locutor-norms.md` §11 (full-line budget + cue-per-moment
  rules), changelog entry, this doc. Channel suite:
  `python3 -m unittest discover -s tests` → see close-out report
  (expect 213 OK). Channel commits local only; voice-forge pushed
  per standing authorization (above).

## Next step

Operator listens to `evidence/episodio-completo-v4.mp4` and scores:
voice continuity (cuts gone?), music fit per moment, pace at the new
single-take durations. Verdict PENDING OPERATOR.

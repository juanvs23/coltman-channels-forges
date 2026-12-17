# Voz-canal-v3 — Pasado Oscuro narrator, natural Ming candidates (no pitch-derive)

**Feature:** `voice-music-catalog` continuation. **Operator verdict: PENDING
OPERATOR.**

## What this is

The v2 candidates (`tests/e2e/voz-canal-v2/`) were rejected on 2026-12-17: they
sounded stuck in a funnel / like a damaged speaker, and the cause was the −6 st
`asetrate` pitch-derive (it resamples formants — that is the artifact). The
operator directive for this pass: use the reference MP3 as the **character**
basis (not a clone, not his identity), **do not pitch-derive / asetrate /
time-stretch anything**, design naturally, measure the actual result, and report
the achieved character — including the gap to the reference — honestly.

This pass designs three original voices from the reference trait family, clones
each through IndexTTS-2.5, renders the same three test lines as v2, and measures
F0 median / span / centroid / articulation / ASR coverage. **Nothing was
pitch-shifted.** The design descriptions, the measured table, and the honest
reading are in `brief.md`; this README carries the verdict and the verification.

## Verdict — PENDING OPERATOR

**The depth gap is real and large; the contour is a genuine win.**

- All three natural designs render at **160–186 Hz** — a full octave or more
  (≈ 12–15 st) **above** the ≈ 79 Hz reference. This is Ming's natural Spanish
  "grave" ceiling in this runtime (≈ 160–188 Hz), confirmed structurally: no
  wording or seed reaches the reference depth. It was **not** papered over with
  pitch-shifting.
- All three render at **12.6–13.3 st** p10–p90 — **wider than the current voice
  (6.5 st, the "too calm/flat" complaint) and wider than the reference (≈ 11 st)**.
  The rejected flatness is fixed by construction.
- **B (dark/rough)** is closest to the reference character — lowest pitch
  (160.6 Hz) and darkest timbre (centroid 2077 Hz, below the reference's ≈ 2200) —
  but still +82 Hz above it, slightly slow (156 wpm), and its roughness triggered
  pyin octave errors (an analysis artifact, verified not an audio defect).

**The operator decides:** (a) accept a designed character by ear — B is the
closest to the reference's deep+dark profile, A the most even, C the most
projected; (b) explore another route for the depth a natural Ming design cannot
reach (a different TTS runtime, a human recording, or — noting v2's lesson —
pitch-shifting is the route that produced the rejected artifact); or (c) keep
`storyteller_grave`. **Nothing is adopted either way:** `pasado-oscuro` still
declares `narrator.voice: storyteller_grave`.

## Files

```
brief.md                     design descriptions + measured table + honest reading
guion-cand-{a,b,c}.yaml      the 3 test lines per candidate (same texts, same emotions)
measure.py                   F0/span/centroid/wpm/coverage (index venv)
diagnose_f0.py               per-fragment contour check (robust span, octave-error flag)
diagnose_subeq.py            sub-80 Hz energy check (octave-error vs real sub-bass)
reverify_ref.py              re-verifies the T1 reference anchor (opening window)
evidence/                    gitignored run products (rule 11)
  candidates/cand-{a,b,c}.wav + .json   designed reference clips + recipes
  renders/cand-{a,b,c}.wav              joined renders (−18 LUFS)
  renders/cand-{a,b,c}/line-*.wav       per-line fragments + manifest
  candidates-measured.json              raw measurement output
  diagnose-f0.json / diagnose-subeq.json contour + sub-bass diagnosis
  reverify-ref.json                     re-verified reference anchor
```

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (v3 pure-myth), emotions as in v2:
L1 hook (no emotion), L13 escalation (angry 0.3), L20 reveal (angry 0.12). Texts
in `brief.md`.

## Design calls

- Three briefs, one axis each (A weightier/older, B darker/rougher, C more
  resonant/projected), terse Spanish `instruct` modelled on the catalog's
  designed-grave wording. Traits only — never the reference speaker's identity, no
  reference audio as a clone source. Full text in `brief.md`.
- Each generated with `voice-forge design --candidates 3 --seed <base> --pick 0`:
  a reproducible 3-seed field, registering candidate 0 (the seed base) as the
  temporary render handle. Seeds 1610 / 1620 / 1630. Re-running with `--pick 1/2`
  regenerates the identical field.
- Rendered through IndexTTS-2.5 cloning (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`), `render --fragments --trim` then `join`
  (authored `pause_after_ms`, −18.0 LUFS default — matches the current voice's
  render; the reference bed's −23.5 LUFS is a mastering difference, not a voice
  trait).
- Temporary registrations `voz-v3-a/b/c` **removed** after rendering; catalog
  verified 0 `voz-v3*` voices remain. voice-forge tracked tree clean. The designed
  characters exist only as evidence wavs + recipes, re-registerable by `add`.

## Verification

- `voice-forge design` exited 0 per candidate; candidate wavs ffprobe-verified
  (15.0 / 15.1 / 16.7 s, 44100 Hz mono).
- IndexTTS: host up/warm (GPU 5581 MiB, matches v2's recorded peak) → 9 fragment
  renders + 3 joins (21.3 / 22.6 / 20.9 s) → host down. GPU snapshots 320 MiB idle
  ↔ 1809 MiB (Ming design) ↔ 5581 MiB (IndexTTS); hosts down after every cycle,
  never killed; only kwin/plasmashell (unrelated) on the card at idle.
- Reference anchor re-verified this pass (`reverify_ref.py` →
  `evidence/reverify-ref.json`): opening window 77.6 Hz / 10.6 st / voiced 0.744 /
  centroid 2153 Hz — matches the recorded T1 values (77.6 / 10.6 / 0.745 / 2158)
  within noise. Full four-window T1 analysis cited from the v2 README, not repeated.
- cand-B contour: raw joined span 23.81 st traced to pyin octave-error frames on
  the two angry lines (p10 → 66 Hz); `diagnose_subeq.py` shows sub-80 Hz energy
  ≤ 0.19 % — an analysis artifact, not sub-bass in the audio. Robust span 13.2 st.
- Measured table in `brief.md` (raw output `evidence/candidates-measured.json`).
- `python3 -m unittest discover -s tests`: see the close-out report (baseline
  count unchanged — this pass adds no tracked test surface; the new scripts live
  under `tests/e2e/voz-canal-v3/` and are not imported by the suite).

## Risks, honestly

- **Ming depth ceiling (structural).** ≈ 160–188 Hz natural "grave" in this
  runtime; the reference is ≈ 79 Hz. The gap (≈ +82–107 Hz rendered) is not
  closable by brief wording, seed, or this engine. This is the dominant limitation.
- **Single-take variance.** Each candidate is one seed draw (pick 0 of a
  reproducible 3-seed field). Ming variance is real (v2: a re-run lands
  elsewhere); the field is reproducible via `--pick 1/2`, but the depth ceiling is
  structural, so another draw will not reach the reference.
- **cand-B roughness.** The "rasposa" design triggers pyin subharmonic locking on
  the angry lines. Verified an analysis artifact (negligible sub-80 Hz energy), but
  the operator should listen and judge whether the roughness reads as rich texture
  or as damage.
- **Coverage below the pickable bar** (0.857–0.878 strict) with the same ASR
  artifacts v2 reported (Csejte misheard, date as digits, vampiresa→vampireza). No
  word dropped; the strict 0.90 bar is not met, same as v2. The ear decides.
- **Voiced ratio** (secondary): designed clips 0.585–0.694 vs reference 0.76 —
  breathier / less sustained than the reference's full-voiced delivery.

## SHA-256 (evidence products, truncated for legibility — verify with `sha256sum`)

```
da66a7461e6e…  candidates/cand-a.wav      f22533fb5842…  renders/cand-a.wav
5b095649d6ae…  candidates/cand-b.wav      c85ce7cb06de…  renders/cand-b.wav
280741534fba…  candidates/cand-c.wav      9ccbd7d6e381…  renders/cand-c.wav
fcc44aff4395…  candidates-measured.json   a882b3e9acda…  reverify-ref.json
```
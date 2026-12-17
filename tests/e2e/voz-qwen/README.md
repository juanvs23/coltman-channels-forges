# Voz-qwen — Pasado Oscuro narrator: Qwen3-TTS VoiceDesign feasibility pass

**Feature:** `voice-music-catalog` continuation. **Operator verdict: PENDING
OPERATOR.** **Nothing adopted:** `pasado-oscuro` still declares its current
narrator voice (`storyteller_grave`).

## What this is

v2/v3 (`tests/e2e/voz-canal-v2/`, `tests/e2e/voz-canal-v3/`) established the
dominant limitation of the Ming design route: its natural Spanish "grave" ceiling
is ≈ 160–188 Hz, a full octave+ (≈ +82–107 Hz) above the ≈ 79 Hz reference
character, unreachable by brief wording or seed. This pass tests the alternative
design model named in the task: **Qwen3-TTS-12Hz-1.7B-VoiceDesign** (text
description → designed voice sample), feeding its designed samples into
**IndexTTS-2.5** (the narration model — clones a reference, narrates with
emotion). Architecture kept distinct: Qwen designs, IndexTTS narrates. Ming is
the current design model; Qwen is the candidate alternative.

Method, test lines and anchors are identical to v3 (same reference character,
same three test lines, same measurement method) so the only change is the design
model. Design prompts: two are the v3 briefs verbatim (identical condition), one
is an explicit-depth probe (≈ 80–100 Hz target). Full detail in `brief.md`.

## Feasibility verdict — Qwen design WORKS for depth; contour is the new limit

**Does Qwen3-TTS VoiceDesign work here as the design model? Yes for the depth
that killed v2/v3 — with a real trade.**

- **Depth: solved.** Both narrated designs render at **89.6 / 92.8 Hz** median —
  ≈ +2–3 st above the ≈ 79 Hz reference and **deeper than the current
  `storyteller_grave` (94.4 Hz)**. IndexTTS clones the designed depth
  faithfully. Where Ming capped at 160–186 Hz (+82–107 Hz gap), Qwen closes the
  gap to ≈ +11–14 Hz. The v2/v3 dominant limitation is gone on this route.
- **Contour: the new limitation.** Robust spans render at **5.0–5.2 st** —
  narrower than the current voice (6.5 st, the rejected "too calm" flatness),
  the reference (≈ 11 st) and the Ming candidates (12.6–13.3 st) on the same
  lines. The "wide, expressive, never monotone" demand is **not** met in the
  final render. Qwen trades Ming's wide contour for depth.
- **Stability: brief-dependent.** qw-a (weighty/old brief) is stable across
  takes (87.1 → 81.2 Hz design; 89.6 Hz render; pace 172 wpm in the reference
  band). qw-c (explicit "80 a 100 Hz" probe) hit the deepest design (81.7 Hz)
  but drifted to 114.9 Hz on take2 — the numeric clause does not lock pitch —
  and its render is fast (210.8 wpm) and breathy (voiced 0.315).
- **qw-b (dark/rough) failed for Qwen:** 179.2 Hz design (Ming-ceiling zone)
  with the brightest centroid (3202 Hz) — "rasposa" does not translate to
  darkness in this model. Not narrated.

**The operator decides:** (a) accept qw-a by ear as the closest candidate to the
reference profile so far (depth +10.6 Hz, pace on target, but flat contour);
(b) treat this as proof that the design route can reach the depth zone and ask
for a contour fix on top (e.g. design wording weighted to dynamics, or render
direction); (c) keep `storyteller_grave`. **Nothing is adopted either way.**

## Files

```
brief.md                     design prompts + measured tables + honest reading
guion-qw-{a,c}.yaml          the 3 test lines per narrated candidate
measure.py                   F0/span/centroid/wpm/coverage (index venv)
evidence/                    gitignored run products (rule 11)
  designs/qw-{a,b,c}.wav + .recipe.json    designed reference clips (Qwen preview)
  designs/qw-{a,c}-take2.wav + .recipe.json  variance takes
  renders/qw-{a,c}.wav                    joined renders (−18 LUFS)
  renders/qw-{a,c}/line-*.wav + manifest.json  per-line fragments
  candidates-measured.json                raw measurement output
  diagnose-perline-f0.json                per-line contour/emotion-dial check
```

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (v3 pure-myth), emotions as in
v2/v3: L1 hook (no emotion), L13 escalation (angry 0.3), L20 reveal
(angry 0.12). Texts in `brief.md`.

## Design calls

- Three Spanish `instruct` briefs: **qw-a / qw-b = v3 briefs verbatim** (A
  weighty/older, B darker/rougher — identical design-text condition, only the
  design model changes), **qw-c = explicit-depth probe** ("en la zona de 80 a
  100 Hz") replacing v3's C axis, which had raised pitch — the opposite of the
  needed direction. Traits only — never the reference speaker's identity, no
  reference audio as a clone source. Full text in `brief.md`.
- Generated via `voice-forge/engines/qwen_host.py` run **standalone** on port
  8791 (the `qwen` adapter + `indextts` speech engine combination is refused by
  `container.py`; the standalone host sidesteps it without touching the
  adapter), qwen-tts venv python, `HF_HOME` → local cache (no download),
  `POST /design` per brief, `audio_b64` decoded to `evidence/designs/`. The host
  passes **no seed** to the model — variance takes (qw-a/qw-c take2) quantify
  the draw-to-draw spread.
- Narrated through IndexTTS-2.5 cloning (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`), `render --fragments --trim` then `join`
  (authored `pause_after_ms`, −18.0 LUFS default — matches v2/v3 and the current
  voice's render).
- Temporary registrations `voz-qw-a` / `voz-qw-c` **removed** after rendering;
  catalog verified 0 `voz-qw*` voices remain. voice-forge tracked tree clean.

## Verification

- **Gate (model load / host health):** qwen_host.py started standalone →
  `GET /health` → `{"status":"up","device":"NVIDIA GeForce RTX 4060 Laptop GPU"}`;
  `POST /warm {"modes":["design"]}` → `{"loaded":["design"]}` in 16.8 s from the
  cached repo (cache-hit fetch, GPU 4543 MiB). First attempt with
  `HF_HUB_OFFLINE=1` failed (`OfflineModeIsEnabled` — this huggingface_hub build
  verifies the revision via API even with a complete cache); rerun without the
  offline flag resolved entirely from cache (841 it/s fetch = no download).
- `/design` exited 0 per brief (27–34 s each); candidate wavs ffprobe-verified
  (23.0 / 26.2 / 19.0 s, 24000 Hz mono pcm_s16le).
- IndexTTS: host up/warm (GPU 5581 MiB, matches v3's recorded peak) → 6 fragment
  renders + 2 joins (21.1 / 19.2 s) → host down. GPU snapshots 320 MiB idle ↔
  4543 MiB (Qwen design) ↔ 5581 MiB (IndexTTS warm) ↔ 7057 MiB (renders) ↔
  320 MiB idle. Hosts down via `/shutdown` after every cycle, never killed;
  only kwin/plasmashell (unrelated) on the card at idle.
- Reference/current/Ming anchors cited from v2/v3 (not re-measured this pass);
  measured table in `brief.md` (raw output `evidence/candidates-measured.json`,
  per-line contour `evidence/diagnose-perline-f0.json`).
- `python3 -m unittest discover -s tests`: see the close-out report (baseline
  count unchanged — this pass adds no tracked test surface; the new scripts live
  under `tests/e2e/voz-qwen/` and are not imported by the suite).

## Risks, honestly

- **Contour narrowness (structural on this route).** ≈ 5 st rendered span vs the
  reference's ≈ 11 st and Ming's 12.6–13.3 st on the same lines. Depth without
  the wide contour does not answer the full reference character; if the operator
  wants both, the contour must be addressed on top of this route (design wording,
  render direction) — not assumed.
- **Single-take variance.** The host passes no seed; qw-c drifted 81.7 → 114.9 Hz
  between takes (the explicit Hz clause does not lock pitch), qw-a was stable
  (87.1 → 81.2). Any future Qwen pass must generate a small field and pick by
  measurement, as this pass did for the two narrated voices.
- **qw-c breathiness + pace.** Render voiced ratio 0.315 (reference 0.76) and
  210.8 wpm — the deepest draw is also the least sustained and fastest. qw-a is
  the healthier all-rounder.
- **qw-b darkness failure.** The v3 "dark/rough" brief that produced Ming's
  darkest candidate lands shallow (179 Hz) and bright (3202 Hz centroid) on
  Qwen. Brief wording does not transfer between design models 1:1.
- **Coverage below the pickable bar** (0.857 / 0.878 strict) with the same ASR
  artifacts v2/v3 reported (Csejte misheard, date as digits, vampiresa →
  vampireza). No word dropped; the strict 0.90 bar is not met, same as v2/v3.
  The ear decides.
- **Host stability.** The standalone host worked first try after the offline-flag
  fix; it holds one model at a time and its `/design` has no seed parameter —
  reproducibility would need a host change (out of scope here; voice-forge is a
  runtime, nothing there was edited).

## SHA-256 (evidence products, truncated for legibility — verify with `sha256sum`)

```
2463085a96c7a111…  designs/qw-a.wav          85458cd2f2960acd…  designs/qw-a-take2.wav
9e0243f6a3f1e058…  designs/qw-b.wav          d6f168b724ec3d14…  designs/qw-c-take2.wav
f005fb913be815d7…  designs/qw-c.wav          b2b3e5663825ace3…  renders/qw-a.wav
6a853d1b073c4b9e…  renders/qw-c.wav          f610407da8c3f5f6…  candidates-measured.json
4dcddbc18c49a8a1…  diagnose-perline-f0.json
```
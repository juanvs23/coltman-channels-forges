# TTS model prototype — IndexTTS-2.5 emotion + duration under the shared pace benchmark

**Feature:** `tts-model-prototype-index`
**Branch:** `feat/index-prototype` (stacked on `feat/cosy-prototype`)
**Status:** in progress
**Route:** delegated direct (download + isolated env inside voice-forge + GPU render grid +
measurement across two repos)
**Delivery strategy:** `ask-on-risk` (evidence wavs gitignored)
**Receipt-driven development:** off (global)
**TDD:** unresolved; ordinary functional checks required
**Canonical test runner (channel-studio):** `python3 -m unittest discover -s tests`
**Engram mirror:** `odd/tts-model-prototype-index/tasks` (writes currently failing —
retry at close, never block)
**Placement rule (operator):** every project self-contained, each thing in its place —
models in `models/`, engines/envs in `engines/<name>/`, tests/evidence inside the repo
worked on; nothing at disk root or `/tmp` as destination. One entry point, several
models behind it ("cableada"), one connected at a time.

## Objective

Download and benchmark **IndexTTS-2.5** (0.8B) — the candidate with the strongest
local emotion design (`emo_vector` 8 floats incl. melancholic/calm, `emo_alpha`
0–1, separate `emo_audio_prompt`) and generative total-duration control
(`duration_factor` 0.5–2.0, token-budget mechanism) — against the shared pace
benchmark, answering: does emotion audibly move? does duration_factor add pauses
or only stretch? can articulation land in 160–180 wpm?

## License (operator informed 2026-12-13, download authorized for test)

bilibili Model Use License (read in full from upstream repo): free use below
100M MAU / RMB 1B revenue thresholds (a separate licence is required only above
those); obligations that DO apply here: retain copyright notices + agreement copy
in every copy used (3.4b), no use to improve other AI models (3.4c), disclaimer if
distributing derivatives (4.1a), all liability on the user, revocable on breach.
Adoption into voice-forge still needs the operator's explicit waiver decision vs
the repo's Apache/MIT-only rule — this prototype tests, it does not adopt.
Copy the upstream `LICENSE` into the models dir as part of T1.

## Prior candidates (closed)

- F5-Spanish: rejected/deleted (weak speed dial). Chatterbox baseline on these
  lines: 153–175 wpm. CosyVoice3-GGUF (measured 2026-12-13, evidence in
  `tests/e2e/cosy-spanish-prototype/`): speed knob exists but is mel-resize;
  no single speed puts all complete lines in 160–180; L3 truncates at default
  seed; verdict: adoption not recommended. Ear column still pending on both.

## Tasks

- [x] **T1 — Download + isolated env (inside voice-forge).** Done 2026-12-13:
  `IndexTeam/IndexTTS-2.5` rev `c39ce5b…` (not gated), 5,491,182,363 bytes into
  `voice-forge/models/IndexTTS-2.5/` incl. upstream `LICENSE` (10,553 B,
  sha256 `cc7da9ea…a87b`); clone `engines/index-tts/index-tts` @ `d9e41aa`;
  venv `engines/index-tts/venv` (Python 3.10.22, torch 2.8.0+cu128 via
  `UV_PROJECT_ENVIRONMENT` + `uv sync --all-extras`). Aux models in
  `hf_cache/` (~5 GB). Gotcha: upstream `need_proxy()` picked ModelScope
  (crawled 150–700 kB/s); forced `USE_MODELSCOPE=false` (HF) thereafter. Resolve the exact
  official checkpoint repo/files for IndexTTS-2.5 (verify from upstream README:
  HF repo id, file list, sizes, total download). Download into
  `/mnt/1TB/IA/voice-forge/models/IndexTTS-2.5/` (+ upstream `LICENSE` copied
  alongside, per 3.4b). Create venv at `/mnt/1TB/IA/voice-forge/engines/index-tts/venv`
  (uv, pinned; never voice-forge core venv). Record versions, sizes, and the
  checkpoint layout. Check: weights present, `LICENSE` present in models dir.
- [x] **T2 — Invocation discovery + smoke.** Done: contract quoted in README
  (`infer_v2_5.py:77-80,506-509,583-617,763-764,829`; no transcript arg —
  engine truncates ref to first 15 s itself; 22.05 kHz mono out; sad =
  vector index 2; duration applied pre-CFM). Smoke L1 ASR-verbatim
  (coverage 1.00), 20.2 s/cell. GPU freed on its own before smoke 2
  (7,541 MiB free); no occupant ever signalled. From upstream code: exact API for
  zero-shot cloning (reference wav + transcript?), `emo_vector`/`emo_alpha`/
  `emo_audio_prompt` semantics, `duration_factor` application point, device/dtype
  options, output sample rate. Smoke: 1 line cloning `storyteller-grave` ref
  (clip + derived transcript, derived inside the test evidence dir), ASR-verbatim.
  VRAM snapshot before/during/after. GPU occupant rule: never kill processes;
  if free VRAM < ~2.5G, poll every ~2 min up to ~15 min; still occupied → finish
  T1, write partial evidence (setup done, renders blocked on GPU), report.
  Check: smoke wav non-silent + ASR coverage ≥0.85, or documented GPU block.
- [x] **T3 — Render grid (reduced, one-factor-at-a-time).** Done: 12 cells +
  L3@d0.8 (best/fastest cell) = 13 renders, 0 failures, exact kwargs in
  `evidence/render-log.txt`; naming `index-l<n>-d<f>[-e<α>].wav`. Lines: reuse
  `tests/e2e/cosy-spanish-prototype/lines.yaml` (same 3 protocol lines).
  Duration sweep (neutral emotion): `duration_factor` {0.8, 1.0, 1.3, 1.6} × L1,L2.
  Emotion sweep (duration 1.0): `emo_vector` sad/melancholic 0.8 with
  `emo_alpha` {0.3, 1.0} × L1,L2. Plus L3 at the most promising cell. Sequential,
  one engine on GPU, exact commands logged. Outputs:
  `tests/e2e/index-tts-prototype/evidence/` (gitignored).
  Check: every cell rendered non-silent or its failure recorded with reason.
- [x] **T4 — Measurement.** Done (librosa pyin, all 13): (a) d1.3 = +29%
  speech vs 1.0, ~83% articulation stretch / ~17% proportional pause
  stretch, pause count unchanged — zero pauses added; (b) emo α0.3→1.0 F0
  median +21% (L1) / +19% (L2), std ×2.3 — proxy YES 2/2 lines; (c) no
  tested cell in 160–180 (max 152.2 @d0.8, coverage 1.00 everywhere);
  interpolation ⇒ ≈0.70–0.75, untested. Per render: trimmed speech s, articulation wpm, pause
  inventory (count + total + median of silences ≥150 ms at −45 dBFS), F0 median/std
  (librosa yin/pyin in the venv — if unavailable, state it and use energy-proxy),
  ASR coverage/tail. Answer numerically: (a) does duration_factor change total
  duration ≥10% at 1.3 and is the change articulation or added pauses?
  (b) does emo_alpha 0.3→1.0 change F0 range audibly (≥2/3 lines proxy)?
  (c) any cell in 160–180 wpm with coverage pass? Table in README + JSON evidence.
- [x] **T5 — Evidence + verdict.** Done: `tests/e2e/index-tts-prototype/README.md`
  carries contract, tables, T4 answers, kill verdicts (ear PENDING
  OPERATOR), licence checklist (waiver still required). Channel suite:
  174 tests OK. Voice-forge status: only intended untracked
  `engines/index-tts/` (local uncommitted `.gitignore`); `models/` ignored. `tests/e2e/index-tts-prototype/README.md`:
  discovered API contract, download/env record, grid table, kill verdicts
  (ear PENDING OPERATOR), licence obligations checklist for adoption decision,
  reproduction commands. Update this doc; channel suite green; voice-forge git
  status shows only intended untracked dirs (models/ + engines/index-tts/ ignored
  — add local `.gitignore` in engines/index-tts/ if needed, uncommitted).

## Kill criteria (from research)

Emo_alpha produces no audible/F0 change on ≥2/3 lines · duration_factor 1.3
changes total <10% or is pure vowel stretch with zero added pause time · no
setting ≤2.0 reaches 160–180 wpm · timbre metallic/artefacted at ear (pending) ·
word drops (coverage <0.85/tail <0.6) · VRAM does not fit alone on 8GB.

## Verification evidence

- Download: `hf download IndexTeam/IndexTTS-2.5` → 5,491,182,363 B in
  `voice-forge/models/IndexTTS-2.5/`; `LICENSE` present (sha256
  `cc7da9ea0f8a97ef15ab3bf0389e636ce79ffca1aef5489520796ac87d87a87b`).
- Smoke: L1 neutral ASR-verbatim (coverage 1.00); 13/13 grid cells rendered
  non-silent, all coverage/tail 1.00.
- VRAM: 317 MiB used before/after every run (occupant gone on its own);
  sampled peak during grid 6603 MiB used / 1256 MiB free.
- `git check-ignore` on `evidence/index-l1-d1.wav` → `.gitignore:22:*.wav`.
- `python3 -m unittest discover -s tests` → Ran 174 tests, OK.
- Full table + answers: `tests/e2e/index-tts-prototype/README.md`.

## Next step

Operator ear verdict on the 13 wavs (esp. α1.0 sad direction/length and
0.8 compression smearing) + licence-waiver decision vs Apache/MIT rule.
If both pass: optional d≈0.7 band probe, then a separate adapter task.

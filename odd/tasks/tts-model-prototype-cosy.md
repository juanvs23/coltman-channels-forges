# TTS model prototype — CosyVoice3 GGUF numeric speed under the shared pace benchmark

**Feature:** `tts-model-prototype-cosy`
**Branch:** `feat/cosy-prototype` (stacked on `feat/f5-spanish-prototype`; F5 deleted by operator after rejection — evidence remains as record)
**Status:** measured — gate passed, matrix rendered and measured; verdict in `tests/e2e/cosy-spanish-prototype/README.md` (ear column PENDING OPERATOR)
**Route:** delegated direct (writer trigger: engine invocation discovery + GPU renders + measurement across two repos)
**Delivery strategy:** `ask-on-risk` (evidence wavs gitignored; authored lines well under 400)
**Receipt-driven development:** off (global); the old `gentle-ai:persona` block was removed from harness configs by the operator this session — persona now loads via the `persona` skill only.
**TDD:** unresolved; ordinary functional checks required
**Canonical test runner (channel-studio):** `python3 -m unittest discover -s tests`
**Engram mirror:** `odd/tts-model-prototype-cosy/tasks` (writes currently failing session registration — retry at close, never block)
**Placement rule (operator, 2026-12-13):** every project is self-contained and each thing in its place — tests/evidence inside the repo worked on, models in `models/`, adapters in `adapters/` or their own class folder (`loras/`), engines in `engines/`; nothing at disk root or in `/tmp` as a destination. Many models may share ONE entry point, one connected at a time ("cableada"): switching = reconnect, few lines touched.

## Objective

Test **CosyVoice3-GGUF** (already on disk: `voice-forge/models/CosyVoice3-GGUF/`, 2.2G)
with its **numeric `speed`** (not the previously rejected instruct path) under the
shared pace benchmark: same 3 lines as the F5 prototype
(`tests/e2e/f5-spanish-prototype/lines.yaml`), target articulation 160–180 wpm.

## Known facts (verified 2026-12-13)

- audiocpp binary has CosyVoice3 support: spec at
  `voice-forge/dist/src/audio.cpp/model_specs/cosyvoice3.json`, binary strings
  include `cosyvoice3.frontend.reference_ms`. WebUI param catalogs exist at
  `dist/src/audio.cpp/webui/configs/model_params.json` / `models_catalog.json`.
- UNKNOWN (the gate): whether the GGUF host exposes a `speed` session/load option,
  its name/range, and the reference-audio frontend contract (task `tts` vs `clon`,
  family name, ref duration limits).
- CosyVoice3 upstream `speed` is mel-domain linear interpolation before the vocoder
  (verified in research obs 2418) — expected risk: robotic smearing at 0.8, same
  failure class as the rejected waveform tempo-stretch. Also pending: the
  word-end pitch-rise the operator heard under instruct (unmeasured anywhere).
- F5-Spanish was rejected by the operator (2026-12-13) and deleted with its venv
  and caches; Chatterbox baseline numbers (153–175 wpm on these lines) stand.

## Tasks

- [x] **T1 — GATE: invocation discovery.** From the audiocpp spec/catalogs and
  binary help, determine the exact CosyVoice3 GGUF invocation: family, task,
  reference-audio options (incl. `reference_ms` semantics), and whether a speed
  option exists (name, range, unit). Also record VRAM of a warm load.
  **STOP GATE:** if the GGUF host exposes no speed control, stop here — write the
  evidence README with the discovered contract and the blocker, commit docs, and
  report. Do NOT download the PyTorch checkpoint (~5G) or create a venv unprompted.
  Check: a 1-line smoke render with the reference clip, transcribed correctly by ASR.
- [x] **T2 — Render matrix (only if T1 passes).** (9/9 rendered non-silent; L3 ASR check FAILS at default seed — see T3/Kill criteria; renders on CPU backend, CUDA blocked by GPU occupant, never killed) CLI-first (no voice-forge tracked
  code change for a prototype): render the 3 protocol lines × speeds
  {0.8, 0.9, 1.0} cloning `storyteller-grave` (clip to the frontend's reference
  window; derive transcript via faster-whisper and record it — the F5-derived
  transcript copies were deleted with the F5 venv). Sequential, one engine at a
  time, VRAM snapshots before/during/after; never kill other GPU processes.
  All outputs under `tests/e2e/cosy-spanish-prototype/evidence/` (gitignored).
  Check: 9 wavs present, each non-silent after −50 dB trim, ASR hears the words.
- [x] **T3 — Measurement.** Reuse/adapt `tests/e2e/f5-spanish-prototype/measure.py`
  inside the new test dir (self-contained): trimmed speech s, articulation wpm,
  ASR coverage ≥0.85 + tail ≥0.6 per render; compare against the existing
  Chatterbox baseline table in the F5 README. Answer numerically whether any
  speed lands articulation in 160–180 wpm without word drops.
  Check: table covers all renders; pitch-rise/robotic quality marked PENDING OPERATOR.
- [x] **T4 — Evidence + verdict.** `tests/e2e/cosy-spanish-prototype/README.md`
  (committed): exact invocation discovered in T1 (family/task/options — this is
  the wiring contract a future adapter would implement), sizes/VRAM, measurement
  table, kill-criteria verdict per criterion (ear column PENDING OPERATOR),
  reproduction commands. Confirm `git check-ignore` covers `evidence/*.wav`.
  If T1 stopped the run, this README is the deliverable: contract + blocker + options.
- [x] **T5 — Close.** Update this doc (boxes, hashes, evidence). Channel suite
  still passes untouched. If measurements pass, state the follow-up clearly:
  wiring a `SpeechSynthesizer` adapter in voice-forge (Chatterbox precedent,
  ~100–200 lines) is a SEPARATE task gated on the operator's ear — not done here.

## Kill criteria

No speed option in GGUF host (T1 stop) · articulation outside 160–180 at every
speed · coverage <0.85 or tail <0.6 on any line · VRAM does not fit one-engine-
at-a-time · robotic smearing or word-end pitch rise at the ear (operator, pending).

## Verification evidence

- Gate smoke: CUDA attempt OOM (`cudaMalloc failed` on HiFT weights;
  occupant game held ~5.9 GiB, free 1601 MiB, never killed); same
  invocation on `--backend cpu` exit 0, 10.86 s @24 kHz, ASR (small, es)
  heard L1 verbatim. `speed` confirmed: request option, float >0,
  default 1.0 (`model_specs/cosyvoice3.json:57-63`,
  `docs/models/cosyvoice3.md:85-87`, `session.cpp:304`,
  `hift.cpp:81-106` mel resize frames/speed). `cosyvoice3.frontend.reference_ms`
  is a timing-log elapsed-ms scalar (`frontend.cpp:228`), not a window option.
- `nvidia-smi --query-gpu=memory.used,memory.free --format=csv`:
  6257/1601 MiB before CUDA attempt, sampler spike 7790/68 during,
  6247/1611 after; CPU matrix throughout ≈5988–6429 used (occupant).
  CUDA warm-load VRAM UNVERIFIED (catalog `min_vram_gb: 8`).
- 9 matrix wavs + smoke + seed-7 diagnostic under
  `tests/e2e/cosy-spanish-prototype/evidence/` (gitignored);
  `git check-ignore` → `.gitignore:28:tests/e2e/*/evidence/`.
  Non-silent after −50 dB trim: all ≥5.14 s speech.
- Measurement (`measure.py`, faster-whisper small es): speech scales
  exactly ×1/speed (L1 10.20→11.32→12.74 s); L2 @0.9 = 166.7 wpm in band,
  L1 @1.0 = 158.8 (just below band, fastest protocol speed), no single
  speed puts all complete lines in 160–180. L3 @ default seed 1986:
  coverage 0.41 / tail 0.00 at every speed (AR truncation, identical
  heard text across speeds); seed-7 diagnostic renders L3 verbatim
  (154.5 wpm) — seed-specific failure. Full table: evidence README.
- `python3 -m unittest discover -s tests`: Ran 174 tests, OK, exit 0.
- voice-forge `git status --short`: clean (untouched); catalog ref.wav
  SHA-256 `ba6f8b27…f6b6` unchanged vs its `voice.json`.

## Commits (work-unit evidence)

- `c2251d9` feat(cosy-proto): add protocol lines and pace measurement
  harness (T1/T3 committable artifacts: `lines.yaml`, `measure.py`).
  T2 renders are gitignored evidence — no committable artifact.
- This doc update + evidence README (T4/T5) land in the following
  commit on this branch. No push/PR/merge.
- voice-forge tracked code untouched (verified clean).

## Next step

Delegate T1–T5 to one writer. Ends at "CosyVoice3 measured" or "GGUF has no
speed knob" — never "model adopted".

# TTS model prototype — F5-TTS Spanish under the shared pace benchmark

**Feature:** `tts-model-prototype-f5`
**Branch:** `feat/f5-spanish-prototype` (stacked on `feat/narration-pacing-mp3-rebase`)
**Status:** prototype measured (2026-12-13) — verdict inconclusive; ear PENDING OPERATOR, licence waiver pending. Never "model adopted".
**Route:** delegated direct (writer trigger: isolated environment setup + GPU renders + evidence + measurement code; 2+ non-trivial files)
**Delivery strategy:** `ask-on-risk` (evidence wavs are gitignored; authored lines well under 400)
**Receipt-driven development:** off (global setting, verified 2026-12-13; do not enable)
**TDD:** unresolved; ordinary functional checks required
**Canonical test runner (channel-studio):** `python3 -m unittest discover -s tests`
**Engram mirror:** `odd/tts-model-prototype-f5/tasks`
**Research input:** Engram `voice/rate-control-candidates` (obs 2418) — F5-TTS is the
only candidate with genuine generative duration control + cloning; speed sets the
diffusion duration before sampling (verified in upstream source).

## Objective

Prototype **F5-TTS with the community Spanish checkpoint**
(`jpgallegoar/F5-Spanish`) under the shared pace benchmark, to learn whether a
real articulation-rate lever exists for the `storyteller_grave` use case —
**without adopting or wiring it into voice-forge**. Adoption remains gated on
(1) the operator's ear, (2) license clearance, (3) measured VRAM fit.

## Known blockers / unknowns carried in

- License: HF card says CC-BY-NC-4.0 while upstream SHARED.md lists cc0-1.0 for
  the Spanish checkpoint (contradictory). Voice-forge rule is Apache/MIT-only.
  A prototype render is fine; **adoption requires the operator to clear or
  explicitly waive this**. Record the finding, do not resolve it unilaterally.
- Spanish quality of the checkpoint: no published es WER/similarity benchmark.
- VRAM: unknown for torch F5 on this machine (RTX 4060 Laptop, 8 GB total,
  partially occupied at session start). Measure; never kill other GPU processes.
- F5 chunking quirk: very short texts (<10 bytes) force `speed×0.3`
  (upstream `_infer_basic`) — prototype uses full 25–30-word lines only.

## Shared benchmark protocol (from research shortlist)

Same 3 Spanish narrative lines (25–30 words each, grave documentary register,
no digits — digits are spelled by `tools/spoken.py` in production), the
existing `storyteller-grave` reference from `voice-forge/catalog/`, renders at
`speed ∈ {0.75, 0.85, 1.0}`, silence trimmed at −50 dB, articulation wpm =
words ÷ speech-seconds × 60 (pacing-diagnosis method), word coverage ≥0.85 and
last-5-words tail ≥0.6 (verify-lines gates), Chatterbox baseline renders of the
same lines for A/B. Target: articulation 160–180 wpm, `pause_after_ms` untouched.

**Kill criteria:** cannot reach ≤180 wpm at speed 0.75 without word drops or
audible smearing; coverage/tail gates fail; VRAM does not fit alongside the
one-engine-at-a-time policy; Spanish pronunciation fails the ear test
(operator, pending — measurements alone never pass this gate).

## Tasks

- [x] **T1 — Isolated environment. DONE (observed):** venv `/mnt/1TB/IA/voice-forge/engines/f5-proto/venv` (Python 3.11.16; relocated 2026-12-13 from a former disk-root scratch directory into voice-forge per the operator's inside-the-project rule — `/tmp` is a 16 GiB tmpfs here), f5-tts 1.2.0, torch 2.15.0+cu132, torchaudio 2.11.1, vocos 0.1.0; checkpoint `model_1200000.safetensors` 1,348,435,761 B, sha256 `9cd5757a…a3b2`, repo `4765c14f…`. Licence observed verbatim on the HF card: frontmatter/API `cc-by-nc-4.0` vs body "released under the CC0-1.0 license" — contradiction recorded, not resolved. VRAM: session start 6176/8188 MiB used (game 5735 MiB, never touched) → F5 GPU load OOM at 1.62 GiB allocated, Chatterbox warm failed; operator freed the GPU (321/8188 used) → GPU smoke 24 kHz, 6.8 s/line, ASR verbatim. One CPU smoke (9m07s) exists in the log as the blocked-path evidence. Full record: run README. Create a throwaway venv outside both
  repos (e.g. `/tmp/opencode/f5-venv`), install F5-TTS + the Spanish
  checkpoint (record exact versions, download sizes, license text found on
  the card/repo). Never install into voice-forge's core venv or
  channel-studio's environment. Record `nvidia-smi` free/total VRAM before
  and during a warm render. GPU renders run in the foreground; if VRAM is
  exhausted by other processes, stop and report — do not kill anything.
  Check: a 1-line smoke render saliency — a non-empty wav at 24 kHz with the
  requested words (ASR spot-check), sizes/versions recorded in the run README.
- [x] **T2 — Render matrix. DONE (observed):** 9 F5 wavs (3 lines × {0.75, 0.85, 1.0}, seeds 4201–4203) + 3 Chatterbox baseline fragments via voice-forge `up/warm/render --fragments --trim/down` (2nd attempt, after operator freed VRAM; 1st warm failed on allocation). Reference pre-clipped to 10.2 s with matching faster-whisper transcript (F5 clips refs to ~12 s internally; full transcript would corrupt the duration ratio). All 12 non-silent (9.6–14.0 s speech). Evidence gitignored under `tests/e2e/f5-spanish-prototype/evidence/`. Render the 3 protocol lines × speeds
  {0.75, 0.85, 1.0} with F5-Spanish cloning `storyteller-grave`, plus the
  same 3 lines on current Chatterbox via voice-forge (fragments path) as
  baseline. All outputs under `tests/e2e/f5-spanish-prototype/evidence/`
  (gitignored). Run renders sequentially (one engine at a time).
  Check: 12 wavs present, each non-silent (duration > 1 s after trim).
- [x] **T3 — Measurement. DONE (observed):** `measure.py` (pace.py method adapted to −50 dBFS RMS windows; faster-whisper `small` es for ASR — `verify-lines` unusable: fragments-manifest only + no whisper.cpp on this machine). All 12 renders ≤180 wpm at every speed (F5 0.75: 124.5–167.3; F5 1.0: 135.9–151.4; Chatterbox: 153.4–174.6), coverage ≥0.97, tail 1.00. **The speed dial does not reliably move trimmed articulation:** file length grows ×1.33 at 0.75 but extra duration lands in pad silence (L1 speech span identical 0.75 vs 1.0; L2 non-monotonic; only L3 responds). Table + JSON in run README / `evidence/measurements.json`. For every render: trimmed speech seconds,
  articulation wpm, ASR word coverage and last-5 tail (faster-whisper or
  voice-forge `verify-lines` where applicable — state which). Produce a
  small table (committed in the run README, numbers also machine-readable
  JSON in `evidence/`). Check: table covers all 12 renders; the ≤180 wpm
  question at 0.75 is answered numerically.
- [x] **T4 — Evidence folder. DONE (observed):** `tests/e2e/f5-spanish-prototype/README.md` committed (goal, environment, exact commands, 12-render table, VRAM snapshots incl. operator-freed retry, licence finding, kill-criteria verdict with ear PENDING OPERATOR, reproduce/cleanup). `git check-ignore` verified for `evidence/*.wav` (`.gitignore:28 tests/e2e/*/evidence/`). `tests/e2e/f5-spanish-prototype/README.md`
  (committed): goal, environment, exact commands, measurement table, VRAM
  observations, license finding, kill-criteria verdict per criterion
  (measurement column only — ear column marked PENDING OPERATOR), and how to
  reproduce/clean up. Confirm `git check-ignore` covers `evidence/*.wav`.
- [x] **T5 — Verdict + doc truth. DONE (observed):** recommendation **inconclusive** — numeric gates pass at all speeds (incl. 1.0, ≈143 wpm weighted vs Chatterbox ≈161), but the speed lever is weak/non-monotonic as measured and adoption stays blocked on (1) ear PENDING OPERATOR, (2) CC-BY-NC vs CC0 vs Apache/MIT-only rule, (3) VRAM scheduling. Nothing under voice-forge edited; CosyVoice3 discrepancy re-verified at HEAD `24674c0` (no cosy code in `src/`, only `models/CosyVoice3-GGUF/` on disk) and flagged in the run README for a separate doc fix. Channel-suite untouched (see Verification). In the run README and this feature doc:
  adopt-prototype / kill / inconclusive recommendation with the numbers;
  explicitly state adoption blockers (ear pending, CC-BY-NC vs Apache/MIT
  rule, VRAM). Also fix nothing in voice-forge (out of scope) but record the
  already-found discrepancy that `workers/voice.md` claims CosyVoice3 is
  wired when HEAD `24674c0` has no cosy code — flag for a separate doc fix.
  Check: `python3 -m unittest discover -s tests` still passes (channel-suite
  untouched); `git status` shows only intended files.

## Verification evidence

- `nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free --format=csv`:
  before first GPU render 6176 used / 1682 free (F5 load OOM, Chatterbox warm
  allocation failure — game never touched); after operator freed memory,
  before retry 321 / 7537; after last render 1401 / 6458 (F5) and 321 / 7537
  after voice-forge `down`. Snapshots in run README + `evidence/render-log.txt`.
- Smoke/ASR spot-check: F5 L1 @1.0 transcribed verbatim by faster-whisper
  (`small`, es); all 12 renders measured in T3 (coverage ≥0.97, tail 1.00).
- `git check-ignore -v tests/e2e/f5-spanish-prototype/evidence/<wav>` →
  `.gitignore:28:tests/e2e/*/evidence/` (verified with a dummy wav).
- `python3 -m unittest discover -s tests`: 174 tests OK (baseline before
  renders and again at close; suite untouched).
- Reference transcript: catalog had none (`ref_transcript: null`); derived
  via faster-whisper `small` es, then re-derived for the 10.2 s clip actually
  fed to F5. See run README.
- Relocation (2026-12-13): per the operator's rule that everything
  voice-forge-related stays inside the project in a clear destination
  folder, the F5 prototype assets moved from the former disk-root
  scratch directory to `models/f5-proto/` (checkpoint + vocab) and
  `engines/f5-proto/` (venv, `cache/hf`, `cache/uv`, reference clips)
  inside voice-forge; checkpoint sha256 unchanged (`9cd5757a…a3b2`);
  venv recreated at the new path from the moved uv cache (offline)
  and verified (imports + entry points). No model, engine, profile,
  craft or production behaviour changed.
- Parent spot check (2026-12-13, orchestrator re-run): 12 evidence wavs present
  on disk; commits `ed71870` + `73d1c92` on `feat/f5-spanish-prototype`, tree
  clean; `python3 -m unittest discover -s tests` re-run unpiped — exit 0, OK.
  Ear column remains PENDING OPERATOR; licence waiver pending. Nothing wired
  into voice-forge; no push/PR/merge.

## Commits (work-unit evidence)

- `ed71870` feat(f5-proto): add F5-Spanish prototype render and pace
  measurement scripts (T2/T3 committable artifacts: `lines.yaml`,
  `render_f5.py`, `measure.py`). T1 (venv/download) produced no committable
  artifact — recorded in the run README instead.
- This doc update + run README (T4/T5) land in the following commit on this
  branch. No push/PR/merge (operator's call).

## Next step

Delegate T1–T5 to one writer. Close only with numbers recorded; the ear
verdict is the operator's, so the feature ends at "prototype measured",
never "model adopted".

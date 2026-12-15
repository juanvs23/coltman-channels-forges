# Full-stack audio pipeline — IndexTTS wired, music in-episode, emotion policy, E2E mini-episode

**Feature:** `full-stack-audio-pipeline`
**Branches:** voice-forge `feat/indextts-host` (from published `master@9536ca4`) · channel-studio `feat/full-stack-audio` (from `feat/index-prototype`, local only)
**Status:** in progress — point 1 delegated first
**Route:** delegated direct, one writer per point (sequential; shared GPU + working trees)
**Delivery strategy:** `ask-on-risk`
**Receipt-driven development:** off (global)
**Placement rule:** autocontenido — code/tests in the repo worked on, models in `models/`, engines in `engines/`, evidence in `tests/e2e/<name>/`; nothing at disk root.
**Two-engine decision (operator):** Ming creates voices · IndexTTS-2.5 narrates (clone + emotion dial). License: bilibili exception already documented in voice-forge (free below thresholds; LICENSE retained in `models/IndexTTS-2.5/`).

## Point 1 — Wire IndexTTS-2.5 host in voice-forge (FIRST)

Spec already written: `voice-forge/docs/index-tts-host.md`. Prototype evidence:
`channel-studio/tests/e2e/index-tts-prototype/` (venv `voice-forge/engines/index-tts/venv`,
clone `engines/index-tts/index-tts`, weights `voice-forge/models/IndexTTS-2.5/`).

- [x] **P1.1 HTTP host** at `voice-forge/engines/index_tts_host.py` (qwen precedent):
  `/health` capability block (sample_rate 22050, supports_emotion, min_vram_gb,
  languages ES…, self-reported VRAM), `/synthesize` with field allowlist
  (unknown keys → 400 loud), per-op timeouts from spec, explicit up/warm/down
  lifecycle via existing supervisor (`engine_process.py` patterns), stderr
  redaction, wedge kill + exactly-one respawn. Model load lazy on first use
  after `ready` semantics; bf16 on CUDA; run with
  `VOICEFORGE_ENGINE_PYTHON=engines/index-tts/venv/bin/python`.
- [x] **P1.2 Adapter + selection.** New adapter following `HttpEngine` as qwen does;
  domain `Emotion` axes → `emo_vector`/`emo_alpha` via existing pure mapping
  (`index_tts_mapping.py`), `speed` → `duration_factor=1/speed` clamped 0.5–2.0
  (mapping already does this — reuse, don't reinvent). Engine selection:
  `VOICEFORGE_SPEECH_ENGINE=index-tts` (exact token writer chooses consistently
  with config conventions) resolves to the HTTP host; `auto` behavior unchanged
  unless doc'd otherwise. Doctor table: indextts `planned` → `available` when host passes.
- [x] **P1.3 Tests + real smoke.** Unit: payload mapping/allowlist rejection with
  fake HTTP (existing style). Smoke (GPU free ≥2.5G else report blocked, never kill):
  one real ES line through `voice-forge render --fragments` with engine index-tts,
  cloning a catalog voice; verify wav non-silent + ASR coverage (faster-whisper
  from the index venv; `verify-lines` whisper.cpp absent on this box — state method).
  VRAM peak recorded. Non-slow suite green (`uv run pytest -q -m "not slow"`).
- [x] **P1.4 Docs.** README/architecture: indextts HTTP-host adapter (not audiocpp),
  doctor row, models-tested.md status flip planned→wired with smoke evidence.
  Commits per work unit; ff-merge to master + push voice-forge at point close
  (operator authorized publishing voice-forge; channel-studio stays local).

## Point 2 — Music inside the episode (channel-studio)

- [ ] **P2.1 Loop/extend tool** `channel-studio/tools/music_mix.py`: given a
  generated ACE track + target duration + narration wav → loop/crossfade-extend
  track to length, sidechain-duck under narration (ffmpeg), loudness-normalize
  to the profile target, output final mix. Deterministic unit tests with
  synthetic wavs (sine/noise via ffmpeg lavfi): duration exact, ducking gain
  reduction measurable (music-only regions louder than under-voice regions),
  no clipping (true-peak ceiling).
- [ ] **P2.2 Assembler craft wiring**: `agents/assembler/SKILL.md` + `workers/music.md`
  describe: generate cue per scene via ACE-Step socket (ace-step-mcp or CLI),
  run music_mix, place result; music never re-stretched by tempo, narration
  timings authoritative. Profile audio gains/ducking fields honored if present.
  Check: channel suite green incl. new tests; craft text asserts single ducking owner.

## Point 3 — Emotion policy per channel (channel-studio)

- [ ] **P3.1 Schema + profile.** Extend `schemas/profile.schema.json` narrator block
  with an optional emotion policy (base emotion+intensity; per-scene-type
  overrides using the 8 axis names). Conservative defaults from measurements:
  neutral base (no forced emotion), revelation = sad low α, peak/action =
  happy/angry mid α (avoid α1.0 extremes measured: sad length explosion,
  angry F0 ~250Hz falsetto risk), calm reset = sad α0.3-style low energy.
  Apply to `pasado-oscuro` only; `desde-el-inmaterium` untouched.
- [ ] **P3.2 Wiring.** Segmenter craft assigns emotion per line from policy;
  `tools/guion.py` forwards optional per-line emotion (today it emits none);
  voice-forge domain already accepts axes. Tests: guion passthrough, profile
  validation, policy present in brief (`tools/brief.py` carries it if narrator
  block is forwarded — verify).
  Check: channel suite green; one segmented fixture line carries emotion end-to-end.

## Point 4 — E2E mini-episode (both repos, evidence only)

- [ ] **P4.1** 60–90 s mini-episode audio: 4–6 lines (opening calm → tension →
  peak → reset) narrated by wired IndexTTS under P3 policy + ACE suspense cue
  (existing `suspenso-v1.wav` or fresh) looped/ducked via P2 tool → final mixed
  wav + measurement (wpm per line, coverage, music-under-voice ducking depth,
  integrated loudness). Evidence in `channel-studio/tests/e2e/end-to-end-mini/`.
  Operator listens; verdict recorded (ear column). No HyperFrames video in this point.

## Verification evidence

- **Point 1 (done 2026-12-14, voice-forge `7244d46` on master, pushed):**
  `uv run pytest -q -m "not slow"` → **459 passed**. Real smoke
  (`voice-forge/tests/e2e/index-tts-smoke/`): GPU free 7535 MiB before;
  `VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts
  voice-forge up|warm|render --fragments|down`, one ES line
  (storyteller-grave, sad 0.5 @ intensity 0.4, speed 0.85 →
  duration_factor 1.176) → fragment 22050 Hz mono 9.63 s non-silent
  (peak 21275, RMS 2981); ASR via the index venv's faster-whisper
  `small` CPU int8 (whisper.cpp absent): 12/13 token-exact = 92 %
  (only miss `aun`→`aún` accent); VRAM peak 6980 MiB used total
  (baseline 323). Live probes: `seed`/`speed` → HTTP 400 naming them,
  `/design` → 405. Doctor post-change: `indextts available`.
  Measured deviation: QwenEmotion (`emo_text`) loaded by default OOM'd
  at inference on the 8 GB card (adapter respawned exactly once, then
  failed loudly) → opt-in `VF_INDEXTTS_USE_QWEN_EMO=1`, loud 400 while
  off. Residual risks kept: low-VRAM 200 ms segment joins on lines
  >40 chars; uniform-stretch `duration_factor`; α=1.0 extremes untested
  through the wired host.
- Points 2–4 pending.

## Commits

- voice-forge (published, ff-merged + pushed, `ls-remote` == local
  `7244d46016c08191b289372e2ac0e50b45a4dd33`):
  `69810dd feat(indextts): wire IndexTTS-2.5 HTTP host, adapter and selection` ·
  `7244d46 feat(indextts): report available in doctor on smoke evidence`.
- channel-studio: local only (this doc update on `feat/full-stack-audio`;
  remote branch verified absent).

## Next step

Delegate Point 2 (music inside the episode) to its own writer. Points 3–4
follow sequentially, each its own writer pass, reusing this doc.

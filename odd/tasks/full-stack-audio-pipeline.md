# Full-stack audio pipeline — IndexTTS wired, music in-episode, emotion policy, E2E mini-episode

**Feature:** `full-stack-audio-pipeline`
**Branches:** voice-forge `feat/indextts-host` (from published `master@9536ca4`) · channel-studio `feat/full-stack-audio` (from `feat/index-prototype`, local only)
**Status:** in progress — points 1–3 done, point 4 next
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

- [x] **P2.1 Loop/extend tool** `channel-studio/tools/music_mix.py`: given a
  generated ACE track + target duration + narration wav → loop-extend (hard
  `-stream_loop` seam, no crossfade — documented limitation) to length,
  sidechain-duck under narration (ffmpeg `sidechaincompress`; `--duck-db`
  required positive depth, threshold derived from the narration's measured
  gated loudness at `--duck-ratio` 10), loudness-normalize two-pass
  measure-then-gain toward −18 LUFS under a −1.0 dBTP ceiling (ceiling wins
  and is reported when gain would breach it), output final mix (stereo at the
  narration sample rate; narration never time-stretched). Deterministic unit
  tests with synthetic wavs (sine via ffmpeg lavfi): duration exact incl.
  target longer than both inputs, ducking depth measurable at the music
  frequency (Goertzel; ≥ duck−3 dB asserted, 12.65 dB measured at nominal 12),
  no clipping (sample peak ≤ ceiling, incl. ceiling-binding case), loud
  refusals write nothing.
- [x] **P2.2 Assembler craft wiring**: `agents/assembler/SKILL.md` + `workers/music.md`
  describe: generate cue per scene via ACE-Step socket (ace-step-mcp or CLI),
  run music_mix, place result; music never re-stretched by tempo, narration
  timings authoritative. Profile audio gains/ducking fields honored if present
  (attack/release pass through as `--duck-attack-ms`/`--duck-release-ms`; the
  profile declares no depth/music-gain field, so `--duck-db` is stated per call
  and the absolute threshold is re-derived per narration — documented in
  `workers/music.md`; cue destination `outputs/music/<scene>.wav` in-project).
  Check: channel suite green incl. new tests (191 OK); craft text asserts
  single ducking owner; no mechanism named under `agents/` (sockets law).

## Point 3 — Emotion policy per channel (channel-studio)

- [x] **P3.1 Schema + profile.** Extend `schemas/profile.schema.json` narrator block
  with an optional emotion policy (base emotion+intensity; per-scene-type
  overrides using the 8 axis names). Conservative defaults from measurements:
  neutral base (no forced emotion), revelation = sad low α, peak/action =
  happy/angry mid α (avoid α1.0 extremes measured: sad length explosion,
  angry F0 ~250Hz falsetto risk), calm reset = sad α0.3-style low energy.
  Apply to `pasado-oscuro` only; `desde-el-inmaterium` untouched.
  Shape chosen: `narrator.emotion_policy {base?, scenes?}`; entries
  `{emotion: <closed-8 axis>, intensity: 0..1}`; `scenes` keyed by the seven
  existing scene functions (`craft/scenes.md`: hook, context, escalation,
  reveal, turn, closure, cta) as explicit properties so `validate.py`'s
  hand-checker enforces enum+range. Absence of policy/base/entry = neutral.
  Pasado defaults: reveal sad 0.3, closure sad 0.3, escalation angry 0.5
  (mid ≤0.6); hook/context/turn/cta undeclared = neutral base. Happy axis
  available but unassigned (grave register). `x-status: wired` (P3.2 wires it
  in the same work unit); guide shows the block (remaining scenes commented,
  pinned via `OPTIONAL_COMMENTED`).
- [x] **P3.2 Wiring.** Segmenter craft assigns emotion per line from policy;
  `tools/guion.py` forwards optional per-line emotion (today it emits none);
  voice-forge domain already accepts axes. Tests: guion passthrough, profile
  validation, policy present in brief (`tools/brief.py` carries it if narrator
  block is forwarded — verify).
  Check: channel suite green; one segmented fixture line carries emotion end-to-end.
  Wiring verified: segmenter copies the policy entry verbatim per narration
  line (`emotion: {emotion, intensity}`, null = neutral, dialogue always
  null) → `guion.py` refuses malformed emotion loudly (unknown axis,
  non-numeric/out-of-range intensity, missing/extra keys) and converts to
  voice-forge's `_emotion` shape `{<axis>: 1.0, intensity}` (verified against
  voice-forge `parse_dialogue` read-only). Brief deliberately EXCLUDES the
  policy, exactly as it excludes `reading_rate_wpm`/`articulation_wpm`
  (verified in `tools/brief.py`); the segmenter reads the profile directly,
  mirroring the rates channel —pinned by test. Residual: axis weight 1.0 is
  a convention (prototype cell was sad vector 0.8 @α0.3); α mapping to
  IndexTTS is intensity→`emo_alpha` via voice-forge, extremes avoided by
  policy; ear verdicts operator-pending (P4).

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
- **Point 2 (done 2026-12-14, channel-studio `3fa6d49` + `8227d83`, local only):**
  `python3 -m unittest discover -s tests` → **191 OK** (179 + 12 new in
  `tests/test_music_mix.py`). Real-input smoke (read-only inputs, output to
  `/tmp`, nothing committed): narration
  `tests/e2e/index-tts-prototype/evidence/index-l1-d1.wav` (14.37 s, 22050 Hz
  mono) + music `/mnt/1TB/IA/ACE-Step-1.5/outputs/background-tests/suspenso-v1.wav`
  (60 s, 48 kHz), `--duck-db 12 --duck-attack-ms 15 --duck-release-ms 600` →
  threshold derived 0.022874 from narration reference −19.48 LUFS, applied
  +1.74 dB; output 14.37 s stereo 22050 Hz, **−18.00 LUFS**, true peak −3.65
  dBTP, sample peak −4.0 dB (volumedetect max), mean −20.1 dB. Residual risks
  kept: loop seam is a hard cut (audibility on programme material unmeasured —
  generate cues ≥ span or joining ends); profile gain/depth wiring is
  craft-level (no depth/music-gain fields exist in schema or profile today);
  achieved duck depth tracks speech dynamics around the measured reference.
- **Point 3 (done 2026-12-14, channel-studio `cc71cde`, local only):**
  `python3 -m unittest discover -s tests` → **201 OK** (191 + 10 new:
  guion emotion passthrough/refusals, profile-shape policy presence/refusals/
  brief-exclusion pin, segmenter craft assertion). `tools/validate.py
  pasado-oscuro` + `desde-el-inmaterium` → OK (inmaterium untouched, no
  policy). Fixture proof (recorded CLI run + unit tests): segmented lines
  with `emotion: {emotion: sad, intensity: 0.3}` / `{angry, 0.5}` →
  guion.yaml `emotion: {sad: 1.0, intensity: 0.3}` / `{angry: 1.0,
  intensity: 0.5}`; null/absent emits nothing (pre-emotion fixtures
  byte-identical key sets). Emitted shape verified against voice-forge
  `domain/script.parse_dialogue` (read-only): sad/angry cells →
  `Emotion(axes={axis: 1.0}, intensity=α)`, absent → neutral. Brief-policy
  decision: excluded like the rates (segmenter reads profile direct) —
  traced in `tools/brief.py` narrator block, pinned by test, documented in
  segmenter craft + `docs/locutor-norms.md` §8 + changelog. Residual risks
  kept: axis weight 1.0 convention vs prototype's measured 0.8 vector
  (unmeasured combination, P4 to judge); intensity→`emo_alpha` extremes
  avoided by policy but schema-legal; ear verdicts on all directions
  operator-pending (P4).
- Point 4 pending.

## Commits

- voice-forge (published, ff-merged + pushed, `ls-remote` == local
  `7244d46016c08191b289372e2ac0e50b45a4dd33`):
  `69810dd feat(indextts): wire IndexTTS-2.5 HTTP host, adapter and selection` ·
  `7244d46 feat(indextts): report available in doctor on smoke evidence`.
- channel-studio: local only (this doc update on `feat/full-stack-audio`;
  remote branch verified absent):
  `3fa6d49 feat(music): add music_mix loop/duck/loudnorm tool with synthetic tests` ·
  `8227d83 docs(music): wire the music bed into assembler craft and worker contract` ·
  `b5caa7a docs(odd): record Point 2 evidence, smoke numbers and hashes` ·
  `cc71cde feat(emotion): wire per-channel emotion policy from segmenter to guion` ·
  this Point 3 evidence update.

## Next step

Delegate Point 4 (E2E mini-episode) to its own writer, reusing this doc:
60–90 s of narration under the P3 policy + ACE cue ducked via the P2 tool,
evidence in `tests/e2e/end-to-end-mini/`, operator ear verdict recorded.

# Voice-forge adaptations — [pause] intra-line, doctor, IndexTTS host contract, models record

**Feature:** `voiceforge-adaptations`
**Repos:** voice-forge (primary; branch `feat/pause-doctor-index-spec` → ff-merge `master` → push `origin`) · channel-studio (secondary; commit local on `feat/index-prototype`, NO push — operator: channel-studio not complete)
**Status:** done (2026-12-14) — voice-forge ff-merged and pushed; channel-studio committed local only
**Route:** delegated direct (writer trigger: multi-file code in voice-forge + tests + docs, one channel-studio file)
**Delivery strategy:** `ask-on-risk`
**Receipt-driven development:** off (global)
**TDD:** unresolved in both repos; run each repo's existing suite style (voice-forge: discover its runner from pyproject, non-slow subset; channel-studio: `python3 -m unittest discover -s tests`)
**Architecture decision (operator):** two-engine end state — Ming creates voices, IndexTTS-2.5 narrates with emotion dial. voice-forge is independent of channel-studio (standalone repo; channel-studio consumes it via the CLI/guion socket only).
**Adaptation source:** VoiceStudio @ `a8371baa` concepts only (AGPL — clean-room reimplementation from behaviour spec; NO code/regex/tests copied). Evidence: session research reports (VoiceStudio engine map; adaptation review).

## Tasks

- [x] **T1 — `[pause]` intra-line in voice-forge.** Pure span parser in
  `src/voiceforge/domain/script.py` (behaviour spec: `[pause]` bare = 350 ms;
  units `ms`/`s`/bare number; clamp 10 000 ms; adjacent markers sum; leading
  marker → empty first span; unknown `[...]` tags pass through as text).
  `DialogueService` synthesizes span-by-span via the existing `SpeechSynthesizer`
  port, applies per-span `tempo` BEFORE stitching (authored silences never
  stretched), hands assembler flat `[(wav, pause_ms)]` segments (already accepted).
  Declared interactions in code/README: authored silence stacks ON TOP of
  punctuation pauses; combining markers with whole-line duration targeting is
  refused loudly where the port cannot mean it (per-span only). Unit tests:
  parser spec cases + service stitching with fake synth (existing test style).
  Check: voice-forge non-slow suite green incl. new tests.
- [x] **T2 — channel-studio `spoken.py` bracket masking.** `spoken()` must mask
  `[...]` spans before digit spelling so `[pause 500ms]` passes verbatim
  (today digits inside would be spelled/refused). `tools/guion.py` passes
  markers through (verify, change only if it strips/refuses them).
  Check: `python3 -m unittest discover -s tests` green (174+new), incl. a
  spoken/guion test with a `[pause 500ms]` line.
- [x] **T3 — `voice-forge doctor` + engines table.** Data file (e.g.
  `engines.yaml`: id, role design|speech, display_name, model path env/default,
  `min_vram_gb` advisory, supports_emotion, supports_cloning, isolation,
  install_hint, setup_snippet) covering actual engines: ming, chatterbox, qwen,
  cosyvoice3 (GGUF present, unwired), indextts (planned host — unavailable until
  T4 host exists; do not fake availability). Read-only CLI printing availability,
  reason, hint, host VRAM vs floor (advisory), and would-be narrator. Existing
  `narrator_engine` selection keeps working unchanged unless sharing the table
  is trivial and test-covered.
  Check: `voice-forge doctor` runs and output matches reality (index-tts reported absent).
- [x] **T4 — IndexTTS host contract + emotion mapping (spec-side, no GPU).**
  Spec doc in voice-forge `docs/` for the future HTTP host on the qwen precedent:
  endpoints, `/health` capability block (sample_rate, supports_emotion,
  min_vram_gb, languages, self-reported VRAM), field allowlist for `/synthesize`
  (unknown keys rejected loudly), per-op timeouts, wedge kill/respawn, explicit
  up/warm/render/down cycle (no auto-reap default). Pure mapping module +
  unit tests: emotion axes→`emo_vector` order
  `[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]`,
  `intensity`→`emo_alpha`, `hint`→`emo_text` path, `speed`→`duration_factor`
  clamped 0.5–2.0. No model load, no weights touched.
  Check: mapping tests green; spec doc present and referenced from architecture docs.
- [x] **T5 — `ref_transcript` at register-candidate (quick win, if low-risk).**
  When registering a designed voice candidate, copy the recipe's known
  `preview_text` into the catalog entry's `ref_transcript` (IndexTTS cloning
  benefits; qwen host already switches mode on transcript presence). If the
  registration path makes this invasive, skip and report exactly why.
  Check: existing catalog/registration tests green; new behavior test if added.
- [x] **T6 — Tested-models record + licence correction (voice-forge docs).**
  New docs page (e.g. `docs/models-tested.md`) + README/architecture updates:
  per model — status (in use / superseded / rejected-locally / researched-not-tested)
  and WHY, honestly: Ming (voice creation kept; narration rejected by ear:
  metallic/boxy), Chatterbox (current default; fixed ~192–198 wpm, upstream
  retired → superseded by IndexTTS once wired), CosyVoice3-GGUF (measured:
  mel-resize speed only, L3 seed truncation, not recommended), Zonos3 (noise +
  dropped words; deleted), F5-Spanish (weak speed dial = pad silence; CC-BY-NC;
  deleted), IndexTTS-2.5 (ADOPTED for narration pending host wiring; emotion
  dial verified moving F0; bilibili license — exception to Apache/MIT rule
  documented, thresholds inapplicable at operator scale, LICENSE retained in
  models dir), Qwen3-TTS (host precedent; speed is atempo there — excluded
  mechanism), researched-not-tested: VoxCPM2, OmniVoice (CC-BY-NC), MOSS-TTS-v1.5,
  dots.tts (one honest line each). Correct the stale statements that IndexTTS is
  licence-excluded (README/architecture). Registry on the doctor table stays truthful.
  Check: grep shows no stale "IndexTTS excluded" claims; links resolve locally.
- [x] **T7 — End-to-end smoke + publish.** One real line with `[pause 500ms]`
  through voice-forge fragments path on the current default engine; measure the
  interior gap (≈500 ms ±50) from the output wav (ffmpeg silencedetect or existing
  harness) and record it. Then: ff-merge `feat/pause-doctor-index-spec` → `master`,
  push `origin master` (voice-forge ONLY). Channel-studio: commits stay local.
  Check: push succeeds, remote master == local master; both suites green as left.

## Verification evidence (filled 2026-12-14, observed outcomes)

- **voice-forge suite:** `uv run pytest -q -m "not slow"` → **434 passed**
  (baseline 391; +16 pause, +2 catalog, +13 mapping, +12 doctor). Runner
  discovered from `pyproject.toml` (`pytest`, `slow` marker = real engine/GPU,
  excluded).
- **channel-studio suite:** `python3 -m unittest discover -s tests` →
  **Ran 179 tests, OK** (174 baseline + 5 new bracket tests).
- **T7 smoke (real line, fragments path, default engine Chatterbox):** GPU
  snapshot before `up`: RTX 4060 Laptop, 8188 MiB total / 7537 MiB free (gate
  ≥2.5 GiB passed; nothing killed). Warm 5.0 s, 1 fragment (5.34 s), engine
  down after (`via: signal`). `silencedetect=noise=-50dB:d=0.1`: raw interior
  silence 1.058 s — attributed by a control render (span texts as two lines):
  span 1 wav = 2.320 s with 475 ms engine tail padding; span 2's internal
  115.8 ms silence sits at 3.154583 s in the marker render vs 0.334583 s in
  control → span 2 placed at exactly **2.820000 s = 2.320 + 0.500**: the
  authored `[pause 500ms]` landed exactly; the extra audible gap is engine
  span padding, not authored silence. Record: voice-forge
  `tests/e2e/pause-marker/README.md` (evidence wavs gitignored there).
- **T3 doctor (live run matches reality):** host VRAM 8188 MiB total / 7537 MiB
  free; would-be narrator `chatterbox` (auto + model present); ming
  available (design), chatterbox available (speech), qwen available (host
  script present, venv not probed), cosyvoice3 **unwired**, indextts
  **planned** (weights present on disk explicitly do not fake availability).
- **T6 stale-claim grep:** no current-state "IndexTTS excluded" claims remain
  in README/architecture/AGENTS/context/roadmap-normative text; remaining
  mentions are dated history (changelog 0.2.0 entry, roadmap 2026-11-20
  decision-log row, immediately superseded by the 2026-12-14 row) and the
  models-tested page describing the superseded rule. Local links verified
  (`docs/models-tested.md`, `docs/index-tts-host.md`, `engines.yaml` exist).
- **Core purity check:** `grep -rn "qwen|torch|indextts|zonos" src/voiceforge/domain
  src/voiceforge/application` → no hits (mapping lives in adapters).

## Commits (work-unit evidence)

Voice-forge (branch `feat/pause-doctor-index-spec`, ff-merged to `master`, pushed):

- `2178e9a` feat(pause): authored [pause] silences inside a synthesised line (T1)
- `a389220` feat(catalog): register the preview text as the candidate's ref_transcript (T5)
- `308eb7e` feat(indextts): pure emotion mapping and the HTTP host contract spec (T4)
- `6fa6f03` feat(doctor): read-only engine diagnostics over the engines table (T3)
- `889f7d5` docs(models): tested-models record and the IndexTTS licence correction (T6)
- `9536ca4` test(pause): real-line smoke record for the authored 500 ms silence (T7)

Publish proof: `git push origin master` → `24674c0..9536ca4 master -> master`;
`git ls-remote origin master` == local master ==
`9536ca4b6599d00c732137b7865cf3f6fb671de6`.

Channel-studio (branch `feat/index-prototype`, **local only, no push**):

- `f811721` feat(spoken): mask bracket spans so [pause] markers pass verbatim (T2)
- this feature-doc update (docs commit on the same branch)

## Residual risks / honest carry-overs

- Punctuation stacking is **uncalibrated**: authored silence stacks on the
  engine's punctuation pauses by construction, but the engine-side pause per
  sign (~0.2–0.45 s, measured pre-feature) was not re-measured per span.
- Interior span padding: per-span synthesis inherits each span wav's engine
  head/tail padding (475 ms tail measured on span 1), so the *audible* gap
  exceeds the authored one unless a montage trims. `--trim` only trims line
  ends, not interior span joins.
- IndexTTS host is **spec + mapping only**; `duration_factor` × markers: the
  mapping is per synthesize call, and markers resolve to per-span calls with
  silence unstretched, so no whole-line duration factor ever applies to a
  marked line (refused by design — no such field exists in the port).
- Fragments manifest keeps the original line text (with markers); a future
  `verify-lines` coverage comparison would need marker-stripped text.
- Pre-existing untracked `engines/index-tts/` in voice-forge (prototype venv)
  left untouched and uncommitted.

## Next step

IndexTTS HTTP host implementation is the named follow-up (spec from T4), gated
by its own task when the operator says go. Channel-studio branch
`feat/index-prototype` remains unpushed by operator decision.

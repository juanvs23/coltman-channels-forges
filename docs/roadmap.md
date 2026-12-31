# Roadmap

What is next, and the debts that are scheduled rather than hoped. A `[DEBT]`
marker names the shortcut; the resolution is a step here, not a wish.

## Now

- [x] **Factory hardening closed (`2026-12-31`, `ALL 9/9 FACTORY GATES GREEN`).**
  Existing channels and episodes served as proving grounds to seal the reusable
  production line: declarative `workers/platforms.yaml` registry driving
  `export_social_bundle.py` and `dispatch_episode.py`; staging anti-leak,
  `host_traits`, `require_faction`, `require_all_hosts`, and
  `fidelity`/`era_context` in `compile_visual_prompts.py` + `gflow_cast_sheets.py`
  (`nano3` → `nano21`); `canvas_lint.py` + `assets/sfx/animation-map.yaml` wired
  into `layout_lint.py` (Gate #9; Gate #6 restricted to `persistent-scene`) and
  `new_episode.py`; pre-render `emotion_lint.py` / `narration_lint.py` wired
  into `layout_lint.py` (Gate #10); and zero channel IDs left hardcoded in
  `publish_episode.py` (`disclosure_suffix`) or `build_short_endcard.py`
  (`short_endcard`). Full record in `docs/changelog.md` (`2026-12-31`).
- [ ] **First clean end-to-end production run on the sealed factory.** Run one
  brand-new `persistent-canvas` episode and one `persistent-scene` episode
  through `new_episode.py → layout_lint --stage pre-render → dispatch_episode.py`
  before adding any further linters or abstractions (YAGNI).
- [ ] **Legacy episode debt (optional, operator-prioritized):**
  - `tecnologia-sin-humo/wireguard-vpn`: generate `1280×720` thumbnail + upload 3 Shorts (`s1/s2/s3`).
  - `desde-el-inmaterium/cap-003-guerra-en-el-cielo`: decide whether to regenerate `p04`, `p12`, `p21` before `2027-01-09`.
  - `tecnologia-sin-humo/profile.yaml`: review `min_gap_days: 4 → 2`.
  - Meta Business Suite remains manual for Facebook Reels until App `channel_studio` leaves Development Mode.
- [x] **The sockets law (§4) has a guard and a probe.** `AGENTS.md` §4 — no
  catalog, craft or channel may name a tool — was a comment with no
  enforcement; nothing refused a tool name below the boundary. Landed
  2026-12-04: `tests/test_sockets.py` declares in one place every tool,
  model, endpoint and version this project has ever wired, fails while a
  name in `workers/` is undeclared (the swap is recorded at the moment the
  list grows, so the guard learns instead of being remembered), and refuses
  any declared name under `catalogs/` or `agents/`, naming the file, the
  line number and the line. `tools/probe.py` tests a candidate before it is
  registered: `--dry` (the default) checks every worker entry structurally —
  the call shape, the capability, the auth expectation, the cost note and
  the retire note — with no network and no process; `--live` runs one
  entry's smoke command and refuses more than one per invocation, because
  the card is one GPU at a measured 8188 MiB and two heavy generators at
  once is an impossibility, not a preference. The swap is now: write the
  entry, probe it dry and once live, re-run the suite — it fails until the
  new tool's name is declared. Retiring is deleting the entry: nothing
  below the boundary moves, because nothing there names the tool.
- [x] **Run persistence and the assembler contract land; the shared tail routes
  both new stages.** `tools/store.py` now keeps runs, artifacts, claims, gaps and
  capability calls in one SQLite database, with hashed stage artifacts and an
  atomic resume record. `agents/assembler` owns the single plan-and-execute
  montage pass: audio, scene track, then montage, with no committed stage
  re-rendered and no uncommitted stage skipped. The `segmentation` and
  `montage` stages are now declared in `flows/contract.yaml` and routed by
  every regime flow through `flows/tail.yaml`
  (`retention → segmentation → produce → montage → seo → publish`), and the
  six flows resolve V1–V5. This is a contract landing, not a measured video
  render.
- [x] **The repository is public and `master` follows the work.** `origin` is
  `https://github.com/juanvs23/coltman-channels-forges.git`. On 2026-12-07 the
  operator chose a direct fast-forward merge over the five-PR chain
  (`odd/tasks/integration.md`, *Decision*): `origin/master` moved from `26245eb`
  to `fd4d624`, and at the close of the day he advanced it again to `3c4d7c1`
  (everything then on `docs-hygiene`). Later commits sit on `docs-hygiene` until
  the operator advances `master` again; the chain map stays as the record of how
  the 24 commits group.
- [x] **The crafts exchange what they say they exchange.** Reading the stages
  against each other found three broken handoffs: the CTA had two authors (the
  writers and the rubric own it, the segmenter expected retention to write it,
  and its e2e had run on a simulated retention); `upload` looked for the video in
  the production manifest, which runs before the video exists, and for `chapters`
  the SEO package does not have; `production` named the origin project as a
  source. Fixed, with `tests/test_oficios.py` (every craft a valid Agent Skill,
  referenced files exist, every craft run by a flow or explained) and
  `TheHandoffCase`, which fails on the three defects against the old crafts.
- [x] **The documentation stops naming the origin project.** `TheOriginResidueCase`
  fails any live surface that names `src/network`, `network.tools`,
  `profiles/research` or `assets/catalogs`; `docs-contracts.md` moved to
  `docs/contracts.md` with a provenance notice (its 26 named guards are the
  origin's; see the debt `CONTRACT-GUARDS`).
- [x] **The four sockets are documented against the tools as they are.** Each
  `workers/*.md` was rewritten from a read-only review: a port contract (what any
  local or paid replacement must answer), real versions, ports and measured
  limits, and a `**Smoke:**` where a cheap command exists. The music worker named
  a folder and port that do not exist; the images worker quoted an undocumented
  timing; voice records a role-to-slug gap. Open joins: `SOCKET-GAPS`.
- [x] **Render decision: HyperFrames primary, fframes second.** The operator's
  call after the spike in `tests/e2e/fframes-hook/`: the same hook HyperFrames
  rendered in 43.8 s renders in 6–28 s in fframes (1.6× to 7×, files 2–4× larger,
  byte-identical on repeat, `inspect` and `audio analyze` working); ducking drops
  the bed exactly 12 dB but never releases inside a single narration file. Not
  wired: no gate, motion, captions or full chapter yet.
- [x] **Blender MCP installed as an operator tool.** The official Blender Lab MCP
  runs under `/mnt/1TB/IA/blender-mcp` with its add-on enabled in Blender 5.2.4
  LTS: 41 of 41 server tests, 38 of 41 against a real Blender (the 3 errors are
  its documentation tools, an upstream defect). Not registered in any harness; it
  runs arbitrary Python, so it works on copies.

## Next

- [ ] **Chapter 2 rendered with the ratified voice — verify/re-scope.** The
  operator confirmed on 2026-12-23 that Pasado Oscuro videos were uploaded;
  verify whether this chapter-specific render work is still needed or should be
  re-scoped. Historical note: the brief is complete; the decoration engine's
  output has the defects `docs/narration-engine.md` measures, so the chapter is
  written by the strong model through the instrument and the prose it earns is
  kept line by line.
- [ ] **The two similar tests** the operator set: one chapter of Báthory, one
  regime of the catalog, both through the instrument —to know whether the
  register travels or was one episode's luck.
- [ ] **The narrator per posture.** Measured: the current throat serves
  witness-of-the-scene and carrier-of-the-rumour; the reader-of-the-file needs
  another throat and it is cloned with a measured reason, not on faith.
- [ ] **Explainer-video transfers (queued 2026-12-15).** From
  `doorlessai/explainer-video` (MIT; review in session): (1) readcheck-style
  visual QA gate for the HyperFrames builder (text bounds/collision/frozen
  frame at scene midpoints from fragment timings); (2) procedural Foley bank
  + loudnorm final pass inside `music_mix.py` (summed after ducking, cues
  from writer visual intents); (3) anti-slideshow intent discipline
  (`visual_brief` object→action→place→idea sentence + `camera_motive` +
  type budget per beat in `craft/scenes.md`); (4) SRT sidecar export from
  authoritative fragment timings; (5) 9:16 safe-zone layout rules for Shorts
  derivations (re-authored per scene, never cropped); (6) poster/contact-sheet
  sampler for review. Clean-room only; sequenced after the
  Báthory prologue short test closes (same builder files).

- [x] **Role to voice** (2026-12-07): `tools/guion.py` writes the voice socket's
  guion from the segmenter's lines; `workers/voice-slugs.yaml` is the adapter
  table; refusals instead of guesses.
- [x] **A pace control that works, and the instructions that contradicted it**
  (2026-12-07). voice-forge 0.20.0 gained `tempo` (`render --tempo 0.72`); the
  model's pauses come from punctuation (`tests/e2e/voice-model/`). The review of
  every agent found that the writers' prose engine (`craft/prose-prompt.md`) told
  the writer *not* to punctuate for breath ("a comma does not buy a pause") and the
  segmenter's skill said the pipeline "does not read punctuation": both false, both
  fixed, with a shared rule in `craft/prose.md` (a mark every 3–4 words, no
  sentence over 22 words), a sentence-ceiling guard in the segmenter, and a
  declared `tempo` in production's manifest passed on by the assembler. Three
  guards in `TheHandoffCase` fail on the old text. The numbers (3–4 words, 22) are
  the operator's to confirm by ear. **Corrected 2026-12-08: `tempo` is not for narration.**
  Heard: both stretchers (rubberband, atempo at 0.82) sound robotic, the raw and mastered
  renders do not. Narration is paced by articulation plus spacing (`docs/locutor-norms.md`);
  `guion.py --tempo` stays as a theatrical effect and warns.
- [x] **The reading rate has one meaning and one owner** (2026-12-09, decided by the operator).
  `narrator.reading_rate_wpm` is the GLOBAL pace of the finished piece, silences included;
  `narrator.articulation_wpm` (optional, measured: 198 for Pasado Oscuro's voice, not declared for
  the other channel) is the voice without silences. The four writers copy Z from the profile and
  back-fill `estimated_duration` after the prose; the segmenter counts once (`speech_s +
  Σ pauses`, never words over the global rate plus the silences) and sizes the silence budget
  from the two rates, reporting `global_wpm`; production and the assembler no longer carry
  `tempo`. Guards: `TheHandoffCase` (two tests that fail on the old text). **Still open:**
  the `pace` tokens are not calibrated by ear (items below); `narration_lint.py` now checks a
  script's global rate against the documented delivery band when `--channel` is given, using the
  proposed bands in code (slow 62-126, measured 126-179, brisk 179-241 wpm).
- [x] **The pause between lines is the segmenter's** (2026-12-09, decided by the operator).
  `production` declares no pause and no tempo; the assembler executes `pause_after_ms` and never
  resizes it.
- [x] **Narration pacing rebased on the reference MP3; one mechanism materialises the pause**
  (2026-12-13). Measured reference: articulation ~179 wpm, global ~140 wpm, phrase-break
  gaps median 0.57 s concentrated in 0.5–0.8 s at ~7 words per phrase. The 179 wpm is not
  renderable here (engine articulation fixed ~198, kept in `pasado-oscuro`'s profile);
  `reading_rate_wpm` moved 150 → 155 as the forecast global pace under faithful pauses —
  ordinary `pause_after_ms` 500–800 ms (target ~600) at punctuation-closed sense groups,
  longer pauses explicit and rare, music carrying transitions. Single pause owner:
  `voice-forge render --fragments --trim` plus the per-line `join` override materialises
  each gap once; the assembler preserves it and adds no second empty segment. Still open,
  upstream: a true articulation lever in voice-forge (`docs/locutor-norms.md` §3/§6).
- [x] **The agents were reviewed in full and the hook rewritten** (2026-12-07):
  five independent reviews, about 85 findings, the load-bearing ones verified
  (`docs/agents-review.md`, raw reports in `docs/review-2026-12-07/`). The hook
  rules that made atmosphere the only legal material were fixed and guarded, the
  breathing rules became `tools/narration_lint.py`, `guion.py` gained `--tempo`, and
  the chapter-2 hook was rewritten with all four facts of its brief at 137 wpm
  (`tests/e2e/hook-v3/`). **Pending the operator's ear.** Open, by weight: the
  production to segmenter scene key and the manifest to `guion.py` link; the reading
  rate (five values, no owner); the thumbnail nobody produces and the publish gate that
  does not exist; the retention loop (5 of 11 dimensions, additions-only against the
  rubric's removals); ownership of loudness, music level, captions and the pause between
  lines; the other 159 lines of the chapter still fail the linter.
- [x] **`retention` ran for the first time, twice, blind** (2026-12-07,
  `tests/e2e/retention-hook-v3/`): both reviews `improve`; they agree that the waiting
  man is opened and dropped, that the closing contradiction is implicit and that the
  opening is a header; the `hook` score straddles the 0.7 gate (0.6 and 0.75). It found
  that the hook breaks the channel's own prologue mandate ("abre en la escena, no en la
  fecha"), and confirmed by running it the craft's defects: 5 of 11 dimensions, no way
  to say "cannot be judged", `addition` against `change`, no hook floor in the profile.
  **Correction (2026-12-08):** that run used the craft as written, a judge of the hook; the
  operator's design is that the hook is the writer's and `retention` writes and places the
  CTAs. **Next:** the writer reworks the hook (scene first, the fact in the second
  sentence: the profile's prologue mandate); `retention` is rewritten as the CTA agent,
  which needs the decisions listed below.
- [x] **`retention` is the CTA agent** (operator's design, 2026-12-08; `tests/e2e/cta-cap2/`).
  Done: the writer declares `hooks`, `resolutions` and a `peak` in its plan (`craft/scenes.md`,
  checked by `tools/narration_lint.py --plan`); `retention` writes and places the CTAs (an end
  screen, a subscribe after the peak, keep-watching CTAs that scale with the length, never in
  the first 15 s, never right before a hook or while one is open); the channel profile holds
  the policy (`retention.cta`, `narrator.reading_rate_wpm`); the improve loop and the
  retention rubric gates are gone (the rubric is the writer's own); `--ctas` checks the CTAs.
  Run twice blind on chapter 2 it found that a 19-minute chapter takes no keep-watching CTA.
  The operator settled that the subscribe and the end screen close the video as one gesture
  (the hat passed at the very end, then the notice of the next show, faded in the montage).
  **Open:** a real run where the writer declares its own hooks.
- [ ] **Create the community** (the operator's, wanted soon). It does not exist, so no profile
  declares it and `retention` writes no community CTA; when it does, add `retention.cta.community`
  (`say`, `url`) and `community` to `kinds` in each profile.
- [x] **The profile schema is enforced and brought up to the profiles** (found 2026-12-08, landed
  2026-12-12 in `project-truth-sync`). `tools/validate.py` now hand-checks the schema (stdlib
  only, no `jsonschema` dependency): undeclared keys, missing required blocks and out-of-bounds
  values such as a `gap_ms` of 99999 are refused by name. The schema declares what the live
  profiles and readers already said (`representation.scope` + `instruments` on both sides,
  `structure.delivery` as [planned]); `directives` is optional and [planned]. Drift between
  schema, guide, live profiles and the validate/brief readers is guarded by
  `tests/test_profile_shape.py`.
- [ ] **The narration sounds rushed, flat and empty: four causes, four fixes**
  (`tests/e2e/pacing-diagnosis/`). (1) Pace: the voice speaks at 192–198 wpm
  against a 137 design; a time-stretch was tried and **rejected by ear** (robotic), so the
  pace is spacing (`docs/locutor-norms.md`). (2) Silences: **done 2026-12-08**:
  `render --fragments --trim` plus `join --gap-ms` give exact silences (measured within 50 ms);
  what is left is to split lines at sense groups (next item).
  (3) Sentences of 27–38 words fail the craft's own air test: pick a ceiling and
  guard it (`PROSE-LINT`). (4) Content: the hook used 1 of the 5 documented facts
  the brief offered, 2 of 24 hook lines carry a fact against 37% for the chapter;
  the hook must carry a located fact or contradiction, and retention must run on it.
- [x] **Listen to the emotion samples and decide** (2026-12-08). Decided by the operator's ear:
  Chatterbox at its defaults (`exaggeration` 0.5, `guidance_scale` 0.5) interprets best; the
  expressive settings (1.1, 1.4) did not sound better and the measured intonation did not move
  across the whole grid (7.0–7.6 semitones). Ming has a free-text emotion channel that does move
  intonation (8.3 against 6.5 semitones) but sounds thin and high to the operator; CosyVoice3's
  `instruct` moves pace and intonation but the operator hears the voice rising at the end of every
  word. **Open:** emotion lives in the script and the spacing (short lines, a silence before each
  revelation, the cut-off), or Ming on the strongest lines only (risk: two timbres in one video).
  `tools/guion.py` still emits no `emotion`; `speed` and `tempo` are not levers.
- [ ] **Close the rest of `SOCKET-GAPS`, in this order:** the profile's
  `adapters:` key (the swap point towards paid tools), slugs for `alex_deep` and
  `iris_warm` once heard, then mood-to-music parameters, listened to before
  trusted, and delivery to emotion and speed.
- [~] **Audio montage in this repository** (next, from `docs/locutor-norms.md` §5). `tools/montage_timings.py`
  reads voice-forge's fragments manifest (file, real duration, `pause_after_ms`) and returns global timings
  (per-line start/end/total) for montage/subtitles; `--gap-ms` is a fallback when pause is missing. The join
  itself remains `voice-forge join`.
- [x] **Split lines at sense groups** in the segmenter (2026-12-13, ordinary narration): lines break
  where the writer's punctuation closes a sense group, ordinary pauses land in the 500–800 ms band
  (target ~600 ms), forecasting ~155 wpm global at the fixed ~198 articulation. Still open: doing
  this by the delivery's `pace` token (next item) — a slow delivery spreading silence over groups of
  0.5–1 s, a frantic scene with short lines and a long silence after the cut.
- [ ] **Calibrate the `pace` tokens** (`catalogs/deliveries`: `slow`, `measured`, `brisk`; `validated_against: null`)
  as global words/min bands in code, not in the catalog (Wainschenker 2001, Rioplatense: slow 62–126,
  normal 126–179, fast 179–241); `frantic` only as a per-scene override.
- [ ] **Wire the voice checks into the flow:** run `voice-forge verify-lines` on every render and refuse
  a script whose numbers `tools/spoken.py` cannot resolve (3.5, 12-10-2024, A4); decide who runs it
  (production). The check found a real defect on its first run (the language never reached the engine).
- [ ] **Push voice-forge** (the operator's order): 7 local commits from `1f92109` to `3cca7d6`.
- [ ] **Voices for other channels, untried:** design with Qwen3-TTS VoiceDesign or VoxCPM2 (Apache); voice
  conversion with Chatterbox's own VC task; dots.tts and FireRedTTS3 as engines. Zonos3 (1.2 GB) and
  CosyVoice3 (2.2 GB) are installed and rejected; the operator keeps them for now.
- [ ] **Emotion with Chatterbox is unmeasured by ear:** `exaggeration_for` folds the eight axes into one
  number by arousal (a heuristic); the operator has not heard it with a directed line.

- [ ] **One scene decides the renderer.** Ken Burns on a still, word-by-word
  captions in Spanish, a transition and a lower third, built in HyperFrames and in
  fframes: time, picture quality and what it costs an agent to write each.
- [ ] **A quality gate for the second renderer.** `inspect` and `audio analyze`
  are the raw material; nothing wires them as `gate.sh` does for HyperFrames.
- [x] **Narration mastering** (2026-12-08): the operator heard `loudnorm` as dirt. voice-forge's master
  is now one constant gain plus a true-peak limiter, default **−18 LUFS** (the voice is quiet and peaky:
  −33 LUFS raw, 22 dB crest; −14 would squash 8 dB of peaks). **Still open:** decide the music bed level
  against the voice at −18 LUFS, and whether −18 is the final delivery level for YouTube (the −14 reference
  comes from third-party sources, not from YouTube's own page).
- [ ] **Pin HyperFrames.** The CLI on this machine is 0.9.104; the repository is
  at 0.10.20. Pin one version and run `tools/gate.sh` on a golden composition
  before moving it.
- [ ] **Blender, when a channel needs 3D:** register the MCP (the operator's
  step), then one scene exported to glTF or frames and taken as media by a
  composition; for automation, the headless subprocess adapter.

- [x] **The flows resolver landed; the motor has not.** `flows/` now holds
  the declarative flow — contract vocabulary, shared tail, six regime flows,
  the V1–V5 validator — and `tools/flows.py` resolves a regime's graph or
  refuses; nothing executes it. The engine decision is deferred (provisional
  B1: the session is the motor). Three things it does not close: prose is
  still unchecked (`PROSE-LINT` stays open — flows validate the graph, not
  the text); the dramatisation gate is declared — the operator declared
  `lore-canon: may` and `curious-facts: may_not` on 2026-12-03, and both
  regimes now resolve their writer —`facts-writer` and `canon-writer`,
  restored on 2026-12-04 after a wrong retirement — and `REGIME-REGISTRY`
  stays open (the narration register per regime, whether the scene sheet
  `craft/dramatisation.md` now applies to `lore-canon`, and who writes the
  one regime that has no writer of its own, `current-affairs`);
  and `AGENTS.md` §7 still holds — `flows/` never calls a model and never
  decides.

- [ ] **Source acquisition and imaginador remain decisions, not components.**
  The hybrid research layer has landed: `craft/research.md` owns the shared
  claim and claims-brief law, `agents/researcher/SKILL.md` applies each evidence
  regime's policy, and the four evidence flows route research to it. The agent
  consumes supplied source notes and never fetches its own facts; who acquires
  those notes, from where and with what budget is a separate decision.
  `fiction-original` stays provisionally on storytelling until the world-bible
  lifecycle decides imaginador. No acquisition adapter, imaginador, engine,
  state file or event log is part of this layer.

## Debts

### [DEBT] PROSE-LINT — brief-vs-text invariant checker (first slice landed)

**What was shortcut:** the narration engine's four invariables are verified
by eye. **Current reality:** `tools/narration_lint.py` already covers
breathing/sentence-ceiling, hook claim, repetition, chapter floor
(`seo.chapter_floor_min`), and plan/CTA checks (`--plan`, `--ctas`), but it is
not the full brief-vs-text invariant checker this debt named. **First slice
landed:** `tools/prose_lint.py` (`tools/prose-lint.py` symlink) checks
same-length 1-edit token corruptions against brief tokens and status shifts
from unknown (`no consta`) to asserted absence (`no hubo`). Guard:
`tests/test_prose_lint.py` fails on the corrupted run D text with exactly the
two named findings. **Still missing:** full brief exact-block parsing, robust
name/figure mismatch detection, DESCONOCIDO assertion coverage beyond the
first case, out-of-vocabulary content words, and length-out-of-range checks.

### [DEBT] REGIME-REGISTRY — six regimes have no narration register

**What was shortcut:** the prose craft was written for dramatic-history and
inherited as universal. **Why justified:** the register follows the posture,
and only one posture is proven. **Target:** each regime declares a
`narration:` block (register, posture, rhythm, human sentence, atmosphere)
and the profile's style choice is validated against the regime's ceiling.
**Steps:** (1) write the six blocks in the regime files; (2) split
`craft/prose.md` into hygiene (universal) and registers (per posture);
(3) `validate` refuses a style that contradicts the ceiling. The universal
dramatisation layer now exists at `craft/dramatisation.md`; the permission is
declared per regime in `catalogs/research/contract.yaml` —`may`, `may_not`,
`undeclared`— with one line of law per regime file, and the screenwriter
(`agents/screenwriter/SKILL.md`) —which imports the ten speculation conditions
and the eight forbidden validation gates— refuses a regime that is refused or
undeclared, never guessing a permission on its behalf. The operator's
decision on `curious-facts` and `lore-canon` is MADE (2026-12-03):
`curious-facts: may_not`, `lore-canon: may` — and both regimes now have the
writer that decision released: `facts-writer` and `canon-writer` were retired
to `docs/archive/` on 2026-12-04 on a wrong diagnosis and restored the same
day, byte-exact, because each was already the writer its regime asks for.
The writer family is four live writers —`screenwriter` (`dramatic-history`,
`may`; `fiction-original`, `may`), `documentary-writer`
(`technical-documentation`, `may_not`), `facts-writer` (`curious-facts`,
`may_not`) and `canon-writer` (`lore-canon`, `may`)—, and `current-affairs`
is the only regime with no writer of its own: it borrows
`documentary-writer` provisionally, and its permission is `may_not`.
What remains open, flagged and NOT closed by any of this: every regime's
`narration:` block (all six were absent when resolved through
`tools/load.py research <name>` on 2026-12-07), the prose hygiene/register
split, style-ceiling validation, whether speculation on the void is admitted,
and, for `lore-canon`, whether the scene sheet `craft/dramatisation.md` now
applies under `may`.

### [DEBT] SPEAKER-FRONTIER — resolved 2026-12-04

**What was shortcut:** `script.json` dropped the source contract's speaker mark,
so dialogue arrived embedded in prose and the chapter-2 segmenter run routed
zero lines to a second voice. **Why it is justified:** the contract repair and
its guard land without rewriting the immutable pre-fix measurement; only a new
run can prove the axis. **Fix landed 2026-12-04:** the four writers now declare
`NARRADOR (VO):` / `PERSONAJE (id):` or their narration-only refusal, the
segmenter maps the marks to `voice` and `speaker`, and
`tests/test_speaker_frontier.py` guards the frontier. **Resolved 2026-12-04:**
both dramatised writers declare `planning.anchors[].id`, and the guard requires
one-anchor resolution and rejection of undeclared ids.
`tests/e2e/speaker-frontier-cap2/` verifies the two-voice axis: 4 marked lines
became 4 routed dialogue lines, with 0 unmarked lines. Its dated addendum
identifies the manual join as pre-fix; no measured result was changed.

### [DEBT] CEILING-PER-REGIME — two regimes declare one

**What was shortcut:** only `dramatic-history` and `technical-documentation`
declare a `content_ceiling`. **Target:** the other four —`lore-canon`,
`curious-facts`, `fiction-original` and `current-affairs`— declare one;
`validate` refuses a channel whose style contradicts its regime's ceiling.
The 2026-12-07 door audit corrected these counts only: the four declarations
and style-ceiling validation remain open.

### [DEBT] SOCKET-GAPS — the sockets are documented, two joins are not built

**What was shortcut:** the 2026-12-07 review of the four tools found three
joins that a person did by hand. **Why justified:** the harness drives the
tools and the core had to work first. **Closed 2026-12-07: (1) role to voice**
for narration, by `tools/guion.py` and the adapter table
`workers/voice-slugs.yaml` (dialogue needs an explicit `--cast`; voice-forge's
own parser accepted the 166 lines of the chapter-2 segmentation). **Still open
within it:** a slug for `alex_deep` and `iris_warm` after hearing candidates, and
delivery to emotion and speed. **Target of the rest:**
(2) a mood-to-parameters mapping for music (`energy`/`valence`/`tempo` to
prompt, `bpm`, `key_scale`), unheard and still `provisional`, plus a strategy
for pieces above the 480 s job; (3) per-line timings from the voice render: **now
provided** by voice-forge's fragments manifest, not yet read by a montage tool. **Steps:** each is an adapter, never a catalog or a craft; the port
contracts in `workers/*.md` say what it must answer. The profile still has no
key that chooses an adapter (`adapters:`); that is the swap point for paid tools.

### [DEBT] VOICE-FORGE-METALLIC — mitigated 2026-12-26 (Q greedy + 25 ms fade-out + artifact detector)

**What was found & fixed:** Forensic A/B (`tests/e2e/voice-forge-metallic/`) ruled out EQ, `soxr` resampling, and `bf16` vocoder precision (`s2mel` and `BigVGAN` already run in FP32; full FP32 OOMs on 8 GB RTX 4060). Two real defects caused operator-heard artifacts: (1) stochastic GPT sampling (`temp=0.8, top_p=0.8, top_k=30`) on Spanish sibilants/consonants like *"castigar"*, and (2) trailing EOS bursts (`peak 0.005–0.138` after dead silence) escaping `_EOS_SILENCE_DB = -48.0` / `_EOS_MIN_PEAK = 0.02`. **Implemented in `/mnt/1TB/IA/voice-forge` (`51/51` unit tests green):** env-configurable greedy decoding (`VF_INDEXTTS_TEMPERATURE=0.1`, `TOP_P=0.2`, `TOP_K=1`, operator ear winner `Q`), mandatory `25 ms` cosine tail fade-out on both `index_tts_host.py` and `ffmpeg_trimmer.py` (`_EOS_SILENCE_DB = -65.0`, `_EOS_MIN_PEAK = 0.003`), and automatic artifact flags in `prosody_check.py` (`TAIL_BURST`, `CLIPPING`, `HF_HARSHNESS`). **Replacement engine tested & rejected:** `VoxCPM2` (Apache-2.0, `48 kHz`, `6.7 GiB`, `RTF ~0.80`) was rejected by ear (hoarse, unstable/inverted emotions) and deleted.
**Remaining watch item:** Monitor ear quality of `Q (greedy)` across upcoming episodes; revisit replacement engines only if `22 kHz` `IndexTTS-2.5` regresses or a better Apache-2.0 `≤ 8 GB` Spanish emotional model lands.
- **2026-12-28 note (non-blocking):** operator heard subtle intermittent "small/bad speaker" coloration in `WireGuard v6` (`tecnologia-sin-humo-narrador`, MP3 proxy review in FableCut). Non-blocking for current release; check raw `narration-v6.wav` vs `IndexTTS-2.5` `22 kHz` band limiting during next voice-forge maintenance pass.

### [DEBT] CONTRACT-GUARDS — `docs/contracts.md` names guards that are not here

**What was shortcut:** the registry was copied from the origin project with its
26 named guards (`tests/test_*_contract.py` and others); none existed in this
repository when the debt was recorded, and a provenance notice opens the file.
**Progress 2026-12-12:** contract 1's profile-shape guard now exists
(`tests/test_profile_shape.py`, with `validate.py` enforcing the schema by
hand-checks) and the registry's claim for that guard was corrected; the rest
of the named guards are still absent. **Why justified:** the laws are
the reference and the five suites that run here cover the door, the sockets, the
crafts, the flows and the research. **Target:** for each law, port its guard or
retire the law from the registry. **Steps:** (1) list the laws whose guard is
absent; (2) port the guards of the contracts a flow depends on first (retention,
publication, grounding); (3) delete what no longer applies, in the same commit.

## Done this session

See `docs/changelog.md` (2026-12-07 entries). In short: the PR chain was
mapped and then replaced by a direct merge; the crafts' handoffs and the
documentation's origin residue were fixed and guarded; the four sockets were
rewritten from their tools; fframes was measured against HyperFrames (primary
stays HyperFrames); the Blender MCP was installed; the vault and `documentacion/`
got their notes. Tests: 71, all passing.

**2026-12-08, the voice** (`docs/locutor-norms.md`, `workers/voice.md`): pace is articulation plus spacing,
never `tempo`; voice-forge gained fragments, trim, join, `--rate`, a constant-gain master, Chatterbox as the
engine and `verify-lines`; `tools/spoken.py` spells the numbers; the channel's voice is `storyteller_grave`
(Chatterbox, defaults), chosen by the operator's ear after Ming, Zonos3 and CosyVoice3 were rejected.
Tests: 146, all passing.

## Maturity (general) — 2026-12-20

Objetivo: pasar de "pipeline probado en 1 caso" a "sistema repetible por régimen/canal".

- [ ] **M1 — Pilotos E2E por régimen.** 1 episodio piloto real por régimen faltante: `fiction-original` (El Umbral), `curious-facts` (Dato vs Dato), `current-affairs` (En Contexto), `lore-canon` (Desde el Inmaterium), `technical-documentation`. `dramatic-history` ya probado (Peste Negra).
- [ ] **M2 — Bases de canal completas (activos).** Por canal activo: voz real diseñada+slug, estilo musical propio (muestra ACE aprobada), identidad visual/animación definida, biblia narrativa y formato fijo (ángulo/promesa/plantilla) cerrados.
- [ ] **M3 — Plantillas por tipo.** Formalizar plantillas: narrativa 5-actos (narrativos), `modular-blocks` (curiosidades), analítica `current-affairs` (gancho-noticia→qué pasó→cómo funciona→resultado/qué puede venir), procedural `technical-documentation`. Alinear kind/template/arc.
- [ ] **M4 — Calidad/medida.** Criterios de aceptación por etapa + checks automatizados (guion/claims/pacing/brand_limits) + bucle de evaluación de agentes de escritura (probar/cambiar si no convence) con métricas.
- [ ] **M5 — Operación publicable.** Canal YouTube real+alias por canal activo, convención de gemelo de idioma (reuso manual de assets agnósticos), checklist publicación/AI-disclosure/shorts/cards, flujo de correcciones (`current-affairs`).
- [ ] **M6 — Gobierno de datos.** Catálogos completos (moods/estilos música/visual, voces de reparto), trazabilidad de decisiones, tests de validación para nuevos catálogos.
- [ ] **M7 — Distribución multiplataforma (Shorts `85–88 s`, `≤ 90 s`, transversal).** Estándar universal único (`9:16`, `1080×1920`, autoconclusivo, cierre apuntando al canal) compatible con **Facebook Reels API (`≤ 90 s`)**, **TikTok Creator Rewards (`> 60 s`)**, **YouTube Shorts / Instagram Reels (`≤ 180 s` discovery)**, **Threads (`≤ 300 s`)** y **X**. Ver investigaciones verificadas en [`docs/research-multiplatform-2026-12-25.md`](research-multiplatform-2026-12-25.md) y [`docs/research-short-form-apis-2026-12-28.md`](research-short-form-apis-2026-12-28.md).
  - **Próxima fase de tools (prioridad tras cerrar `El Silbón`):**
    1. **M7.1 — Bundle exportable `H.264` MP4** (`9:16`, `1080×1920`, `30 fps`, `aac 48 kHz`, `85–88 s`) + campos de funnel por plataforma en `publication.json` (FB enlace en 1er comentario, IG link en bio, TikTok botón YT + búsqueda).
    2. **M7.2 — `tools/publish_meta.py` + `workers/meta.md`:** Facebook Reels (`POST /{page_id}/video_reels`, `rupload`, `SCHEDULED`, `is_ai_generated=true`) e Instagram Reels (`media` → poll → `media_publish`, `upload_type=resumable` con `Authorization: OAuth <TOKEN>`, `is_ai_generated=true`) usando *System User Token* en `config/tokens/` (gitignored).
    3. **M7.3 — `tools/publish_tiktok.py` + `workers/tiktok.md`:** arranque inmediato con `video.upload` (bandeja/borrador sin esperar auditoría); Direct Post (`video.publish`, `is_aigc: true`) solo tras pasar auditoría UX (evita el bloqueo `SELF_ONLY`).

Orden: M1 (Dato vs Dato) → M1 (En Contexto) → M2/M3 en paralelo → M4 → M5 → M7.

### Next Phases (operator order, 2026-12-26)
1. **Remaining channels:** `tecnologia-sin-humo` → **`el-umbral` LAST** (operator rule `2026-12-25`; `la-historia-rara` and `mente-en-corto` remain paused).
2. **Multi-platform social marketing system (`M7`):** exportable `85–88 s` (`≤ 90 s`) bundle and distribution adapters across YouTube Shorts, Instagram Reels, Facebook Reels, TikTok, Threads, and X.
3. **Optional `FableCut` human-edit layer (MIT, `ronak-create/FableCut`, socket under `workers/`):** co-editing handoff — agent assembles `<episode>/fablecut/project.json` referencing `master.mp4` (never recompressed H.265 `delivery.mp4`) plus separated stems (narration WAV, music WAV, optional third-party clips/markers); operator edits visually in the browser UI; agent exports the master via FFmpeg/FableCut and finishes with `tools/recode_h265_nvenc.sh` (`cq 23`).
4. **M8 — Sibling channels & dual-language pipeline (`extends:`, deferred until first EN sibling, 2026-12-30):** future English sibling channels (e.g. `from-the-immaterium`) inherit from a base Spanish channel via `extends: <parent_id>` in `profile.yaml` (~25-line deep-merge loader), overriding only `id`, `name`, `language`, `voice-register.md`, `narrator.voice`, `seo`, `publication.json`, and OAuth. Language-free visual assets (`assets/generated/` plates with zero baked text, 2.5D/parallax layers, particles, music stems, SFX timings) are produced **once** and reused across both languages; only script, `narration.wav`, PNG text overlays (`mq_*`, `loc_*`, `chr_*`, intro/outro), and thumbnail text are localized per language. Keep both invariants intact today (no baked text in AI plates; text overlays separate from base plates).

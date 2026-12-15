# Narrator intent chain — writer owns emotion/music/visual intent, downstream agents translate

**Feature:** `narrator-intent-chain`
**Branch:** `feat/narrator-intent` (channel-studio only, local; voice-forge untouched — its line/emotion contract already exists)
**Status:** T1–T8 complete (local; ear verdicts pending operator)
**Route:** delegated direct (one writer; craft files across writer agents + segmenter + assembler + workers + guion tool + tests)
**Delivery strategy:** `ask-on-risk`
**Receipt-driven development:** off (global)
**Placement rule:** autocontenido — everything inside channel-studio; crafts are repo files (validate via existing tests, never install anywhere).

## Decision (operator, 2026-12-14)

The narration **writer** is the single source of creative intent per scene.
Downstream agents **translate and validate**, they do not decide:
writer intent → segmenter transmits intact + validates against channel policy →
`guion.py` forwards → assembler/workers translate each intent through their
socket (emotion→IndexTTS vector via voice-forge mapping; music type→ACE-Step
cue via `workers/music.md` table; visual shot→image service prompt with catalog
style anchor named, never its prompt text).

Guardrails stay with the channel profile: `narrator.emotion_policy` bounds
(axis set + intensity ranges in the authored schema), channel music/image style
defaults for when intent is absent. Absence of intent = neutral/defaults —
backward compatible, nothing invented downstream.

## Tasks

- [x] **T1 — Writer crafts author intent.** In every regime writer agent
  (`agents/screenwriter`, `canon-writer`, `documentary-writer`, `facts-writer`,
  `storytelling` SKILL.md — inspect each; shared output contract lives where it
  lives, follow it): per scene, the writer writes three intent fields —
  `emotion: {emotion: <axis>, intensity: <0..1>}` (semantic intent within
  policy bounds; omit = neutral), `music: {type: <cue-type>, mood: <short>}`,
  `visual: {shot: <one-line shot description>}`. Writers indicate INTENT
  (semantic), never socket mechanics (no ACE prompts, no image prompts, no
  vector numbers beyond axis+intensity). Where writer crafts share a script
  format contract, define the fields once there and reference from each writer.
- [x] **T2 — Segmenter transmits + validates.** `agents/segmenter/SKILL.md`:
  intent fields pass through per line/scene **unchanged**; segmenter validates
  emotion against the profile policy (axis allowed, intensity within policy
  bounds for that scene — policy defaults from P3: reveal/closure sad 0.3,
  escalation angry 0.5, extremes >0.6 not authored) and REFUSES/flags
  out-of-policy intent instead of silently rewriting it; dialogue lines carry
  no music/visual intent from narration policy. Segmenter no longer assigns
  emotion by table lookup — writer intent is authoritative within bounds.
- [x] **T3 — guion.py forwards.** `tools/guion.py`: accept optional per-line
  `music: {type, mood}` and `visual: {shot}` in segmented lines, validate
  shape strictly (refuse malformed like emotion is refused), forward verbatim
  into guion lines (extend the exact output key set deliberately + update
  tests). Emotion forwarding from P3 stays. Absent intent ⇒ keys absent.
- [x] **T4 — Assembler + workers translate.** `agents/assembler/SKILL.md`:
  consume per-scene cues — group consecutive lines by music type, obtain/generate
  one ACE cue per (type, channel) via the music socket (cache by type),
  mix per scene with `tools/music_mix.py` (single ducking owner stays the tool),
  never one bed for the whole piece unless cues say so; images: one per visual
  intent via image socket naming the brief's style (anchor travels, prompt text
  stays in catalog), placed on the timeline segment. `workers/music.md`: wait —
  workers/music.md already updated in P2 with tool contract; ADD the cue-type
  translation table (type → ACE prompt style/bpm/duration defaults) there.
  `workers/images.md`: add visual-intent translation note (shot → service call
  fields) if that file owns the image socket contract; else record in assembler.
- [x] **T5 — Tests + docs truth.** test_oficios-style locks: writer crafts define
  the three intent fields; segmenter guard (transmit/validate, never invent);
  assembler single-ducking-owner + per-scene cue consumption. Guion tests:
  passthrough + refusal for music/visual malformed. `docs/locutor-norms.md`:
  intent-chain section (who decides what, bounds, absence semantics). Changelog
  entry. Profile guide (`channels/profile.guide.yaml`) note if emotion_policy
  bounds wording needs aligning with "writer authors within bounds".
- [x] **T6 — Audio mini v2 proof (no image generation yet).** New evidence dir
  `tests/e2e/narrator-intent-mini/`: 4–6 lines authored WITH writer-style intents
  (escalation angry 0.5 + music tension, reveal sad 0.3 + music suspense-dark,
  closure sad 0.3 + music calm-resolve), segmented → guion (verify fields) →
  voice-forge IndexTTS fragments → TWO ACE cues (reuse suspenso-v1 + generate or
  reuse a second existing cue if available cheaply — else one cue + documented
  reuse) mixed per scene via music_mix → final wav + measurements (wpm/coverage
  per line, per-scene duck estimate). Image generation itself is the NEXT point
  (operator-gated); this proof stops at intent→audio chain with visual fields
  present in guion but not yet rendered to images. GPU rules as before.

## T7 — Video E2E (operator extension, complete)

- [x] **T7 — Video assembler + mini-episode mp4.** Image socket per
  `workers/images.md` (started per contract, flux2-klein, anchor travels,
  catalog prompt never pasted): 5 stills for the T6 mini. Assembler became
  the video assembler (composition timed by fragments manifest, render +
  ffprobe/thumbnail verify); `workers/render.md` gained composition inputs;
  production honours writer intent as input. Rendered 720p
  `episodio-mini.mp4` (67.10 s vs narration 67.082 s), thumbnails checked.
  Evidence: `tests/e2e/narrator-intent-mini/` (README T7 addendum).

## T8 — Full episode ×2 channels (operator extension, complete-video ×2)

- [x] **T8.** 11-line episodes following each channel's regime writer
  (pasado-oscuro screenwriter path; desde-el-inmaterium canon-writer path),
  full chain per channel: guion (fields verified) → IndexTTS fragments/join →
  cached ACE cues per type mixed per group → 5 stills per channel → 720p
  HyperFrames mp4. **Both channels complete-video**: pasado-oscuro 121.40 s
  (storyteller-grave), desde-el-inmaterium 103.37 s (lucia-grave — ref clip
  EXISTS in voice-forge catalog; expected blocker did not materialise).
  desde-el-inmaterium has no `emotion_policy`; none invented (pending
  operator decision). Evidence:
  `tests/e2e/full-episode-pasado-oscuro/`,
  `tests/e2e/full-episode-desde-el-inmaterium/` (READMEs committed; wavs/
  stills/mp4 gitignored).

## Verification evidence

- `python3 -m unittest discover -s tests`: 201 baseline → **207 OK** (new:
  guion music/visual passthrough+refusals, oficios intent/video locks).
- `python3 tools/validate.py pasado-oscuro` OK; guion fixtures show
  emotion/music/visual keys on exactly the intended lines (all three dirs).
- GPU: nvidia-smi snapshots in evidence (323/7535 MiB baseline before and
  after every stage; 5584/2274 after IndexTTS warm). Mix durations equal
  narration ±0.000 s; video durations +0.02/+0.03 s (frame rounding).
- ffprobe final mp4s: h264 1280×720 + AAC stereo, both episodes;
  thumbnails confirm right image per scene (two era/setting defects caught
  on thumbnails and regenerated before final render — recorded in READMEs).

## Commits

- Conventional per work unit, channel-studio LOCAL only (no push). See
  `git log --oneline feat/narrator-intent`.

## Next step

Operator ear verdicts (voice/emotion reads, music balance and group seams,
image fidelity) on the three episodes; operator decisions pending:
desde-el-inmaterium `emotion_policy` defaults, cue-table provisional rows
(listen), α-extremes policy. Image/video chain is proven; nothing is
published.

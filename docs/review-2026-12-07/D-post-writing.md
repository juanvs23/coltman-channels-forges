# D-post-writing: independent review of segmenter, production, assembler

Paths: S = agents/segmenter/SKILL.md, P = agents/production/SKILL.md, A = agents/assembler/SKILL.md (all under /mnt/1TB/IA/video-channels/channel-studio). Read-only; nothing edited. Line numbers are those of the files (S, P and A lines checked with grep where marked; others read from the numbered load.py output, +/-1).

Measured on tests/e2e/segmenter-cap2/evidence/segmented-cap2.yaml (my own count): 166 lines, 3021 words, silences 140,400 ms, max line 41 words, 51 sentences over 22 words, 11 lines of more than 12 words with no inner comma or full stop, all `voice: narration`.

## 1. Contradictions between agents / with workers

### F1 [blocker] The tempo chain is cut at tools/guion.py
- A:111 "Route every line to its declared voice, speaker anchor and tempo"; P:73 `"voice": {... "tempo": 1.0}` (per scene); workers/voice.md:45-46 "`voice-forge render <guion> --tempo 0.72` ... or `tempo:` on a line".
- tools/guion.py: signature `build(segmented, profile, cast, slugs)` and `out.append({"voice": voice, "text": text, "pause_after_ms": pause})`. It never reads production's manifest and emits no `tempo`. Its docstring says only "Emotion and speed are NOT emitted"; tempo is not mentioned at all.
- Problem: the only tool that turns lines into the voice script cannot carry production's tempo (nor `instruct`/emotion, see F6). Unless the assembler hand-edits the guion (it must not: A "you do not ... trim, paraphrase"), tempo is 1.0, i.e. 194 wpm.
- Fix: give guion.py a `--manifest production_manifest.json` input that maps scene.voice.tempo (and emotion hint) onto each line through its `scene`, and refuse when a scene has no entry.

### F2 [blocker] Production never receives the segmenter's lines, yet decides per-scene values on them
- P:27-29 `script | the write stage | scenes, functions, narration, durations`; tail.yaml: `segmentation -> produce -> montage`; A:50 `segmented | agents/segmenter`.
- Production's input is the writer's `script`, not the segmented file. Its manifest keys scenes as `"id": "s1"` (P:69); the segmenter's scenes are names (`scene: hook`, `scene_order: [hook, context, escalation, reveal, reveal, turn, closure, cta]` in segmented-cap2.yaml). The scene_order repeats `reveal` twice, so a name cannot be a unique join key.
- Problem: the assembler must align `manifest.scenes[].id` to `segmented.lines[].scene` with no declared join; and "pauses that carry weight" (P:40) are claimed with no sight of the lines. Also P:29 lists `durations` as input.
- Fix: add `segmented` to production's World and key manifest scenes by the segmenter's scene id (made unique, e.g. hook, reveal-1, reveal-2).

### F3 [major] "Pauses are not an audio request" vs the voice script that carries them
- A:112 "Materialise each authored pause as timeline space, not as an audio request"; A:73-76 "an empty interval ... never a generated breath".
- tools/guion.py docstring: "lines: - voice: <slug> text pause_after_ms: <int>" and workers/voice.md:9-11 "optionally `emotion`, `speed` and `pause_after_ms`"; voice.md:36-37 "Per-line rendering with `pause_after_ms` works". S:106 "never asked of the model" is also contradicted by that guion.
- Problem: either voice-forge inserts the silence (then the assembler adding it again doubles it, and the "gap equals pause_after_ms" guard fails) or the assembler inserts it (then guion.py must not forward it, and the render-cap2-v2 approach "concatenated" is what is meant). Both specs are live.
- Fix: state one owner; if the assembler, guion.py drops `pause_after_ms` from what voice-forge receives, or voice-forge is rendered per line and the assembler concatenates.

### F4 [major] "Authored silence ... contains no sound" vs a bed that must play under it
- A:193 "each timeline gap equals that line's `pause_after_ms` ... and contains no sound"; craft/montage.md:25 "M8 | The film is not silent. | The bed is what carries a mute-first viewer."; P:45 "silence as a deliberate instrument, ducking under the voice".
- Measured: tests/e2e/fframes-hook/README.md:71-73 the bed in the 0.9 s authored pauses drops 12.0 dB (single voice file) or 9.7/8.6 dB (per paragraph); it is attenuated, not silent. render-cap2-v2 README measured -91.0 dB in a pause, but that mix had no bed.
- Problem: a pause with a bed in it is a gap "with sound"; the guard as written fails every bed-carrying render, or the bed is excluded from the pause without anyone saying so.
- Fix: reword the guard to "the voice track is silent in the gap"; say whether the bed runs through it.

### F5 [major] Music generation has no stage in the assembler
- A:104-130 stages: audio (voice), scene_track, montage only; A:143 "At most one heavy generation call is in flight". workers/music.md:8-9 "music plus images is a measured OOM", :11-14 "A 15-minute piece is several jobs, and the seam between them has no strategy yet".
- Problem: P:74 `"sound": {"bed": ..., "mood": ...}` demands a bed; nobody generates it, no store row exists for it (store.py has UNIQUE(run_id, stage); stages are audio/scene_track/montage), and the multi-job seam is an unowned gap. A:195-196 "production executed ... sound" cannot be checked.
- Fix: add a `bed` stage between audio and scene_track (music and images are exclusive on the card), and declare the seam as a gap until solved.

### F6 [major] `instruct` and "emotional instruction" claimed, free text, and not deliverable
- P:22-23 "every visual, voice and sound choice resolves to a name the channel declared" vs P:73 `"instruct": "..."` (free text) and P:40 "the emotional instruction".
- workers/voice.md:27-30 "`speed` does not control speed ... nobody has listened to whether the emotions sound right. Mapping a delivery to axes stays a listening decision"; guion.py emits no emotion.
- Problem: production is asked to author a field nothing consumes and no rule can verify; and "any instruction narrows the pitch variability" (voice.md:27-28) is the measured cause of the flat voice the operator complained about, which the craft still asks for.
- Fix: make `instruct` a catalog-resolved name or drop it until listened; say it is not forwarded.

### F7 [major] The duration check can never pass and compares against a number the segmenter does not emit
- A:161 `segmenter_duration_ms: <measured from segmented>`; A:198 "the achieved duration equals the segmenter's achieved duration, or the signed difference is declared and the run stops". S:116-136 output has `achieved_words`, `duration_target_min`, `shortfall: "1.86 min short ..."` (a string), no duration field and no rate.
- Problem: (a) the segmenter's duration must be derived from words and an undeclared rate; "measured from segmented" is not measurable. (b) Equality to the millisecond with a measured TTS is impossible, so every run "stops"; the assembler is told to stop on any difference. (c) with tempo (F1) the segmenter's 150-wpm figure is a forecast, which A:178-179 "Stage measurements report observations, not targets or forecasts" forbids.
- Fix: segmenter emits `duration_estimate_s` and `rate_wpm`; the assembler guard becomes "difference declared in ms; stop only above a tolerance the profile declares" (tolerance UNVERIFIED in profile).

### F8 [major] The segmenter's duration excludes the silences it writes, and the shortfall is therefore wrong
- S:101-103 "Sum the words, divide by the reading rate ... report the achieved duration against the declared target"; evidence README line 34 "`shortfall: "1.86 min short of the declared target"` — 20.14 min at 150 wpm against the 22-min target" and line 42 "Silences: 140,400 ms total (2.3 min, ~11% of runtime)".
- My computation: 3021/150 = 20.14 min of speech + 2.34 min of authored silence = 22.48 min, which is over the 22-min target, not 1.86 min short. At the measured 194 wpm: 15.57 min + 2.34 = 17.91 min, about 4.1 min short.
- Problem: the contract counts words only while the README itself counts silence in "runtime"; the reported shortfall is an artefact, and S:106-107 "never used to hide a short episode" cannot be told apart from a silence added to fill it.
- Fix: define duration = words/rate + sum(pause_after_ms) and report both terms.

### F9 [major] Captions: the law requires them, the evidence removed them, nobody owns them
- craft/montage.md:22 "M5 | Every sentence is captioned"; :20 M3 caption groups "opens at or before its first word"; render-cap2-v2/README.md:24 "Subtitles duplicating the narration ... No text on screen — imagery and voice only".
- P:62-81 manifest has no caption field; A:36-40 "you do not change framing ... visual treatment"; workers/voice.md:11-12 "the render returns no per-line timings", :58-59 "the timings are what a subtitle and the montage need, and today they are estimated".
- Problem: M5/M3 need per-line start/end that the voice tool does not return, and no agent decides whether captions exist. The gate (montage.md:40) checks M1-M4, M7-M8 but M5 only by "the caption cover check" (nothing named).
- Fix: production declares `captions: on|off` per channel; the voice socket returns line timings or the assembler renders per line.

### F10 [minor] Residual CTA owner in the assembler
- A:23 "retention's CTA is already placed" vs S:31 "the writer's `cta` scene *is* the CTA" and A:86 (CTA not yours). The CTA fix reached the segmenter but this sentence in A kept the old owner. Fix: "the writer's CTA".

## 2. Rules that cannot be checked / name guards that do not exist

### F11 [major] Segmenter "breathing" guard: "about 12 words" and "about one mark" are not testable, and the cited evidence violates it
- S:168-171 "no line of more than about 12 words has no comma or full stop inside it"; craft/prose.md:80-83 "about one mark every three or four words".
- Evidence (pre-guard run, 2026-12-04): 11 lines over 12 words with no inner mark and 51 sentences over 22 words in segmented-cap2.yaml, e.g. the longest line is 41 words; README line 47 "median 17 words, max 41" is reported as a success. The evidence README was never superseded by a run with the new guards, so the guard is unproven.
- Fix: replace "about 12" by a number, add a tools/ check (none named), re-run the cap2 segmentation.

### F12 [minor] Silence-length rule has no number and no check
- S:106-109 "A silence after a reveal is longer than a silence after a fact; a silence before a question is the longest of the three." Guard S:160 only checks "every line carries an explicit `pause_after_ms`". Taste rule, untestable; the evidence has 800/900/600 ms and a max of 2,200 ms with no declared bounds.
- Fix: declare floor/ceiling in the profile or mark the rule as taste.

### F13 [minor] "no silence was used to reach a duration" / "no duration was reached by padding" cannot be verified
- S:160-161; A:199. There is no baseline to compare pauses against. Same as F8. Fix: log the pause distribution in the output.

### F14 [minor] Guards name checks that are not wired
- S:98 "Read back with two filters" (scene/author time, open/closed circuit) is a read-back with no guard line and no tool. P:50-58 Guard cites `docs/contracts.md` §5-7 (file exists; contents UNVERIFIED, not in my read list). A names neither `tools/gate.sh` nor montage.md M1-M8 though montage.md:40 "no green, no MP4"; the gate is not in the assembler's sequence.
- Fix: add the gate to A's step 6 and Guard.

### F15 [minor] Production Guard contradicts its own schema
- P:55-56 "the manifest declares no length and no forecast; the duration is measured" vs P:75 `"montage": {"duration_s": 0, ...}` and P:29 input `durations`. A schema that carries `duration_s` while forbidding length invites a number. Fix: remove `duration_s` or say it must stay 0 and is filled by the assembler's measurement.

### F16 [minor] Shot-length law has no owner or field
- montage.md:18 "M1 | No still holds longer than the channel's declared `shot_s`." Production's scene has one `shot` object (P:72) and no shots-per-scene or `shot_s`; the assembler may not add scene material (A:36-37). In render-cap2-v2 each paragraph (9 to 21 s) got a still and the check "passed (3 `dead_stretch` warnings...)" (README:32), i.e. M1 failed and the run shipped. A cap2 scene is about 2.5 min (3021 words / 8 scenes).
- Fix: production owns shots-per-scene with `shot_s` from the profile; assembler refuses a scene with fewer shots than duration/shot_s.

## 3. Numbers that disagree

### F17 [major] Reading rate: five different values and a wrong division
- S:101-103 "reading rate the analysis declares (the e2e used 150 words per minute)"; P:41-44 "about 190 words per minute ... (190 into 150 is about 0.77)"; workers/voice.md:39-40 "192–196 words per minute ... against the 137 the chapters are designed for"; voice.md:45-47 "0.72 ... from 195 to 140 wpm"; the brief says ~194 measured.
- 150/190 = 0.789, not 0.77 (0.77 gives 146 wpm); 137/194 = 0.706, close to the 0.72 actually tried. Also voice.md:25-27 says an emotion hint slows delivery about 6%, so the measured rate depends on the instruction chosen in P:40 and the tempo is computed on a rate that the same manifest changes.
- Fix: one measured rate (with its test path) in one place; production computes tempo = target/measured per voice and must re-measure after an instruction is set.

### F18 [major] Loudness: no target anywhere, the measured value is off the one cited
- Measured fframes-hook/README.md:64-66 "narration is −12.5 LUFS integrated, true peak −1.4 dBTP: 1.5 LU above the −14 LUFS the tool's own guide recommends ... a voice-forge mastering matter"; :77-79 "Music at −18 dB under this voice is inaudible in the numbers: integrated loudness is −12.5 LUFS with or without it".
- P:77 `audio` block has ducking only; no LUFS field. A:88 "the sound design, the bed" not yours; workers/music.md:23-24 "loudness left to the mixer". No document names a mixer or target; voice.md does not mention mastering.
- Problem: the target is claimed by none (see table). Fix: add `audio.loudness_lufs` and `audio.bed_db` to production's manifest; the assembler measures and declares.

### F19 [major] Ducking parameters do not map to the measured behaviour
- P:77 `"ducking": {"threshold": 0.05, "ratio": 4.0, "attack": 20, "release": 400}` (units unstated: ms? linear?). fframes-hook/README.md:68-73 "bed at −30 dB, ducked −12 dB ... the duck holds 0.3 s and releases over 0.8 s" and "authored silences never release the duck" with one voice file; level during voice "not independently measured" (:101-102). workers/render.md has no audio or ducking section at all.
- Problem: P:45 "ducking under the voice by construction" is not what was measured, and the parameters are of a compressor model the measured engine does not expose. Whether HyperFrames honours them is UNVERIFIED.
- Fix: state units, map to the renderer in workers/render.md, and add a measured guard (bed attenuation in speech and in pause).

## 4. Forbidden-but-needed / required-but-impossible

### F20 [major] Per-line rendering and line timings
- A:110-113 and A:152-158 require `start`/`end` per line, measured; A:191 "one render per line". workers/voice.md:11-12 "the render returns no per-line timings"; :9-10 and 31-36 render takes a whole guion; per-line rendering "works". render-cap2-v2 rendered per paragraph (3 calls) as the fix for deleted pauses.
- Problem: with one render call the assembler has no per-line times (it would have to estimate, which A:94 forbids: "built against measured audio, not an estimated reading speed"); with 166 per-line calls the cost and model-load behaviour is unmeasured at that scale (the "6.9 s silence" defect was only probed on 14 + 6 lines, voice.md:33-36). A does not say which.
- Fix: A states "render per line, one call per line, tempo per line, concatenate with authored silence" and the 166-line case is run once.

### F21 [major] "Do not select another voice" vs operator-cast dialogue
- A:40 "a voice caster — you route declared voices; you do not select another voice"; A:195 "every dialogue line resolves its speaker to exactly one declared speaker anchor"; guion.py docstring "dialogue -> the voice the operator casts for that speaker (`--cast`); the writer declares a character's voice as free text, so nothing in the data can choose it".
- Problem: the speaker anchor is not declared as data (free text); the guard cannot be satisfied except by the operator at run time, and S:40 says `id` "is the character whose voice anchor the writer declared". The two-voice path is also unverified: segmenter-cap2 README:77-78 "The two-voice axis needs a fresh run to be verified." Two of three catalog voices have no slug (voice.md:22-23).
- Fix: declare the cast in the profile, and add the dialogue run.

### F22 [minor] `voice_set` holds roles, not voices
- S:120 `voice_set: [<narration voice>, <optional second voice>]`; evidence `voice_set: [narration, dialogue]`. guion.py needs the channel's `narrator.voice`. Naming mismatch between field and content. Fix: rename to `roles`.

### F23 [minor] The segmenter forbids slowing; the project now needs it, and the line is blurry
- S:52-54 "you do not slow the reading, you do not breath-pad" and S:23 "a re-timer"; P:40-44 tempo exists precisely to move speech to the analysis rate (so the segmenter's 150 is only true if production applied the tempo). Not a contradiction in ownership (tempo is production's), but S's count assumes a rate that production creates and S never sees. Covered by F7/F17.

## Decision -> who claims it

| Decision | Claimed by | Conflict |
| --- | --- | --- |
| Pause between lines (ms) | segmenter (S:63-64 "You write the pause after every line"); production (P:40 "the pauses that carry weight"); assembler (A:73-76 "how silence occupies the timeline"); voice socket (voice.md `pause_after_ms`, guion.py forwards it) | four claimants; materialisation doubled (F3); production's has no schema field |
| Pauses inside a line | writer (punctuation, prose.md:80-84), voice model | none explicit; segmenter hard-guards it (S:168) but cannot edit it |
| Voice tempo | production (P:43-44, manifest `tempo`); assembler passes it (A:98-99); guion.py (drops it); voice.md (tool control) | chain broken at guion.py (F1); nobody measures after the instruction (F17) |
| Reading rate | segmenter counts with "the rate the analysis declares" (S:101); production states 190 and divides (P:41-43); voice.md measures 192-196; analysis (no document read) | three numbers, no owner of the measurement (F17) |
| Scene durations | assembler (A:94-95 "built against measured audio") yet "Not yours: the episode's duration, its pacing" (A:87); production (`montage.duration_s`, P:75) while "declares no length" (P:55); segmenter reports only a total | claimed by two, forbidden to both; effectively none (F15, F16) |
| Shots per scene / shot length | montage.md M1 (law); production ("shot length rhythm", P:47) with one shot per scene; assembler (forbidden to add) | none can satisfy M1 (F16) |
| Captions | montage.md M3/M5 (law); render-cap2-v2 removed them; production/assembler silent | none (F9) |
| Music level | production `sound.bed` (a name, no dB); fframes test used -18 dB; assembler "not yours" (A:88); music.md "left to the mixer" | none (F18) |
| Ducking | production (P:77 numbers); renderer/composition (fframes engine fixed -30/-12 dB) | numbers not mappable (F19) |
| Loudness target | nobody (fframes README: "a voice-forge mastering matter") | none (F18) |
| Bed generation | production names it; assembler's 3 stages omit it; music.md wrapper "not registered" | none (F5) |
| Voice casting of dialogue | writer (free text), segmenter (`speaker`), operator (`--cast`), assembler "do not select" | operator at run time; unverified (F21) |
| CTA | writer (S:31) vs assembler text "retention's CTA" (A:23) | residual (F10; ownership otherwise fixed) |
| Duration check | segmenter reports (words/rate), assembler compares (A:198) | unmeasurable (F7, F8) |

UNVERIFIED: docs/contracts.md §5-7 contents; whether HyperFrames honours P:77 ducking parameters; the profile's `shot_s`/tolerances; the `analysis` agent's declared rate (no document in my read list); whether the evidence guards (22-word, breathing) pass after a fresh segmentation.

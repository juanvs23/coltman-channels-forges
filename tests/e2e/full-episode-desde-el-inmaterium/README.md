# E2E · full episode, desde-el-inmaterium (T8, `narrator-intent-chain`)

## Complete definition (bounded)

One complete playable episode: **11 narration lines** (242 words), arc
hook→context→escalation→reveal→closure, writer intent per scene, no digits
("cuarenta días" spelled). Pauses 500–800 ms band, last line 0. Text is a
proof script in the channel's grave register ("la nota del Inmaterium"),
written from canon-general setting material (Warp/Inmaterium, geller
field, astropath) with no specific canon event asserted. Duration is an
outcome: **103.338 s** narration/mix, video 103.37 s.

## Voice-ref finding (verbatim, checked before rendering)

Profile declares `narrator.voice: lucia_grave`. Resolution:
`workers/voice-slugs.yaml` maps `lucia_grave → lucia-grave`; voice-forge
catalog entry `catalog/lucia-grave/` **exists with `ref.wav`**
(voice.json: slug `lucia-grave`, `ref_audio: ref.wav`,
`ref_transcript: null` — IndexTTS-2.5 needs no transcript). The expected
missing-ref blocker did **not** materialise; no voice was substituted and
none was designed. The render below is the empirical proof.

## Emotion policy note

This channel declares **no `narrator.emotion_policy`** and none was invented
for this task (P3 untouched): writer intents are within the schema ranges
only (closed-eight axes, intensities 0.2–0.5). Its policy defaults remain a
pending operator decision.

## Chain

1. **Script + intents** (`segmented.yaml`): canon-writer/lore-canon path.
   Music arc neutral-bed → tension → suspense-dark → calm-resolve; one
   visual shot per scene on each of its lines.
2. **Guion**: `lucia-grave` on all lines; emotion present exactly as
   authored (melancholic .2 hook, afraid .5 escalation ×2, angry .4,
   melancholic .4 reveal, sad .3 closure; context omitted);
   music/visual verbatim.
3. **Narration**: wired IndexTTS fragments+trim, join: 96.5 s speech +
   6.8 s pauses = **103.338 s**.
4. **Music**: cache reuse by type (T6 cues + `suspenso-v1.wav` as
   suspense-dark; no new ACE generation). Groups 0–34.737 / 34.737–61.685 /
   61.685–83.893 / 83.893–103.338 s, `--duck-db 12`, envelope 15/600 →
   `evidence/episodio-mezcla.wav` (**−17.98 LUFS, −2.84 dBTP**).
5. **Images** (`../full-episode-pasado-oscuro/gen_images.sh` covers both
   channels): `dark-fantasy-animated` style, anchor travels (prompt text
   stays in catalog), 1536×864, 8 steps, seeds 301–305 (reveal seed 313
   regen): 2.39 / 2.04 / 2.55 / 2.24 / 1.60 MB. First reveal take placed
   the ship over a city with pseudo-text (caught on t=72 thumbnail);
   regenerated with explicit no-city/no-text prompt — shipped frame is
   the ship in its field-net over a starfield.
6. **Video**: HyperFrames 720p composition from manifest spans, mix as
   audio. Check 0 errors. `composition/episodio-completo.mp4` 9.2 MB:
   h264 1280×720 + AAC stereo, **103.37 s** (±0.03 s of narration).
   Thumbnails t=8/26/48/72/93 s; t=72 (reveal net) visually confirmed
   after regen.

GPU serialised (IndexTTS session down to 323 MiB before images; images
down to 323/7535 after). Nothing killed but our own hosts.

## Measurements (measure.py)

| Line | Scene/emotion | Words | Frag s | WPM | Cov | Tail |
| --- | --- | --- | --- | --- | --- | --- |
| L1 | hook/melancholic .2 | 23 | 8.088 | 170.6 | 0.96 | 1.00 |
| L2 | hook/melancholic .2 | 22 | 8.132 | 162.3 | 0.86 | 0.80 |
| L3 | context/— | 19 | 8.248 | 138.2 | 1.00 | 1.00 |
| L4 | context/— | 22 | 7.469 | 176.7 | 1.00 | 1.00 |
| L5 | escalation/afraid .5 | 24 | 8.411 | 171.2 | 0.96 | 1.00 |
| L6 | escalation/afraid .5 | 24 | 8.639 | 166.7 | 1.00 | 1.00 |
| L7 | escalation/angry .4 | 22 | 7.898 | 167.1 | 0.95 | 1.00 |
| L8 | reveal/melancholic .4 | 23 | 9.972 | 138.4 | 0.87 | 0.80 |
| L9 | reveal/melancholic .4 | 26 | 10.836 | 144.0 | 1.00 | 1.00 |
| L10 | closure/sad .3 | 22 | 8.473 | 155.8 | 1.00 | 1.00 |
| L11 | closure/sad .3 | 23 | 10.373 | 133.0 | 1.00 | 1.00 |

Manifest wpm runs hotter than pasado-oscuro (this voice unmeasured in the
profile; declared global rate is 150 planned — closest to a global rate
here is 133–177 per line, ear's call). L2/L8 coverage/tail <1.0 are ASR
mishears ("abordo", "estrópata", "rollendo") — pronunciation vs ASR error
is **PENDING OPERATOR**. Mix: 103.338 s, −17.98 LUFS, TP −2.84 dBTP.

## Evidence

Committed: this README, `segmented.yaml`, `mix_groups.py`,
`build_composition.py`, `measure.py`, `composition/` source (same shape as
the pasado-oscuro dir). Gitignored: wavs, cue copies, stills, asset
copies, mp4, logs, thumbnails, `measurements.json` (verified by
`git status`). Image generation script lives in
`../full-episode-pasado-oscuro/gen_images.sh` (both channels, one socket
law). Ear verdicts owed on everything audible/visible.

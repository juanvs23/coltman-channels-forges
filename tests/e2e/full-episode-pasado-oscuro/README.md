# E2E · full episode, pasado-oscuro (T8, `narrator-intent-chain`)

## Complete definition (bounded)

One complete playable episode for this channel: **11 narration lines**, arc
hook→context→escalation→reveal→closure (5 scenes, `craft/scenes.md`
functions), each line carrying writer `emotion`/`music`/`visual` intent,
235 words total, no digits (figures spelled: "cincuenta años", "mil
seiscientos diez"). Pauses in the ordinary 500–800 ms band, last line 0.
Text is an invented proof script in the channel's grave register
("la campana sin badajo") — not a documented-claim episode. Duration is an
outcome: **121.376 s** narration/mix, video 121.40 s.

## Chain (reconfigured agents, no shortcuts)

1. **Script + intents** (`segmented.yaml`): screenwriter/dramatic-history
   path. Emotion within `pasado-oscuro` policy ceilings (escalation angry
   0.5/0.4, reveal+closure sad 0.3; hook/context omitted = neutral). Music:
   neutral-bed → tension → suspense-dark → calm-resolve. One visual shot
   per scene, carried on each of its lines.
2. **Guion**: `tools/guion.py <…> pasado-oscuro` — verified per line:
   `storyteller-grave` voice; emotion converted only on L5–L11; music/visual
   verbatim on all 11 (`evidence/guion.out.yaml`).
3. **Narration**: voice-forge wired IndexTTS (`indextts`), fragments+trim,
   join `--no-master`: 114.6 s speech + 6.8 s authored pauses = 121.376 s.
4. **Music**: cue **cache reuse by type** — neutral-bed/tension/calm-resolve
   copied from the T6 generated cues, suspense-dark = existing
   `suspenso-v1.wav` (no new ACE generation; `evidence/cues/`). Per-group
   mix (`mix_groups.py`, groups 0–40.969 / 40.969–76.778 / 76.778–98.181 /
   98.181–121.376 s), `--duck-db 12`, envelope 15/600 ms from the profile,
   concatenated → `evidence/episodio-mezcla.wav` (**−17.99 LUFS, −1.9 dBTP**,
   duration = narration ±0.000 s).
5. **Images** (`images/`, `gen_images.sh`): image socket per
   `workers/images.md`, flux2-klein, 1536×864, 8 steps, seeds 201–205,
   prompt = concrete shot + `gothic-ink-wash` anchor (catalog prompt text
   never pasted). 5 stills: 3.17 / 3.09 / 2.69 (seed-213 regen) / 2.48 /
   2.48 MB. First escalation take showed bicycles (era violation, caught on
   the t=58 thumbnail) and was regenerated; the shipped frame has none.
6. **Video** (`composition/`, `build_composition.py`): HyperFrames 720p,
   scene spans from the fragments manifest exact ms, mix as audio track,
   GSAP inlined locally. Check: 0 errors (5 deliberate-still warnings).
   Render: `composition/episodio-completo.mp4` 11.6 MB, ffprobe h264
   1280×720 + AAC stereo, **121.40 s** (narration ±0.02 s frame rounding).
   Thumbnails at t=10/30/58/87/110 s in `evidence/frame-*.png`; t=58
   (escalation, dark street + tower) visually confirmed after regen.

GPU serialised throughout: IndexTTS up→render→down (VRAM 323→5584→**323
MiB**), images later in their own window, down again to 323/7535. Nothing
killed but our own hosts.

## Measurements (measure.py)

| Line | Scene/emotion | Words | Frag s | WPM | Cov | Tail |
| --- | --- | --- | --- | --- | --- | --- |
| L1 | hook/— | 21 | 10.097 | 124.8 | 0.95 | 1.00 |
| L2 | hook/— | 21 | 8.230 | 153.1 | 1.00 | 1.00 |
| L3 | context/— | 20 | 8.823 | 136.0 | 1.00 | 1.00 |
| L4 | context/— | 21 | 11.019 | 114.3 | 0.86 | 1.00 |
| L5 | escalation/angry .5 | 22 | 12.340 | 107.0 | 1.00 | 1.00 |
| L6 | escalation/angry .4 | 23 | 10.445 | 132.1 | 1.00 | 1.00 |
| L7 | escalation/angry .5 | 19 | 11.024 | 103.4 | 0.95 | 1.00 |
| L8 | reveal/sad .3 | 21 | 11.076 | 113.8 | 0.95 | 1.00 |
| L9 | reveal/sad .3 | 22 | 8.927 | 147.9 | 0.91 | 1.00 |
| L10 | closure/sad .3 | 23 | 10.708 | 128.9 | 1.00 | 1.00 |
| L11 | closure/sad .3 | 21 | 11.887 | 106.0 | 1.00 | 1.00 |

Coverage notes: L4's 0.86 is ASR writing "1610" for the spelled
"mil seiscientos diez" (3 tokens) — the spoken form is correct; L9 ASR
heard "repicar a / vadajo" for "repicar la / badajo" (ear's call). Mix:
121.376 s, 48 kHz stereo, −17.99 LUFS, TP −1.9 dBTP. Audibility of every
line/cue/image: **PENDING OPERATOR** at encode time — **operator verdict
2026-12-15: functional test 7/10; emotions exaggerated and abrupt (responsible:
narrator intent steps); visual level flat — needs HTML work (marquees with
dates/key points at indicated spots, banners), fades and SVG for a more
striking visualisation. Follow-up: `feat/emotion-visual-v2`.**

## Evidence

Committed: this README, `segmented.yaml`, `mix_groups.py`, `gen_images.sh`,
`build_composition.py`, `measure.py`, `composition/{index.html,
hyperframes.json, package.json, gsap.min.js}`. Gitignored (`*.wav`, `*.png`,
`*.mp4`, `tests/e2e/*/evidence/`, verified by `git status`): all wavs
(fragments, narration, cue copies, seg/mix stems, final mix), `images/`
stills, `composition/` asset copies + `episodio-completo.mp4`, logs,
thumbnails, `measurements.json`. Operator verdict 2026-12-15 recorded above
(7/10 functional; emotions exaggerated/abrupt; visual flat). Residual ear
items for v2: timbre, smoothed emotion ramps, music balance per group and
group seams at 40.969/76.778/98.181 s, image era fidelity at full size.

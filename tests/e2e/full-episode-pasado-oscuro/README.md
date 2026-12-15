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

---

## V2 addendum — emotion ramps + visual layers (`emotion-visual-v2`, 2026-12-15)

Same 11 script lines as v1 (`segmented-v2.yaml`: texts, pauses, music and
shots **identical** —verified by diff; only intents changed). Verdict column:
**PENDING OPERATOR** (target >7/10; the ear re-scores).

### Emotion: the ramp arc (policy caps wired)

`pasado-oscuro` now declares escalation angry ≤ **0.4** (was 0.5) and
`narrator.emotion_policy.max_step: 0.25`; the segmenter craft validates
consecutive-line delta ≤ max_step plus the neutral/low (≤0.15) axis-family
bridge, flagging violations by name, never clamping (`craft/scenes.md`,
`agents/segmenter/SKILL.md`, schema + `validate.py` hand-checker).

| Line | Scene | V1 emotion | V2 emotion (ramp) | Δ vs prev |
| --- | --- | --- | --- | --- |
| L1–L4 | hook/context | — (neutral) | — (neutral 0) | 0 |
| L5 | escalation | angry .5 | angry **.15** | .15 |
| L6 | escalation | angry .4 | angry **.30** | .15 |
| L7 | escalation | angry .5 | angry **.40** (peak = new ceiling) | .10 |
| L8 | reveal | sad .3 | sad **.15** (low bridge entry) | .25 = max_step |
| L9 | reveal | sad .3 | sad **.25** | .10 |
| L10 | closure | sad .3 | sad **.20** | .05 |
| L11 | closure | sad .3 | sad **.10** (ramped down out) | .10 |

### Visual: banner + ticker intent, composition v2 layers

Every scene now carries `visual.banner {title, date, key_point}` and
`visual.ticker [{date, text}]` from the script's own dated facts (1610 /
cincuenta años / segunda noche / al amanecer / invierno), forwarded strictly
by `tools/guion.py` (verified in `evidence/v2/guion.out.yaml`: banner+ticker
on all 11 lines, intensities exactly the ramp above). The generalized
builder (`build_composition.py`, now the assembler's worked v2 pattern —
see `agents/assembler/SKILL.md` *The composition* and `workers/render.md`)
renders: ~0.6 s crossfades between stills on distinct tracks, slow Ken
Burns zoom/pan per still, the lower-third HTML banner (SVG date medallion;
animated in/out on the scene's manifest span), the top marquee ticker
(scene items; episode-collected fallback documented in the craft), and an
inline-SVG overlay (corner marks + timeline rule ticks at the exact scene
boundaries). HyperFrames check: **0 errors** (12 structural warnings +
1 text-floor texture warning). Render:
`evidence/episodio-completo-v2.mp4`, h264 1280×720 + AAC 48 kHz stereo,
**121.23 s** vs narration 121.207 s (+0.026 s frame rounding, within ±0.5 s).
Thumbnails (gitignored, visually confirmed): `frame-v2-banner-hook.png`
(t=8 s), `frame-v2-banner-context.png` (t=30 s, banner + medallion +
timeline ticks legible), `frame-v2-ticker-escalation.png` (t=50 s, ticker
mid-scroll + banner), `frame-v2-mid-fade.png` (t=41.27 s = the
context→escalation boundary +0.3 s: both stills ghosted mid-crossfade).

### Chain and measurements (`measure_v2.py`, same method both versions)

Narration re-rendered on the wired IndexTTS path (up → warm → fragments+trim
→ join `--no-master` → down; VRAM 323 → 5584 → **323 MiB**, nothing killed):
114.4 s speech + authored pauses = **121.207 s** joined. Neutral lines
L1–L4 render bit-identical durations/F0 to v1 (same texts, no emotion,
deterministic seed). Music: cached cues reused by type from the v1 evidence
(read-only); per-group mixes 0–40.969 / 40.969–75.841 / 75.841–98.261 /
98.261–121.207 s (`mix_groups.py`, generalized with evidence-dir args);
final mix **−17.98 LUFS, −1.49 dBTP** (v1: −17.99 / −1.9).

Per-line F0 (librosa `pyin` voiced median; v1 recomputed from its fragments
with identical settings):

| Line | F0 v1 (Hz) | F0 v2 (Hz) | WPM v1→v2 | Cov v1→v2 |
| --- | --- | --- | --- | --- |
| L1 | 89.61 | 89.61 | 124.8→124.8 | .95→.95 |
| L2 | 88.07 | 88.07 | 153.1→153.1 | 1.00→1.00 |
| L3 | 90.65 | 90.65 | 136.0→136.0 | 1.00→1.00 |
| L4 | 91.70 | 91.70 | 114.3→114.3 | .86→.86 |
| L5 | 123.83 | 93.03 | 107.0→107.3 | 1.00→1.00 |
| L6 | 120.30 | 102.34 | 132.1→133.8 | 1.00→1.00 |
| L7 | 143.89 | 102.93 | 103.4→111.2 | .95→.95 |
| L8 | 90.13 | 91.70 | 113.8→106.4 | .95→.95 |
| L9 | 87.56 | 88.07 | 147.9→143.8 | .91→.91 |
| L10 | 90.13 | 88.58 | 128.9→129.0 | 1.00→.96 |
| L11 | 89.09 | 89.09 | 106.0→108.2 | 1.00→1.00 |

**Max consecutive-line |ΔF0|: v1 53.76 Hz (L7→L8, angry .5→sad .3) → v2
11.23 Hz (L7→L8, angry .40→sad .15); mean |ΔF0| 12.44 → 3.23 Hz.** The
escalation peak itself drops from ~144 Hz to ~103 Hz against a ~90 Hz
neutral base. Coverage notes inherit v1's (L4 spelled-year ASR token, L9
"vadajo"); L10 .96 is ASR variance on an otherwise identical line. Full
rows in `evidence/v2/measurements-v2.json` (gitignored). **Operator verdict
2026-12-15 on v2: improved without doubt** (emotion ramps + visual layers
accepted); remaining gap is the PROSE — still too contrived/formal for
platform/social video, rare words (`badajo`), needs plainer language,
better-used references, and writing that calls the viewer's imagination
and expectation. Follow-up: `feat/prose-register-v3`.

### V2 evidence and files

Committed: `segmented-v2.yaml`, `measure_v2.py`, generalized
`mix_groups.py` (episode evidence-dir args; the T8 output-name bug —
`episodio-mini-mezcla.wav` —is fixed to `episodio-mezcla.wav`),
`composition-v2/{index.html, hyperframes.json, package.json, gsap.min.js}`.
Gitignored under `evidence/v2/` + `composition-v2/` asset copies: guion
output, fragments, narration, seg/mix stems, final mix, VRAM snapshots,
`measurements-v2.json`, thumbnails, `episodio-completo-v2.mp4` (193 MB).
Residual risks: the ramp/bridge thresholds (max_step .25, bridge ≤.15) are
craft defaults — operator 2026-12-15 judged the result improved without
doubt; the remaining gap is prose register (see verdict above); the medallion ellipse reads wide
for long dates; ticker speed is one translation per scene span (slowest on
the 35 s escalation scene); group music seams persist at the v2 spans above;
F0 is a proxy —only the operator's ear can score "exaggerated/abrupt".

---

## V3 addendum — plain platform register (`prose-register-v3`, 2026-12-15)

Same 11-scene arc, facts/dates (1610, cincuenta años, segunda noche, al
amanecer, invierno), scene functions, **emotion ramp values, music cue
types, pauses and visual shots identical to v2** (verified programmatically
against `segmented-v2.yaml`); every line's text rewritten in the new
platform-native register (`craft/prose.md` § *Platform-native register*,
locked in `tests/test_oficios.py`). 252 words (v2: 234), 19–27 per line.
Verdict column: **PENDING OPERATOR** (target > v2; the ear re-scores).

### What changed in the prose (before → after)

- L1 hook, «badajo» gone, direct address, plain gloss built into the line:
  - v2: *"En la torre de la iglesia colgaba una campana sin badajo, y sin
    embargo sonaba cada noche sobre el valle dormido."*
  - v3: *"Escuchen bien: en lo alto de la torre colgaba una campana sin la
    pieza que la hace sonar. Y aun así, sonaba cada noche."*
- L4 open loop at the archive reveal boundary (paid at L8–L9):
  - v2: *"…y junto a su nombre, una sola línea tachada con cuidado."*
  - v3: *"El archivo de la iglesia guardaba su nombre desde mil seiscientos
    diez. Y una sola línea lo tachaba, con cuidado. ¿Por qué?"*
- L9 «repicar»/«badajo» out, «fosa común» glossed in-line:
  - v2: *"La carta pedía que nadie repicara la campana sin badajo, porque
    su sonido era la señal acordada para abrir la fosa común."*
  - v3: *"La carta pedía no tocar nunca la campana sin esa pieza. Su
    sonido era la señal acordada para abrir la fosa común, donde enterraban
    a todos juntos."*
- Everywhere: «tañido»→"sonido", «yugo»→"la madera / la viga de madera",
  «alguacil… campanario»→"Prohibieron subir a la torre", «puerto»→"la
  montaña", «medidos»→"lentos". Self-audit: no word in v3 needs a lookup;
  banner/ticker wording simplified to match ("La campana sin su pieza",
  "La carta en la madera"). Zero rare words file-wide (grep-verified).

### Chain and measurements (`measure_v3.py`, same method as v2)

Guion exit 0 (11 lines, voice `storyteller-grave`, ramp intensities and
banner/ticker forwarded verbatim). Narration on the wired IndexTTS path
(up → warm → fragments+trim → join `--no-master` → down; VRAM 323 → 5584 →
**323 MiB**, nothing killed): 129.6 s speech + 6.8 s authored pauses =
**136.424 s** joined. Music: cached cues reused by type from the v1/v2
evidence (read-only; suspense-dark = `suspenso-v1` lineage); per-group mixes
0–46.046 / 46.046–85.715 / 85.715–112.794 / 112.794–136.425 s; final mix
**−17.99 LUFS, −1.79 dBTP** (v2: −17.98 / −1.49), duration = narration
exactly. Composition v3 (same builder, v3 segmented/fragments/mix):
HyperFrames check **0 errors** (1 medallion text-floor texture warning, same
class as v2); render `evidence/episodio-completo-v3.mp4`, h264 1280×720 +
AAC, **136.433 s** vs narration 136.424 s (+0.009 s). Thumbnails
(`evidence/v3/frame-v3-*.png`, visually confirmed): banner-hook t=8 s (new
title "La campana sin su pieza" + ticker), banner-context t=30 s,
ticker-escalation t=55 s, mid-fade t=46.35 s (context→escalation boundary
+0.3 s, both stills ghosted).

| Line | Words v2→v3 | WPM v2→v3 | Cov v2→v3 | F0 v2→v3 (Hz) |
| --- | --- | --- | --- | --- |
| L1 | 21→24 | 124.8→128.8 | .95→1.00 | 89.61→92.77 |
| L2 | 21→22 | 153.1→124.4 | 1.00→1.00 | 88.07→88.07 |
| L3 | 20→24 | 136.0→145.9 | 1.00→1.00 | 90.65→93.30 |
| L4 | 21→22 | 114.3→114.0 | .86→.77 | 91.70→90.65 |
| L5 | 22→22 | 107.3→101.5 | 1.00→1.00 | 93.03→94.39 |
| L6 | 23→23 | 133.8→133.0 | 1.00→1.00 | 102.34→98.00 |
| L7 | 19→19 | 111.2→79.8 | .95→1.00 | 102.93→118.92 |
| L8 | 21→25 | 106.4→126.2 | .95→1.00 | 91.70→92.23 |
| L9 | 22→27 | 143.8→117.5 | .91→1.00 | 88.07→87.06 |
| L10 | 23→22 | 129.0→115.2 | .96→1.00 | 88.58→89.09 |
| L11 | 21→22 | 108.2→114.1 | 1.00→1.00 | 89.09→90.65 |

Coverage mean **.961 → .979** —ASR hears the common words better, as
expected; the only imperfect line is L4 (.77: ASR writes the numeral "1610"
for the spelled year and merges "lo tachaba" —the spoken form is correct,
same class as v2's L4/L9 notes; the "¿Por qué?" tail is heard). **F0 jump,
honest regression: max consecutive-line |ΔF0| v2 11.23 Hz → v3 26.69 Hz at
L8 (mean 3.23 → 7.63)** —still half of v1's 53.76 Hz. Root cause, measured:
L7 (angry .4 peak) renders strained on the new text —14.286 s for 19 words
(79.8 wpm, every other v3 line 101–146 wpm), F0 median 118.92 Hz against
v2's 102.93 at the same intensity; a full re-render reproduced every
fragment duration exactly (deterministic per text+emotion), so this is the
engine's take on this wording at the .4 peak, not a glitch take. The script
was **not** retuned to chase the proxy (test evidence is immutable; the
prose is the operator's to score) —flagged here for the ear: if L7 sounds
strained, the fix is a wording/intensity decision for the follow-up, with
the numbers above as its baseline. Full rows in
`evidence/v3/measurements-v3.json` (gitignored).

### V3 evidence and files

Committed: `segmented-v3.yaml`, `measure_v3.py`,
`composition-v3/{index.html, hyperframes.json, package.json, gsap.min.js}`
(builder `build_composition.py` reused unchanged via its args —the v2
pattern). Gitignored under `evidence/v3/` + `evidence/episodio-completo-v3.mp4`
(205 MB): guion output, fragments, narration, seg/mix stems, final mix, VRAM
snapshots (323→5584→323 MiB), `measurements-v3.json`, thumbnails. v1/v2
artifacts untouched. Residual risks: the L7 F0/pace strain above; L5 also
renders slower (101.5 wpm) on the new wording; group music seams persist at
the v3 spans; F0/ASR are proxies —only the operator's ear scores register,
imagination and expectation. **Operator verdict 2026-12-15 on v3: liked,
much better — time, images and rhythm well. Failure points: (1) the music
does not seem to fit the moments; (2) at moments the voice seems cut,
leaving incomplete phrases. Follow-up: `feat/music-voice-fixes-v4`
(diagnose the cuts first, regenerate cues per scene moment, re-render).**

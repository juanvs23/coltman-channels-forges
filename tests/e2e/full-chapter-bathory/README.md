# E2E · full chapter, Elizabeth Báthory — myth and reality (bathory-chapter)

First complete Báthory chapter script pass (no renders): **203 lines,
5,507 words**, estimated **30.55 min** by the segmenter formula (speech
words at the profile's 198 wpm articulation + authored pauses) and
35.53 min at the 155 wpm reading rate — see `brief.md` for the SEO
target decision (30 in 28–34), the full locator-upgrade table, the
emotion-arc design and the line-by-line math. `tests/test_bathory_chapter_script.py`
locks scale, ramp, intents, locked facts and lint, following the
`test_chapter_script.py` precedent for chapter evidence.

**Authoring choice (stated):** the script was authored in act-sized part
files (one per movement group, scene-grouped music/visual intent),
merged in order into `segmented.yaml` + `lines.yaml` by a throwaway
merge step that validated the emotion ramp and lint before writing.
**Parts and the merge script were deleted after the merge** — the merged
files are the single source of truth. `lines.yaml` carries the ordered
texts with scene labels; `segmented.yaml` carries full per-line intent
(scene, emotion, music, visual, claims, gap, cta) plus an English
`source_index` with the upgraded locators.

## Act map (one line each)

Hook: the 650 without its object (1–10) → the border house and its
servants (11–34) → her road: marriage 1575, war, widowhood 1604 (35–55)
→ the girls who arrived and did not return (56–83) → the 1610 order
descends (84–102) → raid of 29 Dec 1610 and the tortured confessions
36–51 (103–126) → Bytča, 2 & 7 Jan 1611: 80 charged, three executed,
one imprisoned, she absent (127–145) → Susannah repeats Szilvásy's
650; the register never appears (146–163) → the number travels; 1729
prints the blood bath a century late (164–187) → she dies untried in
1614; the names are still missing (188–202) → CTA (203).

## Locator upgrades (summary; full table in brief.md)

Secondary cap2 locators replaced or corroborated with scholarly ones:
Bartosiewicz 2018 (Univ. of Łódź journal article, DOI
10.18778/1644-857X.17.03.04) for the investigation, confession figures,
defendants' names and the Susannah/Szilvásy chain; the Bledsaw Illinois
State thesis (2024) for procedure, the 80 charge, the 29 Dec 1610 raid
and the August 1614 death; Britannica retained only where it converges;
Craft *Infamous Lady* (2009) **verified to exist** and used strictly as a
primary-source translation locator (306 depositions) — its conspiracy
thesis is treated as unsupported per Bledsaw and asserted nowhere.
World-context blocks carry their own locators (manorial jurisdiction and
serfdom: Academia Hungarica + *Slavic Review* 1975; routine punishment:
NatGeo Historia ES 2026, era-general). Blood-bath legend and the
torture-schooling motifs are excluded as DESCONOCIDO fact. Gaps declared
in-script: filed complaints, the register, victims' names, the true toll,
why she was never tried, the debt/land motives.

## What's new vs cap2

Cap2 (155 lines, 2,888 words, 17.44 min segmenter formula on today's
rules) supplied the locked spine and its atmosphere material, re-spoken
in the current register — cap2 as stored fails today's 22-word ceiling
48 times, so no line was copied verbatim. New: three woven movements
(the border household, her road and isolation, the arrived girls as
people), the December 1610 raid, named defendants (Ilona Jó, Dorottya
Szentes, János Újváry, Katarína Benická), the named witness chain
(Susannah ← Jakab Szilvásy), Bytča aftermath, the 1729 Turóczi print
climax and the disputed conspiracy theories named as disputes. All 203
lines are narration (cap2's dialogue folded into marked narration) so
`guion.py` exits 0 uncast.

## Verdict

**PENDING OPERATOR** on the script (read/listen, score the empathy
balance and the scale-up). Verification at authoring:
`narration_lint --channel pasado-oscuro` 0 violations; `guion.py …
pasado-oscuro` exit 0; ramp max Δ 0.12 ≤ 0.25 with bridged family
switches; `tests/test_bathory_chapter_script.py` green. No renders this
pass — IndexTTS/cues/stills/HyperFrames are the next pass on operator go.

---

## RENDER PASS ADDENDUM (2026-12-15, operator: render now)

Operator requirement for this pass: texts ALWAYS with HTML and marquee;
HyperFrames interactivity to the maximum — not stills with an occasional
banner. Every scene below carries a permanent marquee, a lower-third
banner, a kinetic statement, the SVG timeline, and animated stills.

Final video: `evidence/episodio-completo.mp4` — **1,175,356,788 bytes,
h264 1280×720 @30 fps + AAC 48 kHz stereo, duration 2259.2 s (37.65 min)**
(sha256 `505330a0…04c09f`, see `evidence/render/hashes-render.txt`).
Verdict on the render: **PENDING OPERATOR** at encode time —
**operator verdict 2026-12-15: narration fine; HTML segments are fine but
must not stay on screen the whole time (show → be seen → disappear);
music does not fit the moments — it calls to calm from the start when it
should be intriguing, strong and somewhat medieval; file weight questioned
(720p / 1.1 GB). Follow-up: `feat/chapter-v5-polish` (transient overlays,
opening cues regenerated intriguing-medieval, upload encode CRF 21).**

Honest duration note: the segmenter estimate was **30.55 min**
(1,832.8 s); the delivered narration is **2259.2 s (37.65 min)** — the
IndexTTS delivery runs at the reading-rate pace (~158 wpm speech), so
the chapter renders *above* the 28–34 target range the script was
measured against. Speech 2,095.2 s + authored pauses 164.0 s = the
2259.2 s span. Accepting the pace or asking for a tempo pass is the
operator's call; nothing was time-stretched in this pass.

### R1 — Guion

`python3 tools/guion.py segmented.yaml pasado-oscuro` → exit 0,
`evidence/render/guion.yaml` (203 lines, all `storyteller-grave`).
Key counts on the guion output: emotion **82** lines, music **203**
(neutral-bed 108, tension 52, suspense-dark 27, calm-resolve 16),
visual **203** (shot+banner+ticker on every line).

### R2 — Narration (IndexTTS, act batches)

Host up/warm once (`VOICEFORGE_ADAPTER=indextts
VOICEFORGE_SPEECH_ENGINE=indextts`), 11 act batches rendered with
`render --fragments --trim` into `evidence/render/fragments-actNN/`,
host held across batches, combined manifest
(`evidence/render/fragments/manifest.json`, symlinked wavs, global
indices, authored pauses) joined with `voice-forge join` →
`evidence/render/narration.wav`. No batch failed; no retries needed.

| Act (lines) | Wall | VRAM peak (sampled, used) |
| --- | --- | --- |
| 01 (1–10) | 105 s | 6982 MiB |
| 02 (11–34) | 245 s | 6982 MiB |
| 03 (35–55) | 227 s | 6982 MiB |
| 04 (56–83) | 309 s | 6982 MiB |
| 05 (84–102) | 205 s | 6982 MiB |
| 06 (103–126) | 252 s | 6982 MiB |
| 07 (127–145) | 189 s | 6982 MiB |
| 08 (146–163) | 189 s | 6982 MiB |
| 09 (164–187) | 271 s | 6982 MiB |
| 10 (188–202) | 172 s | 6982 MiB |
| 11 (203) | 10 s | 6982 MiB |

Batch walls total 2174 s (36.2 min) + warm. Join: **2259.178 s,
203 lines** vs segmenter estimate 1832.8 s — both numbers stated; the
gap is delivery pace (see duration note), not missing/added silence:
the joined span equals Σ(duration+pause) over the manifest exactly
(2259.168 s by line spans; file 2259.178 s).

Resume state had any batch failed: fragments on disk per act +
re-running `render_batches` logic per remaining act guion in
`evidence/render/parts/`; not needed (all exit 0 first try).

### R3 — Music (ACE-Step-1.5, fresh per (type,mood) group)

Caption-family check against v4 `cues.json`: the v4 captions carry
another episode's bell/letter/valley scene colour, so **no v4 cue was
reused**; `suspenso-v1.wav` (generic suspense caption, 60 s) was not
reused either — the suspense groups span 148–156 s and a fresh cue at
span length avoids an in-group loop. 12 fresh cues
(`gen_cues_bathory.py`, pt backend, offload, seeds 7201–7212,
duration = ceil(span)+2 s capped at 180 s; cap applied on groups
1,2,3,4,5,8,11 — `music_mix.py` loops those cues inside the group).
Loudness-matched to −18 LUFS pre-duck (constant gain, −1 dBTP limiter),
duck 12 dB attack 15 / release 600, 1 s acrossfade seams →
`evidence/render/mezcla.wav` (2259.168 s, exactly the narration span).

| Group | Type / mood | File (seed) | LUFS pre → post (gain) |
| --- | --- | --- | --- |
| 0 | neutral-bed · la mesa de invierno | cue0-neutral-bed.wav (7201) | −18.24 → −18.00 (+0.24) |
| 1 | neutral-bed · la casa de la frontera | cue1-neutral-bed.wav (7202) | −17.12 → −17.98 (−0.88) |
| 2 | neutral-bed · una señora al frente | cue2-neutral-bed.wav (7203) | −17.67 → −18.00 (−0.33) |
| 3 | tension · las muchachas y las casas | cue3-tension.wav (7204) | −16.55 → −18.00 (−1.45) |
| 4 | neutral-bed · la orden baja a los pueblos | cue4-neutral-bed.wav (7205) | −17.97 → −18.00 (−0.03) |
| 5 | tension · la noche de la redada | cue5-tension.wav (7206) | −17.05 → −18.00 (−0.95) |
| 6 | neutral-bed · camino hacia Bytča | cue6-neutral-bed.wav (7207) | −19.23 → −18.06 (+1.23) |
| 7 | suspense-dark · el acta de enero | cue7-suspense-dark.wav (7208) | −16.30 → −18.00 (−1.70) |
| 8 | neutral-bed · el número repetido de oídas | cue8-neutral-bed.wav (7209) | −19.12 → −18.07 (+1.12) |
| 9 | neutral-bed · cocinas y caminos | cue9-neutral-bed.wav (7210) | −19.33 → −18.01 (+1.33) |
| 10 | suspense-dark · la leyenda impresa | cue10-suspense-dark.wav (7211) | −17.44 → −18.01 (−0.56) |
| 11 | calm-resolve · la casa en silencio | cue11-calm-resolve.wav (7212) | −18.22 → −18.00 (+0.22) |

ACE generation ~7–16 s per cue (turbo, offload; log peak allocated
5.79 GB). Full table with captions/spans: `evidence/render/cues.json`.

### R4 — Images (flux2-klein, one still per shot-group scene)

12 scenes by consecutive identical `visual.shot`
(`evidence/render/images/scene-01.png` … `scene-12.png`), service
started per `workers/images.md` (flux2-klein-4b-gguf-q4, steps 8,
1536×864, ~29 s each, sampled VRAM peak 4166 MiB used, stopped after).
Prompts are the shot rendered concrete in English + the channel style
name (`gothic-ink-wash`) + era anchor; no catalog prompt text was
pasted. Seeds 7301–7312; scene-08 was regenerated once (seed 7399)
after the first take put a modern radiator in the tribunal hall —
visually verified fixed. Known draft-grade residue: scene-01 carries
a gibberish wall plaque ("ILO.IA") — operator eye decides.

### R5 — Composition (MAX HyperFrames)

`build_composition_max.py` on the v2 builder pattern, all layers
always on: permanent top marquee (22 collected dated ticker items ×3,
90 s GSAP-seeked loops, whole duration), per-scene lower-third banner
(title/date/key_point + SVG medallion, GSAP in/out; every scene has
banner data), kinetic statement per scene (big type, fade/slide/scale
in, holds ~22 s), SVG timeline bottom (1610→1614 axis, dated markers
1610/1611/1729/1614 positioned by narration time, animated progress
fill), thin progress bar, number-gap graphic at the reveal scene
(36–51 / 80 / 650 bars, animated reveal widths, labels), crossfades
~0.6 s + Ken Burns per still, end card over the final CTA line
(closure chair line + next-chapter hook + subscribe).

HyperFrames check, first run: **12 lint errors** (statement tween used
`letterSpacing`, a non-transform motion the capture engine snaps) +
**9 contrast errors** (timeline year labels on bright still areas).
Builder fixed in the evidence script (transform-only statement tween,
dark band behind the timeline, gradient backing behind statements) →
**check passed, 0 errors** (31 warnings remain, mostly the craft
text-floor warning on 10–11 px SVG medallion/timeline labels, which
are texture-sized by design and were the v2 pattern's same sizes).

### R6 — Render + thumbnails (looked at each)

First render (18m08s) thumbnail review caught two defects: the final
banner overlapped the end card, and adjacent 1611 timeline labels
collided. Builder fixed (last banner clears before the end card; year
markers deduped to first occurrence per year), check passed again,
re-rendered (**17m35s**, workers 4). Final file above; ffprobe:
h264 + AAC, 1280×720, 2259.2 s — narration 2259.178 s, within ±0.5 s.

Thumbnails in `evidence/render/thumbnails/` (each visually inspected):

- **t5-hook**: marquee scrolling dated facts across the top; kinetic
  statement "SEISCIENTAS CINCUENTA — SIN REGISTRO"; banner "1610 · El
  número sin objeto" with medallion; timeline starting at 1610.
- **t300-ticker**: marquee items legible mid-scroll ("1610 Thurzó
  ordena recoger declaraciones…"); banner "1593–1606 · Una frontera en
  guerra"; timeline progress ~13%.
- **t652-escalation**: banner "antes de 1610 · Las que llegaban a
  servir" over the castle-street still mid-Ken-Burns; marquee and
  timeline (~29%) present. (The statement is front-loaded ~22 s per
  scene by design, so it has faded by mid-scene.)
- **t1436-reveal**: statement "OCHENTA CARGADAS · ELLA AUSENTE";
  number-gap card with the three bars (36–51 short, 80 medium, 650
  full-width hatched) and labels; banner "1611 · El juicio de los
  cuatro".
- **t2254-endcard**: end card with the closure chair line, the
  next-chapter hook ("El expediente … tiene más páginas"), and
  "PASADO OSCURO · SUSCRÍBETE" over the silent-tower still; banner
  cleared, timeline complete, marquee still running.

### R7 — Measure

ASR: whole-file transcribe of `narration.wav` (faster-whisper `small`,
es, **CPU int8**, wall 394 s), word-level coverage vs the script texts
(accents/case normalized, numbers as spelled): **whole-file coverage
0.9586; per-line mean 0.9574, min 0.565**. The weakest lines are the
proper-name lists (111, 120, 119 — Ilona Jó / Dorottya Szentes /
János Újváry / Katarína Benická), an ASR-name weakness, not dropped
narration. Per-act speech wpm from the manifest: act01 160.6, act02
155.4, act03 149.6, act04 153.8, act05 158.3, act06 158.9, act07
164.8, act08 160.0, act09 158.8, act10 163.1, act11 (one line) 136.2 ·
global speech ≈157.7 wpm. Mix loudness (ffmpeg loudnorm, I=−18
measure): **−18.06 LUFS integrated, TP −1.0 dBTP**. F0 spot-check
(librosa pyin, escalation peak line 116 at angry 0.40 vs neighbours
115/117): median F0 126.0 / **114.9** / 112.2 Hz — **no measurable
pitch lift at the intensity peak**; the emotion axis does not raise
pitch on this engine in this spot-check. The operator ear is the
judge; the number is recorded as measured.

Risks carried to the operator: rendered duration 37.65 min sits above
the scripted 28–34 range (pace, not padding); 180 s-capped cues loop
inside seven long groups; flux-klein stills are draft grade (one
gibberish plaque noted); statement text is front-loaded per scene
while marquee/banner/timeline/progress are permanent; HyperFrames
render wall ~18 min at 720p workers=4 for a 37.7 min timeline.

---

## V5 POLISH ADDENDUM (2026-12-15, `chapter-v5-polish` T1–T4 + operator addendum)

Operator verdict addressed: narration fine; HTML segments must show →
be seen → disappear; opening music calm → intriguing/strong/medieval;
file weight questioned. Addendum folded in: progress bar transient too,
full-screen timeline/numbers takeovers, stills era/intensity pass.
**Verdict: PENDING OPERATOR** (listen to the new opening cues, judge
overlay transience + takeovers, check the regenerated stills).

Deliverables: master `evidence/episodio-completo-v5-master.mp4`
(**1,017,792,937 B**, 3.604 Mbps avg, sha256 `b27be70f…83aa5`) and
upload encode `evidence/episodio-completo-v5.mp4` (**531,577,100 B**,
1.882 Mbps avg, sha256 `47822d9e…e02f`; full hashes in
`evidence/v5/hashes-v5.txt`). Both h264 1280×720 @30 fps + AAC,
duration 2259.200 s vs narration 2259.178 s (±0.5 s ✓). Upload is
**−47.8% vs the v5 master and −54.8% vs the v1 master** (1,175,356,788 B
/ 4.162 Mbps). HyperFrames check **0 errors** (78 warnings: mostly
`dead_stretch` on the now-deliberate still-only spans + nested-structure
notes; the two initial `gsap_fullscreen_overlay_starts_visible` errors
were fixed with inline `opacity:0` resting states and recheck passed).
One HyperFrames render (18m03s, workers 4, default looks/CRF16) →
ffmpeg transcode (libx264 slow, CRF 21, VBV maxrate 2500k / bufsize
5000k, AAC 160k; 9m04s). The CLI does expose `--crf`/`--max-bitrate`,
but the transcode path was chosen so exactly one composition render
produces both the mezzanine master and the upload copy. PSNR spot
(master vs upload, 10 s each): t=100 still/grain segment avg
**40.03 dB** (per-frame mean 40.96, min 32.49); t=1455 numbers-takeover
segment avg **56.22 dB** (mean 56.33) — text edges survive CRF 21.

### T1 — Transient overlays (+ addendum: progress transient, takeovers)

`build_composition_max.py` rewritten to the transient rule (also applied
to the generalized v2 builder `full-episode-pasado-oscuro/
build_composition.py`, synced to its inmaterium copy; contract in
`workers/render.md` *Transient overlay rule* + assembler craft). Windows
derived from scene spans (full table: `evidence/v5/overlay-audit.md`,
64 rows; max dwell: banner 7.1 s, statement 5.9 s, ticker 20 s,
timeline-labels 7.8 s, progress-bar 12 s, takeovers 20 s):

- **banner**: in scene+0.5 s, gone +7.6 s (clip ends with the window);
- **statement**: in +0.8 s, gone +6.7 s;
- **marquee ticker bursts only**: opening 0–20 s; act transitions
  (first scene of a new writer function) 16 s at scenes 2/4/5/6/7/9/12
  (108.347 / 591.944 / 915.008 / 1125.589 / 1388.565 / 1586.620 /
  2070.066); reveal 20 s at 1430.927. v1 reading speed preserved inside
  bursts (90 s per copy-width);
- **progress bars transient**: top bar opening 0–12 s, act transitions
  +8 s, closure over the final CTA line (2250.359–2259.168); bottom
  rule/fill share the labelled-timeline windows (intro + dated scenes
  5–12, gone +8.1 s). **No element is always on** — between windows the
  frame is still + narration only (proven by thumbnail t=60);
- **takeover (a) timeline** 24–44 s: still crossfades out, centered
  1610 → 1614 overview with markers at narration-time fractions
  (1610 @0%, 1611 @61%, 1729 @85%, 1614 @92%) pop in as the rule draws,
  still crossfades back;
- **takeover (b) numbers** at reveal +20 s (1450.927–1470.927): still
  yields to centered 36–51 / 80 / 650 count-up bars (textContent tweens,
  mini-test verified seek-safe in `evidence/v5/minitest/`), still resumes;
- crossfades/Ken Burns unchanged. Rule written into `workers/render.md`,
  `agents/assembler/SKILL.md` and `docs/locutor-norms.md`.

### T2 — Opening music intrigue (groups 0–2 regenerated)

Opening groups identified from `segmented.yaml`: group 0 hook +
groups 1–2 opening context (all v1 neutral-bed). Regenerated via ACE
(pt backend, offload, checkpoints env; serial; VRAM 323 MiB before/after,
peak allocated 5.80 GB in log) with medieval-intrigue captions —low
strings drone, frame drums, hurdy-gurdy edge, ominous pulse, strong from
the first second, no calm/resolve/soothing language (`gen_cues_v5.py`,
seeds 7501–7503, D minor, 72/76/80 bpm, duration ceil(span)+2 capped 180).
Loudness-matched to −18 LUFS pre-duck as v1 (`mix_v5.py`); later groups
keep v1 cues/stems read-only. Fit verdict is the operator ear; measured
energy (overall RMS, old → new): g0 −20.91 → −17.17 dB, g1 −19.31 →
−14.95 dB, g2 −20.13 → −15.08 dB (first-5 s spot: g0 −20.35 → −19.93;
g1/g2 intros stay quieter in the first 5 s then enter — recorded in
`evidence/v5/cue-energy-check.txt`, no claim beyond the numbers).

| Group | v1 cue (seed) | v1 LUFS pre | v5 cue (seed) | v5 LUFS pre → post (gain) | RMS pre → post |
| --- | --- | --- | --- | --- | --- |
| 0 hook | cue0-neutral-bed (7201) | −18.24 | cue0-medieval-intrigue (7501) | −15.72 → −18.00 (−2.28) | −17.17 → −19.45 |
| 1 context | cue1-neutral-bed (7202) | −17.12 | cue1-medieval-intrigue (7502) | −14.90 → −18.00 (−3.10) | −14.95 → −18.05 |
| 2 context | cue2-neutral-bed (7203) | −17.67 | cue2-medieval-intrigue (7503) | −14.09 → −18.00 (−3.91) | −15.08 → −18.99 |

### T3 — Recompose + render (narration/stills reused except addendum stills)

Narration reused read-only via the v1 per-group narration slices.
Mix: only groups 0–2 re-mixed (`music_mix.py` --duck-db 12 attack 15
release 600 over the new matched cues); groups 3–11 reuse their v1
per-group stems read-only; 11 × 1 s acrossfade seams as v1 →
`evidence/v5/mezcla-v5.wav` (2259.168 s, −18.05 LUFS integrated,
TP −1.0 dBTP, sha256 `a0db07cd…636d1c`). Stills: v1 set except the five
regenerated offenders (below), all with the v5 intensity grade.
Composition v5 in `evidence/v5/composition/` (builder `--audit-out`
→ `overlay-audit.json`).

### Stills era/intensity pass (addendum 3; flux2-klein test model)

Full review in `evidence/v5/still-review.md` (originals preserved in
`evidence/v5/images-v1-originals/`). **Regenerated:** 01 (ILO.IA plaque,
modern coats), 05 (modern suits/ties — take 2 after a rejected take 1
with one tie figure), 09 (crowned noble = wrong subject), 10 (wall
clock), 11 (photographic modern window — take 2 is true ink engraving;
blank page cropped, tiny gibberish caption blurred to faded print).
**Kept:** 02/03/04/06/08/12; 07 kept with its gibberish bottom caption
strip cropped. All 12 v5 stills got the uniform intensity grade
(contrast 1.12, brightness −0.06, saturation 0.92, darker curve,
vignette) within limits (atmosphere/aftermath only, no gore/torture).
Production-model redo remains a later operator step, as does any still
the operator scores weak at watch size.

### T4 — Verification thumbnails (from the UPLOAD encode, looked at each)

In `evidence/v5/thumbnails/` (+ `v5-contact.png`):

- **t004**: statement + banner + ticker + labelled timeline + progress
  all present inside their windows;
- **t010**: ticker burst + progress only — banner/statement/labels
  provably gone after their exits;
- **t036**: timeline takeover mid-draw (1610/1611 markers in);
- **t060**: **pure still** — every layer gone, image + narration only;
- **t1462**: numbers takeover, counts final (51/80/650), bars complete,
  text legible at CRF 21;
- **t1478**: still resumed, pure frame;
- **t2074**: closure scene (banner + statement + ticker + labels);
- **t2255**: end card only (banner/ticker/labels cleared).

Residual risks: 180 s-capped opening cues (groups 1–2) still loop
inside their groups via `music_mix` (seam is the cue's property, as v1);
generic-builder takeover path is dry-run-verified only (the rendered
instance is this chapter's); scene-11 portrait subject is a test-model
ceiling item; bar/label legibility at CRF 21 is operator eye/ear at
watch size (PSNR + thumbnails above are the measured proxy).

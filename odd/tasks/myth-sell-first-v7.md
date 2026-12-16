# Myth sell-first v7 — legend sold straight, payoff at the end, terror music, intense images

**Feature:** `myth-sell-first-v7`
**Branch:** `feat/myth-sell-first-v7` (channel-studio local only; from `feat/chapter-v5-polish`)
**Status:** delivered — short v7 rendered and measured; verdict PENDING OPERATOR; full chapter restructure after approval
**Route:** delegated direct (one writer: craft rule + short script restructure + terror cues + intense stills + render)
**Delivery strategy:** `ask-on-risk`

## Operator verdict addressed (2026-12-15, recorded in short-test README prologue addendum)

Prologue v6: narration good; music still doesn't fit (ask the music model for
a high-suspense TERROR song); images still soft. Structural correction:
repeatedly announcing «it's a tale/story/myth» kills the tension — that pays
off what should be sold first and paid later. Prologue scenes must be terror:
a seductive, deadly murderess; treat her as a monster through the whole
chapter while the truth emerges (palatine, conspiracy, false data paid at
the end), finishing on the open possibility — vampire or not — viewer decides.

## Narrative contract change (supersedes v6 per-line legend framing)

- **Sell first:** the prologue narrates the legend straight (no per-line
  «es un cuento» hedges). Framing is carried by STRUCTURE: section banners
  (LA LEYENDA → LOS DOCUMENTOS → LA HIPÓTESIS) and the payoff itself, not by
  verbal disclaimers on every line.
- **Monster through the chapter:** narration voice keeps treating her as the
  monster while documents progressively complicate the picture.
- **Payoff at the end:** palatine's move, conspiracy hypothesis (attributed/
  disputed), false data (the 650 register, the 1729 bath print) — paid in the
  final third, not dripped as hedges from line one.
- **Open ending:** «¿una vampira o no?» left to the viewer (question card +
  CTA); record residue stated plainly (cruelty documented; bath not).
- Record discipline unchanged: legend claims are never asserted as documented
  fact in DOCUMENTOS/HIPÓTESIS sections; locators per chapter source_index.

## Tasks

- [x] **T1 — Craft rule.** `craft/scenes.md` (+ locutor-norms §9 sync): replace
  the v6 "frame every legend line as tale" rule with sell-first structure
  (prologue sells straight; structural section framing; payoff placement;
  open ending). Writer craft touch only where the shared contract isn't
  already referenced. Test lock updated with stated contract reason.
- [x] **T2 — Short script v7.** New `segmented-v7.yaml`/`lines-v7.yaml` in
  `tests/e2e/chapter-short-test/` (~75–85 lines; estimate by segmenter formula
  9.5–11 min at profile rates; note delivered pace gap honestly):
  PROLOGUE (new lines: seductive deadly vampiresa legend told straight,
  terror scenes, numbers as legend swelling), BRIDGE (first document crack:
  «pero en los papeles…»), DOCUMENTOS (reuse/adapt chapter lines: Thurzó
  order, 300 declarations/no prior complaint, raid, confessions 36–51 as
  contents-under-torture, bath absent from 1610–11 docs, 1729 print),
  HIPÓTESIS/payoff (palatine politics, conspiracy attributed+disputed,
  false data named), CLOSE (open question card lines: vampire or not —
  viewer decides + CTA). Ramps valid (Δ≤0.25, caps), music/visual per line
  with section banners LA LEYENDA/LOS DOCUMENTOS/LA HIPÓTESIS.
- [x] **T3 — Terror music.** Fresh ACE cues per group with explicit HORROR
  high-suspense captions (dissonant string cluster glissandi, frame-drum/
  taiko low hits, detuned music-box figure, male choir drone, sub-bass
  pulse — strong from second one; no calm/soft/resolve language until
  possibly final question tail which stays unresolved-tense). Duck-db 8,
  loudness-matched pre-duck; report per-cue energy vs v6 cues (first5s RMS
  + LUFS) to evidence the intensity step.
- [x] **T4 — Intense images.** Prologue/menace stills regenerated stronger:
  check the image service's model list per `workers/images.md` — if a
  PRODUCTION model distinct from flux2-klein test model is exposed, use it
  for the prologue stills (operator: «luego intentaremos las imagenes con
  el modelo de produccion»); else flux2-klein with intensified prompts +
  stronger grade (contrast/saturation/vignette up from v5 grade), stated.
  Subjects: seductive deadly countess presence (silhouette/portrait in
  candlelit hall, red drape accent), moonlit castle courtyard, empty beds
  corridor, manuscript/blood-red seal wax motif for documents section.
  HARD LIMITS: no gore closeups, no bathing/torture depiction, no minors in
  danger (silhouettes from behind only), era-1610 discipline, no text.
- [x] **T5 — Render + measure + close.** guion → wired IndexTTS →
  per-group mixes (1 s seams) → composition (transient rules; section
  banners as structural framing; numbers takeover at register beat;
  closing question card held ~5 s) → CRF21 upload encode `evidence/prologo-v7.mp4`.
  Measure: coverage, F0 smoothness, cue energy vs v6, thumbnails (prologue
  vampiresa frame, section banner switch, numbers, closing card). README v7
  addendum (structure map, verdict PENDING OPERATOR). Docs: locutor-norms
  sell-first rule + changelog; odd doc evidence. Suite green; local only.

## Verification evidence

- Script: 80 lines / 1,905 words; estimate 1905/198×60=577.3 s + 67.6 s pauses = 644.9 s = 10.75 min; delivered 821.2 s (13.69 min, pace gap).
- Guion: `python3 tools/guion.py tests/e2e/chapter-short-test/segmented-v7.yaml pasado-oscuro` exit 0; section banners LA LEYENDA (line 1) / LOS DOCUMENTOS (35) / LA HIPÓTESIS (62) verified in segmented-v7.yaml.
- Narration: wired IndexTTS up→warm→render --fragments --trim→join --no-master→down; GPU 323→5584→6982(render)→323 MiB; 753.6 s speech + 67.6 s pauses.
- Music: 12 ACE terror cues seeds 8701–8712 (`evidence/prologo-v7/cues-v7.json`); −18 LUFS pre-duck; duck 8 / attack 15 / release 600; final mix −18.10 LUFS −1.0 dBTP; vs v6 cues Δ +0.36 dB RMS / +0.66 dB first-5s (post-match means).
- Images: moss-dmd-int8 (production) new scenes 01–06 (segment-05: 2 rejected bath-engraving takes, take 3 seed 8735 kept); reused 07–11 listed in README; grade contrast 1.22/brightness −0.08/saturation 1.00/vignette PI/3.9; all stills gothic-ink-wash era (mid-run style switch to dark-fantasy-animated noted).
- Render: HyperFrames check 0 errors (6 warnings); CRF21 upload `evidence/prologo-v7.mp4` 130,682,698 B, 821.205 s, h264 1280×720 + AAC 48 kHz, sha256 3b4bb09f8b536ddca949b10db8a9e442a7bb2acee8f29e2576cb417fcb866563; master sha256 40415d4d5cc897e539af87a73f4f9c2f4a731b2dde3b0020fb0a0a21b22a411d.
- Measurements: ASR whole coverage 0.9349 (mean 0.938, min 0.609); F0 max Δ 14.58 Hz, prologue-peak median 110.3 Hz vs bridge 92.4 Hz; mix −18.10 LUFS.
- Thumbnails (`evidence/prologo-v7/frame-v7-*.png`): banner-leyenda, vampiresa-clean, banner-documentos, banner-hipotesis, numbers-takeover, question-card — all visually verified.

## Next step

Delegate T1–T5 to one writer. If operator approves v7 short, the full chapter gets the same restructure (script pass) as the following task.

## v8 follow-up (2026-12-15, operator specs)

Supersedes the v7 composition/music layer (script + narration reused
read-only, no TTS re-render): timeline entirely removed (takeover,
labelled layer/windows, SVG rule — grep proof in README addendum;
only GSAP's `gsap.timeline` API name remains); numbers infographic at
the register beat + date-highlight cards (1610/300/1611/1729/1614) +
key-question cards (prologue/bridge/hypothesis/closing) as transient
text layers; 12 regenerated tension-mechanics ACE cues (seeds
8801–8812; raw first-5s RMS Δ +3.66 dB vs v7 baseline, matched +1.44 dB);
basin still take1 (seed 8741, empty basin + dark red liquid, operator
overruled the no-bathing limit for the legend tableau) as scene-05.
Deliverable `evidence/prologo-v8.mp4` 129,911,482 B, 821.205 s, sha256
8e95a3dcdcf56e981d097fba5658c64515691697f2d848c4f779fa08f3d07b9b;
check 0 errors; v7 upload untouched. Verdict PENDING OPERATOR.

## v8 narration-test scope (2026-12-16, operator scope change)

Video deliverable superseded for this pass: NEW DELIVERABLE = script +
narration test ONLY (no music/images/composition/render; prior v8/v9
video stages on disk untouched, not continued). Script
`segmented-v8.yaml` (75 lines / 1,661 words; estimate@152 = 719.3 s =
11.99 min; delivered narration 717.5 s). Narration
`evidence/guion-v8.wav` sha256
04b8f327936e2c19eead74ee02aa3e9d6cc9aae55d355fc197ec869df0d9e076
(41 v7 fragments + 2 v9 tone fragments reused by identical text, 32
lines re-rendered). ASR whole 0.9284; F0 max Δ 14.15 Hz. Tone: raw/
strong, surface irony (powerful/liars/myth, never victims), just
punishment plain at Bytča, victims one clean pity stroke, epic close.
Verdict PENDING OPERATOR on script+voice only.

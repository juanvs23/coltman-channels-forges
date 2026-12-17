# Voz-qwen-femeninas-v2 — Qwen3-TTS VoiceDesign, feminine SWEET-SPOT exploration

**Feature:** `voice-music-catalog` continuation of `tests/e2e/voz-qwen-femeninas/`
(v1 feminine pass). **Operator verdict: PENDING OPERATOR.** **Nothing adopted:**
`pasado-oscuro` still declares `storyteller_grave`; no channel declares any
`voz-qf-*` voice.

## What this is

Operator feedback on v1: **qf-1 (107.2 Hz) reads as MALE** (too deep), **qf-3
(324.9 Hz) is too high/shrill**, **qf-2 (183.4 Hz) sounds female but is
emotionally flat**. This pass spends the same proven route — same host, same
env, same three test lines, same measurement — on finding the **sweet spot**:
a clearly-female, grounded, expressive voice in the ≈ **170–250 Hz** rendered
band, avoiding the masculine-deep zone (<150) and the shrill-high zone
(>280). v1 varied *register* (grave/warm-mid/bright); v2 varies a different
**wording lever per voice** and keeps every brief away from the words that
failed v1 (`muy grave/profunda/peso de pecho` → male-reading;
`brillante/liviana/joven` → shrill). Ages stay adult (30–40).

**Original identities only.** Traits-only Spanish briefs — never a specific
person, never "sounds like", no reference audio as a clone source. Full
prompts and recipes in `brief.md` and `evidence/designs/*.recipe.json`.

## Use-case — still OPEN for the operator

**Pasado Oscuro's narration is a grave MALE register. These feminine voices
are not a drop-in narrator replacement for it, and nothing here assumes a
use** — dialogue characters (`guion.py --cast`), a different channel or
segment, or exploration only. The operator names which, if any.

## The levers (one per voice)

| Voice | Lever | Axis tested | Design text (see `brief.md` for the full string) |
|---|---|---|---|
| qf-4 | **A — explicit pitch band** | target Hz range stated in the brief | «voz femenina en la zona de 190 a 230 Hz, grave pero claramente femenina, no infantil ni chillona…» |
| qf-5 | **B — timbre/body descriptors, no extreme age** | roundness/warmth instead of register words | «voz femenina redonda y con cuerpo, timbre cálido y aterciopelado… no aguda» |
| qf-6 | **C — grounded-narrator female** | gravity without deep-masculine pitch | «voz femenina serena y firme, timbre medio-grave pero femenino, presencia cercana, ritmo narrativo pausado, matices amplios» |
| qf-7 | **D — clearly feminine mid voice, explicit warmth** | the balance probe | «voz femenina de registro medio, cálida y cercana… expresiva y natural» |

## Measured results

Method identical to v1 (`measure.py`: librosa pyin F0 50–400 Hz @ 22050 Hz
mono, robust span = p90–p10 of voiced frames ≥ 80 Hz, spectral centroid,
faster-whisper `small` es CPU int8). Raw numbers incl. per-line F0:
`evidence/candidates-measured.json`. **No pitch-derive, no asetrate, no
time-stretch — every number is a raw natural render.**

**Register flags (operator bands):** MASCULINE-READING <150 Hz · LOW-MID
150–170 · **SWEET-SPOT 170–250** · HIGH-MID 250–280 · SHRILL >280.

### Rendered lines (the operator's ear hears these)

| Trait | qf-1 v1 (male-read) | qf-2 v1 (flat) | qf-3 v1 (shrill) | **qf-4 (A)** | **qf-5 (B)** | **qf-6 (C)** | **qf-7 (D)** |
|---|---|---|---|---|---|---|---|
| F0 median (Hz) | 107.2 | 183.4 | 324.9 | **196.6** | **203.5** | **188.8** | **193.2** |
| Register flag | MASCULINE* | SWEET-SPOT | SHRILL | **SWEET-SPOT** | **SWEET-SPOT** | **SWEET-SPOT** | **SWEET-SPOT** |
| Robust span p10–p90 (st) | 6.0 | 5.5 | 6.0 | 12.9 † | 5.9 | **6.4** | 5.6 |
| Spectral centroid (Hz) | 2745 | 2587 | 2651 | 2578 | 3004 | 3008 | **2353** |
| Articulation (wpm) | 168.3 | 158.8 | 128.1 | 165.9 | 168.9 | 166.3 | 184.3 |
| Voiced ratio | 0.684 | 0.584 | 0.728 | 0.635 | 0.601 | 0.647 | **0.650** |
| ASR coverage (strict) | 0.878 | 0.857 | 0.878 | 0.857 | 0.857 | **0.878** | 0.837 |
| Depth gap vs ≈79 Hz male reference | — | — | — | +117.6 | +124.5 | +109.8 | +114.2 |

\* v1 flag per the operator's ear («reads as male»); the numeric band <150 Hz
agrees. The depth gaps vs the male reference character place the voices on the
ladder — they are **not** a defect measure for feminine voices.
† qf-4's joined span is **inflated by an octave-dip artifact** (joined p10 =
100.6 Hz, sitting on line 0 whose per-line p10 is 98.9 Hz — pyin dropping to a
subharmonic, same artifact class as v1 qf-2's L13 p10 99.4). Its clean per-line
spans are 3.76 / 3.74 st — the narrowest of the four. Do not read 12.9 st as
real dynamics.

### Per-line F0 medians (emotion-dial check — L1 hook → L13 angry 0.3 → L20 angry 0.12)

| Voice | L1 | L13 | L20 | Read | Per-line robust spans (st) |
|---|---|---|---|---|---|
| qf-4 | 192.1 | 201.7 | 197.7 | dial moves: angry +9.6 Hz above hook | 13.49 † / 3.76 / 3.74 |
| qf-5 | 204.7 | 207.1 | 194.3 | **weakest/erratic**: L13 +2.4, L20 −10.4 | 6.51 / 4.70 / 5.75 |
| qf-6 | 178.2 | 207.1 | 187.7 | **strongest rise**: L13 +28.9 Hz | 5.83 / 5.50 / 6.84 |
| qf-7 | 185.5 | 211.9 | 185.5 | strong rise +26.4 Hz on angry, back at reveal | 4.95 / 5.40 / 4.70 |

† octave-dip artifact (see above). The v1 complaint was qf-2's flat dial
(187.7 / 179.7 / 186.6 — no rise). **qf-5 partially reproduces that pattern**
(+2.4 Hz on the angry line, a drop on the reveal); qf-6 and qf-7 show the
strongest movement of any voice measured on these lines so far.

### Designed reference clips (raw Qwen preview — register read)

| Trait | qf-4 | qf-5 | qf-6 | qf-7 |
|---|---|---|---|---|
| F0 median (Hz) | **205.9** | **198.8** | **201.2** | **189.9** |
| Register flag | SWEET-SPOT | SWEET-SPOT | SWEET-SPOT | SWEET-SPOT |
| Robust span p10–p90 (st) | 5.2 | 7.5 | 7.2 | 6.9 |
| Spectral centroid (Hz) | 2643 | 2726 | 3175 | 2265 |
| Voiced ratio | 0.624 | 0.710 | 0.622 | 0.727 |
| Duration (s) | 23.6 | 22.0 | 25.6 | 20.8 |

Design→render drift: qf-4 −9.3 Hz, qf-5 +4.7, qf-6 −12.4, qf-7 +3.3 — modest,
all four stay inside the band after cloning (v1's qf-1 drifted +8.3 Hz and
brighter; same class of drift, smaller here).

### Reading, honestly

1. **The sweet spot is reachable — this is the pass's headline.** All four
   levers land in the 170–250 Hz band, design (189.9–205.9) and render
   (188.8–203.5) alike. Where v1 put 2 of 3 voices outside the usable band,
   v2 puts 4 of 4 inside it. The avoided words (`muy grave/profunda/peso de
   pecho`, `brillante/liviana/joven`) and the adult ages (30–40) are what kept
   the draws out of the masculine and shrill zones.
2. **Lever A (explicit Hz) works on a single take.** qf-4 designed at 205.9 Hz
   — inside its stated 190–230 band. The male pass's qw-c had drifted 81.7 →
   114.9 Hz between takes, so the numeric clause is not a lock; but this draw
   honoured it. What it does **not** buy is expressiveness: qf-4's clean per-line
   spans (3.74–3.76 st) are the narrowest of the four and its dial rise is only
   +9.6 Hz.
3. **Lever B is the flatness risk.** qf-5 lands in-band (203.5 Hz) but its dial
   is the weakest (+2.4 Hz on angry, −10.4 on the reveal) and its voiced ratio
   the lowest (0.601) — the v1 qf-2 pattern partly follows this wording family.
   Its bright centroid (3004 Hz) also sits far from the reference's ≈2200.
4. **Levers C and D are the expressiveness leaders.** qf-6: strongest angry-line
   rise (+28.9 Hz), widest genuine joined span (6.4 st), best coverage (0.878) —
   but its «medio-grave» wording did **not** darken the timbre (centroid 3008,
   the brightest of the four); groundedness came through pitch/dial, not
   darkness. qf-7: strong rise (+26.4 Hz), the darkest centroid (2353, closest
   to the reference's ≈2200), the healthiest voiced ratio (0.650), and the
   fastest pace (184.3 wpm — above the reference's 165–178 band, unlike v1's
   slow qf-3).
5. **Contour narrowness persists (structural on this route).** Genuine rendered
   spans 3.7–6.8 st per line vs the reference's ≈11 st. qf-6 reaches the
   current voice's 6.5-st neighbourhood on the joined file; nothing reaches the
   reference. The «matices amplios» demand is again not met in the final render.
6. **Coverage below the pickable bar** (0.837–0.878 strict) with the standing
   ASR artifacts every pass reports: «Csejte» misheard (Xcete/Existe/Xeste/
   exete), the spelled date «mil seiscientos diez» heard as digits «1610»
   (L1 coverage 0.778 everywhere), «vampiresa» → «vampireza», «lo cuenta» →
   «lo cuente» (qf-5, qf-7). No line end lost. The ear decides.

### Listening notes (measurement proxies — the operator's ear is the verdict)

- All four should read **clearly feminine** on pitch — none sits near the
  masculine (<150) or shrill (>280) zones.
- **qf-4:** most pitch-precise; listen for narrow dynamics on the angry lines.
- **qf-5:** listen for residual flatness — the v1 qf-2 complaint is the thing
  to check here first.
- **qf-6:** bright timbre (3008 Hz) despite the «grounded» brief — does the
  brightness undercut the grounding, or does the +28.9 Hz angry rise carry it?
- **qf-7:** warmest/darkest and the most animated dial, but brisk pace (184
  wpm) — judge whether the pace fits the intended use.
- The emotion dial should be audible as a pitch rise on L13 for qf-6/qf-7,
  milder for qf-4, barely present for qf-5.

### Which lever hit the sweet spot best (measurement proxy — the ear decides)

All four hit the band. On the composite target — clearly-female + grounded +
expressive — **lever D (qf-7)** and **lever C (qf-6)** are the strongest
candidates: D for warmth/darkness/voiced health + a strong dial, C for the
strongest dial + widest genuine span + best coverage. **Lever A (qf-4)** is the
pitch-precision champion but contour-narrow; **lever B (qf-5)** is the weakest —
the flatness risk follows its wording family. **PENDING OPERATOR.**

## Files

```
brief.md                     design prompts + pipeline + handling
guion-qf-{4,5,6,7}.yaml      the 3 test lines per candidate
measure.py                   F0/span/centroid/wpm/coverage + per-line F0 + register flags (index venv)
evidence/                    gitignored run products (rule 11)
  designs/qf-{4,5,6,7}.wav + .recipe.json    designed reference clips (Qwen preview)
  renders/qf-{4,5,6,7}.wav                   joined renders (−18 LUFS)
  renders/qf-{4,5,6,7}/line-*.wav + manifest.json  per-line fragments
  candidates-measured.json                   raw measurement output (incl. per-line F0)
```

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (same three lines as the male
Qwen pass and v1), emotions as in v2/v3/qwen/v1: L1 hook (no emotion), L13
escalation (angry 0.3), L20 reveal (angry 0.12). Texts in `brief.md` / the
guion files.

## Design calls

- Four Spanish `instruct` briefs, one per lever (A explicit pitch band, B
  timbre/body descriptors, C grounded narrator, D mid+explicit warmth) —
  traits only, original identities, never "sounds like a specific person", no
  reference audio. Full text in `brief.md`. One correction to the task's
  lever-B example: «aterido» is not standard Spanish; written «aterciopelado».
- Generated via `voice-forge/engines/qwen_host.py` run **standalone** on port
  8793 (the `qwen` adapter + `indextts` speech-engine combination is refused by
  `container.py`), qwen-tts venv python, `HF_HOME` → local cache (no download;
  `HF_HUB_OFFLINE` NOT set — this hub build needs the API check even from
  cache), `POST /warm {"modes":["design"]}` → `POST /design` per brief,
  `audio_b64` decoded to `evidence/designs/`. The host passes **no seed** —
  single-take draws, variance unquantified here (see Risks).
- Narrated through IndexTTS-2.5 cloning (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`), `render --fragments --trim` then `join`
  (authored `pause_after_ms`, −18.0 LUFS default — matches v1/v2/v3/qwen).
- Temporary registrations `voz-qf-4/5/6/7` **removed** after rendering; catalog
  verified 0 `voz-qf*` voices remain. voice-forge tracked tree clean.

## Verification

- **Gate:** qwen_host.py standalone → `GET /health` up (RTX 4060 Laptop);
  `POST /warm {"modes":["design"]}` → `{"loaded":["design"]}` in 14.0 s from
  cache (GPU 4543 MiB — matches the male/v1 passes). Designs 18.9–23.5 s each;
  wavs ffprobe-verified (23.6 / 22.0 / 25.6 / 20.8 s, 24000 Hz mono
  pcm_s16le).
- IndexTTS: host up/warm (GPU 5581 MiB, matches the recorded peak) → 12
  fragment renders + 4 joins (22.3 / 23.4 / 22.5 / 20.8 s) → host down. GPU
  snapshots 320 MiB idle ↔ 4543 MiB (Qwen warm) ↔ 320 MiB ↔ 5581 MiB (IndexTTS
  warm) ↔ 7069–7093 MiB (renders) ↔ 320 MiB idle. Hosts down via `/shutdown` /
  `voice-forge down` after every cycle, never killed; only kwin/plasmashell
  (unrelated) on the card at idle.
- Anchors cited from v1/v2/v3/qwen (not re-measured this pass); measured table
  above from `evidence/candidates-measured.json`.
- `python3 -m unittest discover -s tests`: see the close-out report (baseline
  count unchanged — this pass adds no tracked test surface; the scripts live
  under `tests/e2e/voz-qwen-femeninas-v2/` and are not imported by the suite).

## Risks, honestly

- **No seed parameter = take variance.** The host passes no seed; this pass
  drew one take per lever. The male pass showed a 33 Hz design-to-design drift
  on qw-c between takes. All four v2 draws landed in-band, but that is n=1 per
  lever — a re-draw could land elsewhere the same way. Any adoption decision
  should re-generate and re-measure, not trust this take.
- **Contour narrowness (structural on this route, persists).** Genuine rendered
  spans 3.7–6.8 st vs the reference's ≈11 st. Register precision was solved;
  dynamics were not.
- **qf-4's octave-dip artifact.** Joined p10 100.6 Hz inflates its span to
  12.9 st; the clean per-line spans are 3.74–3.76 st. Any future measurement of
  this take must not quote the joined span without the caveat.
- **Design→render drift is modest but not zero** (−12.4 to +4.7 Hz); cloning is
  not pitch-neutral.
- **qf-5's flat-dial pattern** (v1 qf-2's complaint) and **qf-7's brisk pace**
  (184.3 wpm) are per-voice limits, not route limits.
- **Coverage below the pickable bar** (0.837–0.878 strict) with the standing
  ASR artifacts (Csejte misheard, date as digits, vampiresa → vampireza). The
  ear decides.
- **Use-case is open.** Nothing here is a narrator replacement for Pasado
  Oscuro; the operator names the intended use before any adoption.

## SHA-256 (evidence products, truncated for legibility — verify with `sha256sum`)

```
b83e78276cbd4159…  designs/qf-4.wav          1defa406ca80d0ee…  designs/qf-5.wav
04d96421b8993ade…  designs/qf-6.wav          8b7f2752cd4799d2…  designs/qf-7.wav
d9b285a3c24fcab1…  renders/qf-4.wav          794126c1025c7f94…  renders/qf-5.wav
c242fe56d3c37489…  renders/qf-6.wav          dbe589d4d908ab70…  renders/qf-7.wav
8c42b1da27ced30c…  candidates-measured.json
```
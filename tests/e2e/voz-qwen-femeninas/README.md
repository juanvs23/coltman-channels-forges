# Voz-qwen-femeninas — Qwen3-TTS VoiceDesign, feminine-voice exploration

**Feature:** `voice-music-catalog` continuation of `tests/e2e/voz-qwen/`
(male Qwen feasibility). **Operator verdict: PENDING OPERATOR.**
**Nothing adopted:** `pasado-oscuro` still declares its current narrator voice
(`storyteller_grave`); no channel declares any `voz-qf*` voice.

## What this is

The male pass proved the route: Qwen3-TTS-12Hz-1.7B-VoiceDesign designs voices
that reach the deep zone (qw-a 89.6 Hz, qw-c 92.8 Hz rendered via IndexTTS-2.5,
vs the ≈ 79 Hz reference and the 160–188 Hz Ming ceiling). This pass spends the
same proven route — same host, same env, same three test lines, same
measurement method — on **feminine designs**: three voices in deliberately
varied registers (grave / warm-mid / bright), each designed by Qwen from a
Spanish traits-only brief, cloned by IndexTTS, rendered, measured.

**Original identities only.** The briefs describe age, register, timbre and
pace — never a specific person, never "sounds like", no reference audio as a
clone source. Full prompts and recipes in `brief.md` and
`evidence/designs/*.recipe.json`.

## Use-case — OPEN QUESTION for the operator

**Pasado Oscuro's narration is a grave MALE register. These feminine voices
are not a drop-in narrator replacement for it, and nothing here assumes a
use.** What the measured results plausibly suit — the operator says which, if
any:

- **Dialogue characters** — `tools/guion.py <segmented.yaml> <channel> --cast
  <speaker>=<voice>`; the segmenter already declares `speaker:` per dialogue
  line, and F2/F3 are the natural fits for character voices in any script that
  has them.
- **A different channel or segment** whose narrator register is female or
  mixed (a women-of-history segment, a dialogue-driven format, a lighter
  channel).
- **Exploration only** — mapping the route's feminine capability so the next
  decision is informed, with no adoption implied.

The register ladder below (98.9 → 189.9 → 312.0 Hz designs) is the raw
material; **no use is chosen here.**

## Measured results

Method identical to the male pass (`measure.py`: librosa pyin F0 50–400 Hz @
22050 Hz mono, robust span = p90–p10 of voiced frames ≥ 80 Hz, spectral
centroid, faster-whisper `small` es CPU int8). Raw numbers incl. per-line F0:
`evidence/candidates-measured.json`. **No pitch-derive, no asetrate, no
time-stretch — every number is a raw natural render.**

### Rendered lines (the operator's ear hears these)

| Trait | Reference (T1) | Current (`storyteller_grave`) | Qwen male (qw-a / qw-c) | **qf-1 grave F** | **qf-2 warm F** | **qf-3 bright F** |
|---|---|---|---|---|---|---|
| F0 median (Hz) | ≈ 79 | 94.4 | 89.6 / 92.8 | **107.2** | **183.4** | **324.9** |
| F0 span p10–p90 (st, robust) | ≈ 11 | 6.5 | 5.0 / 5.2 | **6.0** | **5.5** | **6.0** |
| Spectral centroid (Hz) | ≈ 2200 | 2359 | 2862 / 2638 | **2745** | **2587** | **2651** |
| Articulation (wpm) | 165–178 | 173 | 172.0 / 210.8 | **168.3** | **158.8** | **128.1** |
| Voiced ratio | 0.76 | 0.64 | 0.616 / 0.315 | **0.684** | **0.584** | **0.728** |
| ASR coverage (strict) | — | — | 0.857 / 0.878 | **0.878** | **0.857** | **0.878** |
| Depth gap vs reference | — | +15 Hz | +10.6 / +13.8 Hz | +28.2 Hz | +104.4 Hz | +245.9 Hz |

Context for the feminine columns: typical adult female conversational F0 sits
≈ 165–255 Hz, so **qf-1 at 107.2 Hz is a genuinely deep female register**
(below the typical female band — the weighty close-mic character the brief
asked for), qf-2 sits mid-band, qf-3 above it. The depth gaps in the table are
vs the male reference character and are **not** a defect measure for feminine
voices — they place each voice on the register ladder.

Per-line F0 medians (emotion-dial check — L1 hook → L13 angry 0.3 → L20 angry
0.12):

| Voice | L1 | L13 | L20 | Read |
|---|---|---|---|---|
| qf-1 | 102.6 | 111.6 | 112.9 | dial moves the voice: angry lines +9–10 Hz above hook |
| qf-2 | 187.7 | 179.7 | 186.6 | flat — no rise on the angry line (L13 even lower) |
| qf-3 | 319.3 | 329.6 | 326.8 | slight rise (+7–10 Hz) on the angry lines |

### Designed reference clips (raw Qwen preview — register read)

| Trait | qf-1 | qf-2 | qf-3 |
|---|---|---|---|
| F0 median (Hz) | **98.9** | **189.9** | **312.0** |
| Robust span p10–p90 (st) | 5.2 | 7.3 | 10.1 |
| Spectral centroid (Hz) | 2324 | 2467 | 2717 |
| Voiced ratio | 0.727 | 0.624 | 0.837 |
| Duration (s) | 22.7 | 24.2 | 23.1 |

### Reading, honestly

1. **Register separation works — this is the pass's headline.** The three
   briefs land in three clearly distinct registers, design (98.9 / 189.9 /
   312.0 Hz) and render (107.2 / 183.4 / 324.9 Hz) alike, and IndexTTS clones
   each faithfully in its own zone. Qwen honours age + register wording for
   feminine voices the way it did for masculine ones.
2. **qf-1 is the grave female counterpart**: 107.2 Hz rendered, below the
   typical female conversational band, voiced 0.684 (the healthiest sustained
   of the three renders), pace 168.3 wpm — inside the reference's 165–178
   band, next to the current voice's 173 and qw-a's 172. It is the most
   narration-ready of the three.
3. **Contour narrowness partially persists on the feminine side too.** Rendered
   spans 5.5–6.0 st: wider than the male Qwen renders (5.0–5.2 st) and qf-1
   reaches the current voice's 6.5-st neighbourhood, but still far under the
   reference's ≈ 11 st. The "matices amplios, nunca monótona" demand is again
   not met in the final render. qf-2's per-line spans are erratic (4.4 / 12.9 /
   3.94 st — the L13 12.9 sits on a p10 of 99.4 Hz, an octave-dip artifact, not
   real dynamics).
4. **The emotion dial moves qf-1 and qf-3, not qf-2.** qf-1's angry lines sit
   +9–10 Hz above the hook (same pattern as the male pass); qf-3 rises
   +7–10 Hz; qf-2 shows no rise (L13 is *lower* than the hook).
5. **Design→render drift on qf-1.** Designed 98.9 Hz → rendered 107.2 Hz
   (+8.3 Hz) and brighter (centroid 2324 → 2745): IndexTTS cloning is not
   pitch-neutral on deep feminine references; the designed depth lands a little
   shallower than designed. qf-2/qf-3 drift less (−6.5 / +12.9 Hz).
6. **qf-3 is slow.** 128.1 wpm articulation — the brightest voice renders
   markedly slower than the other two (168.3 / 158.8); for a fast dialogue
   character that pace would need the segmenter's spacing or a tempo decision,
   not assumed here.
7. **Coverage below the pickable bar** (0.878 / 0.857 / 0.878 strict) with the
   same ASR artifacts every pass reports: «Csejte» misheard (Xeste/execte/sete,
   and L1 coverage 0.778 everywhere because the spelled date «mil seiscientos
   diez» is heard as digits «1610»), «vampiresa» → «vampireza», one dropped
   final «-s» (qf-2 L1 "lo cuente"). No line end lost. Same as v2/v3/qwen —
   the ear decides.

## Files

```
brief.md                     design prompts + pipeline + handling
guion-qf-{1,2,3}.yaml        the 3 test lines per candidate
measure.py                   F0/span/centroid/wpm/coverage + per-line F0 (index venv)
evidence/                    gitignored run products (rule 11)
  designs/qf-{1,2,3}.wav + .recipe.json    designed reference clips (Qwen preview)
  renders/qf-{1,2,3}.wav                    joined renders (−18 LUFS)
  renders/qf-{1,2,3}/line-*.wav + manifest.json  per-line fragments
  candidates-measured.json                  raw measurement output (incl. per-line F0)
```

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (same three lines as the male
Qwen pass), emotions as in v2/v3/qwen: L1 hook (no emotion), L13 escalation
(angry 0.3), L20 reveal (angry 0.12). Texts in `brief.md` / the guion files.

## Design calls

- Three Spanish `instruct` briefs in **varied registers** (F1 mature/grave
  documentary narrator, F2 warm adult mid-depth, F3 younger/brighter
  contrast/dialogue) — traits only, original identities, never "sounds like a
  specific person", no reference audio. Full text in `brief.md`.
- Generated via `voice-forge/engines/qwen_host.py` run **standalone** on port
  8792 (the `qwen` adapter + `indextts` speech-engine combination is refused by
  `container.py`), qwen-tts venv python, `HF_HOME` → local cache (no download;
  `HF_HUB_OFFLINE` NOT set — this hub build needs the API check even from
  cache), `POST /warm {"modes":["design"]}` → `POST /design` per brief,
  `audio_b64` decoded to `evidence/designs/`. The host passes **no seed** —
  single-take draws, variance unquantified here (see Risks).
- Narrated through IndexTTS-2.5 cloning (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`), `render --fragments --trim` then `join`
  (authored `pause_after_ms`, −18.0 LUFS default — matches v2/v3/qwen).
- Temporary registrations `voz-qf-1/2/3` **removed** after rendering; catalog
  verified 0 `voz-qf*` voices remain. voice-forge tracked tree clean.

## Verification

- **Gate:** qwen_host.py standalone → `GET /health` up (RTX 4060 Laptop);
  `POST /warm {"modes":["design"]}` → `{"loaded":["design"]}` in 21.6 s from
  cache (GPU 4543 MiB — matches the male pass). Designs 28.9–31.7 s each;
  wavs ffprobe-verified (22.7 / 24.2 / 23.1 s, 24000 Hz mono pcm_s16le).
- IndexTTS: host up/warm (GPU 5581 MiB, matches the male pass's recorded peak)
  → 9 fragment renders + 3 joins (21.9 / 24.9 / 26.0 s) → host down. GPU
  snapshots 320 MiB idle ↔ 4543 MiB (Qwen warm) ↔ 5937 MiB (designs) ↔ 320 MiB
  ↔ 5581 MiB (IndexTTS warm) ↔ 6977–7117 MiB (renders) ↔ 320 MiB idle. Hosts
  down via `/shutdown` / `voice-forge down` after every cycle, never killed;
  only kwin/plasmashell (unrelated) on the card at idle.
- Anchors cited from v2/v3/qwen (not re-measured this pass); measured table
  above from `evidence/candidates-measured.json`.
- `python3 -m unittest discover -s tests`: see the close-out report (baseline
  count unchanged — this pass adds no tracked test surface; the scripts live
  under `tests/e2e/voz-qwen-femeninas/` and are not imported by the suite).

## Risks, honestly

- **Contour narrowness (structural on this route, partially persists).**
  5.5–6.0 st rendered vs the reference's ≈ 11 st. Wider than the male Qwen
  renders but still the same trade: depth/register without the wide contour.
- **Single-take variance, unquantified here.** The host passes no seed and
  this pass generated one take per design (scope). The male pass showed a
  33 Hz design-to-design drift on qw-c between takes (81.7 → 114.9 Hz); a
  feminine re-draw could land in a different register zone the same way. Any
  future pass must generate a small field and pick by measurement.
- **Design→render drift on deep feminine references.** qf-1 rendered +8.3 Hz
  and +421 Hz centroid above its design clip; cloning is not pitch-neutral.
- **qf-2 emotion-dial flatness** (no pitch rise on the angry line) and
  **qf-3 slow pace** (128.1 wpm) are per-voice limits, not route limits.
- **Coverage below the pickable bar** (0.857–0.878 strict) with the standing
  ASR artifacts (Csejte misheard, date as digits, vampiresa → vampireza). The
  ear decides.
- **Use-case is open.** Nothing here is a narrator replacement for Pasado
  Oscuro; the operator names the intended use before any adoption.

## SHA-256 (evidence products, truncated for legibility — verify with `sha256sum`)

```
0d0f5fcb15d42050…  designs/qf-1.wav          2462b0a7d7d88d7c…  designs/qf-2.wav
5c5ce02bd9cb5019…  designs/qf-3.wav          8ce07fab59b26baf…  renders/qf-1.wav
047fdde1b946b787…  renders/qf-2.wav          fc95c3edbed96267…  renders/qf-3.wav
363c2039c0790f79…  candidates-measured.json
```
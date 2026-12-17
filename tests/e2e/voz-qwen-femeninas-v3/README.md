# Voz-qwen-femeninas-v3 — Qwen3-TTS VoiceDesign, feminine DARK/GRAVE pass (take-field)

**Feature:** `voice-music-catalog` continuation of
`tests/e2e/voz-qwen-femeninas-v2/` (v2 sweet-spot pass). **Operator verdict:
PENDING OPERATOR.** **Nothing adopted:** `pasado-oscuro` still declares
`storyteller_grave`; no channel declares any `voz-qf-*` voice.

## What this is

Operator feedback on v2: they liked **qf-4** (sounds young) and **qf-7** (feels
grave, the warmest so far, centroid 2353 — v2's darkest). **The new goal:** a
voice **deeper / graver than qf-7 (193 Hz) AND with a darker timbre — target
spectral centroid ≈ 1800 Hz** (darker than the male reference ≈ 2200) — **while
staying clearly FEMALE** (the masculine-reading zone is avoided: v1's qf-1 at
107 Hz read as male).

Centroid is timbre **darkness** (lower = darker) and is **not directly
settable** — it is driven with timbre descriptors. So this pass spends the same
proven route — same host, same env, same three test lines, same measurement — on
**a take-field**: four darkness levers × five independent no-seed draws each
(**20 takes**), every take measured for centroid + F0, and the take closest to
centroid ≈ 1800 with F0 in 150–185 and a clearly-female read promoted.

**The headline answer, plainly: 1800 Hz is NOT reachable as female on this
route.** The darkest female centroid across all 20 takes is **2236 Hz (design) /
2194 Hz (render)** — qf-9 — which is ~394–436 Hz **above** the 1800 target and
sits essentially **at the male reference's ≈ 2200**. Qwen's feminine voices on
this route bottom out around 2200–2400 Hz centroid; they do not go darker while
staying female. This is reported as measured, not faked (see *Reading*).

**Original identities only.** Traits-only Spanish briefs — never a specific
person, never "sounds like", no reference audio as a clone source. Full prompts
and recipes in `brief.md`, `designs.json` and `evidence/takes/*/*.recipe.json`.

## Use-case — still OPEN for the operator

**Pasado Oscuro's narration is a grave MALE register. These feminine voices
are not a drop-in narrator replacement for it, and nothing here assumes a
use** — dialogue characters (`guion.py --cast`), a different channel or segment,
or exploration only. The operator names which, if any.

## The levers (darkness ladder, all feminine-anchored)

| Voice | Lever | Axis tested | Design text (full string in `brief.md` / `designs.json`) |
|---|---|---|---|
| qf-8 | **A — moderate darkness, anchored «grave»** | timbre-darkness words + one anchored pitch word | «voz femenina oscura y cálida … grave pero claramente femenino, no infantil…» |
| qf-9 | **B — pure timbre darkness, no pitch words** | darkness via timbre/body words only (oscuro, cálido, aterciopelado, redonda, con cuerpo) | «voz femenina de timbre oscuro, cálido y aterciopelado, redonda y con cuerpo, claramente femenino…» |
| qf-10 | **C — explicit pitch band + timbre darkness** | v2's proven explicit-Hz lever (holds F0) + darkness words | «voz femenina grave en la zona de 155 a 180 Hz, timbre oscuro, cálido y redondo, claramente femenino…» |
| qf-11 | **D — darkest probe (floor)** | stacks every sanctioned dark word (oscura, grave, profundo, cuerpo, presencia) under the heaviest feminine anchor, to find how dark Qwen goes female | «voz femenina oscura y grave, timbre redondo y profundo pero claramente femenino, cuerpo y presencia…» |

Words v1 associated with the male read (`oscura/oscuro/grave/profundo`) are
**re-admitted here only with an explicit feminine anchor** (`claramente
femenino`, `voz femenina`, `mujer`, `no infantil`) and adult ages (38–42); the
shrill pushers (`brillante/liviana/joven`) and v1's exact failure phrases
(`muy grave`, `profunda`, `peso de pecho`) stay avoided. Measurement is the
safety net — a take that drifts masculine is rejected by its F0, never promoted.

## Take-field results — every take (raw Qwen preview, no derive)

Method identical to v2 (`measure-takes.py`: librosa pyin F0 50–400 Hz @ 22050 Hz
mono, spectral centroid). **Centroid gap** = centroid − 1800 (the darkness
target). **IN** = F0 in the 150–185 grave-but-female band. Full numbers:
`evidence/takes-measured.json`.

| Brief / take | Centroid (Hz) | Gap vs 1800 | F0 (Hz) | In band? | Register flag |
|---|---|---|---|---|---|
| qf-8/take-0 | 2965 | +1165 | 220.6 | — | SWEET-SPOT |
| qf-8/take-1 | 2349 | +549 | 192.1 | — | SWEET-SPOT |
| qf-8/take-2 | 2791 | +991 | 188.8 | — | SWEET-SPOT |
| qf-8/take-3 | 2408 | +608 | 229.7 | — | SWEET-SPOT |
| **qf-8/take-4** | **2329** | **+529** | **179.2** | **IN** | **SWEET-SPOT** ← promoted |
| qf-9/take-0 | 2867 | +1067 | 223.2 | — | SWEET-SPOT |
| qf-9/take-1 | 2315 | +515 | 207.1 | — | SWEET-SPOT |
| qf-9/take-2 | 2370 | +570 | 169.2 | IN | LOW-MID (borderline) |
| qf-9/take-3 | 2583 | +783 | 201.2 | — | SWEET-SPOT |
| **qf-9/take-4** | **2236** | **+436** | **172.1** | **IN** | **SWEET-SPOT** ← promoted (darkest female) |
| qf-10/take-0 | 2474 | +674 | **121.0** | — | **MASCULINE-READING** |
| qf-10/take-1 | 2389 | +589 | 216.8 | — | SWEET-SPOT |
| qf-10/take-2 | 3237 | +1437 | 237.8 | — | SWEET-SPOT |
| qf-10/take-3 | 2692 | +892 | 231.1 | — | SWEET-SPOT |
| qf-10/take-4 | 2525 | +725 | 189.9 | — | SWEET-SPOT |
| qf-11/take-0 | 2750 | +950 | 215.6 | — | SWEET-SPOT |
| qf-11/take-1 | 2832 | +1032 | 219.4 | — | SWEET-SPOT |
| qf-11/take-2 | 3430 | +1630 | 157.8 | IN | LOW-MID (borderline) |
| qf-11/take-3 | 2644 | +844 | 210.7 | — | SWEET-SPOT |
| qf-11/take-4 | 2517 | +717 | 177.2 | IN | SWEET-SPOT |

**Take-field spread:** centroid **2236–3430 Hz**, F0 **121.0–237.8 Hz**. Only
**5 of 20** takes land in the F0 150–185 band; **1 of 20** (qf-10/take-0) reads
**MASCULINE** (121 Hz). The variance across same-brief draws is large — v2's
n=1 risk was real, and the take-field is what caught it.

**Darkest female (in-band) centroid: 2236 Hz — qf-9/take-4.** No take, in any
brief, reaches 1800. The closest is qf-9/take-4 at +436.

## Final rendered lines (the operator's ear hears these)

The two promoted takes, narrated through IndexTTS-2.5 and measured (`measure.py`:
F0/span/centroid/wpm/coverage; anchors cited not re-measured). **No pitch-derive,
no asetrate, no time-stretch — every number is a raw natural render.**

| Trait | ref (male) | qf-7 (v2, liked) | qf-2 (v1, flat) | **qf-8 (v3)** | **qf-9 (v3)** |
|---|---|---|---|---|---|
| F0 median (Hz) | 79.0 | 193.2 | 183.4 | **181.3** | **167.2** |
| Register flag | MASCULINE | SWEET-SPOT | SWEET-SPOT | **SWEET-SPOT** | **LOW-MID (borderline)** |
| Clearly female? | — | yes | yes | **yes (safe)** | **borderline-low** |
| Robust span p10–p90 (st) | 11.0 | 5.6 | 5.5 | 4.76 | 5.15 |
| Spectral centroid (Hz) | 2200 | 2353 | 2587 | **2353** | **2194** |
| Centroid gap vs 1800 | — | +553 | +787 | +553 | **+394** |
| Deeper than qf-7 (193)? | — | — | — | **yes (−11.9)** | **yes (−26.0)** |
| Darker than qf-7 (2353)? | — | — | — | **no (=2353)** | **yes (−159)** |
| Articulation (wpm) | 165–178 | 184.3 | 158.8 | 185.5 | 178.0 |
| Voiced ratio | 0.76 | 0.650 | 0.584 | 0.632 | 0.579 |
| ASR coverage (strict) | — | 0.837 | 0.857 | 0.857 | 0.857 |
| Depth gap vs ≈79 Hz ref | — | +114.2 | — | +102.3 | +88.2 |

**Neither voice reaches the 1800 centroid target.** qf-9 is the **only** voice
darker than qf-7 (2194 < 2353) and it is also deeper (167 < 193) — it is the
closest thing to the operator's goal — but it lands in the **LOW-MID borderline**
register and its render tail (p10 144.7 Hz) touches the 150 Hz masculine
boundary. qf-8 is the **safe expressive** option (SWEET-SPOT 181.3, working
emotion dial) and is deeper than qf-7, but its render centroid (2353) is
**identical to qf-7's** — it did not get darker.

### Per-line F0 medians (emotion-dial check — L1 hook → L13 angry 0.3 → L20 angry 0.12)

| Voice | L1 | L13 | L20 | Read | Per-line robust spans (st) |
|---|---|---|---|---|---|
| qf-8 | 176.1 | 191.0 | 176.1 | **dial works**: angry +14.9 Hz above hook | 4.72 / 5.25 / 3.67 |
| qf-9 | 169.2 | 166.2 | 169.2 | **flat/erratic**: L13 −3.0 Hz (no angry rise) — the v1 qf-2 flatness pattern | 4.53 / 5.45 / 13.81 † |

† qf-9's L20 span (13.81 st) is **inflated by an octave-dip artifact** (per-line
p90 = 323.2 Hz, an octave above its ~161 Hz centre — same artifact class as v2
qf-4's joined 12.9 st). Its clean per-line spans are 4.53 / 5.45 st. Do not read
13.81 st as real dynamics. The **joined** span (5.15 st) is clean.

### Design→render drift (cloning is not pitch/timbre-neutral)

| Voice | Design F0 / centroid | Render F0 / centroid | Drift |
|---|---|---|---|
| qf-8 | 179.2 / 2329 | 181.3 / 2353 | +2.1 Hz / +24 (render slightly brighter) |
| qf-9 | 172.1 / 2236 | 167.2 / 2194 | −4.9 Hz / −42 (render slightly deeper **and darker** — drifted toward the goal) |

### Promoted design clips (raw Qwen preview — what was registered + cloned)

| Trait | qf-8 design | qf-9 design |
|---|---|---|
| F0 median (Hz) | 179.2 | 172.1 |
| Register flag | SWEET-SPOT | SWEET-SPOT |
| Robust span (st) | 4.7 | 7.5 |
| Spectral centroid (Hz) | 2329 | 2236 |
| Voiced ratio | 0.656 | 0.605 |
| Duration (s) | 21.3 | 24.1 |

## Reading, honestly

1. **1800 Hz is not reachable as female — this is the pass's headline.** Across
   20 takes and 4 levers, the darkest female centroid is **2236 (design) / 2194
   (render)**, qf-9 — ~400 Hz above target and at the male reference's ≈2200.
   Qwen's feminine voices floor out around 2200–2400 Hz centroid on this route.
   **Say plainly: the operator's 1800 target is below what this model produces
   for female voices; it is not a wording problem that more briefs will solve.**
2. **More "dark" words ≠ darker centroid (counterintuitive, measured).** The
   darkest probe (qf-11, stacking oscura/grave/profundo/cuerpo/presencia) did
   **not** darken: its in-band takes are centroid 2517 and **3430 (the brightest
   of all 20)**. The **pure timbre** brief (qf-9: oscuro/cálido/aterciopelado/
   redonda/cuerpo, no pitch words) produced the **darkest** female take. Timbre
   texture words darken; piling on register words does not.
3. **Pitch words risk the masculine zone.** qf-10's explicit «grave … 155–180
   Hz» band did **not** hold: its take-0 fell to **121 Hz (MASCULINE-READING)**
   while its other takes ran high (190–238). The one male read in the field came
   from the brief leaning hardest on «grave». Darkness wording must stay
   timbre-led and feminine-anchored, or it drags F0 into the male zone.
4. **The goal is met only partially, by qf-9.** qf-9 is the **only** voice
   **deeper AND darker than qf-7** (render 167.2/2194 vs 193.2/2353) — it is the
   closest thing to the operator's ask. But it pays for it: **LOW-MID borderline
   register** (167.2, tail p10 144.7 near the 150 boundary) and a **flat emotion
   dial** (169→166→169, no angry rise — the v1 qf-2 complaint returns).
5. **qf-8 is the safe alternative, but it is not darker.** SWEET-SPOT (181.3),
   clearly female, working dial (+14.9 on angry), deeper than qf-7 — but its
   render centroid (2353) equals qf-7's. It trades the darkness goal for
   register safety and expressiveness.
6. **Contour narrowness persists (structural on this route).** Genuine rendered
   spans 4.76–5.15 st vs the reference's ≈11 st. qf-8's dial works but mildly;
   qf-9's is flat. The «matices amplios» demand is again not met in the final
   render — and contour is **IndexTTS's domain, not the design's** (both designs
   had wider preview spans: qf-9 design 7.5 st).
7. **Coverage below the pickable bar** (0.857 strict, both) with the standing
   ASR artifacts every pass reports: «Csejte» misheard (Xete/Xeste/exete), the
   spelled date «mil seiscientos diez» heard as digits «1610» (L1 coverage 0.778
   everywhere), «vampiresa» → «vampireza». No line end lost. The ear decides.

## Listening notes (measurement proxies — the operator's ear is the verdict)

- **qf-9 (headline, darkest):** listen first for whether **167 Hz reads as
  "grave feminine" or drifts toward "borderline masculine"** — its p10 tail
  (144.7) is the risk. Then check the **flat angry dial** (L13 should rise; here
  it does not). If it reads female and the flatness is acceptable for the
  intended use, it is the only voice darker than qf-7.
- **qf-8 (safe):** listen for the **angry rise on L13** (+14.9 Hz, milder than
  qf-7's +26.4) and judge whether the **lack of extra darkness** (centroid =
  qf-7's) matters for the intended use. Safely feminine, expressive, but not
  darker than qf-7.
- The darkness the operator wants (≈1800) is **below this route's female floor
  (~2200)** — no take here sounds like 1800. If 1800 is a hard requirement, this
  model/route cannot deliver it female; that is a model-selection question, not
  a wording one.

## Which lever hit closest to the goal (measurement proxy — the ear decides)

**Lever B (qf-9, pure timbre darkness)** produced the darkest female voice and
the only one darker than qf-7 — **but** with a borderline register and a flat
dial. **Lever A (qf-8)** is the safe expressive fallback but not darker.
**Lever C (qf-10)** was the least reliable (one male read, none in band).
**Lever D (qf-11, darkest probe)** confirmed the floor — it did not darken.
**PENDING OPERATOR.**

## Files

```
brief.md                     design prompts + pipeline + handling
designs.json                 the four briefs (single source of truth) + preview text
run-designs.py               take-field HTTP client (separate /design calls per take)
measure-takes.py             take-field instrument: centroid + F0 + flag per take
measure.py                   final F0/span/centroid/wpm/coverage + per-line F0 (index venv)
guion-qf-{8,9}.yaml          the 3 test lines per narrated candidate (qf-8, qf-9;
                             qf-10/qf-11 were take-field only, not narrated)
evidence/                    gitignored run products (rule 11)
  takes/qf-{8,9,10,11}/take-*.wav + .recipe.json   the 20-take field (raw Qwen previews)
  designs/qf-{8,9}.wav + .recipe.json              promoted take per narrated brief
  renders/qf-{8,9}.wav                            joined renders (−18 LUFS)
  renders/qf-{8,9}/line-*.wav + manifest.json      per-line fragments
  takes-manifest.json / takes-measured.json / candidates-measured.json
```

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (same three lines as the male
Qwen pass, v1 and v2), emotions as in v2/v3/qwen/v1: **L1** hook (no emotion),
**L13** escalation (angry 0.3), **L20** reveal (angry 0.12). Texts in
`brief.md` / the guion files.

## Design calls

- Four Spanish `instruct` briefs (three darkness levers + one darkest floor
  probe), traits only, original identities, never "sounds like a specific
  person", no reference audio. Full text in `brief.md` / `designs.json`.
- Generated via `voice-forge/engines/qwen_host.py` run **standalone** on a free
  port (the `qwen` adapter + `indextts` speech-engine combination is refused by
  `container.py`), qwen-tts venv python, `HF_HOME` → local cache (no download;
  `HF_HUB_OFFLINE` NOT set — this hub build needs the API check even from
  cache), `POST /warm {"modes":["design"]}` → `POST /design` per take,
  `audio_b64` decoded to `evidence/takes/`. **The host passes no seed** — each
  of the 5 takes per brief is an independent draw; the 20-take field IS the
  variance measurement (v2's n=1 risk, addressed).
- Narrated through IndexTTS-2.5 cloning (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`), `render --fragments --trim` then `join`
  (authored `pause_after_ms`, −18.0 LUFS default — matches v1/v2/v3/qwen).
- Temporary registrations `voz-qf-8/9` **removed** after rendering; catalog
  verified 0 `voz-qf*` voices remain. voice-forge tracked tree clean (`catalog/`,
  `out/`, `*.wav` are gitignored there). qf-10/qf-11 were **not** narrated (no
  in-band female take worth cloning) — they are take-field data only.

## Verification

- **Gate:** qwen_host.py standalone → `GET /health` up (RTX 4060 Laptop);
  `POST /warm {"modes":["design"]}` → `{"loaded":["design"]}` in ~20 s from
  cache (GPU 4543 MiB — matches v1/v2). 20 design takes, wavs ffprobe-verified
  (24000 Hz mono pcm_s16le; e.g. qf-8 design 21.3 s, qf-9 design 24.1 s).
  Qwen host down via `POST /shutdown` (GPU 5941→320 MiB), never killed.
- IndexTTS: host up (pid 889305) / warm (`{"loaded":["speech"]}`, GPU 5581 MiB —
  matches the recorded peak) → 6 fragment renders + 2 joins (qf-8 21.1 s, qf-9
  20.7 s; renders peaked 6977–7069 MiB) → host down via `voice-forge down` (GPU
  7069→320 MiB). GPU snapshots: 320 idle ↔ 4543/5941 (Qwen) ↔ 320 ↔ 5581
  (IndexTTS warm) ↔ 6977–7069 (renders) ↔ 320 idle. Only kwin/plasmashell
  (unrelated) on the card at idle; nothing killed.
- Temporary voices `voz-qf-8/9` removed; `voice-forge voices` shows 0 `voz-qf*`;
  voice-forge `git status` clean.
- Anchors cited from v1/v2 (not re-measured this pass); measured tables above
  from `evidence/takes-measured.json` and `evidence/candidates-measured.json`.
- `python3 -m unittest discover -s tests`: see the close-out report (baseline
  count unchanged — this pass adds no tracked test surface; the scripts live
  under `tests/e2e/voz-qwen-femeninas-v3/` and are not imported by the suite).

## Risks, honestly

- **No seed parameter = take variance (the reason for the field).** The host
  passes no seed; this pass drew 5 takes per brief (20 total) precisely because
  v2's n=1 could not bound the variance. The spread was large (F0 121–238 Hz,
  centroid 2236–3430 Hz across same-brief draws). **Any adoption decision should
  re-generate and re-measure, not trust a specific take** — the promoted qf-9/
  qf-8 takes are the luckiest in-band draws of their briefs, not their median.
- **Selection bias.** Promoting the best-of-5 take by measurement flatters the
  brief: the chosen take is the field's outlier toward the target, and a fresh
  draw of the same brief could land elsewhere (the field proves it can).
- **1800 Hz is below the route's female centroid floor (~2200).** This is a
  model/route limit, not a wording gap — more briefs will not reach it female.
  If ≈1800 is a hard requirement, the operator must accept a less-female read, a
  different model, or post-processing (out of scope here; nothing was
  pitch/timbre-processed).
- **qf-9's masculine-borderline risk.** Median 167.2 Hz is in band, but its
  render p10 tail (144.7 Hz) touches the <150 masculine boundary, and its emotion
  dial is flat (v1 qf-2's complaint). The ear must confirm it reads female.
- **Contour narrowness (structural on this route, persists).** Genuine rendered
  spans 4.76–5.15 st vs the reference's ≈11 st. Contour is **IndexTTS's domain,
  not the design's** — the designs had wider preview spans (qf-9 design 7.5 st);
  cloning flattened them.
- **Design→render drift is modest but not zero** (F0 −4.9 to +2.1 Hz, centroid
  −42 to +24 Hz); cloning is not timbre-neutral (qf-8 rendered brighter than its
  design).
- **Coverage below the pickable bar** (0.857 strict) with the standing ASR
  artifacts (Csejte misheard, date as digits, vampiresa → vampireza). The ear
  decides.
- **Use-case is open.** Nothing here is a narrator replacement for Pasado
  Oscuro; the operator names the intended use before any adoption.

## SHA-256 (evidence products, truncated for legibility — verify with `sha256sum`)

```
9a4fbe656b0ff53a…  designs/qf-8.wav           f835d9c1da3e7fb4…  designs/qf-9.wav
bbf3f1aee7a404f3…  renders/qf-8.wav           13adf5088893c43f…  renders/qf-9.wav
0337845dfdc8641b…  takes-measured.json        ddb72cdd4ecd00be…  candidates-measured.json
```

(The 20 take wavs + recipes and the 6 fragment wavs + manifests are also under
`evidence/`, gitignored per rule 11; hashes on request.)
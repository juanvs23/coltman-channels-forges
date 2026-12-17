# Voice-design brief — Qwen3-TTS VoiceDesign feasibility pass (Pasado Oscuro narrator)

**Pass:** `voice-music-catalog` continuation. **Purpose:** evaluate
**Qwen3-TTS-1.7B-VoiceDesign** as the *design* model (text description → designed
voice) with **IndexTTS-2.5** kept as the *narration* model (clones the designed
sample, narrates with emotion). Ming is the current design model
(`tests/e2e/voz-canal-v3/`); this pass tests Qwen as the alternative under the
same reference character, the same three test lines, and the same measurement
method. **Nothing is adopted either way.**

## Reference character (the design basis, measured — not imitated)

Same anchors as the v3 pass (cited there): reference character T1
(`tests/e2e/voz-canal-v2/README.md`, re-verified in v3: opening window 77.6 Hz /
10.6 st / voiced 0.744 / centroid 2153 Hz); current channel voice
`storyteller_grave` 94.4 Hz / 6.5 st / centroid 2359 Hz; Ming v3 rendered
160.6–185.5 Hz (its natural Spanish "grave" ceiling in this runtime).

Design target carried from the task: deep zone (≈ 79–100 Hz), dark, close-mic
presence, wide expressive contour, crisp warm diction, grave documentary pace,
neutral Spanish — **original identity only**, never "sounds like the reference
narrator", no reference audio as a clone source.

## Design pipeline (as run)

- **Design:** `voice-forge/engines/qwen_host.py` run **standalone** (the
  `VOICEFORGE_ADAPTER=qwen` + `VOICEFORGE_SPEECH_ENGINE=indextts` combination is
  refused by `container.py`; the standalone host sidesteps the adapter config
  without touching it). Python: `/mnt/1TB/IA/qwen-tts/.venv/bin/python`
  (qwen_tts, flash-attn absent → manual PyTorch path). `HF_HOME` set to
  `/mnt/1TB/IA/modelos/llama/huggingface`; weights resolved from the local cache
  (no download). Port 8791, own lock path in scratch; `/health` → up;
  `/warm {"modes":["design"]}` → `{"loaded":["design"]}` in 16.8 s (GPU 4543 MiB).
- **Endpoint:** `POST /design` per brief, `{"description": <brief>, "language":
  "Spanish", "candidates": 1, "preview_text": <shared passage>}` →
  `{"candidates":[{"index","audio_b64","sample_rate","recipe"}]}`; wavs decoded
  to `evidence/designs/`. Generation 27–34 s per candidate; 24000 Hz mono.
  **The host does not pass a seed to the model** — draws are not reproducible
  (see variance below).
- **Narration:** designed clips registered as temporary catalog voices
  (`voice-forge add`, slugs `voz-qw-a` / `voz-qw-c`, origin `designed`), rendered
  through IndexTTS-2.5 (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`): `up` → `warm` (GPU 5581 MiB) →
  `render --fragments --trim` → `join` (−18 LUFS default) → `down`. Temporary
  registrations **removed** afterwards (catalog verified: 0 `voz-qw*` remain;
  voice-forge tracked tree clean).

**Preview text** (the neutral line each designed voice speaks while being
designed; same passage as v2/v3 for comparable reference clips):

> "En el silencio de la noche, el viento recorre las calles vacías del pueblo.
> Las casas duermen con las puertas cerradas y las ventanas apagadas, mientras
> la luna alumbra el camino de tierra que baja hacia el valle. Nadie camina por
> él a estas horas, y sin embargo el camino parece esperar a alguien."

## The three design descriptions (Spanish — the `instruct` sent to Qwen)

qw-a and qw-b are the **v3 briefs verbatim** (A weighty/older, B darker/rougher)
so the design text is an identical condition and the only change is the design
model. qw-c replaces v3's C axis (resonant/projected) with an **explicit-depth
probe**: v3's C raised pitch and brightness — the opposite of the needed direction
— so this pass spends the third slot on testing whether Qwen honours an explicit
numeric depth target (the task's ≈ 79–100 Hz).

- **qw-a — weightier / older** (v3-A verbatim):
  "Hombre de 65 años, voz muy grave y profunda, peso de pecho, oscura y
  resonante, cercana al micrófono, dicción nítida y cálida, ritmo pausado de
  narrador documental, matices amplios y expresivos, nunca monótona, español
  neutro."
- **qw-b — darker / rougher** (v3-B verbatim):
  "Hombre de 50 años, voz oscura y rasposa, muy grave, fondo de pecho, presencia
  cercana al micrófono, dicción clara y cálida, ritmo lento y grave, contorno
  dinámico amplio y expresivo, español neutro."
- **qw-c — explicit depth probe** (new):
  "Hombre de 45 años, voz extremadamente grave y profunda, en la zona de 80 a
  100 Hz, muy por debajo de una voz grave normal, oscura y resonante, cercana al
  micrófono, dicción nítida y cálida, ritmo pausado de documental, dinámica
  amplia y expresiva, español neutro."

**Variance takes.** Because the host passes no seed, take2 of qw-a and qw-c were
generated to quantify single-take variance (`evidence/designs/*-take2.wav`).
Result: qw-a stable (87.1 → 81.2 Hz), qw-c **not** stable (81.7 → 114.9 Hz).

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (v3 pure-myth), emotions as in
v2/v3: L1 hook (no emotion), L13 escalation (angry 0.3), L20 reveal
(angry 0.12). Narrated for the two deep designs: **qw-a** and **qw-c** (take1,
the deepest draw). qw-b was designed and measured but **not narrated** — its
design landed in the Ming-ceiling zone (179.2 Hz), so a render would only
re-produce the v3 result.

## Measured results

Method identical to v3 (`measure.py`: librosa pyin F0 50–400 Hz @ 22050 Hz mono,
robust span = p90–p10 of voiced frames ≥ 80 Hz, spectral centroid, faster-whisper
`small` es CPU int8). Raw numbers: `evidence/candidates-measured.json`,
per-line contour `evidence/diagnose-perline-f0.json`. **No pitch-derive, no
asetrate, no time-stretch — every number is a raw natural render.**

### Rendered lines (the operator's ear hears these)

| Trait | Reference (T1) | Current (`storyteller_grave`) | Ming v3 (A/B/C) | **qw-a** | **qw-c** |
|---|---|---|---|---|---|
| F0 median (Hz) | ≈ 79 | 94.4 | 160.6–185.5 | **89.6** | **92.8** |
| F0 span p10–p90 (st, robust) | ≈ 11 | 6.5 | 12.6–13.3 | 5.0 | 5.2 |
| Spectral centroid (Hz) | ≈ 2200 | 2359 | 2077–2936 | 2862 | 2638 |
| Articulation (wpm) | 165–178 | 173 | 156.3–171.3 | **172.0** | 210.8 |
| Voiced ratio | 0.76 | 0.64 | — | 0.616 | 0.315 |
| ASR coverage (strict) | — | — | 0.857–0.878 | 0.857 | 0.878 |
| **Depth gap vs reference** | — | +15 Hz | +82–107 Hz | **+10.6 Hz (≈ +2.2 st)** | **+13.8 Hz (≈ +2.9 st)** |

Per-line contour (`diagnose-perline-f0.json`): the emotion dial does move the
voice — the angry L13 sits +11 Hz (qw-a) / +13 Hz (qw-c) above the neutral hook —
but the whole envelope stays inside ≈ 86–101 Hz and per-line spans are 4–6 st.

### Designed reference clips (raw Qwen preview — timbre/zone read)

| Trait | qw-a | qw-b | qw-c | qw-a-take2 | qw-c-take2 |
|---|---|---|---|---|---|
| F0 median (Hz) | **87.1** | 179.2 | **81.7** | 81.2 | 114.9 |
| Robust span p10–p90 (st) | 4.98 | 3.60 | 4.58 | 2.46 | 4.06 |
| Spectral centroid (Hz) | 2616 | 3202 | 2672 | 2651 | 2460 |
| Voiced ratio | 0.608 | 0.470 | 0.442 | 0.439 | 0.602 |
| Duration (s) | 23.0 | 26.2 | 19.0 | — | — |

### Reading, honestly

1. **The depth gap — the dominant limitation of v2/v3 — is essentially closed.**
   Both narrated Qwen designs render at 89.6 / 92.8 Hz: ≈ +2–3 st above the ≈ 79 Hz
   reference, and **below the current `storyteller_grave` (94.4 Hz)**, where every
   Ming candidate sat +82–107 Hz above it. IndexTTS-2.5 clones the designed depth
   faithfully — the depth that is designed is the depth that is narrated.
2. **The contour is the new limitation.** Robust spans render at 5.0–5.2 st —
   *narrower* than the current voice (6.5 st, the rejected "too calm" flatness)
   and far narrower than the reference (≈ 11 st) and the Ming candidates
   (12.6–13.3 st) on the same lines. The "matices amplios y expresivos, nunca
   monótona" demand was **not** met in the final render. Qwen trades Ming's wide
   contour for depth; the operator's original complaint chain (deep **and**
   expressive) is not solved by this route alone.
3. **qw-a is the stable deep draw** (87.1 → 81.2 Hz across takes; render 89.6 Hz;
   pace 172.0 wpm — inside the reference's 165–178 band; voiced 0.616, the
   healthiest of the two). **qw-c is the deepest single take but the least
   reproducible** (design 81.7 → 114.9 Hz across takes — the explicit "80 a 100 Hz"
   clause did not lock pitch) and its render is fast (210.8 wpm) and breathy
   (voiced 0.315, well under the reference's 0.76).
4. **qw-b (dark/rough) failed in both directions for Qwen.** The brief that made
   Ming's darkest, lowest candidate (160.6 Hz, centroid 2077) lands at 179.2 Hz
   with the *brightest* centroid of the set (3202 Hz) and the lowest voiced ratio
   (0.470) — "rasposa" does not translate to darkness in this model. Not narrated
   (it would only re-produce the Ming result).
5. **Coverage below the pickable bar** (0.857 / 0.878 strict) with the same ASR
   artifacts v2/v3 reported: «Csejte» misheard (Eccecete/Xeste/exècte), the
   spelled date heard as digits «1610», «vampiresa» → «vampireza», one dropped
   final «-s» (qw-a L1 "lo cuente"). No line end lost. Same as v2/v3 — the ear
   decides.
6. **Timbre darkness is mid, not dark.** Render centroids 2638–2862 Hz sit above
   the reference's ≈ 2200 and above the current voice's 2359 — the designs read
   deep but not as dark as the reference character. qw-c's render (2638) is the
   darker of the two.

## Handling

Designed clips generated via the standalone host, registered **only** under
temporary slugs (`voz-qw-a` / `voz-qw-c`) so IndexTTS could clone them, rendered,
measured — and the temporary registrations **removed** (catalog verified: 0
`voz-qw*` voices remain; voice-forge tracked tree clean). **Nothing is adopted:**
`pasado-oscuro` keeps `narrator.voice: storyteller_grave` until the operator
picks by ear. The designed characters exist only as evidence wavs + recipes,
re-registerable by `add` when picked.
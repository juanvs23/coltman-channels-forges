# Voice-design brief — Qwen3-TTS VoiceDesign, FEMININE DARK/GRAVE pass (v3)

**Pass:** continuation of `tests/e2e/voz-qwen-femeninas-v2/` (v2 sweet-spot
pass). **Operator verdict on v2: PENDING OPERATOR. Nothing adopted.**

## Operator feedback on v2 (the goal of this pass)

The operator liked **qf-4** (sounds young) and **qf-7** (feels grave, the
warmest so far, centroid 2353 — the darkest of v2). **NEW GOAL:** produce a
voice that is **deeper / graver than qf-7 (193 Hz) AND with a darker timbre —
target spectral centroid ≈ 1800 Hz** (darker than the male reference ≈ 2200 and
than qf-7's 2353) — **while staying clearly FEMALE.** The masculine-reading
zone must be avoided: v1's qf-1 at 107 Hz read as male.

- **Centroid ≈ 1800 Hz** is the darkness target. Centroid is timbre DARKNESS
  (lower = darker); it is **not directly settable** — it is driven with timbre
  descriptors, and this pass measures how dark Qwen will actually go.
- **Deeper / graver than qf-7** but clearly female → aim **F0 ≈ 150–185 Hz**
  (grave-but-female; NOT < 150, where qf-1's 107 Hz read masculine).
- Clearly female, not shrill, not masculine.

## What changed vs v2 — the levers

v2 varied the wording lever and landed all four voices in the 170–250 Hz
sweet spot; its darkest centroid was qf-7's 2353. v3 keeps the same proven route
(same host, same env, same three test lines, same measurement) and pushes the
**darkness** axis: four briefs that vary **how dark** the timbre wording goes
(three levers plus a darkest-floor probe), every one anchored to stay female.

| Voice | Lever | Axis tested |
|---|---|---|
| qf-8 | **A — moderate darkness, anchored «grave»** | timbre-darkness words + one anchored pitch word («grave pero claramente femenino») |
| qf-9 | **B — pure timbre darkness, no pitch words** | darkness carried ONLY by timbre/body words (oscuro, cálido, aterciopelado, redonda, con cuerpo); does timbre wording alone lower the centroid without dragging F0 down? |
| qf-10 | **C — explicit pitch band + timbre darkness** | v2's proven explicit-Hz lever (holds F0 in the grave-but-female band) combined with timbre-darkness words |
| qf-11 | **D — darkest probe (floor)** | stacks every sanctioned dark word (oscura, grave, profundo, cuerpo, presencia) under the heaviest feminine anchor, to find how dark Qwen goes while staying female |

### Words avoided vs words re-admitted (and why)

v1's failures: `muy grave`, `profunda`, `peso de pecho` pushed qf-1 to a
male-reading 107 Hz; `brillante`, `liviana`, `ligera`, `joven` pushed qf-3 to
325 Hz shrill. v2 avoided all of them.

v3 **re-admits the timbre-darkness words** (`oscura/oscuro`, `grave`,
`profundo`) that v1 associated with the male read — **but each is paired with an
explicit feminine anchor** (`claramente femenino`, `inequívocamente femenino`,
`voz femenina`, `mujer`, `no infantil`) **and an adult age (38–42).** The
feminine anchor is the guard against the masculine drift; the shrill words
(`brillante/liviana/joven`) stay avoided. Measurement is the safety net: any
take whose F0 drifts below 150 Hz (or whose read is masculine) is **rejected by
its measurement** and never promoted.

## The four design descriptions (Spanish — the `description` sent to Qwen)

**Original identities, traits only** — no reference speaker, no "sounds like a
specific person", no reference audio as a clone source. Single source of truth:
`designs.json`.

- **qf-8 — Lever A, moderate darkness, anchored «grave»:**
  "Mujer de 38 años, voz femenina oscura y cálida, timbre redondo y con cuerpo,
  grave pero claramente femenino, no infantil, presencia serena, dicción clara,
  español neutro."
- **qf-9 — Lever B, pure timbre darkness, no pitch words:**
  "Mujer de 40 años, voz femenina de timbre oscuro, cálido y aterciopelado,
  redonda y con cuerpo, claramente femenino, no infantil, dicción clara, español
  neutro."
- **qf-10 — Lever C, explicit pitch band + timbre darkness:**
  "Mujer de 40 años, voz femenina grave en la zona de 155 a 180 Hz, timbre
  oscuro, cálido y redondo, claramente femenino, no infantil, cuerpo y
  presencia, dicción clara, español neutro."
- **qf-11 — Lever D, darkest probe (floor; added while the host was warm):**
  "Mujer de 42 años, voz femenina oscura y grave, timbre redondo y profundo pero
  claramente femenino, cuerpo y presencia, dicción clara, grave pero femenino, no
  infantil, español neutro."

## Reference anchors (cited, not re-measured)

- Reference character T1 (`tests/e2e/voz-canal-v2/README.md`): ≈ 79 Hz median,
  ≈ 11 st robust span, centroid ≈ 2200 Hz, voiced 0.76, 165–178 wpm — a MALE
  reference; the bands below are for feminine voices, so the depth gap vs this
  character is not a defect measure.
- Current channel voice `storyteller_grave`: 94.4 Hz / 6.5 st / 2359 Hz / 0.64.
- v2 feminine (`tests/e2e/voz-qwen-femeninas-v2/`): **qf-7 193.2 Hz / centroid
  2353** (warmest/darkest of v2, operator liked it), qf-2 (v1) 183.4 Hz / 2587
  (female but flat), qf-1 (v1) 107.2 Hz (reads MALE — the zone to avoid).

## Register bands used for the flags (operator-defined, carried from v2)

- **MASCULINE-READING:** < 150 Hz
- **LOW-MID (borderline):** 150–170 Hz — flagged honestly, not folded into the
  sweet spot. **The v3 target band's lower half lives here.**
- **SWEET-SPOT:** 170–250 Hz — clearly female, grounded
- **HIGH-MID (borderline):** 250–280 Hz — flagged honestly
- **SHRILL:** > 280 Hz

The v3 target (150–185 Hz) deliberately reaches into LOW-MID. A voice at
150–170 Hz is reported as borderline, with the caveat that the operator asked
for this lower range and the masculine guard is the explicit-female read, not
the number alone.

## Design pipeline (as run)

Identical route to v2 — same host, same env, same method — with one change:
**a take-field, not a single draw.**

- **Design:** `voice-forge/engines/qwen_host.py` run **standalone** on a free
  port (the `qwen` adapter + `indextts` speech-engine combination is refused by
  `container.py`; the standalone host sidesteps it without touching the
  adapter). Python `/mnt/1TB/IA/qwen-tts/.venv/bin/python`; `HF_HOME` →
  `/mnt/1TB/IA/modelos/llama/huggingface` (weights resolved from cache, no
  download; `HF_HUB_OFFLINE` is NOT set — this hub build needs the API check
  even from cache). `POST /warm {"modes":["design"]}` → `POST /design` per
  take → `audio_b64` decoded to `evidence/takes/<slug>/take-<i>.wav`.
- **Take-field:** the host passes **no seed** to `generate_voice_design`, so
  every `/design` call is an independent draw. For EACH brief,
  `run-designs.py` makes `candidates_per_brief` (= 5) **separate** `/design`
  calls — 20 takes total (four briefs x 5; qf-11 is a darkest-floor probe) — and `measure-takes.py` measures every take's centroid
  + F0. The take closest to centroid ≈ 1800 with F0 in 150–185 and a
  clearly-female read is promoted to `evidence/designs/<slug>.wav`. Selection by
  measurement is the method; the selection bias it carries is reported as a risk.
- **Narration:** the promoted design is registered as a temporary catalog voice
  (`voice-forge add`, slugs `voz-qf-8/9`, origin `designed`), rendered through
  IndexTTS-2.5 (`VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts`):
  `up` → `warm` → `render --fragments --trim` → `join` (−18 LUFS default —
  matches v1/v2/v3/qwen). Temporary registrations **removed** afterwards;
  voice-forge tracked tree clean (`catalog/*/`, `out/`, `*.wav` are gitignored
  there, so the temp registrations never dirty it; they are still removed).

**Preview text** (the neutral line each designed voice speaks while being
designed; same passage as v1/v2 for comparable reference clips):

> "En el silencio de la noche, el viento recorre las calles vacías del pueblo.
> Las casas duermen con las puertas cerradas y las ventanas apagadas, mientras
> la luna alumbra el camino de tierra que baja hacia el valle. Nadie camina por
> él a estas horas, y sin embargo el camino parece esperar a alguien."

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (same three lines as the male
Qwen pass, v1 and v2), emotions as in v2/v3/qwen/v1: **L1** hook (no emotion),
**L13** escalation (angry 0.3), **L20** reveal (angry 0.12). Texts in
`measure.py` / the guion files.

## Measured results

Filled in after the run — see `README.md` (take-field table + final table) and
`evidence/takes-measured.json` (every take) / `evidence/candidates-measured.json`
(final, incl. per-line F0). Method identical to v2. **No pitch-derive, no
asetrate, no time-stretch — every number is a raw natural render.**

## Use-case — OPEN QUESTION for the operator (unchanged from v1/v2)

**Pasado Oscuro's narration is a grave MALE register. These feminine voices
are not a drop-in narrator replacement for it, and nothing here assumes a
use.** They are for dialogue characters, a different channel or segment, or
exploration only — the operator names which, if any.

## Handling

Designed clips generated via the standalone host, the take-field measured, the
best take per brief promoted, registered **only** under temporary slugs
(`voz-qf-8/9`) so IndexTTS could clone them, rendered, measured — and the
temporary registrations **removed** (catalog verified: 0 `voz-qf-*` voices
remain; voice-forge tracked tree clean). **Nothing is adopted:** `pasado-oscuro`
keeps `narrator.voice: storyteller_grave` and no channel declares any
`voz-qf-*` voice. The designed characters exist only as evidence wavs + recipes,
re-registerable by `add` when the operator picks — and only for a use the
operator names.
# Voice-design brief — Qwen3-TTS VoiceDesign, FEMININE SWEET-SPOT exploration (v2)

**Pass:** continuation of `tests/e2e/voz-qwen-femeninas/` (v1 feminine pass,
2026-12). **Operator feedback on v1:** qf-1 (107.2 Hz) **reads as male** — too
deep; qf-3 (324.9 Hz) is **too high / shrill**; qf-2 (183.4 Hz) **sounds female
but is emotionally flat**. **Operator verdict on v2: PENDING OPERATOR. Nothing
adopted.**

## Purpose

Find the **sweet spot**: a clearly-female, grounded, expressive voice in the
≈ **170–250 Hz** rendered band, avoiding the masculine-deep zone (<150 Hz,
where qf-1 landed and read male) and the shrill-high zone (>280 Hz, where qf-3
landed). qf-2 shows the band is reachable but its brief produced an
emotionally-flat render, so this pass also varies the **expressiveness**
wording across levers.

## What changed vs v1 — the levers

v1 varied *register* (grave / warm-mid / bright) with age-anchored briefs; two
of the three landed outside the usable band and the third was flat. v2 keeps
the same proven route (same host, same env, same three test lines, same
measurement) and varies a **different lever per voice** — the wording axis, not
the age ladder:

| Voice | Lever | Axis tested |
|---|---|---|
| qf-4 | **A — explicit pitch band** | the target Hz range stated directly in the brief |
| qf-5 | **B — timbre/body descriptors, no extreme age** | roundness/warmth words instead of register words |
| qf-6 | **C — grounded-narrator female** | gravity/seriousness without deep-masculine pitch |
| qf-7 | **D — clearly feminine mid voice with explicit warmth** | the balance probe: mid register + warmth + expressiveness |

**Words avoided in every brief** (learned from v1's failures): `muy grave`,
`profunda`, `peso de pecho`, `oscura` (pushed qf-1 to a male-reading 107 Hz);
`brillante`, `liviana`, `ligera`, `joven` (pushed qf-3 to 325 Hz shrill). Ages
stay adult (30–40), never 60 (v1 qf-1) nor 25 (v1 qf-3).

One correction to the task's lever-B example: «aterido» is not standard
Spanish; the intended velvety-warm quality is written «aterciopelado».

## The four design descriptions (Spanish — the `description` sent to Qwen)

**Original identities, traits only** — no reference speaker, no "sounds like a
specific person", no reference audio as a clone source.

- **qf-4 — Lever A, explicit pitch band:**
  "Mujer de 38 años, voz femenina en la zona de 190 a 230 Hz, grave pero
  claramente femenina, no infantil ni chillona, dicción clara, timbre cálido y
  redondo, expresiva, español neutro."
- **qf-5 — Lever B, timbre/body descriptors without extreme age:**
  "Mujer de 35 años, voz femenina redonda y con cuerpo, timbre cálido y
  aterciopelado, dicción clara, expresiva, no aguda, español neutro."
- **qf-6 — Lever C, grounded-narrator female:**
  "Mujer de 40 años, voz femenina serena y firme, timbre medio-grave pero
  femenino, presencia cercana, ritmo narrativo pausado, matices amplios,
  español neutro."
- **qf-7 — Lever D, clearly feminine mid voice with explicit warmth:**
  "Mujer de 32 años, voz femenina de registro medio, cálida y cercana, timbre
  suave y redondo, dicción clara, expresiva y natural, ritmo pausado, español
  neutro."

## Reference anchors (cited, not re-measured)

- Reference character T1 (`tests/e2e/voz-canal-v2/README.md`): ≈ 79 Hz median,
  ≈ 11 st robust span, centroid ≈ 2200 Hz, voiced 0.76, 165–178 wpm — a MALE
  reference; the bands below are for feminine voices, so the depth gap vs this
  character is not a defect measure.
- Current channel voice `storyteller_grave`: 94.4 Hz / 6.5 st / 2359 Hz / 0.64.
- Male Qwen renders (`tests/e2e/voz-qwen/`): qw-a 89.6 Hz, qw-c 92.8 Hz.
- v1 feminine renders + operator ear (`tests/e2e/voz-qwen-femeninas/`):
  qf-1 107.2 Hz (reads male), qf-2 183.4 Hz (female but flat), qf-3 324.9 Hz
  (shrill).

## Register bands used for the flags (operator-defined)

- **MASCULINE-READING:** < 150 Hz
- **LOW-MID (borderline):** 150–170 Hz — flagged honestly, not folded into the sweet spot
- **SWEET-SPOT:** 170–250 Hz — clearly female, grounded
- **HIGH-MID (borderline):** 250–280 Hz — flagged honestly
- **SHRILL:** > 280 Hz

## Design pipeline (as run)

Identical to v1 — same host, same env, same method:

- **Design:** `voice-forge/engines/qwen_host.py` run **standalone** on port
  8793 (the `qwen` adapter + `indextts` speech-engine combination is refused by
  `container.py`; the standalone host sidesteps it without touching the
  adapter). Python `/mnt/1TB/IA/qwen-tts/.venv/bin/python`; `HF_HOME` →
  `/mnt/1TB/IA/modelos/llama/huggingface` (weights resolved from cache, no
  download; `HF_HUB_OFFLINE` is NOT set — this hub build needs the API check
  even from cache). `POST /warm {"modes":["design"]}` → `POST /design` per
  brief → `audio_b64` decoded to `evidence/designs/`. **The host passes no
  seed** — single-take draws, variance unquantified here (see Risks).
- **Narration:** designed clips registered as temporary catalog voices
  (`voice-forge add`, slugs `voz-qf-4/5/6/7`, origin `designed`), rendered
  through IndexTTS-2.5 (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`): `up` → `warm` →
  `render --fragments --trim` → `join` (−18 LUFS default — matches v1/v2/v3/qwen).
  Temporary registrations **removed** afterwards; voice-forge tracked tree clean.

**Preview text** (the neutral line each designed voice speaks while being
designed; same passage as v1/v2/v3/qwen for comparable reference clips):

> "En el silencio de la noche, el viento recorre las calles vacías del pueblo.
> Las casas duermen con las puertas cerradas y las ventanas apagadas, mientras
> la luna alumbra el camino de tierra que baja hacia el valle. Nadie camina por
> él a estas horas, y sin embargo el camino parece esperar a alguien."

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (same three lines as the male
Qwen pass and v1), emotions as in v2/v3/qwen/v1: L1 hook (no emotion), L13
escalation (angry 0.3), L20 reveal (angry 0.12). Texts in `measure.py` / the
guion files.

## Measured results

Filled in after the run — see `README.md` (table) and
`evidence/candidates-measured.json` (raw output, incl. per-line F0 for the
emotion-dial check). Method identical to v1 (`measure.py`: librosa pyin F0
50–400 Hz @ 22050 Hz mono, robust span = p90–p10 of voiced frames ≥ 80 Hz,
spectral centroid, faster-whisper `small` es CPU int8). **No pitch-derive, no
asetrate, no time-stretch — every number is a raw natural render.**

## Use-case — OPEN QUESTION for the operator (unchanged from v1)

**Pasado Oscuro's narration is a grave MALE register. These feminine voices
are not a drop-in narrator replacement for it, and nothing here assumes a
use.** They are for dialogue characters, a different channel or segment, or
exploration only — the operator names which, if any.

## Handling

Designed clips generated via the standalone host, registered **only** under
temporary slugs (`voz-qf-4/5/6/7`) so IndexTTS could clone them, rendered,
measured — and the temporary registrations **removed** (catalog verified: 0
`voz-qf-*` voices remain; voice-forge tracked tree clean). **Nothing is
adopted:** `pasado-oscuro` keeps `narrator.voice: storyteller_grave` and no
channel declares any `voz-qf-*` voice. The designed characters exist only as
evidence wavs + recipes, re-registerable by `add` when the operator picks —
and only for a use the operator names.
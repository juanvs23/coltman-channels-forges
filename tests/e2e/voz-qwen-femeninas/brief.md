# Voice-design brief — Qwen3-TTS VoiceDesign, FEMININE-VOICE exploration

**Pass:** continuation of `tests/e2e/voz-qwen/` (male Qwen feasibility, 2026-12).
**Purpose:** the male pass proved Qwen3-TTS-12Hz-1.7B-VoiceDesign reaches the
deep zone (89.6 / 92.8 Hz rendered vs ≈ 79 Hz reference) where Ming capped at
160–188 Hz. This pass spends the same proven route on **feminine designs**:
three voices in varied registers, designed by Qwen, narrated by IndexTTS-2.5,
measured with the identical method. **Nothing is adopted either way** — and the
use-case is an open question the operator must answer (see README §Use-case).

## Why feminine voices, and what they are NOT for

Pasado Oscuro's narration is a **grave male** register (`storyteller_grave`,
94.4 Hz). A feminine voice is **not a drop-in narrator replacement** for it.
These designs explore the feminine side of the same design route for whatever
the operator decides it suits: dialogue characters (`guion.py --cast`), a
different channel or segment, or simply mapping the route's feminine capability.
The operator states the intended use; nothing here assumes it.

## Reference anchors (cited, not re-measured)

- Reference character T1 (`tests/e2e/voz-canal-v2/README.md`): ≈ 79 Hz median,
  ≈ 11 st robust span, centroid ≈ 2200 Hz, voiced 0.76, 165–178 wpm.
- Current channel voice `storyteller_grave`: 94.4 Hz / 6.5 st / 2359 Hz / 0.64.
- Male Qwen renders (`tests/e2e/voz-qwen/`): qw-a 89.6 Hz / 5.0 st, qw-c
  92.8 Hz / 5.2 st. Ming v3 ceiling: 160.6–185.5 Hz.

## Design pipeline (as run)

Identical to the male pass — same host, same env, same method:

- **Design:** `voice-forge/engines/qwen_host.py` run **standalone** on port
  8792 (the `qwen` adapter + `indextts` speech-engine combination is refused by
  `container.py`; the standalone host sidesteps it without touching the
  adapter). Python `/mnt/1TB/IA/qwen-tts/.venv/bin/python`; `HF_HOME` →
  `/mnt/1TB/IA/modelos/llama/huggingface` (weights resolved from cache, no
  download; `HF_HUB_OFFLINE` is NOT set — this hub build needs the API check
  even from cache). `POST /warm {"modes":["design"]}` → `POST /design` per
  brief → `audio_b64` decoded to `evidence/designs/`. **The host passes no
  seed** — single-take variance is a known risk (male pass: qw-c drifted
  81.7 → 114.9 Hz between takes).
- **Narration:** designed clips registered as temporary catalog voices
  (`voice-forge add`, slugs `voz-qf-1/2/3`, origin `designed`), rendered
  through IndexTTS-2.5 (`VOICEFORGE_ADAPTER=indextts
  VOICEFORGE_SPEECH_ENGINE=indextts`): `up` → `warm` →
  `render --fragments --trim` → `join` (−18 LUFS default) → `down`. Temporary
  registrations **removed** afterwards; voice-forge tracked tree clean.

**Preview text** (the neutral line each designed voice speaks while being
designed; same passage as v2/v3/qwen for comparable reference clips):

> "En el silencio de la noche, el viento recorre las calles vacías del pueblo.
> Las casas duermen con las puertas cerradas y las ventanas apagadas, mientras
> la luna alumbra el camino de tierra que baja hacia el valle. Nadie camina por
> él a estas horas, y sin embargo el camino parece esperar a alguien."

## The three design descriptions (Spanish — the `instruct` sent to Qwen)

Varied registers on purpose: F1 mirrors the channel's grave male register in a
female voice, F2 is the middle narration-friendly register, F3 is the lighter
contrast/dialogue register. **Original identities, traits only** — no
reference speaker, no "sounds like", no reference audio as a clone source.

- **F1 (`qf-1`) — mature/grave female narrator** (close-mic presence, weight,
  documentary gravity — the female counterpart to the channel's grave register):
  "Mujer de 60 años, voz muy grave y profunda, peso de pecho, oscura y
  resonante, cercana al micrófono, dicción nítida y cálida, ritmo pausado de
  narradora documental, matices amplios y expresivos, nunca monótona, español
  neutro."
- **F2 (`qf-2`) — warm adult female** (expressive, mid-depth,
  narration-friendly):
  "Mujer de 40 años, voz cálida y de profundidad media, timbre suave y
  cercano, dicción clara y expresiva, ritmo narrativo pausado, matices
  amplios, nunca monótona, español neutro."
- **F3 (`qf-3`) — younger/brighter female** (lighter register, for
  contrast/dialogue):
  "Mujer de 25 años, voz joven y brillante, timbre ligero y claro, dicción
  nítida, ritmo ágil y vivo, expresiva, español neutro."

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (same three lines as the male
Qwen pass), emotions as in v2/v3/qwen: L1 hook (no emotion), L13 escalation
(angry 0.3), L20 reveal (angry 0.12). Texts in `measure.py` / the guion files.

## Measured results

Filled in after the run — see `README.md` (table) and
`evidence/candidates-measured.json` (raw output, incl. per-line F0 for the
emotion-dial check). Method identical to the male pass (`measure.py`: librosa
pyin F0 50–400 Hz @ 22050 Hz mono, robust span = p90–p10 of voiced frames
≥ 80 Hz, spectral centroid, faster-whisper `small` es CPU int8). **No
pitch-derive, no asetrate, no time-stretch — every number is a raw natural
render.**

## Handling

Designed clips generated via the standalone host, registered **only** under
temporary slugs (`voz-qf-1/2/3`) so IndexTTS could clone them, rendered,
measured — and the temporary registrations **removed** (catalog verified: 0
`voz-qf*` voices remain; voice-forge tracked tree clean). **Nothing is
adopted:** `pasado-oscuro` keeps `narrator.voice: storyteller_grave` and no
channel declares any `voz-qf*` voice. The designed characters exist only as
evidence wavs + recipes, re-registerable by `add` when the operator picks —
and only for a use the operator names.
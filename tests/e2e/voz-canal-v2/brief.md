# Voice-design brief — Pasado Oscuro narrator v2 (Ming candidates)

Derived from the T1 delta table (`README.md` § T1): the current voice is not
slow — articulation is the same as the reference (~173 vs ~170 wpm). What the
reference has and the current voice lacks is a **lower pitch zone** (median
≈79 Hz vs 94 Hz), a **wider pitch contour** (≈11 vs 6.5 semitones p90–p10), a
**darker timbre** (spectral centroid ≈2158–2289 vs 2359 Hz) and **tighter
spacing** (pause median 0.60–0.62 s vs 0.72 s).

This brief designs an **original** voice in that trait family. It describes
traits only — weight, zone, darkness, clarity — never the reference speaker's
identity, and no reference audio is used as a clone source. Spacing and
contour width are partly render direction (emotion dial + `instruct`), stated
in `docs/locutor-norms.md`; the design brief carries what a timbre can carry:
zone, darkness, weight, diction.

## Shared base (all three candidates)

Male narrator, Spanish (neutral), grave register, close-mic presence, clear
diction. Every variant keeps: low pitch zone, dark/warm timbre, chest weight,
precise consonants.

## Variants (one axis each)

Attempt 2 wording (final; terser briefs modelled on the wording that
produced the catalog's designed graves). Axis: age / weight / projection.

- **A — older / heavy / rough** (seed 707): "Hombre de 65 años, voz muy grave
  y profunda, tono bajo de pecho, rasposa y pesada, ritmo lento, narrador,
  español neutro."
- **B — middle / warm / heavy** (seed 808): "Hombre de 55 años, voz grave,
  cálida y con cuerpo, tono bajo y oscuro, ritmo firme, narrador, español
  neutro."
- **C — younger / projected** (seed 909): "Hombre de 45 años, voz grave y
  potente, tono bajo de pecho, proyección amplia, narrador, español neutro."

**Derive assist (measured necessity, recorded openly).** Both design
attempts landed far above the target zone — attempt 1 medians 171/179/188 Hz,
attempt 2 raw medians 182/164/160 Hz (Ming's Spanish "grave" in this runtime;
the catalog's own designed graves measure 156–195 Hz on their short refs).
Each attempt-2 candidate was therefore pitch-derived −6 semitones (the
`derive --pitch` bound; asetrate shifts pitch and formants, darkening the
timbre) before cloning. Recipes recorded in each candidate's `voice.json`
(evidence/candidates/cand-*.json). Attempt 1 (raw, underived) renders are
archived in `evidence/attempt1/` as the variance record.

## Design preview text (spoken by each candidate; neutral passage)

"En el silencio de la noche, el viento recorre las calles vacías del pueblo.
Las casas duermen con las puertas cerradas y las ventanas apagadas, mientras
la luna alumbra el camino de tierra que baja hacia el valle. Nadie camina por
él a estas horas, y sin embargo el camino parece esperar a alguien."

## Test lines (identical for every candidate)

From `tests/e2e/prueba-prologo/segmented.yaml` (v3 pure-myth), emotions as in
`evidence/guion-v3.yaml` of that run:

1. Hook (L1, no emotion): "Castillo de Csejte. Mil seiscientos diez. La
   condesa recibe a una joven, y esa joven no sale nunca."
2. Escalation (L13, angry 0.3): "Dicen que se baña en la sangre de las
   muchachas, para no envejecer. Eso lo cuenta el pueblo."
3. Reveal (L20, angry 0.12): "¿Qué fue esa mujer de verdad? ¿La condesa de
   Csejte, o la vampiresa?"

## Handling

Candidates are generated with `voice-forge audition`, copied here, registered
under temporary slugs only so IndexTTS can clone them, rendered, measured —
and the temporary registrations are **removed** afterwards. Nothing is
adopted: `pasado-oscuro` keeps `narrator.voice: storyteller_grave` until the
operator picks by ear.

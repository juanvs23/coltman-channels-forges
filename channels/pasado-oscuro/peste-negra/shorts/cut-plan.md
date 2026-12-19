# La Peste Negra — shorts cut plan

**Feature:** `production-bathory-peste` P7 · **Date:** 2026-12-18
**Source:** `segmented-capitulo.yaml` (228 lines) ↔ `fragments/manifest.json` (228 fragments, 1:1).
**Master:** `peste-negra.mp4` (1956.8 s, 32.6 min). Long form goes first; shorts stagger after publish.
**Method:** narration = concat of fragment wavs + declared pauses (no re-synthesis, no mid-line slice); mix = time-window cut from master `peste-musica.wav` (narration+music, same timeline). Boundaries land on line edges.

## Shorts

### Short 1 — «El barco que trajo la muerte»
- **Lines:** 001–006 (6 lines)
- **Span:** 0.00s → 50.10s (master timeline) · **Duration:** 50.10s
- **Hook (first 1-2 s):** on-screen `"EL BARCO QUE TRAJO LA MUERTE"` / `Mesina, 1347: tres galeras entran al puerto` over line 001 opening.
- **Pointer (last ~5-6 s):** on-screen `"🎬 LA HISTORIA COMPLETA EN EL CANAL"` + `Mira el video completo en el canal ↓` + Related video link to the long-form (Studio step at publish). No spoken CTA inside the moment (no TTS in this batch).
- **Audio:** `shorts/audio/short-1-narration.wav` (50.10s) + `shorts/audio/short-1-mix.wav` (50.18s).
- **Arc:**
  - L1: Mesina recibe tres galeras de Génova, en mil trescientos cuarenta y siete. La mitad de la tripulación viene muerta o agonizando.
  - L2: ¿Cómo derriba un barco sin soldados a un mundo entero?
  - L3: Para entenderlo, sigue ese barco. No trae soldados ni cañones. Trae hombres enfermos y un puerto abierto.
  - L4: La razón es simple: ese barco llega a otro puerto antes de que el primero entienda el peligro.
  - L5: Y entonces, la enfermedad sigue el mismo camino. Sale de Mesina y entra en otros puertos del mar Mediterráneo.
  - L6: En varios puertos, cierran las puertas a los barcos nuevos. Nadie quiere recibir hombres enfermos ni mercancía de un barco enfermo.

### Short 2 — «Cuando Génova cerró las puertas»
- **Lines:** 071–076 (6 lines)
- **Span:** 577.28s → 627.42s (master timeline) · **Duration:** 50.14s
- **Hook (first 1-2 s):** on-screen `"GENOVA CERRÓ LAS PUERTAS"` / `Y la peste encontró otro camino hacia Europa` over line 071 opening.
- **Pointer (last ~5-6 s):** on-screen `"🎬 LA HISTORIA COMPLETA EN EL CANAL"` + `Mira el video completo en el canal ↓` + Related video link to the long-form (Studio step at publish). No spoken CTA inside the moment (no TTS in this batch).
- **Audio:** `shorts/audio/short-2-narration.wav` (50.14s) + `shorts/audio/short-2-mix.wav` (50.09s).
- **Arc:**
  - L71: A finales de año, los barcos llegaron ante las murallas de Génova, la ciudad natal de aquellos marineros moribundos.
  - L72: Los genoveses, avisados por mensajeros terrestres, dispararon flechas incendiarias para impedir que atracaran.
  - L73: Rechazadas con violencia, las naves viraron hacia el oeste, rumbo a Marsella y las costas del reino de Francia.
  - L74: El candado medieval había saltado por los aires, y las puertas de Europa quedaban abiertas de par en par.
  - L75: A principios de mil trescientos cuarenta y ocho, la plaga saltó de los puertos a la tierra firme.
  - L76: Marsella fue la primera en recibir el golpe en el reino de Francia, con una furia desconocida.

### Short 3 — «La gente abandonó a los suyos»
- **Lines:** 095–100 (6 lines)
- **Span:** 781.02s → 830.92s (master timeline) · **Duration:** 49.90s
- **Hook (first 1-2 s):** on-screen `"ABANDONARON A LOS SUYOS"` / `Lo que Boccaccio vio en Florencia` over line 095 opening.
- **Pointer (last ~5-6 s):** on-screen `"🎬 LA HISTORIA COMPLETA EN EL CANAL"` + `Mira el video completo en el canal ↓` + Related video link to the long-form (Studio step at publish). No spoken CTA inside the moment (no TTS in this batch).
- **Audio:** `shorts/audio/short-3-narration.wav` (49.90s) + `shorts/audio/short-3-mix.wav` (49.92s).
- **Arc:**
  - L95: Escribió que las personas comían con sus parientes al mediodía, y cenaban ya en el otro mundo con sus antepasados.
  - L96: Los lazos de la sangre se disolvieron, sepultados bajo el pánico general que dominaba la ciudad.
  - L97: Los hermanos abandonaban a los hermanos, los tíos a los sobrinos, y muchas madres se negaban a cuidar a sus hijos.
  - L98: Nadie quería entrar en una casa donde alguien tosía sangre, por temor a no salir vivo de allí.
  - L99: Los enfermos morían solos en sus camas, sin consuelo espiritual ni una mano que les alcanzara un jarro de agua.
  - L100: Los sacerdotes huían de sus parroquias, y los notarios se negaban a redactar los testamentos de los moribundos.

## Publish plan (proposal, needs operator explicit OK before any remote action)
- Long-form: Sun 2026-12-27 19:00:00 America/Bogota (2026-12-28T00:00:00Z).
- Shorts (stagger ~1/1-2 days, 19:00 -05:00): Short 1 Mon 2026-12-28, Short 2 Wed 2026-12-30, Short 3 Fri 2027-01-01.
- Each short: Related video -> long-form URL once published; on-screen pointer; AI disclosure `uses_ai: true` + description declaration + platform synthetic-content toggle (manual until API wired).
- Do NOT upload/publish without explicit operator authorization per action.

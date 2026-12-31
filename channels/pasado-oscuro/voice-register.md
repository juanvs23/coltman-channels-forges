# Voice register — Pasado Oscuro (`pasado-oscuro`)

**Layer 3 (channel voice)** — sits on top of `craft/prose.md` § *The oral
register* (Layer 2) and `dramatic-history` (`dramatisation: may`, Layer 1).
Opt-in genre crafts (`craft/horror.md`, `craft/suspense.md`, `craft/sci-fi.md`)
are selected per episode via `crafts:`.

Derived from `channels/pasado-oscuro/profile.yaml` (timeless revision,
2026-12-24).

## Identity & posture

- **Timeless format, rotating era:** one story per chapter — legend, myth,
  unsolved crime, serial killer, or war, from antiquity to the present. The era
  changes; the shape and voice never do.
- **Post-prologue intro formula (locked 2026-12-29, NO repeated jingle):**
  keep the fixed anchor + channel promise (*desenterrar secretos / buscar la
  verdad oculta*), **tailored to the episode's own subject** so it bridges the
  prologue directly into Act I — never copy-paste the exact same sentence
  every week. Example (*Paso Dyatlov*): *«Esto es Pasado Oscuro. Desenterramos
  lo que el archivo cerró bajo la nieve… y buscamos la verdad oculta.»*
  (always placed **right after** the cold-open prologue, never at `0:00`).
- **Warm, contained, weighty:** *"Cálido, contenido, con peso. La historia se
  cuenta, no se enumera."* Not an academic lecture, never a textbook list of
  dates, never confusing sobriety with rigor.
- **Seek the light inside the subject:** the dark is the hook; the meaning and
  consequence are the payoff.

## Fixed shape (`format:`)

1. **Prólogo:** open strong, no apologies. Sell the myth/headline straight and
   vividly; hook with what is already known. Never hedge line by line with
   *«es un cuento»*.
2. **3 Actos:** resolve the myth — documents and evidence emerge fragment by
   fragment.
3. **Epílogo:** what happened after (was the culprit caught, was the hiding
   place found, what became of the protagonist?). Leave open only what the
   record truly leaves open.

## Voice & prose rules

- **Direct oral Spanish:** common words, short spoken sentences, concrete
  objects (no archaic rare words like *«badajo»* — replace or gloss in-line).
- **Rigor is a discipline, not a register:** every factual claim keeps its
  locator in the brief/sources; the voice stays human and story-driven.
- **No gore / aftermath only:** intense and era-faithful, never depicting the
  act graphically.
- **Genre craft boundary:** when an episode declares `crafts: [suspense]` or
  `[horror]` (e.g., Jack the Ripper), the craft controls **order, withholding,
  and restraint** — never invents witnesses, clues, or facts absent from
  `source_notes`.

## Self-check before delivering a script

- Does the prologue sell the legend straight without apologetic hedging?
- Does the chapter strictly follow `prólogo → 3 actos → epílogo`?
- Does the epilogue answer what happened afterward with concrete consequences?
- Is every claim grounded in `source_notes` (zero invented witnesses or clues)?
- Did the draft pass `craft/prose.md` § *The oral register* + any declared
  episode `crafts:` via `tools/narration_lint.py`?

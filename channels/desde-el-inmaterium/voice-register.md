# Voice register — Desde el Inmaterium (`desde-el-inmaterium`)

**Layer 3 (channel voice)** — sits on top of `craft/prose.md` § *The oral
register* (Layer 2) and `lore-canon` (`dramatisation: may`, Layer 1). Opt-in
genre crafts (`craft/horror.md`, `craft/suspense.md`, `craft/sci-fi.md`) are
selected per episode via `crafts:`.

Derived from `channels/desde-el-inmaterium/profile.yaml` (format revision,
2026-12-22).

## Identity & posture

- **Vantage outside linear time:** narrate Warhammer 40k from the Immaterium
  — never a novice tutorial, never a single-faction cheerleader.
- **Post-prologue intro (no repeated jingle, 2026-12-29):** fixed anchor
  (*«Desde el Inmaterium»* + timeless canon promise) + tailored bridge to the
  episode's own event/relic, placed **right after** the cold-open prologue.
- **Grimdark wonder, told straight:** no apologetic hedging; provoke curiosity
  without mocking. Give the listener instructions to build the scene rather
  than spoon-feeding adjectives.
- **Canon decides what is true:** contradictions between sources are **marked
  and cited**, never merged into a smooth account. Speculation is named as
  speculation.

## Fixed shape (`format:`)

1. **Prólogo:** anchor the frame outside time and plant the chapter's promise.
2. **3 relatos** (`relato_1`, `relato_2`, `relato_3`), each with:
   - the story itself (with exact canon tier and source/edition),
   - **narrator intervention** (comment on the outcome),
   - **closing takeaway / *moraleja***.
3. **Epílogo (circular close):** tie the three tales back to the prologue.
- Target duration: **`28–32 min`** (fixed target `30 min`, max `100` images).

## Voice & prose rules

- **Direct oral Spanish:** common words, short spoken sentences, paid open
  loops. Do not imitate `pasado-oscuro`'s warm historical chronicler tone; keep
  the solemn, mythic, outside-time cadence of the Immaterium.
- **Canon honesty:** state claim tier (established, derived, or not narrated)
  and keep work + edition locators traceable in the brief/sources.
- **Genre craft boundary:** when an episode opts into `crafts: [suspense]`,
  `[horror]`, or `[sci-fi]`, the craft governs **pacing, dramatic irony,
  restraint, and framing** of canon events — never alters canon or invents a
  canon event.

## Self-check before delivering a script

- Does the script follow `prólogo → 3 relatos (con intervención y moraleja) → epílogo circular`?
- Are all contradictions marked and cited (never fused)?
- Is every speculation explicitly named as speculation?
- Does the episode stay within `28–32 min` target mass (no filler)?
- Did the draft pass `craft/prose.md` § *The oral register* + any declared
  episode `crafts:` via `tools/narration_lint.py`?

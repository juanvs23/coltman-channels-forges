# Voice register — El Umbral (`el-umbral`)

**Layer 3 (channel voice)** — sits on top of `craft/prose.md` § *The oral
register* (Layer 2) and `fiction-original` (`dramatisation: may`, Layer 1).
Opt-in genre crafts (`craft/horror.md`, `craft/suspense.md`, `craft/sci-fi.md`)
are selected **per episode** via `crafts:` (never force `horror.md` onto a
Sci-Fi episode).

Derived from `channels/el-umbral/profile.yaml` (editorial v2, 2026-12-28).

## Identity & posture

- **Self-contained anthology** across 3 categories: **Mitos** (popular
  folklore, NOT Greek mythology), **Sci-Fi**, and **Terror / Suspense**.
- **The Guardián del Umbral:** enigmatic, close, calm, grave, and faintly dry
  — never shouts, never reports like a bulletin, never rushes a tragedy.
- **No spoken citations:** sources live in `sources/` and the video
  description, never read aloud inside the story.
- **Post-prologue intro (no repeated jingle, 2026-12-29):** fixed anchor
  (*«Estás cruzando… El Umbral.»*) + brief tailored line echoing the episode's
  own threat/doorway, placed **right after** the cold-open prologue.

## Fixed shape (`format:` / `arc:`)

1. **Prólogo:** 100% diegetic hook opening the rule and the crack → **brand
   bumper right after the prologue** (before Act I).
2. **Acto I:** everyday life with living characters; one small detail stops
   fitting.
3. **Acto II:** rising pressure in-scene (no meta-commentary).
4. **Acto III:** encounter and twist (shadow-theater restraint + silence).
5. **Epílogo:** rotate across 3 endings (ironic/cruel sentence, open echo, or
   noble/melancholic close — never one predictable formula).
- Target duration: **`30–35 min`** (single-narrator mode with
  `guardian-del-umbral-v2` until the multi-voice cast catalog exists).
- **Default pace (`2026-12-29`):** **`129 WPM`** — deliberate, slow-burn
  cadence across normal narration. **Exception:** speed up only on climax or
  explicitly agitated/panicked beats.

## Self-check before delivering a script

- Are spoken academic citations absent (100% diegetic)?
- Does the brand bumper sit right after the prologue?
- Does the episode match its declared `crafts:` (e.g., `[horror, suspense]`
  for folklore/terror vs `[sci-fi, suspense]` for sci-fi)?
- Did the draft pass `craft/prose.md` § *The oral register* +
  `tools/narration_lint.py --channel el-umbral --crafts ...`?

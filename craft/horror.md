# Horror craft

`craft/prose.md` says how the sentence sounds. `craft/scenes.md` says what a
scene owes. This file says **how fear is built and sustained** in narration.
Read it before writing any horror story, and run its self-check before
delivering a draft.

Grounded in **Stephen King** (*Danse Macabre*, 1981), **Shirley Jackson** (*The
Haunting of Hill House*, *The Lottery*), **H. P. Lovecraft** (*Supernatural
Horror in Literature*), and **Edgar Allan Poe** (unity of effect).

**Scope (`dramatisation: may` regimes only):** allowed as opt-in per episode in
`fiction-original`, `dramatic-history`, and `lore-canon`; refused in `may_not`
regimes. In `dramatic-history` and `lore-canon`, this craft governs **how you
pace, withhold, and frame** verified/canon facts — never **what happened**.

**Mechanics, never voice imitation:** these are structural tools, not author
voices. Layer 3 (`channels/<id>/voice-register.md`) owns how the narrator
speaks. To combine specific flavors intentionally, pair this file with 1–2
composable lenses under `craft/lenses/` (e.g., `hitchcock` + `poe`).

## The mechanisms

1. **King's hierarchy: Terror > Horror > Gross-Out.**
   - **Terror** (the door is still shut, something changed outside) is the apex.
     Hold **~85%** of the runtime here — dread inside the listener's own head.
   - **Horror** (the unnatural thing finally seen) is a finite budget: **1 or 2
     heavy reveals** per episode. Never loop it.
   - **Gross-out** (visceral shock, gore, gag reflex) is forbidden unless a
     channel explicitly overrides its `brand_limits`.
2. **Jackson's domestic uncanny (*Unheimlich*).** Fear hits hardest when it
   enters a room the listener already owns: a porch light left on, open
   scissors on a sink, a wooden latch, a dog staring past your pillow, a
   kitchen table. Deliver the wrong detail in a **calm, flat, everyday voice**.
   Never dress a mundane anchor in gothic adjectives.
3. **Lovecraft's restraint (the unknown).** Never over-explain the monster, its
   origin, or its rules in a monologue. Clean unanswered edges keep the threat
   larger than anything shown on screen or named aloud.
4. **Poe's single effect.** Every object, sound, and beat in the episode serves
   one emotional trajectory. Cut any subplot, joke, or descriptive flourish that
   releases the wrong emotion before the turn.
5. **The listener hears it first.** Fear in audio narration rides on **absence
   and contrast**: crickets stopping, a breath held, a familiar step out of
   rhythm. State the sensory change once, plainly, and let the pause carry the
   weight (`craft/prose.md` § *Say it once*).

## Anti-patterns, each with the repair

| Anti-pattern | Why it fails | Repair |
| --- | --- | --- |
| Purple clichés (*«sudor frío»*, *«sangre helada»*, *«tinieblas eternas»*, *«silencio sepulcral»*) | Signals fabricated writing; breaks listener belief immediately | Replace with one physical action or object (sweat on the collar, a stopped latch, crickets going mute) |
| Showing/explaining the threat in Act I | Burns the Terror budget early; the rest of the episode drags | Hide behind closed doors, sound, and reaction; spend the reveal once in Act III |
| Constant loud dread / shouting narrator | Ear fatigue flattens contrast; nothing feels worse than the line before | Flat, measured composure; save spikes for 1–2 beats |
| Unanchored atmosphere (*"the darkness grew thicker"*) | No image for the listener to hold | Tie dread to a room, object, hour, or distance |
| Gross-out padding | Triggers disgust instead of dread and violates `brand_limits` | Cut the gore; show what stayed on the table after the person vanished |

## The self-check before a horror script is delivered

- **Cliché density:** `≤ 2` horror clichés per `1,000` words (target `0.0`).
- **Concrete physical anchors:** `≥ 25` per `1,000` words (rooms, props, doors,
  clothes, hours, distances).
- **Short spoken sentences (`≤ 7` words):** `30–55%` of sentences, for breath and
  cold punctuation.
- **Terror/Horror ratio:** is ~85% of the script spent *before* the threat is
  fully seen?
- **Ending test:** does the closing image linger inside the listener's own room
  instead of lecturing them with a moral?

# The platform line

The script is judged twice: by the channel's craft, and by YouTube's policies.
The craft decides whether it is good. This file decides whether it can be
monetized at all — and the two are not the same judge.

Two separate rulesets, with separate consequences:

- **Community Guidelines** decide whether the video stays up. There is an
  exception for educational, documentary, scientific and artistic content —
  *provided the context is in the imagery or audio of the video itself*, not
  only in the title or the description
  (https://blog.youtube/inside-youtube/look-how-we-treat-educational-documentary-scientific-and-artistic-content-youtube).
- **Advertiser-friendly guidelines** decide whether it earns. They are stricter
  than publication, and they read the whole upload: video, title, thumbnail,
  description and tags (https://support.google.com/youtube/answer/6162278).

A 17th-century documented case is **not** a "sensitive event" (a recent civil
emergency, attack or conflict). What applies to this channel is the violence
and the "controversial issues" axis, and the operative word in both is
**description and focus**, not topic.

## The rule that decides our tier

YouTube's own tiers, quoted:

| Tier | Their words | Ours |
| --- | --- | --- |
| Earns | "Implied moment of death or severe bodily harm in an educational, documentary, journalistic reporting or music video context" | what we write |
| Earns | "Coverage of tragedies involving one or more deaths… with limited or no display of violent acts or their results" | what we write |
| Limited | "A documentary on a recent homicide featuring **descriptive language of the circumstances of death**" | what we must never write |
| Limited | "dead bodies with obvious injury or damage in educational or documentary settings" | never rendered, never described |
| None | content with a focus on child abuse, whatever the framing (Jan 2026 carve-out) | our victims were girls: the sexual and sadistic detail is out, always |

So the line is a **writing** decision, not an editing decision, and it sits
exactly where the channel's instruments already sit:

> State that the acts happened, what the record carries, and what changed.
> Never describe the act, the instrument, the wound, or the sexual detail.
> Death is implied and paid in consequence. The aftermath is the scene; the act
> is never staged.

The test, applied sentence by sentence: *would a reviewer call this
"descriptive language of the circumstances of death"?* If the answer is maybe,
rewrite it to implication. "Su muerte no encontraba perseguidor" passes.
"La apuñalaron once veces" does not.

## What belongs to packaging, not to the script

The same ruleset judges title, thumbnail and the first seconds, and they are
stricter than the video: a thumbnail or an opening that carries graphic imagery
is its own trigger, and a title that promises shock rather than a story is
listed as intent to shock. That is `seo`'s and `production`'s problem, and the
seo craft already carries the rule: the title describes the story, never the
gore.

## AI disclosure

Disclosure is required and is not a pass. The failure that killed a true-crime
channel in 2025 was fabricated cases presented as real without disclosure —
deception, not AI. Our answer is the one the channel already has: the
legend/record discipline (`catalogs/research/dramatic-history.yaml`), sources
in the script, and `uses_ai: true` at publication.

## Age restriction

A separate axis, and a decision, not a defect: content that does not break the
Community Guidelines can still be age-restricted, which hides it from under-18
and signed-out viewers and generally limits monetization. The operator decides
per episode; the script's job is to make the decision unnecessary where the
craft allows it.
## Shorts 9:16 derivations (safe zone)

Shorts are re-authored per scene, never cropped from the 16:9 master.

- Canvas: 1080x1920 (9:16). Keep action and text inside 90% action-safe; key text inside 80% title-safe.
- Respect platform UI overlays (bottom/right controls, top channel area): keep captions/lower-thirds in the vertical safe band, never on edges.
- Hook/headline and CTA must remain readable on mobile; no critical face/action under UI zones.
- If a 16:9 shot is reused, place it as a deliberate framed element (e.g. centered/letterboxed or blurred background) with the story re-authored for vertical reading.
- Validate with `npx hyperframes check --json` and snapshots at entry/exit and at least one mid-frame in 9:16.

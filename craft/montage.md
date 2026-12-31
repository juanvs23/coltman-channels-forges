# The montage law — how a video holds a viewer

The montage is executed by HyperFrames, from the composition. This file is the
law the composition must obey. It is not a suggestion, and it is not enforced
by an agent's promise: every rule here has a checker behind it.

## What this law is not

It is not an agent. There is no `montaje` oficio that writes prose about
pacing: the decisions live in the composition, and a manifest of names cannot
say *"this shot holds eight seconds because the revelation lands at the end"*.
The law plus the checker is stronger than an agent that promises to comply.

## The rules

| # | Rule | Why | Checked by |
| --- | --- | --- | --- |
| M1 | No still holds longer than the channel's declared `shot_s`. | The eye leaves a static frame long before the ear leaves a sentence. | `dead_stretch` |
| M2 | Frame 0 carries the hook. Never black, never a logo. | Frame 0 is the thumbnail on every platform. | `first_frame_empty` |
| M3 | One caption group visible at a time; it opens at or before its first word and closes at or after its last. | Two groups on screen is a stack nobody reads. | `content_overlap` |
| M4 | Text stays inside the platform's safe area. | The platform's own UI eats the edges. | `outside_safe_zone` |
| M5 | Every sentence is captioned. Many viewers watch muted. | A muted viewer is the default, not the exception. | the caption cover check |
| M6 | The cut lands on a settled frame: a still fades out 0,25 s before its end, and the next is already up. | A crossfade on an overlapping frame is the only soft cut; anything else is a gap of black. | the transition check |
| M7 | Nothing moves that is not a function of timeline time. | A clock, a random or a fetch makes the render non-reproducible. | the determinism rule |
| M8 | The film is not silent. | The bed is what carries a mute-first viewer. | `film_silent` |
| M9 | Execute state transitions on the persistent visual world (`image.visual_model`); never reset to a keyword-matched fallback template across consecutive beats. | Disconnected slides and repeated fallback cards break spatial memory. | visual QA / storyboard review |

## The measurement

Every render records, next to the video: `shots`, `mean_shot_s`,
`longest_shot_s`, `caption_groups`, `hook_at_frame_0`, `render_s`, `vram_peak`.
The montage is a craft that learns from numbers, not from instinct.

Measured on this machine today: a 5-minute composition at 1080p with 12 beats,
one still-change per beat, held within M1; `vram_peak` 307 MiB —the same as
idle. The render is the only worker that costs nothing, so the law may be
applied to a composition as often as it takes.

## The gate

A composition that fails M1–M4 or M7–M8 does not render. `tools/gate.sh` runs
the checker and refuses: no green, no MP4.

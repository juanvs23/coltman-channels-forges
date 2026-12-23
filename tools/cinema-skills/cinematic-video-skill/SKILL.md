---
name: cinematic-video
description: Use when the user asks to generate or create a video, clip, shot or moving footage that should look like real live-action cinema. Triggers include "make a video", "generate a clip", "video of", "Veo", "Veo 3.1", "Sora", "Runway", "Kling", "text to video", "image to video", "animate this photo", "bring this image to life", "cinematic video", "film scene", "live action", "b-roll", "commercial spot", "product video", "video ad", "movie shot". For a still image use photoreal-image. For video *strategy*, editing pipelines, avatars or programmatic templates use the video skill.
---

# Cinematic Video

## Overview

A photograph is an instant. A shot is a **change**. The same prompt that makes a beautiful still makes a dead video — a gorgeous tableau that wobbles for eight seconds and resolves nothing. What separates a shot from an animated photo is that the frame at 0:00 and the frame at the end are *different*, and that difference is the point.

**Three axes, not two.**

- **Truth** — would a camera have recorded this? Served by blocks 4, 5, 8, 9.
- **Merit** — is this worth watching? Served by blocks 2, 6, 10, 11.
- **Time** — does something *change*, and is the change the reason the shot exists? Served by blocks 2, 3, 5.

Realism comes from constraint: a named lens, a 180° shutter, a named flaw. Merit comes from commitment. But time is what these models get wrong on their own — asked for "a chef cooking", they produce a person stirring forever, hands melting, nothing at stake.

## The Iron Law

**One shot. One camera move. One light idea. One event.**

No cuts, no montage, no "then". A generation is a single continuous take from a single camera. The instant a prompt implies a second angle, the model either ignores it or morphs between them, and morphing is the one artifact that cannot be graded out.

**Motion budget.** Three things can move: the camera, the subject, the environment. **Pick two.** If all three move significantly, the model runs out of coherence and spends it on the wrong thing — usually faces and hands.

**Never ship a prompt without blocks 2 (Beat), 9 (Imperfections) and 10 (Punctum).** Beat is what stops it reading as a screensaver. Imperfections are what stop it reading as CGI. Punctum is what stops it reading as stock.

## Workflow

1. **Infer, don't interrogate.** Fill every unstated detail with the most plausible concrete choice. Ask only if the *subject* is ambiguous (which product, whose brand). One clarifying question maximum.
2. **Pick the path.** Composition and framing are the expensive things to get wrong, and text-to-video is the expensive place to discover it.
   - **Path B — still first (default for any hero shot).** Use the **photoreal-image** skill to nail the frame for ~$0.04, look at it, then animate the winner with `--image`. You are buying motion, not composition, and you have already *seen* the framing you are paying to animate.
   - **Path A — straight to video.** Use when the shot is defined by its movement (a whip pan, a reveal, a crash-in) or when no single frame carries it.
3. **Choose a look** before writing prose — a preset from `references/looks.md`. It decides blocks 4, 5 and 12 in one move and keeps them consistent with each other. Then choose a **camera move** from the same file; unmotivated movement is worse than a locked frame.
4. **Write the prompt** to the contract below. Prose, not `key: value`. Save it to a file in the scratchpad — never inline a long prompt into a shell argument. **Budget 260–340 words.** Veo's input limit is 480 tokens; over it, the tail of your prompt is silently dropped, and the tail is where imperfections and grade live. Runway is stricter still (1000 characters). Over budget? Cut the least load-bearing sentence — never blocks 2, 9 or 10.
5. **Draft cheap, once.** Video drafts are dollars, not cents — draft one, not three.
   ```bash
   ~/.agents/skills/cinematic-video/generate.sh \
     --prompt-file /path/to/prompt.txt --slug rooftop-technician \
     --aspect 16:9 --duration 8 --model fast
   ```
6. **Watch it.** You cannot read an `.mp4`, so extract frames:
   ```bash
   ~/.agents/skills/cinematic-video/frames.sh ~/Downloads/video-rooftop-technician-*.mp4
   ```
   It writes a contact sheet plus individual frames, and flags hard cuts and dead-static footage automatically. **Read the contact sheet, then the first and last frames.** Score against `references/critique.md`. This step is not optional — an unwatched render is an unfinished job, and "the prompt said so" is not evidence.
7. **Make one targeted fix.** Change the single worst failure. Do not rewrite the prompt; a rewrite trades a known problem for three unknown ones.
8. **Final render** at quality: `--model veo` (Veo 3.1) at `--resolution 1080p`, or `--model sora-pro`.
9. **Report the saved path**, the cost line the script prints, and one line of assumptions ("assumed dusk, 35mm, slow push-in, no dialogue"). The prompt is saved beside the video as `.prompt.txt` — do not paste it into the reply. If the script exits 3 (`NO_PROVIDER`), print the full prompt in a code block instead; that is the deliverable when no key is available.

## The Prompt Contract

One or two sentences per block, in this order. All 12 are REQUIRED. Roughly 25–30 words each.

| # | Block | Must contain |
|---|-------|--------------|
| 1 | **Shot** | Format + shot size + subject + where the camera is. "A live-action medium shot of…, camera at chest height three metres back." Shot size and camera height are the two things models most reliably obey — spend words here. |
| 2 | **Beat** | The change across the clip: what is true at the head, the **turn**, what is true at the tail. One event only. "She is scanning the shelf; she finds it; her hand stops moving and her shoulders drop." If you cannot name the turn, you have an animated photo. |
| 3 | **Camera move** | Move type + **motivation** + speed + easing + what it reveals, or explicitly *locked off*. "A slow 40cm push-in, easing to a stop before the end, closing off the empty space beside her as she settles." A move with no motivation reads as a drone demo. |
| 4 | **Lens & rendering** | Focal length + aperture + **180° shutter (1/48s at 24fps)** + focus behaviour (locked, or a named pull from A to B) + rendering character: diffusion, halation, grain, gate weave, vignetting. |
| 5 | **Light** | Hour, season, weather as one physical fact. Every source and its quality, the **key-to-fill ratio in stops**, and the *light idea* in one clause. If light changes during the shot, say how — a passing cloud, a practical switching on, the subject crossing into a shaft. |
| 6 | **Composition & blocking** | Layers across foreground / midground / background. How the subject separates — by tone, colour or focus; name which. Subject scale, lookroom. **Where the subject sits in the frame at the head and at the tail.** Edge discipline: nothing tangent to the frame edge. |
| 7 | **Environment & atmosphere** | Specific objects distributed across the three planes, including one that does not serve the picture. Then the *moving* environment: what the air is doing, what is alive in the background. Real locations are never still. |
| 8 | **Subject truth** | Exact garments, fit, condition, drape. Human physics: an asymmetrical micro-expression, where the gaze is aimed *and at what*, what the hands are doing, where the weight sits, and **how the weight shifts** during the move. No person in frame → **Materials & surfaces**: substrate, finish, age, how light behaves on each as the camera moves. |
| 9 | **Imperfections** | **5+ concrete flaws**, at least two of them motion-specific: handheld micro-drift, a focus hunt that settles, a highlight clipping as the camera turns, breath and fabric lag, dust crossing the lens. Never skip this block. |
| 10 | **Punctum** | Exactly **one** small, specific, faintly irrational detail that makes this shot this shot — a child's drawing taped inside the equipment door, a wedding ring worn over a work glove. Not a flaw; a fact with a story behind it. |
| 11 | **Sound** | Veo 3.1 and Sora 2 generate audio. Name the ambient bed, **one specific foley event synced to the beat**, and either one short line of dialogue in quotes or "no dialogue, no music". Silence is a choice you have to make out loud. |
| 12 | **Palette, grade & reference** | A colour *relationship* — complementary, analogous, near-monochrome with one saturated break — in 4–6 real tones. A named film stock or grade. What tradition the shot belongs to. Negatives go in `--negative`, not here. |

Vocabulary banks, the camera-move library and a full worked example: `references/craft.md`.
Presets, DP references, film stocks and clichés to avoid: `references/looks.md`.
The frame-extraction rubric for step 6: `references/critique.md`.
Model matrix, durations, aspect ratios, costs and flags: `references/providers.md`.

## Quick Reference

**Camera moves by intent** — every one needs a motivation.

| Intent | Move |
|---|---|
| Let the moment happen | Locked off on sticks — the hardest and most confident choice |
| Draw in, intensify | Slow push-in, 30–60cm, easing to a stop |
| Reveal context | Slow pull-out, or a lateral dolly past a foreground occluder |
| Follow a body | Handheld or Steadicam tracking at walking pace, subject held at the same frame position |
| Present an object | Slow orbit or a 30° arc, subject fixed centre |
| Scale and place | Slow crane down / tilt down to land on the subject |
| Energy, chaos | Handheld with breathing drift and a late reframe |

**Lens** — `24mm` immersive interior, mild edge stretch · `35mm` documentary, near human vision · `50mm` neutral · `85mm f/1.4` isolated portrait, creamy falloff · `100mm macro` product detail · `200mm` stacked, compressed layers.

**Key-to-fill** — `1:1` flat, overcast, honest · `2:1` gentle modelling, editorial · `4:1` dramatic, shadow side still reads · `8:1+` low-key, falls to black.

**Depth of field** — `f/1.4` face isolated · `f/2.8` subject sharp, environment legible · `f/5.6` group in focus · `f/11` near-to-far sharp.

**Rendering character** — the anti-CGI lever: 180° shutter (1/48s at 24fps) for correct motion blur · Black Pro-Mist ¼ for halation and lifted blacks · anamorphic oval bokeh and horizontal blue flare · 35mm grain · gate weave · slight rolling-shutter skew on fast pans.

**Duration** — Veo `4 | 6 | 8s` · Sora 2 `4 | 8 | 12s` · Runway `5 | 10s`. **8 seconds is one beat, not three.** Ask for a second event and you get a morph.

**Aspect** — `16:9` cinema/landscape (default) · `9:16` social vertical. Veo and Sora offer nothing else; crop in post for `2.39:1`.

**Models** — `--model fast` Veo 3.1 Fast, the draft tier · `lite` cheapest, weakest motion · `veo` Veo 3.1, best prompt adherence and native audio, the finisher · `sora` Sora 2, cheap, strong physics, weaker at precise framing, **text-to-video only** · `sora-pro` highest fidelity, slowest · `runway` gen4_turbo image-to-video fallback, silent. `auto` walks the chain cheapest-capable-first. Costs and exact behaviour: `references/providers.md`.

**Other flags** — `--image FILE` first frame (Path B — use `veo` or `runway`; Sora rejects it) · `--last-frame FILE` Veo interpolation to a final frame · `--duration N` · `--resolution 720p|1080p` · `--negative TEXT` · `--out-dir DIR` · `--dry-run` to resolve the chain and print the cost estimate without spending.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Prompting a scene instead of a shot | "A day at the market" is a sequence. One camera, one continuous take, one event. |
| No beat — an activity, not a change | Name what is true at the head, the turn, and what is true at the tail. |
| Asking for a cut, a montage, or "then" | One generation is one take. Two shots means two generations, cut together afterwards. |
| Everything moving at once | Motion budget: camera, subject, environment — pick two. |
| Unmotivated camera movement | State *why* the camera moves. Slow push-ins by reflex are the drone-demo tell. |
| Exceeding the token budget | Veo silently truncates at 480 tokens. Blocks 9–12 are what you lose. Stay at 260–340 words. |
| Negatives written into the prompt | "No subtitles" in prose can *summon* subtitles. Use `--negative`; the script sets a sane default. |
| Forgetting on-screen text | Veo loves burning in captions and subtitles. The default negative prompt covers it — do not remove it. |
| Silent by accident | Block 11 is required. Decide between ambience, foley, dialogue or explicit silence. |
| Long dialogue | One line, under ten words, in quotes. Anything longer desyncs from the mouth. |
| Rendering at quality before looking | Draft on `fast`, extract frames, fix one thing, then finish. A blind 1080p render is money set on fire. |
| Reporting a video you never watched | Run `frames.sh` and read the sheet. Every time. |
| Generating a hero shot from text alone | Path B: make the still first for four cents, then animate the frame you have already approved. |
| Naming real people or trademarked brands | Describe the type: "a service uniform with an unbranded logo patch". |
| Passing the prompt as a shell argument | Quoting breaks on apostrophes and newlines. Always `--prompt-file`. |

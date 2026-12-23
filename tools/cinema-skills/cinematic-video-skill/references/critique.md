# Critique — watching the draft and making the one fix

Load this at workflow step 6, after the draft comes back. **You cannot read an MP4.** Turn it into things you can read:

```bash
~/.agents/skills/cinematic-video/frames.sh ~/Downloads/video-SLUG-STAMP.mp4
```

That writes a contact sheet and individual frames, and runs three checks you cannot do by eye from a single still: **cut detection**, **head-to-tail PSNR** (did anything actually change?), and **audio presence and level**.

Then: read `sheet.jpg` first, then `frame-01.jpg` and the last frame side by side. Scoring from memory of the prompt defeats the purpose — the point is to see what the model did, not what you asked for.

---

## How to run the pass

1. Run `frames.sh`. Read its three checks before looking at anything.
2. Read `sheet.jpg`. Then the head and tail frames.
3. Score against the rubric below. **Motion failures first — they disqualify.** Then truth, then merit.
4. Identify the **single worst failure**.
5. Make one targeted edit using the fix table. **Do not rewrite the prompt** — a rewrite trades one known problem for three unknown ones.
6. Re-render at quality.

If the automated checks pass and the frames look right, stop. Video iterations cost dollars.

---

## The rubric

### Motion — is this a shot? (check these first)

| # | Check | Failing looks like | Where |
|---|---|---|---|
| 1 | **One continuous take.** No cut, no jump, no angle change. | `frames.sh` reports CUT DETECTED; two frames on the sheet share no geography | Automated |
| 2 | **There is a beat.** The tail frame differs from the head frame, and the difference is the point. | PSNR ≥ 34 dB; STATIC warning; you cannot say what changed | Automated + sheet |
| 3 | **No morphing.** Faces, hands, wheels, text and background people stay the same objects throughout. | A hand growing a finger between frames 3 and 4; a face reshaping; signage swimming | Sheet, frame by frame |
| 4 | **Ground contact.** Feet take weight; objects rest on surfaces; nothing slides or floats. | Feet sliding on a stationary floor, a "walk" with no push-off | Sequential frames |
| 5 | **The move was the move you asked for**, at the speed you asked for, with easing. | A push-in that becomes a zoom; a move that starts at full speed; drift with no direction | Head vs tail framing |
| 6 | **Motion blur agrees with shutter.** Fast-moving things blur; static things do not. | Every frame equally crisp at every speed; or everything smeared | Individual frames |
| 7 | **Audio exists and matches.** Ambience present, one foley event, dialogue synced or absent as specified. | `frames.sh` reports no audio stream, or SILENT; stock music you never asked for | Automated |

### Truth — does it read as recorded?

| # | Check | Failing looks like |
|---|---|---|
| 8 | **One light source story.** Shadows agree on direction, hardness and colour, and stay agreeing as the camera moves. | Shadows pointing two ways; a lit face with no corresponding highlight anywhere |
| 9 | **Selective focus.** There is a focal plane, and it behaves as the camera moves. | Uniform micro-detail front to back — the single most reliable render tell |
| 10 | **Skin.** Pores, asymmetry, subsurface scatter at ears and fingers near light, sebum on the T-zone. | Wax, airbrush, uniform tone, poreless cheeks, a symmetrical face |
| 11 | **The four failure zones** — hands, text, reflections, eyes. | Fused fingers; garbled lettering; a reflection that does not match; dead gaze; nobody blinking |
| 12 | **Materials behave.** Metal shows anisotropic streaks that travel; fabric has weight and lag; contact shadows exist. | Objects floating a millimetre above surfaces; fabric that moves like foil |

### Merit — is it worth watching?

| # | Check | Failing looks like |
|---|---|---|
| 13 | **Figure-to-ground separation**, held across the whole move. | A dark jacket merging into a dark background halfway through the dolly |
| 14 | **Edge discipline at both ends.** Nothing tangent at the head frame *or* the tail frame. | A clean opening that dollies into a pole growing out of a head |
| 15 | **Layers.** Something in foreground, midground and background, with parallax if the camera moves. | A subject pasted onto a backdrop; a move with no parallax, which reads as a zoom |
| 16 | **Palette hierarchy.** A dominant, a support, an accent — not six colours of equal weight. | Mud |
| 17 | **The punctum survived.** The one specific odd detail is actually in frame. | A generic scene; nothing you would describe to someone else |
| 18 | **Would you cut this into something?** Name the one thing you would change. | If you cannot name one thing, you have not looked hard enough |

---

## Failure → fix

Change one thing. The right-hand column is the edit, not a rewrite.

| Symptom | Edit |
|---|---|
| CUT DETECTED | Block 1/2: remove every implied second angle or location. Cut the beat down to one event. Shorten `--duration` to 6s — long durations invite the model to invent a cut |
| STATIC — nothing changed | Block 2: the beat has no turn. Give the subject something that *finishes* ("his hand stops", "she sets it down"), or give the light an event. A camera move alone rarely fixes this |
| Frozen stretch mid-clip | The model ran out of motion. Reduce `--duration`, or move the beat later so there is something to do at the end |
| **The beat overshoots** — the subject stands up, turns away, or drifts out of frame after the turn, wrecking the tail framing | The most common Veo failure with a described turn: it executes the whole body instead of the part you named. Block 2/8: **name what does not move.** "Only his eyes and chin lift — he does not straighten, step back, or lower his hands. He is still holding the tweezers over the plate when the shot ends" |
| An object vanishes mid-clip (a tool, a glass, a cigarette) | The same overshoot: once the body moves more than described, held props stop being tracked. Constrain the body first; do not add words about the object |
| Morphing hands or faces | Motion budget is blown. Make the camera move smaller or lock it off. Block 8: name the grip explicitly and give the hands one task only |
| Feet slide, no weight | Block 8: "weight transfers to the left foot as she steps; the heel lands before the toe". Or stop the subject walking — blocking a walk into a stop is easier for every model |
| The move became a zoom | Block 3: say "dolly, the camera physically moves, foreground parallax against the background", and name a foreground object that must pass |
| Move too fast or unmotivated | Block 3: state distance and easing — "about 30cm over the whole shot, easing to a stop before the end" — and name what motivates it |
| Everything equally sharp | Block 4: drop the aperture (f/1.4–f/2.8), name the focal plane and what falls off |
| Waxy skin | Block 9: add three skin-specific flaws by name; block 8: "visible pores at cheek and nose, uneven skin tone" |
| Flat, no drama | Block 5: state a ratio (4:1 or 8:1) and kill the fill — "no fill from camera right; that side falls to near-black" |
| Muddy colour | Block 12: state the relationship before the tones — "near-monochrome cool grey with a single sodium-orange break" |
| Subject lost in background | Block 6: name the separation mechanism — "the wall behind him is two stops brighter, silhouetting the shoulder line" |
| Feels staged | Block 7: add one irrelevant object and one thing moving in the background; block 2: move the beat off the peak |
| Feels generic | Block 10: the punctum was dropped or too vague. Make it a physical object with an implied history |
| Tangent at the tail frame | Block 6: state the *end* framing explicitly — "at the end the shelf line still clears his head by a hand's width" |
| Subtitles or captions burned in | Restore the text clause in `--negative`, and move dialogue out of quotes into reported speech, or drop it |
| No audio at all | Block 11 was too vague. Name the ambience, one foley event and its cause. Confirm the model supports audio — Runway `gen4_turbo` does not |
| Stock music appeared | Block 11: write "no music, no score" explicitly, and add `music, soundtrack, score` to `--negative` |
| Right idea, wrong intensity | Do not touch the blocks. Re-render the same prompt — some of this is sampling luck. Do it once, not three times |
| Composition wrong at the head frame | Stop generating video. Make the still with **photoreal-image** for four cents, approve the frame, then animate it with `--image` |

---

## When to stop

**Two rounds.** If the second targeted fix does not land, the problem is the *idea*, not the wording — go back to the look, the beat and the move, and choose differently. Endless re-rolling costs real money at these prices and converges on nothing.

If two rounds of text-to-video fail on framing, switch to Path B: the still is 1/30th the price, and a frame you have already looked at cannot surprise you.

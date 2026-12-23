# Craft Reference — vocabulary banks and a worked example

Load this when you need concrete wording for a block, or a model of the finished form.

---

## Worked Example

**Request:** "Make a cinematic video of a chef in a restaurant kitchen, really beautiful, good angles."

**What the request did not say:** the kitchen, the hour, the dish, the lens, the move, the beat, the sound, or the grade. All inferred. That inference is the job.

**Finished prompt** (12 blocks, 339 words — inside Veo's 480-token limit):

> **Shot.** Live-action medium shot of a line cook at a stainless pass in a small restaurant kitchen, camera at chest height two metres back, angled down the pass.
>
> **Beat.** He is plating — sauce, then herbs — when the ticket printer behind him starts. His hands finish the herb before his head turns. By the end he has stopped, tweezers still raised.
>
> **Camera move.** A slow 30cm dolly push-in, easing to a stop just before the end; the move finishes the moment he goes still.
>
> **Lens & rendering.** 40mm at f/2.0, 1/48s at 24fps, Black Pro-Mist ⅛. Focus locked on his hands, so his face softens as he turns. Fine 35mm grain, slight vignette.
>
> **Light.** Late evening, no daylight. Flat green fluorescents overhead; a warm heat lamp over the pass keys his hands at 4:1, the far side of his face near black. The idea: warm hands, cold face.
>
> **Composition & blocking.** Three planes — soft plates near, cook and pass mid, blurred shelving behind. Separation by tone: lit forearms against dark. Two-thirds frame height, off-centre left, lookroom toward the printer. Nothing tangent at either end.
>
> **Environment & atmosphere.** Squeeze bottles, a folded blue towel, a scarred board, a taped ticket rail, and a phone charging where someone left it. Steam drifts from a pan out of frame; a hanging ladle sways.
>
> **Subject truth.** White jacket, sleeves shoved past the elbow, one cuff stained. Jaw set, one brow up, eyes to the sound, not the lens. Left hand on the plate rim, right pinching tweezers. Shoulders drop as he stops.
>
> **Imperfections.** Sweat at the temple, a healing burn on one wrist, fingerprints on the steel, micro-drift in the dolly, one clipped highlight under the heat lamp, grain lifting in the shadows.
>
> **Punctum.** A child's drawing of a fish, corners curling, taped to the printer housing at eye height.
>
> **Sound.** Extractor-fan drone, a pan sizzling off-camera; the printer chatters at the turn, sharp and mechanical. No dialogue, no music.
>
> **Palette, grade & reference.** Near-monochrome steel and fluorescent green, broken by one warm amber note on his hands. Kodak Portra 800, low contrast. An observational documentary about a restaurant, not an advert for one.

**Note the discipline.** One event: the printer starts. One move: a push-in, motivated by his going still. Motion budget respected — the camera moves and the subject moves, so the environment only *drifts* (steam, a swinging ladle) rather than acting. The beat and the move end together, which is what makes eight seconds feel finished rather than cut off.

---

## Vocabulary Banks

### Beat (block 2)

An eight-second shot holds **one** event. Name what is true at the head, the turn, and what is true at the tail.

- **The interruption** — working, then something outside the frame takes their attention
- **The arrival** — an object, a person, a light, or a sound enters
- **The decision** — they look at the thing, then act, or deliberately do not
- **The completion** — the last movement of a task, and the stillness after it
- **The reveal by camera** — the subject does nothing; the move exposes what they are looking at
- **The reveal by light** — a cloud passes, a practical trips on, headlights sweep
- **The failure** — something does not work; the second attempt is where the shot lives
- **The exhale** — the body letting go of a held posture

**Test:** can you say what is different at the last frame? If not, you have an animated photo, and `frames.sh` will say so in PSNR.

**Name what does not move.** Models over-execute a turn: ask for a head turn and the whole body straightens, steps back and leaves the frame, taking whatever the hands were holding with it. One clause prevents it — "only his eyes and chin lift; he does not straighten or step back, and the tweezers stay above the plate." Verified on Veo 3.1: without that clause the subject exited frame by second five; the tail framing and the held prop both went with him.

### Camera movement (block 3)

Motivation first, then the mechanics.

| Move | What it does | Motivated by |
|---|---|---|
| **Locked off** | Lets the moment carry itself | Confidence. The default for a strong beat |
| **Slow push-in** | Intensifies, commits | The subject going still, or a realisation |
| **Slow pull-out** | Isolates, contextualises, abandons | The subject finishing, or shrinking against a space |
| **Lateral dolly / truck** | Reveals by parallax, layers foreground | Passing something, or following a line |
| **Handheld follow** | Urgency, embodiment | Someone walking; keep them at the same frame position |
| **Steadicam track** | Elegant, gliding, watchful | Movement through a space with obstacles |
| **Tilt down / crane down** | Scale, then intimacy | Landing from an establishing height onto a person |
| **Pan** | Connects two things in one geography | A gaze, a sound, or an object passing |
| **Whip pan** | Violence, transition | Only when something demands the eye instantly |
| **Rack focus** | Shifts attention without moving | Two subjects in one frame, one at a time |
| **Slow orbit / 30° arc** | Presents an object as a volume | Product, machinery, a sculpture |
| **Static frame, moving subject** | The subject leaves or enters | The most reliable way to get real motion cheaply |

**Always state:** distance or degrees, speed ("slow, about 30cm over the shot"), and easing ("eases to a stop before the end"). Moves that start and stop instantly are the drone-demo tell.

**Motion budget.** Camera, subject, environment — pick two to move meaningfully. The third drifts.

### Lens & rendering (block 4)

**Focal length:** 24mm immersive interior with mild edge stretch · 35mm documentary, near human vision · 50mm neutral · 85mm f/1.4 isolated portrait · 100mm macro product detail · 200mm stacked, compressed layers.

**Shutter:** 1/48s at 24fps (180°) is correct motion blur and the single highest-value token in block 4. 1/96s for crisp, edgy action. Note that "slow motion" must be asked for explicitly — models do not infer it.

**Rendering character — the anti-CGI lever:** Black Pro-Mist ¼ or ⅛ (halation, lifted blacks) · anamorphic (oval bokeh, horizontal blue streak flare, mustache distortion) · vintage uncoated glass (veiling flare, low contrast) · 35mm grain matched to stock · gate weave · slight rolling-shutter skew on fast pans · cat's-eye bokeh at the edges · chromatic fringing on hard edges.

**Focus behaviour:** locked on a named plane · a pull from A to B with a named trigger · a focus that hunts once and settles (very human, very hard to fake in CGI) · deep focus at f/8 where everything holds.

### Light (block 5)

- **Natural:** golden hour rim, blue hour ambient, overcast softbox sky, hard midday, dappled through leaves, window light falling off across a room, north window
- **Practical:** bare tungsten work lamp, fluorescent tube with a green cast, monitor glow, headlights through fog, neon spill, phone screen underlight, firelight flicker
- **Reads as real:** mixed colour temperature, visible falloff across a wall, one blown highlight, flare from an off-axis source, light wrapping an edge
- **Ratios:** 1:1 flat and honest · 2:1 gentle modelling · 4:1 dramatic, shadow still reads · 8:1+ low key, falls to black
- **Light that changes** — the cheapest way to give a shot a beat without moving anything: a cloud crossing the sun · a practical switching on · headlights sweeping a wall · a screen changing what it plays · the subject stepping into a shaft · a door opening onto brighter air

### Composition & blocking (block 6)

- **Layering** — something in each of foreground, midground, background. Depth comes from planes, not from bokeh.
- **Separation** — by tone, colour, or focus. Name which.
- **Head frame and tail frame** — say where the subject sits at the start and at the end. This is what turns a described move into a designed one.
- **Edge discipline** — nothing kissing the frame edge, no background line growing out of a head, no limb cropped at a joint. Check this at *both* ends of the move; a clean opening frame can dolly into a tangent.
- **Lookroom / noseroom / headroom** — space in the direction of the gaze or movement.
- **Obstruction** — shoot *through* something: glass, a doorway, foliage, steam, a shoulder. Instantly reads as witnessed rather than staged, and it gives a moving camera real parallax.
- **Vantage with access** — a position a stock crew would not have had: under the work surface, from inside the machine, over the shoulder, from the floor.

### Environment & atmosphere (block 7)

Distribute across planes, and include at least one thing that does not serve the picture — a coat over a chair back, a charging cable, a bottle set down and forgotten. Then give the air something to do: steam, dust in a beam, breath in cold air, curtain movement, a fan turning, traffic behind glass, an extra crossing the deep background. Real locations are never still, and background life is what makes a locked-off frame live.

### Subject truth (block 8)

- **Micro-expression:** asymmetrical — one brow higher, mouth slightly open, mid-blink, the expression between two expressions
- **Gaze:** aimed at a *specific* thing in or out of frame. Dead, unfocused eyes are the second-biggest AI tell after perfection
- **Hands:** always doing something specific; state the grip. Idle empty hands read uncanny and are where morphing starts
- **Weight:** which foot, leaning on what, and **how the weight shifts during the shot** — feet that slide without taking weight are the clearest video-only tell
- **No person in frame → Materials & surfaces:** substrate, finish, age, and how light behaves on each *as the camera moves* — anisotropic streaks travelling across brushed metal, a specular highlight crawling along an edge, contact shadows staying put

### Imperfections (block 9 — pull 5+, at least two motion-specific)

- **Motion:** handheld micro-drift, a focus hunt that settles, a highlight clipping as the camera turns, fabric and hair lagging the body, breath moving the chest, a foot adjusting for balance, motion blur on the fastest-moving hand
- **Skin:** visible pores, fine lines, uneven tone, stubble, flyaway hairs, sweat sheen at the hairline
- **Fabric:** wrinkles at the elbow, pilling, a loose thread, a collar sitting slightly wrong
- **Surfaces:** fingerprints, water spots, scuffed edges, chipped paint, oxidised metal, crumbs
- **Optical:** one blown highlight, chromatic fringing, sensor noise in the shadows, a smudge on the lens, grain that lifts in shadow
- **Environmental:** cable clutter, a coffee cup out of place, a wear pattern on the floor, a sticker peeling off a panel

### Punctum (block 10 — exactly one)

Not a flaw — a fact with a history. A child's drawing taped inside a service panel · a wedding ring worn over a work glove · a name scratched into a tool handle · a birthday card still standing on the shelf in March. It should be describable to someone else in one sentence, and it should be the thing they remember.

### Sound (block 11)

Veo 3.1 and Sora 2 generate audio. Three parts:

- **Ambient bed** — the room's own noise: extractor fan, traffic through glass, wind in dry grass, fluorescent hum, distant conversation
- **One foley event synced to the beat** — the printer chattering, a latch clicking, a bottle set down, footsteps stopping. One. It is what makes the picture and the sound feel like the same recording
- **Dialogue or explicit silence** — one line, under ten words, in quotes, attributed ("he says, quietly: '...'"). Longer lines desync from the mouth. If there is none, write "no dialogue, no music" — models fill silence with stock score if you leave it open

### Palette & grade (block 12)

Name the **relationship** first, then the tones. Complementary (warm subject, cool ground) · analogous · near-monochrome with one saturated break · split-tone (cool shadows, warm highlights) · muted with a single accent.

Starting points: Industrial — brushed metal, neutral grey, safety yellow, navy workwear, warm skin · Domestic morning — warm oak, cream linen, pale sky blue, brass · Clinical — cool white, stainless, pale mint · Night urban — sodium orange, deep cyan shadow, wet asphalt black, neon magenta.

Film stocks and grades: `looks.md` §3.

---

## Negative Prompts

Veo and Runway take a **separate negative field** — `generate.sh --negative`. Two rules:

1. **Describe what you do not want, do not phrase it as a command.** "no birds" can summon birds; "birds, flying wildlife" reliably suppresses them. The script's default is already phrased this way.
2. **Never delete the text clause.** `subtitles, captions, burned-in text, watermark` is in the default because Veo burns in captions unprompted, especially when block 11 contains dialogue. It is the single most common ruined render.

Add to the default rather than replacing it when a scene invites a specific failure — `--negative "$(cat default) , rain, wet ground"`.

## Scene Adaptations

| Scene type | Swap block 8 (Subject truth) for | Emphasise |
|---|---|---|
| Product | Materials & surfaces: substrate, finish, micro-texture, edge wear | Slow orbit or macro push, controlled reflection travel, contact shadow, f/8 |
| Architecture / interior | Materials: flooring, wall finish, fixture metal, textile | Locked-off or slow lateral dolly, corrected verticals, dusk balance, occupied clutter |
| Food | Plating & serviceware: ceramic glaze, linen, utensil metal | Steam, a pour or a cut as the beat, side light, 100mm, no camera move |
| Landscape | Terrain & vegetation | Weather as the event, atmospheric layers, locked frame, very slow push |
| Portrait / testimonial | Keep clothing; add fit, condition, drape | Catchlights, 85mm, one key plus fill, the gaze target, dialogue in block 11 |
| Action | Keep clothing; add what they carry | 1/96s shutter, handheld, motion budget spent entirely on the subject |

## Continuity Across Shots

A sequence is several generations cut together, never one prompt. To keep shots in the same world:

1. Freeze blocks 4, 5 and 12 (or one preset from `looks.md`) into `style.txt`.
2. Write only blocks 1, 2, 3, 6, 7, 8, 9, 10, 11 per shot into `shot-N.txt`.
3. `cat style.txt shot-N.txt > prompt-N.txt` before each generation.
4. Better still: generate the **last frame** of shot N as a still, and pass it as `--image` to shot N+1. That carries wardrobe, set dressing and grade across the cut in a way no prompt can.

Faces will still drift between generations. No prompt fixes that; it needs reference-image conditioning, which is a different endpoint than the one wired into `generate.sh`.

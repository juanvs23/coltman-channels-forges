# Cinematic Video — an agent skill

> Generate **live-action cinematic video** — not an animated photo that wobbles for eight seconds —
> via a 12-block shot contract, the one-shot "Iron Law", and a multi-provider generator with a
> draft → watch → fix loop.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Agent Skill](https://img.shields.io/badge/type-agent%20skill-6E56CF.svg)](./SKILL.md)
[![Works with Claude Code](https://img.shields.io/badge/works%20with-Claude%20Code-D97757.svg)](https://claude.com/claude-code)

This is a **skill for AI coding agents** (Claude Code, Codex, Cursor, Gemini CLI, OpenCode, and
anything that reads an `AGENTS.md` / `SKILL.md`). It teaches the agent *how a cinematographer thinks*
so that "make a video of X" produces a real shot with a beginning and an end — then hands it a
script that routes the finished prompt to the best video model available on your API keys
(Veo 3.1, Sora 2, or Runway), and a tool to actually *watch* the result.

---

## Why it exists

A photograph is an instant. A shot is a **change**. The prompt that makes a beautiful still makes a
dead video — a gorgeous tableau that resolves nothing. What separates a shot from an animated photo
is that the frame at `0:00` and the frame at the end are *different*, and that difference is the point.

The skill is built on three axes:

- **Truth** — would a camera have recorded this?
- **Merit** — is this worth watching?
- **Time** — does something *change*, and is the change the reason the shot exists? *(This is what
  these models get wrong on their own: asked for "a chef cooking", they produce a person stirring
  forever, hands melting, nothing at stake.)*

### The Iron Law

> **One shot. One camera move. One light idea. One event.**

No cuts, no montage, no "then". A generation is a single continuous take. **Motion budget:** three
things can move — the camera, the subject, the environment — so pick *two*. The moment a prompt
implies a second angle, the model morphs between them, and morphing is the one artifact that cannot
be graded out.

## What's in the box

| File | Purpose |
|---|---|
| `SKILL.md` | The skill itself — philosophy, the Iron Law, the 12-block shot contract, workflow, and a mistakes table. This is what the agent reads. |
| `generate.sh` | Sends a finished prompt to the cheapest capable video model, polls the async job, and saves the MP4 + a `.prompt.txt` sidecar. Handles fallback, per-model clamping, and cost estimates. |
| `frames.sh` | You can't read an `.mp4` — this extracts a contact sheet + individual frames and auto-flags hard cuts and dead-static footage. |
| `references/craft.md` | Vocabulary banks, the camera-move library, and a full worked example. |
| `references/looks.md` | Presets, DP references, film stocks, and clichés to avoid. |
| `references/critique.md` | The frame-extraction scoring rubric. |
| `references/providers.md` | Model matrix, hard limits, costs, and failure modes for Veo / Sora / Runway. |
| `install-everywhere.sh` | Wires the skill into every agent on your machine from one canonical copy. |

## The 12-block shot contract (at a glance)

One or two sentences per block, in order. Full detail lives in `SKILL.md`.

1. **Shot** — format, shot size, subject, camera position
2. **Beat** — the change across the clip: head → *turn* → tail *(no turn = animated photo)*
3. **Camera move** — type, **motivation**, speed, easing, what it reveals *(or locked off)*
4. **Lens & rendering** — focal length, aperture, 180° shutter, focus behaviour, grain/halation
5. **Light** — hour/season/weather, sources, key-to-fill ratio, and how light changes mid-shot
6. **Composition & blocking** — layers, subject separation, where the subject sits head vs. tail
7. **Environment & atmosphere** — real objects across three planes, plus the *moving* environment
8. **Subject truth** — garments, human physics, and how the weight shifts during the move
9. **Imperfections** — 5+ flaws, ≥2 motion-specific *(never skip — this is what stops it reading as CGI)*
10. **Punctum** — one small, faintly irrational detail that makes this shot *this* shot
11. **Sound** — ambient bed, one foley event synced to the beat, and dialogue *or* explicit silence
12. **Palette, grade & reference** — a colour *relationship*, a named stock, the tradition it belongs to

## Requirements

- **`curl`**, **`jq`** (`brew install jq`), and **`ffmpeg`** (`brew install ffmpeg`, for `frames.sh`)
- At least one video-model API key exported in your shell:
  - `GEMINI_API_KEY` — for **Veo 3.1** (`fast` draft tier + `veo` finisher, native audio)
  - `OPENAI_API_KEY` — for **Sora 2** (`sora` / `sora-pro`, strong physics, text-to-video only)
  - `RUNWAY_API_KEY` — for **Runway** `gen4_turbo` (silent image-to-video fallback)

No key? The skill still works — the agent produces the finished shot prompt as the deliverable.

## Install as an agent skill

The included installer keeps **one canonical copy** and points every agent at it. Clone into the
canonical location and run it:

```bash
git clone https://github.com/olegspiridonovdev-spec/cinematic-video-skill.git \
  ~/.agents/skills/cinematic-video

~/.agents/skills/cinematic-video/install-everywhere.sh      # wire into every agent
# ~/.agents/skills/cinematic-video/install-everywhere.sh --remove   # to undo
```

That links it into Claude Code (`~/.claude/skills`), puts `cinematic-video` on your `PATH`, and adds
a pointer block to `AGENTS.md` / `GEMINI.md` / Cursor rules. **Claude Code / OpenCode users** can
skip the installer — dropping this folder into `~/.claude/skills/cinematic-video` is enough for
native discovery.

## Use the generator directly

```bash
# 1. Put a finished shot prompt in a file (see references/craft.md).
# 2. Draft ONCE on the cheap tier (video drafts are dollars, not cents):
~/.agents/skills/cinematic-video/generate.sh \
  --prompt-file /path/to/prompt.txt --slug rooftop-technician \
  --aspect 16:9 --duration 8 --model fast

# 3. WATCH it — you cannot read an mp4:
~/.agents/skills/cinematic-video/frames.sh ~/Downloads/video-rooftop-technician-*.mp4

# 4. Fix one thing, then finish at quality:
~/.agents/skills/cinematic-video/generate.sh \
  --prompt-file /path/to/prompt.txt --slug rooftop-technician \
  --model veo --resolution 1080p --duration 8
```

| Flag | Values | Default |
|---|---|---|
| `--model` | `auto` · `fast` · `lite` · `veo` · `sora` · `sora-pro` · `runway` · exact id | `auto` (cheapest capable first) |
| `--aspect` | `16:9` · `9:16` | `16:9` |
| `--duration` | `4 6 8 10 12` (clamped per model) | `8` |
| `--resolution` | `720p` · `1080p` (1080p is 16:9 only) | `720p` |
| `--image` | first-frame image for image-to-video (Path B) | — |
| `--negative` | negative prompt (a sane default is preset) | — |
| `--dry-run` | resolve the chain + print the cost estimate, spend nothing | — |

Run `generate.sh --help` for the full list. **8 seconds is one beat, not three** — ask for a second
event and you get a morph. For a hero shot, make the still first with the companion skill below, then
animate the frame you've already approved.

## Related

- **[photoreal-image-skill](https://github.com/olegspiridonovdev-spec/photoreal-image-skill)** — the
  still-image counterpart: photorealistic frames from Nano Banana Pro / GPT-Image, with a 10-block
  prompt contract. The recommended first step for any hero shot (`--image`).

## License

[MIT](./LICENSE) © 2026 Oleg Spiridonov. Contributions and issues welcome.

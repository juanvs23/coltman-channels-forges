# E2E · a real render, chapter 2 hook

## What this run proves

That the segmented narration becomes a real video file with real audio and real
imagery, produced by the project's own tools on this machine. Not a contract,
not a plan: an MP4.

## Date

2026-12-04.

## Scope

The hook's first paragraph — 6 beats, 203 words — from
`tests/e2e/speaker-frontier-cap2/evidence/segmented-cap2.yaml`. Not the whole
chapter. A full 20-minute episode is a separate, longer run.

## Measurements, verified on the files

| Stage | Result |
| --- | --- |
| **Audio** | `hook-super-m5.wav` — **65.300 s**, 6.27 MB, one paragraph, voice `super-m5`. 203 words in 65.3 s = **187 wpm** |
| **Image** | `hook-sala-fria.png` — 1536×864, 8 steps, seed 249375369, **33.4 s** of generation, 2.12 MB |
| **Composition check** | `Check passed` — 5/5 text checks WCAG AA, 0 audio errors, 0 motion errors, 6 `dead_stretch` warnings (static subtitles) |
| **Video** | `renders/hook-audio_2026-12-04_18-15-02.mp4` — **66.700 s**, 1920×1080 h264, AAC 48 kHz stereo, 9.09 MB, 2,001 frames, hardware GPU, **rendered in 43.8 s** |

Wall time from the first engine start to the finished MP4: about 18 minutes,
including model load, warm-up, one image and the render.

## Failures and limitations, recorded rather than hidden

1. **Subtitle timings are estimated, not measured.** Each beat's on-screen
   interval is proportional to its word count. The assembler's contract requires
   the scene track to be built against measured audio, so this render does not
   satisfy that clause. Per-line measured audio is the missing step.
2. **GSAP was fetched from a CDN.** `workers/render.md` requires libraries to be
   inlined, never fetched, and everything visible to be a function of timeline
   time. This composition fetched `gsap.min.js` from jsdelivr, so determinism
   holds only while that URL answers. Inlining is a debt, not a fix applied here.
3. **The voice does not match the channel profile.** The profile declares
   `narrator.voice: lucia_grave`; this render used `super-m5`, the voice the
   measured pipeline ratified earlier. Which of the two is the channel's voice is
   unresolved and needs the operator's word.
4. **Six `dead_stretch` warnings** stand: nothing on screen changes for 8–12 s at
   a time. Static subtitles on a still image are the cause, and the tool's own
   recommendation (`data-hold`) was not applied.
5. **The image prompt was used as written, in Spanish**, from the writer's visual
   sheets. Whether the image service wants English prompts for its models was not
   tested; the still rendered and is in the evidence folder.

## Evidence

Gitignored, per rule 11.

- `evidence/audio-hook.yaml` — the one-paragraph input.
- `evidence/hook-super-m5.wav` — the narration.
- `evidence/hook-sala-fria.png` — the still.
- `evidence/hook-audio/` — the HyperFrames composition and the MP4.
- `evidence/frame-5s.png` — a frame extracted at 5 s.
- `evidence/voice-run.log`, `image-run.log`, `images-start.log` — the tool logs.
</content>
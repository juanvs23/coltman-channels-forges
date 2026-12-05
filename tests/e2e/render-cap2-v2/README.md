# E2E · the re-render with the four fixes, chapter 2 hook

## What this run proves

The four defects the operator found in `tests/e2e/render-cap2/` are fixed, each
verified by measurement rather than by assertion.

## Date

2026-12-05.

## Scope

The hook's first three paragraphs, from the narration the **corrected** brief
produced (`tests/e2e/brief-corregido-cap2/`), not the previous report-like prose.

## The four fixes, and how each was verified

| Defect found | Fix applied | Verification |
| --- | --- | --- |
| **Flat voice, no separation** | Audio rendered **per paragraph** (3 calls), then the authored silences **concatenated** between them. The first render had grouped six beats into one paragraph, which deleted every pause. | `silencedetect` on the final MP4's audio: **two pauses**, 20.87–22.01 s (1.14 s) and 34.75–36.04 s (1.29 s), at the paragraph joints. `volumedetect` inside a pause: **−91.0 dB** (digital silence), against −15.7 dB mean in speech |
| **One image for the whole clip** | **Three stills**, one per paragraph, each from the visual sheets with a different framing (detail of the table, the cold room, the notary's face in candlelight) | Frames extracted at 5 s and 25 s are **different scenes**, matching the paragraphs. Both were inspected visually |
| **Anachronistic image** | Prompts rebuilt from the scene's own material (the pliego and dry quill, the open door to the cold, the tallow candle) | Frames show the goose quill and the queue with hats in hand; no modern objects, no electric light. The earlier prompt's own contradiction (a glass-paned window when the brief asked for none) is not repeated |
| **Subtitles duplicating the narration** | **No text on screen** — imagery and voice only | The composition carries three `img` clips and one `audio` element and no text nodes |

## Measurements

- Audio clips: p1 21.1 s, p2 13.1 s, p3 9.2 s; concatenated with two authored
  pauses of 0.9 s → **45.2 s total**.
- Images: three stills at 1536×864, 8 steps, **25.1 s / 23.5 s / 22.9 s** of
  generation.
- Composition check: **passed** (3 `dead_stretch` warnings, 0 audio errors).
- **Video: `comp_2026-12-05_09-00-54.mp4` — 45.200 s, 1920×1080 h264, AAC 48 kHz
  stereo, 6.86 MB, rendered in 43.8 s.**

## Still outstanding, honestly

- This is the **hook only**, 45.2 s. The full chapter is ~20 minutes over 8
  scenes and needs the same treatment per scene.
- The channel profile declares `narrator.voice: lucia_grave`; this render uses
  `super-m5`. Unresolved, and the operator's decision.
- GSAP is still fetched from a CDN, which `workers/render.md` forbids; inlining
  remains a debt.

## Evidence

Gitignored, per rule 11.

- `evidence/audio-p{1,2,3}.yaml`, `evidence/p{1,2,3}-super-m5.wav`
- `evidence/hook-v2-con-silencios.wav` — the concatenated narration with pauses
- `evidence/escena-{1,2,3}.png`
- `evidence/comp/` — the composition and the MP4
- `evidence/frame-5s.png`, `frame-25s.png`
</content>
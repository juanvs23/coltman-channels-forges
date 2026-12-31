# Visual Register — Desde el Inmaterium

Layer 3 of the 4-layer visual stack (mirror of `voice-register.md`).
Loaded by `tools/compile_visual_prompts.py` for every episode image plan.

## Core Identity (Non-Negotiable)
- **Base style (`profile.yaml`):** `dark-fantasy-animated` (clean crisp ink outlines, painterly cel-shading, gothic illustrated still — matching `branding/inquisidor-biblioteca-v1.jpg` and `v2.jpg`).
- **Channel palette (`branding/brand.yaml`):** void `#0A0A0A`, obsidian `#141210`, iron `#1E1B18`, parchment `#E6D8B5`, bone `#F2E8D5`, auric gold `#D4AF37`, brass `#8A6A2F`, wax seal `#7A1F1C`, verdigris `#5D7F73`.
- **Lighting & mood:** deep chiaroscuro, warm flickering candlelight against cold obsidian/iron shadows, solemn mythic scale.
- **No-go list:** no generic photorealistic AI stock look, no bright cartoon/anime colors, no text, no watermarks, no corner signatures, no official Games Workshop logos.

## Recurring Host Anchor — El Bibliotecario
- **Reference assets (already approved):**
  - `branding/inquisidor-biblioteca-v1.jpg` (seated writing with quill by candlelight)
  - `branding/inquisidor-biblioteca-v2.jpg` (standing at wooden lectern with scroll)
  - `branding/inquisidor-fullbody-v1.jpg` (full-body costume turnaround)
- **Fixed visual traits:** weathered older inquisitor-chronicler, crimson hooded robe with gold filigree trim, brass ocular monocle on a chain, skull-and-iron pendant, red wax purity seals on parchment ribbons, gothic stone archive filled with chained tomes and warm candles.
- **Mandatory placement:** appears in framing beats — **Prólogo**, **each Narrator Intervention (1/2/3)**, and **Epílogo** (minimum 1 host frame per framing movement).

## Visual Pacing & Engine Notes
- **Minimum plate budget:** at least `25` distinct plates per long-form episode, and **max `65 s` per plate** (e.g. a `27 min` video requires **>= 25** plates; a `30 min` video requires **>= 28** plates).
- **Target engine:** Google Flow (or any adapter consuming `compiled-prompts.json`) with `branding/inquisidor-biblioteca-v1.jpg` as style/character reference.

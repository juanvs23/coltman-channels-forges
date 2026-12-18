# Bathory — visual plan (stills, per workers/images.md)

One still per visual intent: the chapter carries 229 `visual{shot}` lines
(228 unique values + 1 repeated family shot), so 229 stills, one per line,
placed on that line's timeline span in the composition.

## Style and direction

- **Style:** `dark-fantasy-animated` (profile `default_style`, operator
  2026-12-15). The style's PROMPT (technique) stays in the catalog; the
  service call carries it as built prompt text because the service has no
  catalog — the adapter (this run) reads the catalog and builds the call.
- **Anchor (law, travels):** "every garment, building, tool and prop in this
  scene belongs exactly to the era described in the scene; all elements are
  faithful to that single time period" — 17th-century Hungary (Csejte/Čachtice,
  1610), no anachronisms.
- **Direction:** `dramatic` (profile) — read into the manifest at composition;
  it decides HOW the shot is built (framing, camera), not the still's look.

## Model and call shape

- **Model:** `moss-dmd-int8` (production entry; klein is the draft entry).
  8 steps (the DMD native count), CFG 3.0 per-entry, default box 1280×720
  (the entry's ceiling and the delivery's SD 720p box). ~41 s/still measured,
  6188 MiB peak. 229 stills ≈ 2.6 h of exclusive GPU.
- **Language:** the shots are Spanish (channel language). MOSS's text encoder
  is Qwen3.5-9B (multilingual), so Spanish prompts are expected to work —
  but this is UNVERIFIED on this host, so a 3-still smoke batch runs first and
  is read back (the operator's eye or my read of the PNGs) before the full
  batch. Fallback if Spanish degrades: translate shots to English, re-smoke.
- **Prompt shape per call:** `<shot>, <style prompt text>, <anchor>`.
- **Seed:** `5300 + line index` (auditable, one seed per line).
- **Out:** absolute paths under `production/bathory/images/`.
- **No LoRA:** the no-LoRA CFG 3.0 path is the measured quality
  configuration; the realism LoRA is an option for character close-ups only
  if the smoke batch shows soft skin (not planned).

## Policy guard (the channel's law, at the image socket)

Aftermath and atmosphere, never the act; no gore, no method, no instrument,
no wound detail, no sexual content. The shots are already written inside this
law (the writer's aftermath-not-act discipline); the generator adds nothing —
`prompt` = shot + style + anchor, and the shot may not introduce a fact the
narration does not carry (workers/images.md sheets law). If a still comes out
crossing the line (the model inventing gore the shot did not ask for), that
still is re-rolled with a different seed or the shot is tightened — never
shipped.

## Batch structure

- `production/bathory/images/line-<NNN>.png` — one file per line (1-based).
- `production/bathory/images/manifest.json` — line → {shot, seed, prompt,
  render_s, model, size} from the service's `--json` answers.
- Generator: `production/bathory/images/generate_images.py` (coltman
  lifecycle: start --model moss-dmd-int8 → generate × 229 → stop; one
  request at a time; exit 4 = server down, never auto-retry).
- GPU exclusive with music: this runs AFTER the music cues finish.

## Smoke batch (first 3 calls, before the full batch)

- line 1 (prologue hook — castle at night), line 100 (act 2), line 200
  (act 3/epilogue): three different acts, three different lighting moods.
- Read the PNGs back; check era fidelity (anchor), no gore, the style's look
  (cel-shading, chiaroscuro, slate blue/teal + orange rim).
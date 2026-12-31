# sfx — shared sound-effects catalog and mixer

**Assets:** `assets/sfx/` (19 curated MP3 files + `manifest.json` + `CREDITS.md`, Pixabay Content License — free commercial and non-commercial use without attribution required).
**Rules catalog:** `catalogs/sfx/<name>.yaml` (one file per sound, readable via `python3 tools/load.py sfx <name>`; zero tool/model names).
**Mixer:** `python3 tools/sfx_mix.py --base <wav> --cues <yaml|json> --out <wav> [--catalog assets/sfx/manifest.json] [--ceiling-db -1.0]`

## How any channel uses it

1. Keep the audio files **once** in `assets/sfx/` — never duplicate MP3 files inside individual channel folders.
2. Each channel declares only its own semantic mapping in `channels/<id>/assets/sfx/sfx-map.yaml` (e.g. `mito_card_in -> pop`, `dato_reveal_ping -> ping`, `verdict_verificado -> chime`) with its own taste/volume bounds.
3. For each episode, build a cue list (`cues.yaml` or `cues.json`) with `{name, at_s, volume?, offset_s?}` and run `tools/sfx_mix.py` on top of the narration or voice+music mix.

## Standing guarantees

- Unknown cue names, missing audio files, volumes outside `(0, 0.6]`, negative `at_s`, above-zero `--ceiling-db`, and output paths overwriting an input refuse nonzero and write nothing.
- Output stays stereo at the requested sample rate (default `48000 Hz`) with `duration=first` and a -1.0 dB limiter (`normalize=0`, so the base voice+music balance is untouched).
- Restraint rule for spoken video: keep SFX under the voice (`0.15–0.28` typical; ceiling `0.6`) and sparse enough that speech stays clear.

## Provenance

Copied once from the repository's bundled media library (see `PROVENANCE.md` and `assets/sfx/CREDITS.md`).

## The port

Any replacement resolves a cue name to an audio file + duration + recommended volume, mixes ordered timed cues onto a base track without changing the base track's duration, and refuses unknown names or missing assets loudly.

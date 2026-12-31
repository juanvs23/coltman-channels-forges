# SFX Credits

All sound effects in this directory are sourced from [Pixabay](https://pixabay.com/sound-effects/) and used under the [Pixabay Content License](https://pixabay.com/service/license-summary/).

The Pixabay license allows free use for commercial and non-commercial purposes without attribution, but attribution is appreciated and given here for transparency.

## Files

The following `.mp3` files are bundled with this skill:

- `chime.mp3`
- `click.mp3` / `click-soft.mp3`
- `error.mp3`
- `glitch-1.mp3` / `glitch-2.mp3` / `glitch-3.mp3`
- `impact-bass-1.mp3` / `impact-bass-2.mp3`
- `key-press.mp3`
- `notification.mp3`
- `ping.mp3`
- `pop.mp3`
- `riser.mp3`
- `sparkle.mp3`
- `typing.mp3`
- `whoosh.mp3` / `whoosh-short.mp3` / `whoosh-cinematic.mp3`

See `manifest.json` for per-file metadata (duration, energy character, recommended use).

## Real Foley Promoted via `tools/sfx-tagger` (`AST + CLAP`, Mixkit Free SFX)

Selected semantically from `agentic-channel-system/core/assets/library/SFX/` (Mixkit Free Sound Effects License — commercial use in videos allowed without attribution, no standalone pack redistribution) and converted to `48 kHz` mono MP3:

- `quake-rumble.mp3` ← Mixkit `war__461.mp3` (trimmed `4.2 s` w/ fades; CLAP `0.575`, AST `Eruption 0.34`, `96%` `<250 Hz`)
- `wood-creak.mp3` ← Mixkit `church__187.mp3` (trimmed `2.4 s` w/ fades; CLAP `0.405`, AST `Door 0.25, Slam 0.10, Sliding door 0.07`)
- `object-crash.mp3` ← Mixkit `transport__2757.mp3` (`1.3 s`; CLAP `0.532`, AST `Bang 0.73, Smash/crash 0.07`)
- `glass-break.mp3` ← Mixkit `sword__2790.mp3` (`1.1 s`; CLAP `0.611`, AST `Breaking 0.81, Chink/clink 0.14, Glass 0.12`)

## Locally Synthesized Procedural Foley (CC0 / Own)

- `fall-whistle.mp3` (`1.10 s`, descending cartoon slide whistle `1620→270 Hz`; CLAP `0.627`, kept as top match over Mixkit library)

## License

All files are distributed under the [Pixabay Content License](https://pixabay.com/service/license-summary/), which permits:

- Commercial and non-commercial use
- Modification and remixing
- Redistribution as part of derivative works (such as videos rendered with HyperFrames)

without any attribution requirement.

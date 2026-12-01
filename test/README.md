# test

Evidence from media experiments: voice auditions, tempo probes, render tests.

This is **not** the code test suite. That lives in `../tests/` (pytest).

## Layout

| Path | What it holds |
| --- | --- |
| `voz/ab-final/` | First A/B of five catalog voices on the episode opening, with real pauses. |
| `voz/pruebas/` | Tempo and emotion probes that established `speed` is an instruction, not a rate control. |
| `voz/emocion/` | Six samples: `lucia-grave` / `alex-grave` / `elizabeth` × neutral / strong, same text. |
| `coste-memoria-15/` | Fifteen-minute reference workspace: narration, music bed, 18 stills, `shots.tsv`. |
| `hyperframes/` | HyperFrames project tests (`smoke`, `estudio-ia-local`). |

## Policy

Media (`*.wav`, `*.mp3`, `*.mp4`, `*.png`) is gitignored. The YAML scripts and
TSV plans are kept: they are the part that reproduces the experiment, and the
media can always be rendered again from them.

A test folder is disposable by design. If an experiment graduates into an
episode, its script moves to `../channels/<channel>/assets/guion/`.

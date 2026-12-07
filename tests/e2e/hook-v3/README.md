# E2E · the chapter-2 hook rewritten under the new rules

## What this run proves

That the hook can carry the brief's facts, stay inside the breathing rules and be
read at the design pace through the real chain: lines, `tools/narration_lint.py`,
`tools/guion.py`, voice-forge with `tempo`. It does **not** prove the hook is good:
nobody has listened to it, and the writing is a draft for the operator's ear.

## Date

2026-12-07.

## What changed from the hook that was rendered before

| | Hook of `render-cap2-v2` | This hook |
| --- | --- | --- |
| Facts of the brief's first block used | 1 of 4 (the year) | **all 4** |
| Sentences over 22 words | 3 (27, 36, 38) | **0** |
| Lines of 12+ words with no mark inside | the paragraphs ran 63, 45 and 31 words | **0** |
| Reads at | 194 wpm | 171 wpm untouched, **137 with `tempo 0.82`** |
| Written silences used | 2 gaps of 0.9 s between paragraphs | 7 lines, 6.8 s of authored silence |
| Linter | 3 violations | **0 violations** |

The four facts, each as the brief marks it (`channels/pasado-oscuro/assets/guion/
cap2-brief-completo.md`, block P1): `c1` in 1610 the palatine Thurzó opened the
investigation by order of the king of Hungary (DOCUMENTADO); `c2` the notaries took
almost three hundred declarations in the villages around Elisabeth's properties
(DOCUMENTADO); `c3` most had seen nothing and repeated what had reached them
(DOCUMENTADO); `c4` "no consta" a single complaint before 1610 (DESCONOCIDO, said as
exactly that). The scene material is the brief's permitted list: the big house in a
nameless village, the open door, the dry pen, the thick ink warmed by the hand, the
hat in the fist of the man waiting on his feet.

## The text (`evidence/segmented-hook-v3.yaml`)

1. En 1610, por orden del rey de Hungría, el palatino György Thurzó abre la investigación.
2. En una casa grande, de un pueblo sin nombre, con la puerta abierta al frío, el notario apoya un pliego.
3. Toma la pluma, seca, y espera a que la tinta, espesa, se suelte con el calor de la mano.
4. Delante de él, de pie, con el sombrero en el puño, espera un hombre.
5. Los notarios toman casi trescientas declaraciones, en los pueblos que rodean las propiedades de Elisabeth.
6. La mayoría no vio nada, y repite lo que le ha llegado.
7. Pero no consta una sola queja, presentada ante ninguna autoridad, antes de 1610.

Choices made, so they can be argued with: the fact comes **first** (the craft asks for
it in the first two sentences); the figure is held by hands that write ("los
notarios toman"), as `craft/dramatisation.md` now says; the open contradiction is the
brief's own (three hundred declarations, none a complaint) and is left unclosed, not
explained; nothing says "no one complained" (that would affirm what the brief holds
as unknown), only "no consta"; the notary stays nameless; no sentence promises what
the episode will prove.

## Measurements

| File | words/min | duration | rendered in |
| --- | --- | --- | --- |
| `gancho_t100.wav` (`tempo` untouched) | 171 | 45.1 s | 14.2 s |
| `gancho_t082.wav` (`tempo 0.82`) | **137** | 54.4 s | 15.6 s |
| `gancho_t072.wav` (`tempo 0.72`) | 120 | 61.3 s | 15.7 s |
| the old hook | 194 | 45.2 s | — |

The punctuation alone took 194 to 171 wpm (about 12%, as measured in
`tests/e2e/voice-model/`); `tempo` did the rest. The written silences are not
stretched.

## Not measured, honestly

- Whether it sounds better, or whether the commas are where a person would breathe:
  that is for the operator's ear. The WAVs are in `/mnt/1TB/IA/voice-forge/out/hook-v3/`.
- No emotion was sent: that lever is still unlistened (`tests/e2e/voice-emotion/`).
- The hook was written by the driver following the `screenwriter` craft, not by a
  separate writer agent run, and `retention` has not judged it.
- Seven lines is a hook, not a chapter: the other 159 lines of the chapter still
  fail the linter (51 sentences over the ceiling, 11 lines with no mark).

## Evidence

- `evidence/segmented-hook-v3.yaml` — the seven lines in the segmenter's format.
- The scripts and WAVs: `/mnt/1TB/IA/voice-forge/out/hook-v3/`.

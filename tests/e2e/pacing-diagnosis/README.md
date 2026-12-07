# Diagnosis · "the video sounds rushed, has no narrative spaces and no emotion, and the narration is pure prose with null content"

## What this is

The operator's complaint about the chapter-2 hook, taken apart with measurements.
Four separate causes, in four different places of the chain. Nothing here fixes
them: it says where each one lives and what each fix would cost.

## Date

2026-12-07. Data: `tests/e2e/render-cap2-v2/` (the real render) and
`tests/e2e/segmenter-cap2/` (the real segmentation), plus new renders on the CUDA
backend. Nothing was listened to by the author: the samples are for the operator.

## 1. "Rushed" — the voice speaks at 192–196 words per minute

| Measure | Value |
| --- | --- |
| The real hook, three paragraphs | 139 words in 43.4 s of speech = **192 wpm** (179, 206, 202) |
| The chapter's design pace (3021 words in 22 min) | **137 wpm** |
| 14 real lines rendered line by line | 322 words, 99.4 s of speech = **194 wpm** |

It is the engine's own rate, not a consequence of rendering whole paragraphs.
What does **not** slow it (one paragraph, 31 words, base 196 wpm):

| Tried | Result |
| --- | --- |
| `speed` 0.85 | no change (see `tests/e2e/voice-emotion/`) |
| `speed` 1.15 | slower, not faster |
| a hint "narra muy despacio, con voz baja y pausada" | 10.4 s against 10.0 s (+4%) |
| a hint "habla lentamente, deteniéndote en cada coma…" | 10.1 s (+1%) |
| a hint "voz grave, lenta y solemne… sin prisa" | 10.3 s (+3%) |

What **does**: time-stretching the rendered audio. `ffmpeg` `atempo` and
`rubberband` (formant preserved) at `0.70` gave **137 wpm**, at `0.75` **147 wpm**
(`/mnt/1TB/IA/voice-forge/out/pacing-ab/stretch_*.wav`). Whether it sounds natural
is not known; that is for ears.

## 2. "No narrative spaces" — the render threw away the written silences

- The segmentation wrote **166 lines with a median pause of 0.7 s, 140.4 s of
  silence** (10.6% of the chapter). The real render used none of it: it sent each
  paragraph as one line with `pause_after_ms: 0` and glued three paragraphs with
  **two pauses of 0.9 s** (4% silence).
- The reason on record was the "6.9 s silence on short texts" defect, which made
  per-sentence rendering unsafe. **It did not reproduce**: 14 real lines of 12–36
  words gave 23 silences, the longest 1.32 s; 6 lines of 1–7 words gave 6 silences,
  the longest 1.28 s. (Two tests, not a proof it is fixed.)
- The sentences themselves are long: **27 to 38 words** in the hook, against the
  craft's own air test ("if you run out of breath…", `craft/prose.md`). A pause
  between sentences cannot give a 36-word sentence a breathing point; at the
  design pace it would run about 16 s.

Samples: `lineas14.wav` (14 real lines, real pauses, as rendered, 194 wpm) and
`lineas14_ritmo140.wav` (the same stretched to 140 wpm, pauses stretched with it).

## 3. "No emotion" — none was ever sent

The three scripts of the real render contain no `emotion` and no `speed`. The
controls exist and the effect measured is small (`tests/e2e/voice-emotion/`);
whether any emotion is audible is unknown.

## 4. "Pure prose, null content" — the facts were in the brief and not in the text

The brief's first block (`## P1 · El expediente`) offered documented facts: in
1610 the palatine Thurzó opened the investigation by order of the king; the
notaries took almost three hundred declarations; most had seen nothing and
repeated what had reached them; and **no complaint is on record before 1610**.
The narrated hook says: a village with "no name this story needs", "someone" laid
a sheet on a table, a dry pen, thick ink, a cold room, a tallow candle, a notary
writing. It uses **one** of those facts, the year.

| Measure | Value |
| --- | --- |
| Hook lines carrying a rigid fact | **2 of 24 (8%)** |
| The chapter | 61 of 166 (37%) |
| The craft's rule for the hook | "one concrete unresolved particular: an image, a **number**, a **contradiction** the viewer cannot close" (`craft/scenes.md`) |

The brief's contradiction (three hundred declarations, nobody had complained) was
available and unused. The text is the brief's *permitted scene material* narrated
as atmosphere; the corrected brief had removed the thesis (`render-cap2-v2`'s first
fix) and the writer filled the hook with scene and no question. The retention gate
was not run on this output, so the rubric's `hook` dimension never judged it.

## Where each fix lives, and what it needs

| Cause | Layer | Fix | Needs |
| --- | --- | --- | --- |
| speaks at ~194 wpm | voice adapter (mastering) | time-stretch to a target pace, e.g. 0.70–0.75 | the operator's ear on the two samples |
| silences thrown away | the render step | render per segmented line with `pause_after_ms` (via `tools/guion.py`) | nothing: verified viable |
| sentences too long | writer craft | an oral sentence ceiling the segmenter or a lint refuses (`PROSE-LINT`) | a number the operator chooses |
| no emotion | voice adapter | try `hint` and axes per scene | listening |
| content null | writer craft and the hook's brief | the hook must carry a located fact or contradiction from the brief, and retention must run on the hook | a rule change in `agents/screenwriter` and a rewritten hook |

## Evidence

- `evidence/lineas14.yaml`, `cortas.yaml`, `H1-despacio.yaml`, `H2-silencios.yaml`,
  `H3-grave.yaml` — the scripts sent.
- `evidence/pace.py` — words per minute of a WAV.
- The WAVs stay in `/mnt/1TB/IA/voice-forge/out/pacing-ab/`.

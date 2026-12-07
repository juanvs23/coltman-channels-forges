# E2E · emotion and speed in the voice socket, measured on one real paragraph

## What this run proves

Whether voice-forge's per-line `emotion` and `speed` change the narration, by how
much, and what they cannot be trusted for. It does **not** prove that a variant
*sounds* better: no one listened to these files yet.

## Date

2026-12-07.

## Scope

One 31-word paragraph (the third paragraph of the chapter-2 hook), voice
`lucia-grave`, the CUDA backend, seven renders of 3.5–4.8 s each. The paragraph
and the voice are the ones the real render used; that render sent **no** `emotion`
and **no** `speed` (0 occurrences in `render-cap2-v2/evidence/audio-p*.yaml`), so
the flat voice the operator found there was never tried against these controls.

## What the controls are (read in voice-forge's code, `audiocpp_cli.py`)

Emotion axes (`happy angry sad afraid disgusted melancholic surprised calm`, 0 to
1), the free-text `hint` and `speed` are composed into **one Spanish sentence**
the model is asked to follow, for example "claramente melancólico, levemente
aterrado, ritmo lento y pausado, <hint>". Three consequences:

- `speed` is not a time-stretch: below 0.92 it adds "ritmo lento y pausado", above
  1.08 "ritmo rápido", in between nothing.
- The global `intensity` is not read by this adapter; strength lives in the words
  ("levemente", "claramente", "intensamente").
- The free-text `hint` **is** a field for the channel's `narrator.instruct`. An
  earlier note in `workers/voice.md` said there was none; it was wrong.

## The variants (`evidence/guiones/`)

| Variant | Sent |
| --- | --- |
| A-base, A2-base-repeat | nothing (the repeat measures the model's own run-to-run noise) |
| B-instruct | the channel's `narrator.instruct` as the hint |
| C-ejes | `melancholic 0.6, afraid 0.3` (the channel's moods: somber, tense) |
| D-lento | `speed 0.85` |
| E-rapido | `speed 1.15` |
| F-combinado | the axes, the hint and `speed 0.9` |

## Results (`evidence/results.log`, from `evidence/measure.py`)

| Variant | Speech s | Words/s | F0 median Hz | F0 sd Hz | LUFS |
| --- | --- | --- | --- | --- | --- |
| A-base | 9.48 | 3.27 | 137.9 | 44.9 | −15.1 |
| A2-base-repeat | 9.36 | 3.31 | 141.6 | 46.6 | −15.2 |
| B-instruct | 10.00 | 3.10 | 145.5 | 40.1 | −15.4 |
| C-ejes | 9.54 | 3.25 | 137.5 | 39.3 | −14.9 |
| D-lento (0.85) | 9.46 | 3.28 | 152.4 | 36.9 | −15.0 |
| E-rapido (1.15) | 9.78 | 3.17 | 148.8 | 38.0 | −15.0 |
| F-combinado | 10.02 | 3.09 | 140.8 | 37.7 | −15.1 |

**Noise first:** the two base renders differ by 0.12 s of speech, 3.7 Hz of F0
median and 0.1 LUFS. Only differences clearly above that mean anything.

## Findings

1. **`speed` does not control speed.** 0.85 left the pace unchanged (9.46 s against
   9.36–9.48 s) and 1.15 made it *slower* (9.78 s). One paragraph, one run each:
   a measurement, not a proof of every case, but no support for using it.
2. **A hint makes the delivery slower**: B and F took about 6% more speech time
   (10.0 s against 9.4 s), beyond the noise.
3. **Any instruction narrows the pitch variability** by 12–19% (F0 sd 36.9–40.1
   against 44.9–46.6), including the two speed-only variants. Entering the
   freeform path changes the output; these metrics do not tell the instructions'
   content apart. F0 is a crude autocorrelation estimate: read it as relative.
4. **Loudness does not move** (−14.9 to −15.4 LUFS): none of this fixes the hot
   level found on the whole narration (−12.5 LUFS).
5. **The service runs**: the host came up on CUDA, warmed in 0.7 s and rendered a
   10 s line in 3.5–4.8 s.

## What this cannot say, honestly

- Whether "melancólico" *sounds* melancholic or the hint reads better. That needs
  ears: the seven WAVs are in `/mnt/1TB/IA/voice-forge/out/emotion-ab/` (about
  6.7 MB, outside the repository).
- Anything about other voices, other paragraphs, or the 0.92–1.08 dead band.

## Consequence

Use the **hint** and the **axes** as trials once listened to; do not rely on
`speed`. Pace stays in the authored `pause_after_ms` and the paragraph split. If a
slower pace is needed, a time-stretch in mastering is the candidate (unmeasured).
`tools/guion.py` emits none of these yet, on purpose.

## Evidence

- `evidence/guiones/*.yaml` — the seven scripts sent.
- `evidence/measure.py` and `evidence/results.log` — the metrics and their output.
- The WAVs and render logs stay in `/mnt/1TB/IA/voice-forge/out/emotion-ab/`.

# Prueba-capitulo — merged 5-act Báthory chapter (bathory-chapter-video)

Run folder for the complete chapter production: **prologue + Act 1 (context) +
Act 2 (runway) + Act 3 (conflict/payoff) + epilogue (consequences)**, ~27–30
min, staged S1–S7 (scripts → narration → music → images → composition →
render), GPU-serial, each stage verified before the next.

- **Feature:** `bathory-chapter-video` · **Branch:** `feat/bathory-chapter-video`
  (channel-studio local only, no push) · **Date:** 2026-12-16
- **Operator decision (2026-12-16):** complete 5-act chapter; the prologue is
  approved and reused as-is (`../prueba-prologo/`, narration
  `evidence/prologo-limpio.wav`, music direction G pending); the other four
  acts written fresh under the same rules. Full contract:
  `../../../odd/tasks/bathory-chapter-video.md`.
- **Source of truth:** `segmented-capitulo.yaml` — the S2 structural merge of
  the five act files into ONE chapter (226 lines; no prose rewritten; the four
  act transitions carry a 2000 ms boundary pause). Regenerate with
  `merge_chapter.py`. `lines-capitulo.yaml` is the review index; `brief.md`
  holds the S1 size math, locators and ramp validation; `stage_checks.py` is
  the read-only S1 analyst.

This README records the stages as they are delivered. S1–S2: see `brief.md`
and the task file. **S3 (narration) is recorded below.**

## S3 — Full-chapter narration (2026-12-16)

**What it tests:** that the full 226-line chapter narrates to one wav —
reusing the approved prologue where the text is identical, rendering the four
fresh acts through the wired IndexTTS, and joining everything with the
authored `pause_after_ms` (including the act-boundary pauses). Narration only:
no music, no images, no composition, no render.

### Reuse decision (verified, not assumed)

Chapter lines 1–23 were compared line-by-line against
`../prueba-prologo/segmented.yaml`: **text, emotion, music and scene are
identical on all 23 lines**; the only difference is line 23's
`pause_after_ms` (2000 in the chapter vs 600 in the prologue — the authored
prologue→act 1 boundary pause). Decision: **REUSE** the approved
`prologo-limpio.wav` for lines 1–23 and narrate only lines 24–226 (203
lines) fresh. The 2000 ms boundary gap is inserted at the join (the approved
prologue wav ends dry — its join placed no trailing pause after line 23).

The reuse is verified at the bit level: the prologue region of the delivered
file is **byte-identical** to `prologo-limpio.wav` (raw PCM `cmp` clean;
payload sha256 `d3248574…` on both).

### Pipeline (exact commands, all exit 0)

1. `python3 s3_extract_guions.py` — cuts the four act-batch subsets (chapter
   lines 24–74, 75–125, 126–175, 176–226 → 51/51/50/51 lines) out of
   `segmented-capitulo.yaml` and generates each guion with
   `tools/guion.py <subset> pasado-oscuro` (narration → `storyteller-grave`
   through the channel profile + `workers/voice-slugs.yaml`).
2. GPU cycle, engine = wired IndexTTS
   (`VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts`):
   `voice-forge doctor` (indextts `available`, narrator = IndexTTS-2.5 HTTP
   host) → `up` → `warm` (host pid 339171, 5258 MiB) →
   `voice-forge render evidence/s3/guion-<act>.yaml --out
   evidence/s3/fragments-<act> --fragments --trim` per act → `down`.
   GPU snapshots before/after every stage: `evidence/s3/gpu-*.txt`.
3. `python3 s3_combine_manifest.py` — merges the 203 fresh fragments into
   `evidence/s3/manifest-capitulo-nuevos.json` in chapter order, each
   `pause_after_ms` taken from `segmented-capitulo.yaml` lines 24–226
   (text + pause cross-checked against the source of truth per fragment; the
   three internal act-boundary pauses — chapter lines 74, 125, 175 = 2000 ms
   — are in the placed set) and reports per-act wpm.
4. `voice-forge join evidence/s3/manifest-capitulo-nuevos.json --out
   evidence/narracion-actus.wav` — one join, one mastered pass (−18 LUFS
   default, 48 kHz): 203 lines, 1418.496917 s.
5. Assembly — `ffmpeg -f concat -c copy` of `prologo-limpio.wav` +
   `evidence/s3/silence-2000ms.wav` (exactly 2.000000 s, `anullsrc` mono
   48 kHz) + `narracion-actus.wav` → **`evidence/narration-capitulo.wav`**
   (stream copy: both parts stay bit-identical inside the final file).

### Measurements

- **ffprobe:** 1598.191208 s = **26.637 min (26:38.19)**, `pcm_s16le`,
  48000 Hz, 1 channel, 16-bit, 153,426,434 bytes. Duration equals the
  component sum to 6 decimals (177.694292 + 2.000 + 1418.496917).
- **Estimate vs delivered:** brief.md estimate **27.60 min** (segmenter
  formula, 152 wpm, 3,712 words) → delivered 26.637 min = **−3.5%**.
  Precedent: the prologue delivered −2.9% under its estimate. Cause: the
  engine's delivered articulation is **158.6 wpm** against the 152 assumed
  (speech ~4% faster); the authored pauses are materialised exactly. Inside
  the operator's ~27–30 min window; per brief.md, any further spacing/CTA
  adjustment belongs to S2/S7 — the prose is not padded (forbidden).
- **Loudness:** −18.0 LUFS integrated, true peak −1.5 dBFS — identical to the
  prologue (no loudness step at the reuse boundary; both halves mastered at
  the same −18 LUFS target).
- **Boundary gap (prologue → act 1):** the inserted silence is **exactly
  2000.000 ms** (the silence file is exactly 2.000000 s; the same
  `anullsrc -t` construction `join` uses for authored pauses). Measured at
  the −50 dB threshold the silence reads 2.040 s: 6.6 ms of the approved
  prologue tail + 33.6 ms of line 24's fragment head decay below −50 dB —
  edge decay inherent to the approved `--trim`/join pipeline, present at
  every boundary.
- **Trailing pause:** chapter line 226's authored 1200 ms is NOT
  materialised — `join` never places a pause after the last fragment (the
  approved prologue join followed the same rule: "no trailing pause after
  line 23"). The narration ends dry; S6 must not add a second silence for it
  (double-silence rule, `workers/voice.md`).
- **ASR coverage spots** (faster-whisper `small`, `es`, beam 5, via the
  IndexTTS venv; CUDA attempted first and failed — `libcublas.so.12` missing
  for ctranslate2 — **device stated honestly as CPU int8**, the prologue
  precedent; same token-alignment metric as the prologue spots):
  - Spot 1 — first 3 min (0.0–180.0 s), scored lines 1–23 (417 words):
    **406/417 = 97.4%** ≥ 0.90. Matches the prologue's own whole-coverage
    record (97.6%); misses are the same known ASR-side artefacts (Csejte →
    «sette», vampiresa → «vampireza», «no saldrá» → «nos saldrá», date
    digit-normalisation). Confirms the reused prologue region is intact and
    intelligible inside the chapter.
  - Spot 2 — mid-act (993.752–1113.752 s), scored lines 141–158 (258 words,
    the conflict/payoff numbers): **236/258 = 91.5%** ≥ 0.90. Every miss is
    an ASR-side artefact, verified against the transcript: number
    normalisation («treinta y seis» → «36», «cincuenta y una» → «51»,
    «ochenta» → «80», «dos y el siete de enero de mil seiscientos once» →
    «El 2 y el 7 de enero de 1611» — the digit forms can only appear if the
    number words were spoken), proper-noun approximations (Bytča → «Vitaca»,
    Katarina Benická → «Catarina Benicala», Thurzó → «Thurso»), and
    word-boundary slips (anotó → «notó», acusan → «cusan», acta con sello →
    «acta-consello»). All 18 lines are heard, verbatim, in order. **No TTS
    drops.**
- **Per-act wpm** (words / trimmed speech, from the combined manifest):

  | Span | Lines | Words | Speech s | wpm |
  |---|---|---|---|---|
  | Prologue (reused) | 23 | 417 | 159.9 | 156.5 |
  | Act 1 (context) | 51 | 832 | 304.2 | 164.1 |
  | Act 2 (runway) | 51 | 822 | 310.3 | 158.9 |
  | Act 3 (conflict/payoff) | 50 | 779 | 309.7 | 150.9 |
  | Epilogue (consequences) | 51 | 862 | 320.3 | 161.5 |
  | **Total** | **226** | **3,712** | **1,404.5** | **158.6** |

- **GPU (serial, snapshots in `evidence/s3/gpu-*.txt`):** before up 325 MiB
  used / 7533 free → after up 422/7436 → after warm 5586/2272 (IndexTTS host
  pid 339171, 5258 MiB) → render steady state across all four acts 6984/874
  (host 6656 MiB) → after down **325/7533 — fully restored to pre-run**.
  Only kwin (9 MiB) + plasmashell (274 MiB) on the card throughout,
  untouched; **no unrelated process was killed**. The ≥2.5 GB-free gate was
  checked at GPU-work start (7533 MiB free before `up` — pass); the 874–2272
  MiB free during warm/render is the host's documented steady state (the
  prologue rendered at 2175 MiB free).

### Files (evidence, gitignored)

| Artifact | Where |
|---|---|
| **Delivered chapter narration** | `evidence/narration-capitulo.wav` |
| Fresh-acts narration (203 lines, pre-assembly) | `evidence/narracion-actus.wav` |
| Act guions + line subsets | `evidence/s3/guion-*.yaml`, `evidence/s3/segmented-*-subset.yaml` |
| Per-act fragments + manifests | `evidence/s3/fragments-<act>/` |
| Combined 203-fragment manifest (chapter order) | `evidence/s3/manifest-capitulo-nuevos.json` |
| Combined fragments (chapter order) | `evidence/s3/fragments/` |
| GPU snapshots, render logs, ASR spots, silence + concat list | `evidence/s3/` |

### Hashes (sha256)

- `evidence/narration-capitulo.wav` —
  `f60c0a2285f619a0370a6d4243c53926acd96aded0195c998fb65a277e04ce0a`
- `evidence/narracion-actus.wav` —
  `fbac7368ee0b1a9ff310941a8a9ac216a62ba29bc641e634aa87e5f0ed25c58a`
- `../prueba-prologo/evidence/prologo-limpio.wav` (approved, unchanged) —
  `2e626684e16d45673e9bf2be410425f5c1385120c5b37dd43c2cc6ca4df3cc10`
- prologue-region PCM payload inside the delivered file —
  `d3248574f4e847ecf9ae761a878c90ff365d095cabbe858a99ed99241c975965`
  (byte-identical to the prologue file's payload)
- `evidence/s3/manifest-capitulo-nuevos.json` —
  `66bd3dfd896284f78b9c92715d8352310e70c9c6bbb677e51644b88a3f76c250`
- `segmented-capitulo.yaml` (input, committed) —
  `3efdd13c76df4cd457bba98a5b6572becf33c33c6d2d73346844d6c0cd7a682d`

### Risks / operator notes

- **Spot 2 margin is thin** (91.5% over a 90% floor). Every miss is a
  documented ASR artefact class (numbers/proper names), and the payoff numbers
  (36/51/80/1611) are proven spoken by their digit forms in the transcript —
  but if the operator wants more headroom, the fix is ASR-side (or
  `voice-forge verify-lines` per fragment with whisper.cpp), not the audio.
- **Proper names ride the voice as written** (Thurzó, Bytča, Katarina
  Benická, Csejte) — ASR hears them loosely; an ear check on pronunciation is
  recommended (same note the prologue README carries).
- **Duration is −3.5% under the 27.60-min estimate** (delivered 26.637 min),
  consistent with the ~3%-under prologue precedent. If ≥27 min is wanted,
  S2/S7 adjusts spacing/CTA per brief.md — the prose is not padded.
- **The narration ends dry** (line 226's trailing 1200 ms not materialised,
  by the join's last-fragment rule) — S6 composition must not insert a second
  silence for it.

### Verdict

**S3 delivered and mechanically verified** (226 lines: 23 reused bit-identical
+ 203 fresh; exact authored pauses; −18 LUFS; ASR ≥ 0.90 on both spots; GPU
restored). Operator listening pass pending before S4 (music, direction G).

### Regenerate

```bash
cd tests/e2e/prueba-capitulo
python3 s3_extract_guions.py          # subsets + guions (exit 0 per act)
# GPU: cd /mnt/1TB/IA/voice-forge with VOICEFORGE_ADAPTER=indextts
#      VOICEFORGE_SPEECH_ENGINE=indextts — doctor, up, warm, then per act:
#   voice-forge render <guion> --out evidence/s3/fragments-<act> --fragments --trim
#   voice-forge down
python3 s3_combine_manifest.py        # combined manifest + per-act wpm
voice-forge join evidence/s3/manifest-capitulo-nuevos.json \
    --out evidence/narracion-actus.wav
ffmpeg -f concat -safe 0 -i <list: prologo-limpio.wav, s3/silence-2000ms.wav,
       narracion-actus.wav> -c copy evidence/narration-capitulo.wav
```
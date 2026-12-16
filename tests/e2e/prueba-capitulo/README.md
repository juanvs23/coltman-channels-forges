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

## S4 — Full-chapter music bed, one cue per scene group (2026-12-16)

**What it tests:** that the 226-line chapter gets ONE fresh ACE cue per
music group (consecutive lines sharing a writer `music.type`), all in the
operator-approved **direction G** (epic-strident-emotional, NON-medieval —
the `prueba-prologo` example G lineage, seed 7707), laid under the chapter
narration at the operator's bed settings (**−4 dB bed gain, duck-db 8**),
joined with 1 s acrossfade seams into a bed whose duration equals the
narration exactly. Music only: no images, no composition, no render.

### Group detection (`s4_groups.py` → `evidence/s4/groups.json`)

**88 groups** over the 226 lines: suspense-dark 37, tension 23,
neutral-bed 18, calm-resolve 10. Grouping rule: consecutive lines sharing
the same `music.type` (the cue-per-moment rule, `docs/locutor-norms.md`
§11). Moods ride into each group's caption as colour, never as a group
split — every line here carries a unique mood phrase, so a (type,mood) key
would explode the chapter into ~220 one-line groups.

Spans are computed, never guessed: lines 1–23 from the prologue fragments
manifest (region end anchored to the measured `prologo-limpio.wav`
177.694292 s, then the authored 2000 ms prologue→act 1 gap, which rides
with group 11); lines 24–226 from `evidence/s3/manifest-capitulo-nuevos.json`
(duration + authored pauses incl. the three internal 2000 ms boundary
pauses), anchored at 179.694292 s; the last span re-anchored to the measured
narration end (the join placed no trailing pause after line 226). Groups
are contiguous by construction (each ends where the next starts), so the
bed covers the narration with no holes.

| Grp | Lines | Start s | End s | Span s | Type |
|---|---|---|---|---|---|
| 0 | 1–4 | 0.000 | 26.765 | 26.8 | suspense-dark |
| 1 | 5–6 | 26.765 | 43.170 | 16.4 | tension |
| 2 | 7–7 | 43.170 | 50.668 | 7.5 | suspense-dark |
| 3 | 8–8 | 50.668 | 59.133 | 8.5 | tension |
| 4 | 9–10 | 59.133 | 73.518 | 14.4 | suspense-dark |
| 5 | 11–11 | 73.518 | 81.293 | 7.8 | tension |
| 6 | 12–12 | 81.293 | 89.393 | 8.1 | suspense-dark |
| 7 | 13–14 | 89.393 | 105.136 | 15.7 | tension |
| 8 | 15–18 | 105.136 | 137.665 | 32.5 | suspense-dark |
| 9 | 19–20 | 137.665 | 156.185 | 18.5 | tension |
| 10 | 21–22 | 156.185 | 171.737 | 15.6 | suspense-dark |
| 11 | 23–23 | 171.737 | 179.694 | 8.0 | tension |
| 12 | 24–25 | 179.694 | 193.961 | 14.3 | neutral-bed |
| 13 | 26–26 | 193.961 | 200.792 | 6.8 | suspense-dark |
| 14 | 27–28 | 200.792 | 215.399 | 14.6 | neutral-bed |
| 15 | 29–29 | 215.399 | 222.370 | 7.0 | suspense-dark |
| 16 | 30–30 | 222.370 | 229.646 | 7.3 | neutral-bed |
| 17 | 31–32 | 229.646 | 244.629 | 15.0 | tension |
| 18 | 33–33 | 244.629 | 251.414 | 6.8 | neutral-bed |
| 19 | 34–34 | 251.414 | 258.313 | 6.9 | suspense-dark |
| 20 | 35–41 | 258.313 | 304.903 | 46.6 | tension |
| 21 | 42–43 | 304.903 | 316.469 | 11.6 | suspense-dark |
| 22 | 44–46 | 316.469 | 337.604 | 21.1 | calm-resolve |
| 23 | 47–47 | 337.604 | 344.424 | 6.8 | tension |
| 24 | 48–48 | 344.424 | 351.222 | 6.8 | neutral-bed |
| 25 | 49–49 | 351.222 | 358.302 | 7.1 | tension |
| 26 | 50–53 | 358.302 | 385.369 | 27.1 | neutral-bed |
| 27 | 54–54 | 385.369 | 392.210 | 6.8 | suspense-dark |
| 28 | 55–58 | 392.210 | 421.364 | 29.2 | neutral-bed |
| 29 | 59–61 | 421.364 | 440.660 | 19.3 | suspense-dark |
| 30 | 62–66 | 440.660 | 473.293 | 32.6 | tension |
| 31 | 67–68 | 473.293 | 486.751 | 13.5 | suspense-dark |
| 32 | 69–70 | 486.751 | 499.328 | 12.6 | neutral-bed |
| 33 | 71–71 | 499.328 | 505.232 | 5.9 | suspense-dark |
| 34 | 72–72 | 505.232 | 513.019 | 7.8 | tension |
| 35 | 73–74 | 513.019 | 527.034 | 14.0 | suspense-dark |
| 36 | 75–75 | 527.034 | 533.936 | 6.9 | neutral-bed |
| 37 | 76–76 | 533.936 | 539.825 | 5.9 | suspense-dark |
| 38 | 77–78 | 539.825 | 553.053 | 13.2 | calm-resolve |
| 39 | 79–85 | 553.053 | 599.227 | 46.2 | neutral-bed |
| 40 | 86–86 | 599.227 | 606.866 | 7.6 | suspense-dark |
| 41 | 87–91 | 606.866 | 643.808 | 36.9 | neutral-bed |
| 42 | 92–93 | 643.808 | 655.978 | 12.2 | suspense-dark |
| 43 | 94–99 | 655.978 | 696.336 | 40.4 | neutral-bed |
| 44 | 100–100 | 696.336 | 702.618 | 6.3 | suspense-dark |
| 45 | 101–108 | 702.618 | 762.264 | 59.6 | tension |
| 46 | 109–110 | 762.264 | 776.129 | 13.9 | suspense-dark |
| 47 | 111–113 | 776.129 | 799.228 | 23.1 | calm-resolve |
| 48 | 114–115 | 799.228 | 813.134 | 13.9 | neutral-bed |
| 49 | 116–116 | 813.134 | 818.863 | 5.7 | suspense-dark |
| 50 | 117–117 | 818.863 | 824.947 | 6.1 | neutral-bed |
| 51 | 118–118 | 824.947 | 832.097 | 7.1 | suspense-dark |
| 52 | 119–122 | 832.097 | 859.522 | 27.4 | tension |
| 53 | 123–125 | 859.522 | 881.152 | 21.6 | suspense-dark |
| 54 | 126–126 | 881.152 | 889.692 | 8.5 | neutral-bed |
| 55 | 127–132 | 889.692 | 935.845 | 46.2 | tension |
| 56 | 133–133 | 935.845 | 943.073 | 7.2 | suspense-dark |
| 57 | 134–137 | 943.073 | 973.892 | 30.8 | tension |
| 58 | 138–138 | 973.892 | 980.510 | 6.6 | suspense-dark |
| 59 | 139–140 | 980.510 | 993.752 | 13.2 | tension |
| 60 | 141–142 | 993.752 | 1005.842 | 12.1 | suspense-dark |
| 61 | 143–144 | 1005.842 | 1020.269 | 14.4 | tension |
| 62 | 145–145 | 1020.269 | 1028.481 | 8.2 | suspense-dark |
| 63 | 146–146 | 1028.481 | 1035.118 | 6.6 | tension |
| 64 | 147–147 | 1035.118 | 1041.339 | 6.2 | suspense-dark |
| 65 | 148–150 | 1041.339 | 1060.922 | 19.6 | calm-resolve |
| 66 | 151–152 | 1060.922 | 1075.185 | 14.3 | suspense-dark |
| 67 | 153–153 | 1075.185 | 1081.694 | 6.5 | calm-resolve |
| 68 | 154–154 | 1081.694 | 1088.191 | 6.5 | suspense-dark |
| 69 | 155–156 | 1088.191 | 1101.387 | 13.2 | tension |
| 70 | 157–159 | 1101.387 | 1119.494 | 18.1 | suspense-dark |
| 71 | 160–169 | 1119.494 | 1189.751 | 70.3 | tension |
| 72 | 170–170 | 1189.751 | 1197.316 | 7.6 | suspense-dark |
| 73 | 171–173 | 1197.316 | 1219.205 | 21.9 | tension |
| 74 | 174–174 | 1219.205 | 1226.748 | 7.5 | suspense-dark |
| 75 | 175–175 | 1226.748 | 1234.472 | 7.7 | calm-resolve |
| 76 | 176–177 | 1234.472 | 1250.326 | 15.9 | neutral-bed |
| 77 | 178–178 | 1250.326 | 1257.274 | 6.9 | suspense-dark |
| 78 | 179–187 | 1257.274 | 1323.952 | 66.7 | calm-resolve |
| 79 | 188–189 | 1323.952 | 1338.651 | 14.7 | neutral-bed |
| 80 | 190–192 | 1338.651 | 1362.595 | 23.9 | suspense-dark |
| 81 | 193–205 | 1362.595 | 1457.560 | 95.0 | tension |
| 82 | 206–206 | 1457.560 | 1464.772 | 7.2 | suspense-dark |
| 83 | 207–211 | 1464.772 | 1497.739 | 33.0 | calm-resolve |
| 84 | 212–217 | 1497.739 | 1540.164 | 42.4 | neutral-bed |
| 85 | 218–220 | 1540.164 | 1559.732 | 19.6 | calm-resolve |
| 86 | 221–222 | 1559.732 | 1572.831 | 13.1 | suspense-dark |
| 87 | 223–226 | 1572.831 | 1598.191 | 25.4 | calm-resolve |

### Cue generation (`s4_gen_cues.py` → `evidence/cues/`, 88 raw wavs, gitignored)

Every cue is **direction G** — the approved caption verbatim (piercing high
strings, crying solo cello/violin lead, whisper→fortissimo swings, brass
fanfare stabs, cinematic percussion, rising dissonant tension; explicit
no-medieval/no-hurdy-gurdy/no-folk negatives) with two clauses inserted per
group: the **emphasis** and an English **scene colour** rendered from the
group's writer moods. bpm 96 / D minor for all 88 (direction G's own
identity — one chapter score, coherent seams). Seeds 7901–7988 (one per
group, recorded in `evidence/s4/cues.json`). Instrumental
(`lyrics=[Instrumental]`), no vocals.

Emphasis per group type (task rule 2026-12-16):

| Emphasis | Groups | Count |
|---|---|---|
| driving accelerating pressure (INTENSE) | suspense-dark + tension | 60 |
| restrained epic underscore (still epic G) | neutral-bed | 18 |
| reflective colour, still strong and present, NO soft resolution | calm-resolve acts 1–3 (grps 22, 38, 47, 65, 67, 75) | 6 |
| softer epic resolution but still present | calm-resolve epilogue (grps 78, 83, 85, 87) | 4 |

**Operator-rule note:** the task's "(epilogue only)" note on calm-resolve
does not match the merged YAML — six calm-resolve groups sit in acts 1–3
(the "names behind the numbers" memorial beats and the trial-days beat).
The operator rule ("soft moments only in the epilogue") wins: those six
stay intense-present (reflective colour, no soft resolution); only the four
epilogue calm-resolve groups are softened.

Duration = ceil(span) + 2 s, clamped to ACE's 10–600 s range: 19 groups
whose span+2 falls under 10 s were generated at the 10 s floor (their
spans are 5.7–7.0 s; no loop seam in any group — every cue is ≥ its
span+1 s seam extension). Generation: one ACE-Step process, one cue on the
GPU at a time, 593 s total wall (5.4–11.3 s per cue), exit 0, 0 failures,
all 88 files at their requested duration. GPU snapshots serial
(`evidence/s4/gpu-00-before-gen.txt` 325 MiB used / 7533 free →
`gpu-01-after-gen.txt` 325/7533 — fully restored; only kwin + plasmashell
on the card throughout, **nothing killed**; ACE-Step used read-only, no
write under `/mnt/1TB/IA/ACE-Step-1.5`).

### Match + mix + join (`s4_match_mix.py` → `evidence/musica-capitulo.wav`)

1. **Match (pre-duck):** each raw cue loudness-matched to −18 LUFS by
   constant gain under a −1 dBTP lookahead limiter (raw LUFS spread
   −17.36…−13.25 → matched −18.04…−17.91; applied gains −4.75…−0.64 dB),
   so no group sits relatively louder merely because its cue happened to be
   mastered hotter (`docs/locutor-norms.md` §11). Before/after recorded in
   `evidence/s4/cues.json`.
2. **Mix (per group):** each matched cue laid under ITS narration span with
   `tools/music_mix.py --duck-db 8 --music-gain-db -4 --duck-attack-ms 15
   --duck-release-ms 600` (the operator's bed settings — bed ~30% lower so
   the narration dominates; the pasado-oscuro duck envelope). Each group
   mix except the last is rendered 1 s long (running 1 s into the next
   group's span over the same narration), per the v4 seam pattern.
3. **Join:** the 88 group mixes chained with `acrossfade=d=1.000:c1=tri:
   c2=tri` (87 seams) → **`evidence/musica-capitulo.wav`** (stereo
   pcm_s16le 48 kHz). The overlaps shorten the total by exactly the
   extensions: the bed equals the narration to **−0.000208 s**.

### Measurements (`s4_measure.py`, `s4_asr_spot.py`)

- **ffprobe:** bed 1598.191000 s vs narration 1598.191208 s
  (delta −0.000208 s, well inside ±0.5 s); `pcm_s16le`, 48000 Hz, 2 ch,
  306,852,750 bytes. Per-cue seed/type/span/RMS/LUFS table in
  `evidence/s4/measure.json` (raw −17.36…−13.25 LUFS → matched
  −18.04…−17.91; matched RMS −23.52…−19.07 dBFS).
- **Bed loudness:** **−18.09 LUFS integrated, true peak −2.34 dBTP** (the
  voice+bed mix normalised per group to −18 LUFS under the −1 dBTP ceiling,
  then seam-crossfaded; the ceiling never bound — TP −2.34 leaves 1.34 dB
  of headroom).
- **ASR intelligibility spots** (faster-whisper `small`, `es`, beam 5,
  IndexTTS venv; CUDA attempted first and failed — `libcublas.so.12`
  missing for ctranslate2 — **device stated honestly as CPU int8**, the
  S3/prologue precedent; same token-alignment metric as the S3 spots;
  scored on the delivered bed, where the −4 dB bed is already under the
  voice):
  - Spot 1 — **act 3 tension span**, group 71, lines 160–169
    (1119.494–1189.751 s, 70.3 s, the 650-register debunk):
    **136/143 = 95.1%** ≥ 0.90. All 10 lines heard verbatim in order;
    misses are documented ASR-side artefacts — «seiscientas cincuenta» →
    «650» ×2 (digit forms prove the number words were spoken), Szilvásy →
    «Silbasi» ×2 (proper-noun approximation), one word-boundary slip.
  - Spot 2 — **epilogue span**, group 81, lines 193–205
    (1362.595–1457.560 s, 95.0 s, the legend-growth run):
    **211/217 = 97.2%** ≥ 0.90. All 13 lines heard verbatim in order;
    misses — «mil seiscientos diez» → «1610» (digit form), «la caza de una
    vampiresa» → «la casa de una vampireza» (the prologue-documented
    vampireza artefact), one word-boundary slip.
  - The −4 dB bed costs no intelligibility at these spans: 95.1% / 97.2%
    against a 90% floor, the same miss classes the narration-only S3 spots
    documented.

### Files (evidence, gitignored)

| Artifact | Where |
|---|---|
| **Delivered chapter bed** | `evidence/musica-capitulo.wav` |
| Group table (spans, types, moods) | `evidence/s4/groups.json` |
| 88 raw ACE cues + captions/seeds/durations | `evidence/cues/`, `evidence/s4/cues.json` |
| 88 matched cues (−18 LUFS pre-duck) | `evidence/cues-matched/` |
| 88 group narration slices + group mixes | `evidence/s4/seg*.wav`, `evidence/s4/mix*.wav` |
| Cue measurement table | `evidence/s4/measure.json` |
| ASR spots + transcripts | `evidence/s4/asr-spot-{1,2}.txt`, `asr-spots.json` |
| GPU snapshots, gen/mix logs | `evidence/s4/` |

### Hashes (sha256)

- `evidence/musica-capitulo.wav` —
  `c1065ba00c545b8b9eac6d43175e6f1ca1a6a99088a5299a6d5d26f2d9484ae4`
- `evidence/narration-capitulo.wav` (input, unchanged) —
  `f60c0a2285f619a0370a6d4243c53926acd96aded0195c998fb65a277e04ce0a`
- `segmented-capitulo.yaml` (input, unchanged) —
  `3efdd13c76df4cd457bba98a5b6572becf33c33c6d2d73346844d6c0cd7a682d`

### Risks / operator notes

- **Epilogue softening is the only softness in the chapter** (operator
  rule): groups 78/83/85/87 carry «softer epic resolution … still present»;
  the six act 1–3 calm-resolve groups stay intense-present by rule, which
  may read busier under the memorial beats than the writer's calm intent —
  the ear decides whether those six want a gentler emphasis on a re-run
  (that would be an operator-rule amendment, not a defect).
- **Proper-name pronunciation under the bed**: Spot 1's Szilvásy →
  «Silbasi» is an ASR-side approximation of the spoken name; the voice
  itself is untouched by S4 (the bed only ducks under it). The S3 ear-check
  note on Thurzó/Bytča/Katarina Benická/Csejte still stands.
- **Seam feel**: 87 one-second crossfades at 96 bpm / D minor throughout —
  coherent by construction, but the operator's listening pass should check
  the act-boundary seams (groups 11→12, 35→36, 53→54, 75→76) where the bed
  changes type across a 2000 ms authored pause.
- **Duration is the narration's, exactly** (−0.0002 s): S6/S7 must not add
  a trailing silence for line 226's unmaterialised 1200 ms (the S3
  double-silence rule still applies to the bed).

### Verdict

**S4 delivered and mechanically verified** (88 groups → 88 direction-G
cues, all seeds recorded; −18 LUFS pre-duck match; −4 dB bed / duck 8 /
15-600 envelope; bed duration = narration to −0.0002 s; −18.09 LUFS /
−2.34 dBTP; ASR 95.1% + 97.2% ≥ 0.90 on the two representative spans; GPU
restored; ACE-Step read-only). Operator listening pass pending before S5
(images).

### Regenerate

```bash
cd tests/e2e/prueba-capitulo
python3 s4_groups.py                     # groups.json (spans from both manifests)
ACESTEP_CHECKPOINTS_DIR=/mnt/1TB/IA/ACE-Step-1.5/checkpoints \
  /mnt/1TB/IA/ACE-Step-1.5/.venv/bin/python s4_gen_cues.py   # 88 cues, resume-safe
python3 s4_match_mix.py                  # match + 88 mixes + acrossfade join
python3 s4_measure.py                    # per-cue + bed measurement
/mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python s4_asr_spot.py  # ASR spots
```

# Prototype · F5-TTS Spanish under the shared pace benchmark (`tts-model-prototype-f5`)

## What this is

A measurement, not an adoption. `jpgallegoar/F5-Spanish` renders the three
protocol lines at `speed ∈ {0.75, 0.85, 1.0}` cloning `storyteller-grave`,
against the same lines on the current Chatterbox through voice-forge. The
question: does a genuine articulation-rate lever exist for the grave
narration use case (target 160–180 wpm), and what does it cost in VRAM,
coverage and licence? Nothing was wired into voice-forge; no production
profile, craft or worker doc was touched. Nothing here was listened to by
the author: pronunciation is the operator's ear, marked PENDING OPERATOR
everywhere below.

## Date

2026-12-13. Feature contract: `odd/tasks/tts-model-prototype-f5.md`
(research input: Engram obs 2418, `voice/rate-control-candidates`).

## Protocol lines

Spanish grave documentary narration, 25–30 words, no digits, punctuation
closed (`lines.yaml`, committed):

- **L1** (27 words) "En el silencio de aquella noche cerrada, el pueblo entero
  aguardaba una explicación que nunca llegó, mientras el viento movía las
  ramas secas contra las ventanas rotas."
- **L2** (28 words) "Los testigos declararon después, con la voz baja y las
  manos temblorosas, que nadie había visto salir al desconocido por la
  puerta trasera de la casa aquella madrugada."
- **L3** (29 words) "Cuando amaneció sobre los campos mojados, las
  autoridades encontraron el lugar vacío y ordenaron cerrar todos los
  accesos, convencidas de que el caso apenas comenzaba a revelar su
  verdad."

## Reference clip and its transcript

- File: `/mnt/1TB/IA/voice-forge/catalog/storyteller-grave/ref.wav`
  (read-only; 34.24 s, 24 kHz mono). Its `voice.json` records
  `ref_transcript: null` and `GUIDE.md` says "(no transcript — cloned in
  speaker-only mode)", so **no transcript existed**.
- Derived with faster-whisper (`small`, CPU int8, `language="es"`, beam 5,
  system python3): "30 de junio de 1559, París celebra un torneo real bajo
  el sol de verano. Una lanza se astilla contra el gel moderado del rey.
  Enrique segundo, cae de su caballo, la corte entera contiene el aliento.
  Nadie grita todavía, una astilla en el rostro. 10 días de agonía, y desde
  entonces, durante casi cinco siglos, un nombre se repite junto a esa
  lanza. El de un boticario de Provenza que, dicen, lo había visto venir."
  ("gel moderado" is almost certainly an ASR mishear; kept verbatim.)
- F5 zero-shot actually used a **10.2 s pre-clip** of that file with its
  matching first-two-sentences transcript (re-transcribed from the clip,
  identical text). Reason, verified in `f5_tts/infer/utils_infer.py`
  (`preprocess_ref_audio_text`): F5 clips any reference to ~12 s internally,
  so passing the full 34 s transcript against clipped audio would corrupt
  the duration ratio — and with it, the speed being measured.

## Environment (isolated, throwaway)

| Piece | Value |
| --- | --- |
| Venv | `/mnt/1TB/IA/voice-forge/engines/f5-proto/venv` (Python 3.11.16, `uv venv`) — relocated 2026-12-13 from a former disk-root scratch directory into voice-forge per the operator's inside-the-project rule; `/tmp/opencode/f5-venv` was rejected at creation time because `/tmp` here is a 16 GiB tmpfs and torch's CUDA wheels are multi-GB |
| f5-tts | 1.2.0 |
| torch / torchaudio | 2.15.0 (+cu132) / 2.11.1 |
| vocos | 0.1.0 (vocoder `charactr/vocos-mel-24khz`, 53 MB in HF cache) |
| Checkpoint | `jpgallegoar/F5-Spanish` @ `4765c14ffd01075479c2fde8615831acc0adca9a`, `model_1200000.safetensors` 1,348,435,761 bytes, sha256 `9cd5757a92c0b979e9769558fea922243c4916090ad93dd2c595b73e6f05a3b2`, plus its `vocab.txt` (14 KB). Loaded on the `F5TTS_Base` architecture; seeds fixed per line (4201–4203, same across speeds) |
| Sizes | venv 6.5 GiB, uv cache ~8 GiB, models 1.3 GiB, HF cache 53 MB — checkpoint + vocab under voice-forge `models/f5-proto/`, venv + caches (`cache/hf`, `cache/uv`) + reference clips under voice-forge `engines/f5-proto/`; nothing installed into voice-forge's core venv, channel-studio's env, or system python |

Install note: the first `uv pip install f5-tts` was killed by the author
mid-download (PyPI CDN at ~1.7 MB/s) and resumed from uv's cache; total
wall time ~23 min across both attempts. No download was gated.

## VRAM observations (RTX 4060 Laptop, 8188 MiB total)

Recorded with `nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free --format=csv`
before/after warm-up and during renders (`evidence/render-log.txt`):

| When | Used / free (MiB) | Note |
| --- | --- | --- |
| Session start | 6176 / 1682 | a game (PID 14512) held 5735 MiB; **never killed or signalled** |
| Chatterbox `warm` then | fail | `500 … failed to allocate backend tensors for T3 decode runner`; engine brought `down` |
| F5 GPU load then | OOM | `torch.OutOfMemoryError` at 1.62 GiB allocated during checkpoint load, 17 MiB free |
| One CPU smoke render | 321 / 7537 after | 9m07s for one line on CPU (12 threads); during those minutes the game exited on its own |
| **Operator freed the GPU; retry** | 321 / 7537 before | fresh snapshot before the GPU smoke |
| F5 after load (GPU) | 1161 / 6698 | engine ≈ 0.84 GiB over desktop |
| F5 during renders | 1309–1401 / 6458–6526 | 6.8 s per line |
| Chatterbox warm+render (retry) | 2227 / 5632 | engine ≈ 1.9 GiB over desktop |
| After `down` | 321 / 7537 | |

Both engines fit comfortably alone. Neither fits alongside a 5.6 GiB
occupant; that is a scheduling constraint, not a model property.

## Exact commands

```bash
# T1 environment (isolated venv inside voice-forge, engines/f5-proto/)
uv venv --python 3.11 /mnt/1TB/IA/voice-forge/engines/f5-proto/venv
HF_HOME=/mnt/1TB/IA/voice-forge/engines/f5-proto/cache/hf \
UV_CACHE_DIR=/mnt/1TB/IA/voice-forge/engines/f5-proto/cache/uv \
  uv pip install --python /mnt/1TB/IA/voice-forge/engines/f5-proto/venv/bin/python f5-tts
hf download jpgallegoar/F5-Spanish model_1200000.safetensors vocab.txt \
  --local-dir /mnt/1TB/IA/voice-forge/models/f5-proto    # HF_HOME as above

# T2 F5 matrix (render_f5.py; --smoke = L1 @ 1.0 first)
HF_HOME=/mnt/1TB/IA/voice-forge/engines/f5-proto/cache/hf \
  /mnt/1TB/IA/voice-forge/engines/f5-proto/venv/bin/python \
  tests/e2e/f5-spanish-prototype/render_f5.py \
  --ckpt /mnt/1TB/IA/voice-forge/models/f5-proto/model_1200000.safetensors \
  --vocab /mnt/1TB/IA/voice-forge/models/f5-proto/vocab.txt \
  --ref /mnt/1TB/IA/voice-forge/engines/f5-proto/ref10.wav \
  --ref-text /mnt/1TB/IA/voice-forge/engines/f5-proto/ref10-transcript.txt \
  --device cuda [--smoke]

# T2 baseline (documented voice-forge cycle, fragments path)
cd /mnt/1TB/IA/voice-forge
uv run voice-forge up && uv run voice-forge warm
uv run voice-forge render <this evidence>/baseline-guion.yaml \
  --out <this evidence>/chatterbox-fragments --fragments --trim
uv run voice-forge down
# fragments copied to evidence/chatterbox-L{1,2,3}.wav

# T3 measurement (system python3: faster-whisper + numpy; see Method)
python3 tests/e2e/f5-spanish-prototype/measure.py
```

## Method (T3)

`measure.py` (committed here), adapted from
`tests/e2e/pacing-diagnosis/evidence/pace.py`: speech span = first-to-last
20 ms window above threshold, here **RMS > −50 dBFS** per window (pace.py
used a fixed 0.01 mean-amplitude floor; cross-checked — both give the same
spans to 0.1 s on these files). Articulation wpm = expected words ÷ speech
seconds × 60. ASR tool: **faster-whisper `small`**, CPU int8, `language="es"`,
beam 5, VAD on — for the reference transcript, the smoke spot-check and every
coverage/tail number. voice-forge `verify-lines` was **not** used: it only
accepts `--fragments` manifests (not arbitrary wavs) and needs
`VOICEFORGE_WHISPER_BIN`/`VOICEFORGE_WHISPER_MODEL`, which are not installed
on this machine. Coverage = normalised (case/accents/punctuation stripped)
multiset intersection ÷ expected words; tail = same over the last 5 words.
Machine-readable numbers: `evidence/measurements.json` (gitignored).

## Measurement table (12 renders)

| Engine | Speed | Line | File s | Speech s | Articulation wpm | Coverage | Tail (last 5) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F5-Spanish | 0.75 | L1 | 16.99 | 11.28 | 143.6 | 1.00 | 1.00 |
| F5-Spanish | 0.75 | L2 | 16.89 | 10.04 | 167.3 | 1.00 | 1.00 |
| F5-Spanish | 0.75 | L3 | 18.78 | 13.98 | 124.5 | 1.00 | 1.00 |
| F5-Spanish | 0.85 | L1 | 14.99 | 11.28 | 143.6 | 1.00 | 1.00 |
| F5-Spanish | 0.85 | L2 | 14.90 | 10.08 | 166.7 | 1.00 | 1.00 |
| F5-Spanish | 0.85 | L3 | 16.57 | 12.44 | 139.9 | 0.97 | 1.00 |
| F5-Spanish | 1.0 | L1 | 12.74 | 11.26 | 143.9 | 1.00 | 1.00 |
| F5-Spanish | 1.0 | L2 | 12.66 | 11.10 | 151.4 | 1.00 | 1.00 |
| F5-Spanish | 1.0 | L3 | 14.08 | 12.80 | 135.9 | 1.00 | 1.00 |
| Chatterbox | — | L1 | 10.38 | 10.34 | 156.7 | 1.00 | 1.00 |
| Chatterbox | — | L2 | 9.65 | 9.62 | 174.6 | 1.00 | 1.00 |
| Chatterbox | — | L3 | 11.38 | 11.34 | 153.4 | 1.00 | 1.00 |

Word-weighted means: F5 ≈ 143 wpm at speed 1.0, ≈ 149 at 0.85, ≈ 143 at
0.75; Chatterbox ≈ 161. Every render is non-silent (≥ 9.6 s speech).

**Direct answer:** yes — speed 0.75 reaches ≤180 wpm on all three lines
(124.5–167.3 wpm) with coverage 1.00. But speed 1.0 already does (135.9–151.4).
The `speed` dial barely moves trimmed articulation: file length grows ×1.33
at 0.75 exactly as the duration formula promises, yet the extra time lands
mostly in **leading/trailing pad silence** (L1: speech span 11.58 s vs
11.60 s by whisper word timestamps at 0.75 vs 1.0; L2 is non-monotonic,
10.30 s vs 11.40 s — slower setting, shorter speech). Only L3 responds as
advertised (speech 12.80 s at 1.0 → 13.98 s at 0.75). With n = 1 seed per cell, pause placement
noise cannot be separated from a real effect on L1/L2.

## Kill-criteria verdict (measurement column; ear column is the operator's)

| Criterion | Measurement | Ear |
| --- | --- | --- |
| Cannot reach ≤180 wpm at 0.75 without word drops/smearing | **Not triggered on numbers:** 124.5–167.3 wpm at 0.75, coverage 1.00; no drops detected by ASR. Smearing is not measurable here | PENDING OPERATOR |
| Coverage/tail gates fail | **Not triggered:** min coverage 0.97 (≥0.85), tail 1.00 everywhere (≥0.6) | — |
| VRAM does not fit one-engine-at-a-time | **Fits alone** (F5 ≈0.84 GiB, Chatterbox ≈1.9 GiB over desktop); **does not fit** beside a 5.6 GiB occupant — schedule, don't oversubscribe | — |
| Spanish pronunciation fails the ear test | ASR hears every word correctly at all speeds; that says nothing about accent, prosody or clone quality | **PENDING OPERATOR** |

## Licence finding (observed, not resolved)

HF API for `jpgallegoar/F5-Spanish` (repo `4765c14f…`): tag
`license:cc-by-nc-4.0`, card frontmatter `license: cc-by-nc-4.0`. The same
card's body says, verbatim: "This model is released under the CC0-1.0
license, which allows for free usage, modification, and distribution."
Both texts were observed on 2026-12-13; they contradict each other.
voice-forge's rule is Apache/MIT-only (its README: "Everything is
Apache-2.0 / MIT: custom-licensed weights are out of scope"), so
**adoption is blocked pending an operator waiver or a licence
clarification from upstream** — whichever the operator chooses to trust.

## Verdict

**Inconclusive — prototype measured, adoption not recommended yet.**
The gates that numbers can judge pass at every speed, including 1.0, where
F5's native pace on these lines (≈143 wpm weighted) already sits under the
180 ceiling and under Chatterbox's ≈161. What did **not** reproduce is the
headline mechanism: `speed` as a reliable articulation lever (see the pad
silence above; a `fix_duration` experiment is the honest next probe if the
ear test passes). Adoption additionally remains blocked on (1) the
operator's ear (pronunciation, clone quality, smearing), (2) the
CC-BY-NC vs CC0 contradiction vs the Apache/MIT-only rule, and (3) the
scheduling constraint above. Risks even if numbers pass: single seed per
cell; the reference is a 10.2 s clip of an already-generated voice (clone
of a clone) with an ASR-derived transcript containing at least one likely
mishear; no published Spanish WER/similarity for this checkpoint; a padded
wav per render that the montage would have to trim; and a 6.5 GiB torch
environment against voice-forge's deliberate no-torch core.

Also flagged for a separate doc fix (out of scope here, nothing edited in
voice-forge): `workers/voice.md` claims CosyVoice3 is wired into voice-forge
(0.21), but at HEAD `24674c0` there is **no cosy code in `src/`**
(`grep -rni cosy src --include='*.py'` → no matches) — only a
`models/CosyVoice3-GGUF/` directory on disk.

## Evidence and cleanup

Committed: `README.md` (this file), `lines.yaml`, `render_f5.py`,
`measure.py`. Gitignored (`tests/e2e/*/evidence/` in `.gitignore`, verified
with `git check-ignore`): the 12 wavs, `measurements.json`,
`baseline-guion.yaml`, `chatterbox-fragments/`, `render-log.txt`.
Reproduce with the commands above. Clean up the prototype entirely with
`rm -rf /mnt/1TB/IA/voice-forge/models/f5-proto /mnt/1TB/IA/voice-forge/engines/f5-proto`
(checkpoint, venv, caches, clips) — besides this folder, the prototype's
assets live only under those two gitignored voice-forge directories.

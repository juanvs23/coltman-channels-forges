# Prototype · CosyVoice3-GGUF numeric speed under the shared pace benchmark (`tts-model-prototype-cosy`)

## What this is

A measurement, not an adoption. CosyVoice3-GGUF (already on disk in
voice-forge, Q8_0, 2,257,658,336 bytes) renders the three shared protocol
lines at `speed ∈ {0.8, 0.9, 1.0}` cloning `storyteller-grave`, under the
same measurement law as the F5-Spanish prototype (target articulation
160–180 wpm). Nothing was wired into voice-forge; no tracked voice-forge
file was touched (its `models/` and `catalog/` dirs were read-only inputs;
`git status` there is clean, and the catalog reference SHA-256 still
matches its `voice.json`). Nothing here was listened to by the author:
smearing, pitch-rise and clone quality are the operator's ear, marked
PENDING OPERATOR everywhere below.

## Date

2026-12-13. Feature contract: `odd/tasks/tts-model-prototype-cosy.md`.

## T1 gate — discovered invocation contract (verbatim sources)

Binary: `dist/bin/audiocpp_cli --version` →
`audio.cpp dev / git: a282e4e 2026-11-20 / build: RelWithDebInfo, gcc 16.2.1, Linux x86_64 / backends: cpu,cuda`.
CLI help exposes `--task …|tts|clon|…`, `--family`, `--model`, `--backend cpu|cuda|…`,
`--threads`, `--text`, `--voice-ref <wav>`, `--reference-text <text>`,
`--request-option key=value`, `--session-option key=value`, `--out <file>`.

| Item | Discovered value | Source |
| --- | --- | --- |
| Family | `cosyvoice3` | `model_specs/cosyvoice3.json:3`; `src/models/cosyvoice3/session.cpp:28` |
| Tasks | `tts`, `clon` (offline only) | spec `:8`; `docs/models/cosyvoice3.md:51-53`; `session.cpp:199-204` |
| Clone route used here | `--task clon` + `template_name=zero_shot` (default) | catalog `models_catalog.json:76` (id `cosyvoice3`, task `clon`); spec `:45-56`; `session.cpp:320-321` |
| Instruct route (not used) | `--task tts` + `template_name=instruct` + `instruct=…` | catalog `:78`; docs `:32-43`; `session.cpp:324-325` |
| Reference audio | `--voice-ref <wav>` **required**; `--reference-text` = its transcript | docs `:54,68-69`; spec `:64-69`; `session.cpp:308-312,321` |
| **`speed`** | **request option, `float`, finite and positive only (no explicit range in spec), default `1.0`; "Values above 1 are faster"** | spec `:57-63`; docs `:85-87`: "Speech speed multiplier: above 1 is faster, below 1 is slower. Resizes mel before HiFT, matching upstream offline inference… Speed does not set an exact target duration or change AR sampling."; parsed at `session.cpp:304` (`parse_positive_finite_float_option`) |
| Speed mechanism | post-AR mel resize: `output_frames = frames / speed`, linear `Interpolate1d` over mel frames before HiFT | `src/models/cosyvoice3/hift.cpp:81-106` |
| Sampling/output | HiFT vocoder, `sampling_rate = 24000`, mono; observed wavs 24 kHz mono pcm16 | `hift.cpp:21,107-112`; measured wavs |
| Other request options | `text_chunk_size` int>0 default 600; `text_chunk_mode` default\|tag_aware\|japanese\|endline; `max_tokens` −1 (=20× target tokens) or >0; `min_tokens` −1 (=2× target) ; `top_k` >0 default 25; `num_inference_steps` >0 default 10; `seed` ≥0 default 1986 | spec `:45-139`; docs `:73-84` |
| Session options | `cosyvoice3.weight_type` (native default), `cosyvoice3.graph_arena_mb` 64, `cosyvoice3.weight_context_mb` 4, `cosyvoice3.reference_cache_slots` 4 (≥0), `cosyvoice3.mem_saver` false, `cosyvoice3.exec_plan` `{}`, `cosyvoice3.lora[_scale]` | spec session block; docs `:89-99`; `session.cpp:206-228` |
| Load options | none (`"load": []`) | spec load block |
| Package | `cosyvoice3_q8_0` default, `models/CosyVoice3-GGUF/cosyvoice3-q8_0.gguf` (on disk here under voice-forge) | spec `:210-224`; catalog `:76` (`min_vram_gb: 8`) |

**The `cosyvoice3.frontend.reference_ms` string is not an option at all.**
It is a timing-log scalar: `frontend.cpp:228`
`timing_log_scalar("cosyvoice3.frontend.reference_ms", elapsed_ms(started))`
— elapsed wall-clock milliseconds spent preparing reference features, with
no unit-as-duration, no window semantics and no default to set. The
frontend (`frontend.cpp:207-240`) consumes the **whole** reference clip:
S3 speech-tokenizer at 16 kHz, prompt mel at 24 kHz (hop 480 → 50 fps),
CAMP++ fbank at 16 kHz. There is no internal reference-window truncation
and no reference-duration option in the spec, session or WebUI catalogs,
so any clip-length discipline is the caller's. (The audio.cpp docs note
the flow frame count includes the prompt mel, so a long reference inflates
every utterance's flow cost — `docs/models/cosyvoice3.md:155-160`.)

**WebUI divergence (observed):** `webui/configs/model_params.json:610-618`
lists `cosyvoice3` params `template_name`, `instruction` (the spec/session
name is `instruct`; legacy `instruction` is still accepted,
`session.cpp:125-127`), `text_chunk_size`, `text_chunk_mode`,
`num_inference_steps`, `min_tokens` (WebUI default `0` vs spec `−1`),
`top_k` — **and no `speed`**. Speed is reachable only via
`--request-option speed=…` (or the API), not the WebUI sliders.

**Gate verdict: PASS (no STOP).** A speed knob exists in the GGUF host,
is parsed, and is applied as mel-domain linear interpolation before HiFT
— exactly the upstream CosyVoice3 mechanism. No PyTorch checkpoint, venv
or download was needed or attempted.

### Gate smoke render

- CUDA attempt (the contracted backend): `audiocpp_cli … --backend cuda …
  --request-option template_name=zero_shot --request-option speed=1.0`
  on L1 failed in 1 s: `cudaMalloc failed: out of memory …
  failed to allocate framework.hift.weights backend weight buffer`.
  Cause was the occupant, not the invocation: a game
  (`sp26-cod.exe`, PID 75550) held ~5.7–5.9 GiB; free VRAM was
  1601 MiB before, 1611 MiB after (sampler caught a 7790 MiB-used spike
  during the allocation attempt). **The occupant was never killed or
  signalled** (hard rule). See VRAM section.
- CPU fallback (same invocation, `--backend cpu --threads 8`), deviation
  recorded: exit 0, `smoke.wav` 10.86 s, 24 kHz mono. ASR spot-check
  (faster-whisper `small`, es) heard L1 **verbatim**. The full matrix
  below renders on this same CPU backend for consistency; CUDA warm-load
  VRAM therefore remains **unmeasured** (below).

## Reference clip and its transcript

- Source (read-only, untouched): `/mnt/1TB/IA/voice-forge/catalog/storyteller-grave/ref.wav`
  (34.24 s, 24 kHz mono; `voice.json` `ref_transcript: null`, SHA-256
  `ba6f8b27…f6b6` — re-verified after this run, unchanged).
- Into evidence: first **10.2 s** copied to `evidence/ref10.wav`
  (gitignored). Rationale: the frontend applies no window, so the clip
  itself is the window; 10.2 s keeps the prompt-mel/token prefix bounded
  (a 34 s prompt would add ~1700 prompt-mel frames to every flow pass)
  and matches the exact clip the F5 prototype used for this voice, so
  the two prototypes stay comparable.
- Transcript derived with faster-whisper (`small`, CPU int8,
  `language="es"`, beam 5, system python3; `measure.py --ref`), saved at
  `evidence/ref10-transcript.txt`:
  "30 de junio de 1559 París celebra un torneo real bajo el sol de
  verano. Una lanza se astilla contra el gel moderado del rey."
  **Suspect ASR word:** "gel moderado" is almost certainly a mishear
  (kept verbatim because the clone prompt must match the audio as heard;
  the F5 run derived the identical text).

## Protocol lines

Same three lines, `lines.yaml` copied verbatim from
`tests/e2e/f5-spanish-prototype/lines.yaml` (diff-clean): L1 27 words,
L2 28 words, L3 29 words, Spanish grave documentary narration.

Baseline (cited, not re-rendered — from the F5 README measurement table,
same measurement law): Chatterbox articulation **156.7 / 174.6 / 153.4 wpm**
on L1/L2/L3 (word-weighted ≈161 wpm), coverage 1.00 everywhere.

## Exact render invocation (the future-adapter contract)

One invocation per cell, sequential, foreground, `timeout 600`:

```bash
/mnt/1TB/IA/voice-forge/dist/bin/audiocpp_cli \
  --task clon --family cosyvoice3 \
  --model /mnt/1TB/IA/voice-forge/models/CosyVoice3-GGUF/cosyvoice3-q8_0.gguf \
  --backend cpu --threads 8 \
  --text "<protocol line>" \
  --voice-ref tests/e2e/cosy-spanish-prototype/evidence/ref10.wav \
  --reference-text "30 de junio de 1559 París celebra un torneo real bajo el sol de verano. Una lanza se astilla contra el gel moderado del rey." \
  --request-option template_name=zero_shot \
  --request-option speed=<0.8|0.9|1.0> \
  --out tests/e2e/cosy-spanish-prototype/evidence/cosy-l<1|2|3>-s<0.8|0.9|1>.wav
```

Every executed command line (with the CUDA gate failure, the CPU smoke,
the 9 matrix renders and one diagnostic) is logged verbatim in
`evidence/render-log.txt` (gitignored). Deviation from the intended CUDA
backend is forced by the VRAM occupant above and applies uniformly to
all matrix cells; `--backend cuda` is a one-word change for a re-run
once the GPU is free. All other request options stayed at their defaults
(`seed 1986`, `top_k 25`, `num_inference_steps 10`, …), so the only
per-cell variable is `speed` — and since speed is applied **after** AR
sampling, all three speeds of a line share the identical AR generation
(ASR-heard text is byte-identical across speeds per line, confirming it).

## VRAM observations (RTX 4060 Laptop, 8188 MiB total / 7857 MiB usable)

| When | Used / free (MiB) | Note |
| --- | --- | --- |
| Session start | 6354 / 1505 | `sp26-cod.exe` PID 75550 ≈ 5912 MiB + desktop; never killed/signalled |
| CUDA smoke attempt | 6257 / 1601 before; sampler spike 7790 / 68 during; 6247 / 1611 after | OOM allocating HiFT weights (79.26 MiB buffer) — load never completed |
| CPU smoke + all 9 matrix renders | ≈5988–6429 used throughout (occupant fluctuation) | engine on CPU; no engine VRAM attributable |
| Catalog requirement | `min_vram_gb: 8` | vs 7857 MiB usable on this card: tight even alone; **CUDA fit alone is UNVERIFIED** by this run |

## Method (T3)

`measure.py` (committed here), adapted from the F5 prototype's: speech
span = first-to-last 20 ms window with RMS > **−50 dBFS**; articulation
wpm = expected words ÷ speech seconds × 60. ASR: faster-whisper `small`,
CPU int8, `language="es"`, beam 5, VAD on. Coverage = normalised
(case/accents/punctuation stripped) multiset intersection ÷ expected
words; tail = same over the last 5 words. Machine-readable numbers:
`evidence/measurements.json` (gitignored).

## Measurement table (9 matrix renders + 1 diagnostic)

| Engine | Speed | Line | File s | Speech s | Articulation wpm | Coverage | Tail (last 5) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CosyVoice3-GGUF | 0.8 | L1 | 13.56 | 12.74 | 127.2 | 1.00 | 1.00 |
| CosyVoice3-GGUF | 0.8 | L2 | 12.32 | 11.34 | 148.1 | 1.00 | 1.00 |
| CosyVoice3-GGUF | 0.8 | L3 | 6.92 | 6.42 | 271.0 | 0.41 | 0.00 |
| CosyVoice3-GGUF | 0.9 | L1 | 12.06 | 11.32 | 143.1 | 1.00 | 1.00 |
| CosyVoice3-GGUF | 0.9 | L2 | 10.94 | 10.08 | 166.7 | 1.00 | 1.00 |
| CosyVoice3-GGUF | 0.9 | L3 | 6.14 | 5.70 | 305.3 | 0.41* | 0.00 |
| CosyVoice3-GGUF | 1.0 | L1 | 10.86 | 10.20 | 158.8 | 1.00 | 1.00 |
| CosyVoice3-GGUF | 1.0 | L2 | 9.86 | 9.08 | 185.0 | 1.00 | 1.00 |
| CosyVoice3-GGUF | 1.0 | L3 | 5.54 | 5.14 | 338.5 | 0.41 | 0.00 |
| CosyVoice3-GGUF (diagnostic, seed 7) | 1.0 | L3 | 11.54 | 11.26 | 154.5 | 1.00† | 1.00† |

\* L3 coverage is 0.41 at every speed. † Diagnostic row: extra render
outside the matrix (`--request-option seed=7`, file
`cosy-l3-s1-seed7.wav`); ASR heard L3 verbatim. Every matrix wav is
non-silent after −50 dB trim (≥ 5.14 s speech).

**How `speed` behaved:** unlike F5 (where the dial mostly grew pad
silence), Cosy's post-AR mel resize scales trimmed speech almost
exactly: L1 10.20 s @1.0 → 11.32 s @0.9 (×1.111) → 12.74 s @0.8 (×1.25);
L2 identical ratios. The lever works arithmetically — pauses stretch
with the speech because the whole mel is resampled.

**Direct answer (160–180 wpm band): no single protocol speed puts every
line in band without drops.** On the two complete lines: L2 @0.9 lands
in band (166.7 wpm, coverage 1.00); L1's fastest protocol cell (1.0) is
158.8 wpm — just *below* the band, and slower speeds only lower it;
L2 @1.0 overshoots (185.0). L1 wants speed >1.0 (untested by protocol),
L2 wants ≈0.9: the needed speed is line-dependent, driven by pause
placement, not a global constant. L3 at the default seed is excluded by
drops at every speed (below).

**The L3 failure is AR-seed-specific, not speed:** at the default
`seed=1986` all three L3 cells produce the same truncated generation —
ASR hears only "…las autoridades encontraron el lugar vacío y ordenaron
cerrar todos los accesos." (opening clause dropped, tail missing,
coverage 0.41, tail 0.00). The seed-7 diagnostic renders L3 complete and
verbatim (154.5 wpm @1.0). Because speed never touches AR sampling, the
failure repeats identically across speeds. A production adapter would
need a seed/retry policy for such cells; with the protocol's fixed
default seed, this is a measured coverage-gate failure.

## Kill-criteria verdict (measurement column; ear column is the operator's)

| Criterion | Measurement | Ear |
| --- | --- | --- |
| No speed option in GGUF host (T1 stop) | **Not triggered:** `speed` request option exists, is parsed (`session.cpp:304`) and measurably rescales trimmed speech ×1/speed | — |
| Articulation outside 160–180 at every speed | **Triggered for L1** (max 158.8 @1.0, the fastest protocol speed; band needs speed >1.0, untested); **not for L2** (166.7 @0.9 in band). No single speed satisfies all lines | — |
| Coverage <0.85 or tail <0.6 on any line | **Triggered:** L3 @ default seed = 0.41 / 0.00 at all speeds (AR truncation; seed-7 diagnostic passes, proving seed sensitivity, not robustness) | — |
| VRAM does not fit one-engine-at-a-time | **UNVERIFIED on CUDA:** warm load never completed (occupant held ~5.9 GiB; never killed). Catalog claims `min_vram_gb: 8` against 7857 MiB usable — tight even alone. CPU backend fits trivially | — |
| Robotic smearing (mel interpolation @0.8) / word-end pitch rise | Not measurable by ASR/energy metrics; note speed stretches pauses uniformly, so any smearing at 0.8 is smeared over the whole utterance | **PENDING OPERATOR** |

## Risks and divergences (even where numbers pass)

- **Mel-interpolation smearing expectation:** `speed` linear-interpolates
  mel frames before HiFT (`hift.cpp:81-106`). At 0.8 every frame is
  stretched ×1.25 — the same failure class as the operator-rejected
  waveform tempo-stretch, one domain earlier. Numbers cannot see it;
  only the ear verdict can.
- **Word-end pitch rise:** heard by the operator under the `instruct`
  path (unmeasured anywhere). This run used `clon`/`zero_shot`, not
  `instruct`; whether the rise persists there is PENDING OPERATOR on
  these very wavs.
- **GGUF-vs-PyTorch divergences:** Q8_0-quantised weights and the
  audio.cpp AR/flow/HiFT reimplementation vs upstream PyTorch; the WebUI
  param catalog omits `speed` entirely and disagrees on `min_tokens`
  default (0 vs −1) and `instruction` vs `instruct` naming. Behaviour
  measured here is GGUF-host behaviour, not upstream-CosyVoice behaviour.
- **Seed sensitivity:** L3 truncates at the default seed and completes
  at seed 7 — single-seed cells cannot bound the failure rate of other
  lines/texts; speed comparisons within a line are seed-controlled
  (post-AR dial) but coverage is not.
- **Reference:** 10.2 s clip of an already-generated voice (clone of a
  clone) with an ASR-derived transcript containing one likely mishear
  ("gel moderado"); Spanish is a listed language but the catalogues
  historically privilege zh/en paths.
- **VRAM/latency:** CUDA load and speed unverified on this card (CPU
  renders took ~1.5–3 min/line under load); catalog `min_vram_gb: 8`
  vs 7857 MiB usable leaves little headroom even with the GPU free.

## Verdict

**Measured; adoption not recommended on this evidence.** The gate
question is answered YES — the GGUF host exposes a real numeric `speed`
request option, and it moves trimmed articulation exactly by 1/speed
(the F5 pad-silence failure does not recur). But under the protocol's
fixed default seed the matrix fails the coverage gate on L3 at every
speed, no single speed lands all complete lines in the 160–180 band
(L1 needs faster-than-1.0, L2 needs 0.9), CUDA fit on this card is
unverified, and the smearing/pitch-rise ear column is entirely pending.
If the operator's ear passes the 0.9/1.0 wavs, the honest follow-ups
are: a seed-robustness probe (failure rate over seeds/texts), a
speed >1.0 cell for L1-class lines, one CUDA re-run with the GPU free —
and only then a separate `SpeechSynthesizer` adapter task in
voice-forge, gated on that ear verdict. Not done here.

## Evidence and cleanup

Committed: `README.md` (this file), `lines.yaml`, `measure.py`.
Gitignored (`tests/e2e/*/evidence/` in `.gitignore`, verified with
`git check-ignore` on a matrix wav): all wavs (`cosy-*.wav`,
`smoke.wav`, `ref10.wav`, `cosy-l3-s1-seed7.wav`), `measurements.json`,
`render-log.txt`, `vram-during.txt`, `ref10-transcript.txt`,
`smoke-transcript.txt`. Reproduce with the invocation above once the
GPU occupant is gone (swap `--backend cpu --threads 8` for
`--backend cuda`). Delete the prototype with
`rm -rf tests/e2e/cosy-spanish-prototype` — nothing was written into
voice-forge.

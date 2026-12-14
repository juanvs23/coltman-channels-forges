# Prototype · IndexTTS-2.5 emotion + duration under the shared pace benchmark (`tts-model-prototype-index`)

## What this is

A measurement, not an adoption. IndexTTS-2.5 (0.8B, bilibili custom licence —
see obligations below) was downloaded into voice-forge's model area, run from
its upstream code in an isolated venv, and rendered on the three shared
protocol lines cloning `storyteller-grave`: a `duration_factor` sweep
{0.8, 1.0, 1.3, 1.6} × L1,L2 neutral, a sad-vector emotion sweep
(`emo_alpha` {0.3, 1.0}) × L1,L2 at duration 1.0, and L3 at the most promising
cell (d0.8, the fastest). 13 renders, all on the RTX 4060 Laptop (the game
occupant had released the GPU before the first successful render; it was
never killed or signalled). Nothing was wired into voice-forge; no tracked
voice-forge file was touched (only gitignored `models/` content, the new
`engines/index-tts/` tree, and an uncommitted local `.gitignore` there).
Nothing here was listened to by the author: timbre/artefact quality and
whether the emotion change is *audibly* right are the operator's ear,
marked PENDING OPERATOR everywhere below.

## Date

2026-12-13. Feature contract: `odd/tasks/tts-model-prototype-index.md`.

## T1 — Download and environment record

- Checkpoint repo (verified from the upstream HF model card, not guessed):
  **`IndexTeam/IndexTTS-2.5`**, revision `c39ce5ba981572cb187443877ff559dfb246ce63`,
  not gated. Total **5,491,182,363 bytes**, downloaded with
  `hf download IndexTeam/IndexTTS-2.5 --local-dir=/mnt/1TB/IA/voice-forge/models/IndexTTS-2.5`.
- Files (bytes): `gpt.pth` 3,259,599,833 · `qwen0.6bemo4-merge/model.safetensors`
  1,192,135,096 (+ tokenizer files ~14 MB) · `codec.pth` 607,290,935 ·
  `s2mel.pth` 414,908,601 · `multilingual_zh_ja_yue_char_del.tiktoken` 907,395 ·
  `feat2.pt` 374,866 · `feat1.pt` 57,170 · `config.yaml` 2,860 · `README.md` ·
  `.gitattributes` · `wav2vec2bert_stats.pt` 9,343 · **`LICENSE` 10,553**
  (upstream bilibili Model Use License text, present in the models dir as
  required by §3.4b; SHA-256
  `cc7da9ea0f8a97ef15ab3bf0389e636ce79ffca1aef5489520796ac87d87a87b`).
- Auxiliary models (downloaded by upstream code into
  `models/IndexTTS-2.5/hf_cache/` on first construct): `w2v-bert-2.0`
  (facebook/w2v-bert-2.0 snapshot, 4.4 GB on disk incl. both bin+safetensors),
  `bigvgan` (nvidia/bigvgan_v2_22khz_80band_256x, 429 MB),
  `semantic_codec_model.safetensors` (amphion/MaskGCT, 169 MB),
  `campplus_cn_common.bin` (funasr/campplus, 27 MB). Models dir total on disk
  after aux: ~11 GB.
- Upstream code: `git clone https://github.com/index-tts/index-tts.git` into
  `/mnt/1TB/IA/voice-forge/engines/index-tts/index-tts`, HEAD
  `d9e41aac89fd00b3d71497fddb287b7f24613712`.
- Venv: `/mnt/1TB/IA/voice-forge/engines/index-tts/venv` — Python 3.10.22
  (upstream requires ≥3.10,<3.12), created by
  `UV_PROJECT_ENVIRONMENT=…/engines/index-tts/venv uv sync --all-extras --python 3.10`
  from the clone (uv 0.12.5). Key versions: torch 2.8.0+cu128 (CUDA 12.8),
  transformers 4.52.1, librosa 0.10.2.post1, numpy 2.2.6; faster-whisper
  1.2.1 added afterwards for measurement only. **The voice-forge core venv
  was never touched.**
- Gotcha (observed, ~30 min lost): upstream `ensure_models_available` routes
  aux downloads by network probe (`indextts/utils/network_detection.py`
  `need_proxy()`); here it picked **ModelScope**, which crawled at
  150–700 kB/s (ETA hours) and stalled the first smoke at the w2v-bert
  download. Fix used: `USE_MODELSCOPE=false` (the upstream override env var)
  for all renders; the partial ModelScope tree was deleted and HF completed
  the aux set inside the 134 s first load.
- `engines/index-tts/.gitignore` (local, uncommitted, ignores `index-tts/`
  and `venv/`) keeps voice-forge `git status` to just that intended untracked
  dir; `models/` was already ignored by voice-forge's root `.gitignore`.

## T2 — Discovered invocation contract (verbatim sources)

All citations are `indextts/infer_v2_5.py` in the clone above unless noted.

| Item | Discovered value | Source |
| --- | --- | --- |
| Constructor | `IndexTTS2(cfg_path, model_dir, use_bf16=False, device=None, use_cuda_kernel=None, use_deepspeed=False, use_accel=False, use_torch_compile=False, use_qwen_emo=False)` | `:77-80` |
| Device/dtype | `device=None` → `cuda:0` if CUDA present; explicit `device="cpu"` forces bf16 off; `use_bf16=True` → `torch.bfloat16` autocast dtype | `:95-119` |
| Clone call | `infer(spk_audio_prompt, text, output_path, lang, emo_audio_prompt=None, emo_alpha=1.0, emo_vector=None, use_emo_text=False, emo_text=None, use_random=False, interval_silence=200, verbose=False, max_text_tokens_per_segment=120, stream_return=False, more_segment_before=0, duration_factor=1.0, text_normalization=True, **generation_kwargs)` | `:506-509` |
| **Reference transcript** | **None.** v2.5 clone takes only the wav path; there is no transcript argument (contrast CosyVoice `--reference-text`). The clip is loaded with librosa at native SR and internally truncated to its **first 15 s**, then resampled to 22.05 kHz (mel/style) and 16 kHz (w2v-bert/CAMPPlus) | `:397-409`, `:627-645` |
| Spanish | `lang="ES"` (any case): text is upper-cased for es `:709-710`, NeMo-normalised `:703-704`; token via `lang_to_token` (`utils/tokenizer.py:173-177`) | `:696-723` |
| **Output** | **22,050 Hz mono** PCM wav (`sampling_rate = 22050`), tail fade-out applied | `:737`, `:868`, `:887` |
| `emo_vector` | 8 floats, order **[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]** (`:493`). When set, any `emo_audio_prompt` is discarded `:583-586`; `emo_alpha` pre-scales the vector (clamped 0–1, truncated to 4 dp) `:602-610`; blend at synthesis: `emovec = emovec_mat + (1 − Σweight_vector)·emovec_base` `:763-764`. The WebUI-only `normalize_emo_vec` (bias + sum-cap 0.8, `:489-503`, called only from `webui.py:678`) is **not** applied on the direct API path — for sad=0.8 it would be a no-op anyway (bias 1.0, sum = 0.8) | as listed |
| `emo_alpha` + `emo_audio_prompt` | Separate emotion-reference wav; blended inside GPT `merge_emovec(..., alpha=emo_alpha)` `:755-761`. With no external emo wav and no vector, the speaker wav doubles as emo reference and alpha is forced to 1.0 `:612-617` | as listed |
| **`duration_factor`** | Range 0.5–2.0 (WebUI slider). Applied **after** GPT codes: `target_lengths = int(S_infer.shape[1] * 1.72 * duration_factor)` feeds the s2mel length regulator before CFM `:829-834`. It is not a waveform resample and not a GPT token budget — the AR codes are identical; the semantic features are stretched/compressed uniformly before flow-matching | `:829-834`; `webui.py` slider |
| Low-VRAM segmentation | Card <10 GB ⇒ `low_vram=True` `:124-131`; `infer()` then splits any text >40 chars at punctuation into ≤40-char segments, renders each separately and joins with 200 ms silence `:510-547`. All cells here ran under this behaviour (segment counts are visible in the stdout logs) | as listed |
| Generation defaults | `do_sample=True, top_p=0.8, top_k=30, temperature=0.8, num_beams=3, repetition_penalty=10.0, max_mel_tokens=1500` `:728-736`. **No seed parameter exists** (`inference_speech`, `gpt/model_v2_5.py:679-689`, forwards kwargs to HF generate); `render.py` sets `torch.manual_seed(1986)` before each cell as a caller-side control, documented as such | as listed |
| Aux models | `hf_cache/` under model_dir, fetched by `ensure_models_available` (`utils/model_download.py:154-237`) when w2v-bert/CAMPPlus/BigVGAN are missing; routing via `need_proxy()` with `USE_MODELSCOPE` override | as listed |

**Smoke (T2 check):** one neutral L1 cell (`duration_factor=1.0`, no emotion)
rendered in 20.2 s wall (upstream logs: gpt 1.53 s + s2mel 3.02 s + bigvgan
0.38 s for the sampled segment; RTF 0.89). ASR (faster-whisper `small`, es)
heard L1 **verbatim** — coverage 1.00. VRAM before/after in the table below.
GPU note: at delegation the card held ~1.6 GiB free (game occupant); by the
time the first successful smoke ran, the occupant had exited on its own
(7,541 MiB free) — no process was ever killed/signalled by this work except
our own stalled ModelScope download (see T1 gotcha).

## Reference clip and its transcript

- Source (read-only, untouched): `/mnt/1TB/IA/voice-forge/catalog/storyteller-grave/ref.wav`
  (34.24 s, 24 kHz mono; SHA-256 `ba6f8b27…f6b6`, `voice.json`
  `ref_transcript: null` — re-verified after this run, unchanged).
- Into evidence: first **10.2 s** copied to `evidence/ref10.wav` (gitignored) —
  the same clip the F5 and CosyVoice prototypes used for this voice. The
  engine itself would truncate at 15 s (`:627`), so 10.2 s is inside its
  window and keeps the s2mel prompt bounded.
- Derived transcript (faster-whisper `small`, es, beam 5; the v2.5 API does
  not consume it — recorded here for parity with the other prototypes and as
  the human-readable record of what the clone heard), saved at
  `evidence/ref10-transcript.txt`:
  "30 de junio de 1559, París celebra un torneo real bajo el sol de verano.
  Una lanza se astilla contra el gel moderado del rey."
  ("gel moderado" is almost certainly an ASR mishear, kept verbatim — same
  text the CosyVoice run derived.)

## Protocol lines

`lines.yaml` copied verbatim from `tests/e2e/cosy-spanish-prototype/lines.yaml`
(diff-clean): L1 27 words, L2 28 words, L3 29 words, Spanish grave
documentary narration. Baselines from prior prototypes (same measurement
law): Chatterbox 153–175 wpm; CosyVoice3-GGUF reached the band only on L2
and truncated L3 at default seed.

## Exact render invocation

Engine venv python, upstream clone on `sys.path` (set inside `render.py`),
`USE_MODELSCOPE=false`, constructor
`IndexTTS2(cfg_path="…/models/IndexTTS-2.5/config.yaml", model_dir="…/models/IndexTTS-2.5", use_bf16=True, device="cuda:0")`,
then per cell (`render.py` logs the exact kwargs):

```python
tts.infer(
    spk_audio_prompt="tests/e2e/index-tts-prototype/evidence/ref10.wav",
    text="<protocol line>", lang="ES", output_path="evidence/index-….wav",
    duration_factor=<0.8|1.0|1.3|1.6>, verbose=True,
    # emotion cells only:
    emo_vector=[0.0, 0.0, 0.8, 0.0, 0.0, 0.0, 0.0, 0.0],  # sad = index 2
    emo_alpha=<0.3|1.0>,
)
```

Naming scheme: neutral `index-l<1|2|3>-d<factor>.wav`; emotion
`index-l<1|2|3>-d1-e<alpha>.wav` (sad vector 0.8, duration 1.0). Every
executed call (smoke ×2, 12-cell grid, L3 cell) is logged verbatim in
`evidence/render-log.txt` (gitignored); full stdout in `evidence/*-stdout.txt`.
Sequential, foreground, one engine instance; ~13–20 s per cell; first load
134 s (incl. aux downloads), warm loads ~36 s.

## VRAM observations (RTX 4060 Laptop, 8188 MiB total)

| When | Used / free (MiB) | Note |
| --- | --- | --- |
| Delegation / session start | ~6193 / ~1665 | `sp26-cod.exe` held ~5.7 GiB; never killed/signalled |
| First smoke attempt (ModelScope stall) | 4067 / 3792 plateau | GPT already on GPU while aux download crawled; aborted by us (own process) |
| Smoke 2 / grid / L3 (successful) | 317 / 7541 before and after each run | occupant gone on its own |
| During grid (10 s sampler, 23:29–23:35 window) | peak **6603 used / 1256 free** at 23:30:20 | engine ≈ 6.3 GiB over desktop baseline; **fits alone on 8 GB** with ~1.25 GiB sampled headroom |

Raw snapshots: `evidence/vram.txt`, `evidence/vram-during.txt` (gitignored).

## Method (T4)

`measure.py` (committed here, adapted from the CosyVoice prototype's):
speech span = first-to-last 20 ms window above **−50 dBFS**; articulation
wpm = expected words ÷ speech seconds × 60. Pause inventory: runs of
20 ms windows below **−45 dBFS** inside the span, ≥150 ms → count/total/median.
F0: **librosa.pyin** (fmin 50, fmax 400 Hz) on the trimmed span — pyin
succeeded on all 13 files (`f0_methods=['pyin']` in the JSON; yin fallback
was not needed). ASR: faster-whisper `small`, CPU int8, `language="es"`,
beam 5, VAD on; coverage = normalised multiset intersection ÷ expected
words, tail = same over last 5 words. Machine-readable numbers:
`evidence/measurements.json` (gitignored).

## Measurement table (13 renders)

| Duration | Emo (sad 0.8) | Line | File s | Speech s | Articulation wpm | Pauses ≥150 ms (count × total, median) | F0 median ± std (Hz) | Coverage | Tail |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.8 | — | L1 | 11.57 | 10.66 | 152.0 | 2 × 2.06 s, med 1.03 | 88 ± 8 | 1.00 | 1.00 |
| 1.0 | — | L1 | 14.37 | 13.22 | 122.5 | 2 × 2.50 s, med 1.25 | 88 ± 10 | 1.00 | 1.00 |
| 1.3 | — | L1 | 18.55 | 17.08 | 94.8 | 2 × 3.14 s, med 1.57 | 88 ± 12 | 1.00 | 1.00 |
| 1.6 | — | L1 | 22.74 | 20.92 | 77.4 | 2 × 3.76 s, med 1.88 | 87 ± 8 | 1.00 | 1.00 |
| 1.0 | α0.3 | L1 | 16.43 | 14.76 | 109.8 | 2 × 3.78 s, med 1.89 | 89 ± 8 | 1.00 | 1.00 |
| 1.0 | α1.0 | L1 | 22.27 | 21.22 | 76.3 | 9 × 7.10 s, med 0.62 | 108 ± 18 | 1.00 | 1.00 |
| 0.8 | — | L2 | 12.17 | 11.04 | 152.2 | 2 × 1.96 s, med 0.98 | 87 ± 10 | 1.00 | 1.00 |
| 1.0 | — | L2 | 15.12 | 13.72 | 122.4 | 2 × 2.38 s, med 1.19 | 87 ± 11 | 1.00 | 1.00 |
| 1.3 | — | L2 | 19.55 | 17.70 | 94.9 | 2 × 2.98 s, med 1.49 | 88 ± 11 | 1.00 | 1.00 |
| 1.6 | — | L2 | 23.96 | 21.72 | 77.3 | 2 × 3.56 s, med 1.78 | 87 ± 10 | 1.00 | 1.00 |
| 1.0 | α0.3 | L2 | 16.32 | 14.36 | 117.0 | 2 × 3.22 s, med 1.61 | 90 ± 7 | 1.00 | 1.00 |
| 1.0 | α1.0 | L2 | 23.35 | 22.44 | 74.9 | 7 × 6.82 s, med 1.66 | 107 ± 16 | 1.00 | 1.00 |
| 0.8 | — | L3 | 12.82 | 12.04 | 144.5 | 2 × 2.34 s, med 1.17 | 90 ± 12 | 1.00 | 1.00 |

Every wav is non-silent after −50 dB trim (≥10.66 s speech) and every cell
passes coverage/tail at 1.00 — including L3 complete and verbatim at d0.8
(contrast CosyVoice3's default-seed L3 truncation).

## T4 answers (numeric)

**(a) Does `duration_factor` 1.3 change total duration ≥10%, and is the
change articulation or added pauses? — YES, +29%; ~83% articulation
stretch, ~17% proportional pause stretch, zero pauses added.**
L1 speech 13.22 s @1.0 → 17.08 s @1.3 (×1.29); L2 13.72 → 17.70 (×1.29).
Pause count is constant (2) across the whole duration sweep while pause
durations scale with the factor (L1 medians 1.03 → 1.25 → 1.57 → 1.88 s for
0.8/1.0/1.3/1.6): the length regulator (`:829`) interpolates the semantic
features uniformly, so everything — vowels and pauses alike — stretches by
the factor and nothing new is inserted. Of the +3.86 s L1 increase,
+3.22 s is non-pause speech and +0.64 s is stretched existing pauses. The
dial is a true duration control (unlike F5's pad-silence or Cosy's mel
resize — though mechanistically it is the same uniform-stretch family,
applied one stage earlier, on semantic features pre-CFM).

**(b) Does `emo_alpha` 0.3 → 1.0 change F0 audibly (≥2/3 lines proxy)? —
YES on the proxy, 2/2 lines.** L1: F0 89 ± 8 Hz @α0.3 → 108 ± 18 Hz @α1.0
(median +21%, std ×2.3). L2: 90 ± 7 → 107 ± 16 (+19%, std ×2.3). Against
neutral (88 ± 10 / 87 ± 11), α0.3 is indistinguishable in F0 while α1.0 is
clearly higher and wider — the alpha blend (`:764`) measurably moves the
pitch distribution. Two caveats the numbers also carry: (i) the direction
is *up* for a sad vector, which the ear must judge (proxy ≠ correctness);
(ii) α1.0 also grossly lengthens the generation (speech 21.2/22.4 s,
7–9 pauses, 75–76 wpm, voiced fraction 0.35–0.42 vs ~0.65 neutral) — the
emotion conditioning changes the AR sampling path itself, not just pitch.

**(c) Any cell in 160–180 wpm with coverage pass? — NO tested cell.**
Coverage passes everywhere (1.00), but the fastest protocol cells (d0.8)
reach only 152.0 (L1) / 152.2 (L2) / 144.5 (L3) wpm — just below the band.
Because speech duration scales almost exactly ∝ `duration_factor`
(×1.24 from 0.8→1.0 on both lines), linear interpolation puts the band at
≈0.70–0.75 for L1/L2-class lines (and ≈0.65 for L3) — inside the legal
0.5–2.0 range but **untested by this protocol grid**; whether d≈0.7 holds
coverage/quality is an open follow-up, not a measured fact.

## Kill-criteria verdict (measurement column; ear column is the operator's)

| Criterion | Measurement | Ear |
| --- | --- | --- |
| Emo_alpha no audible/F0 change on ≥2/3 lines | **Not triggered (proxy):** F0 median +19–21% and std ×2.3 from α0.3→1.0 on 2/2 lines | Audibility/appropriateness **PENDING OPERATOR** |
| duration_factor 1.3 changes total <10%, or pure stretch with zero added pause time | **Not triggered on magnitude** (+29%); mechanism is uniform stretch — pauses grow proportionally (+0.6 s) but none are added (count 2→2). Whether uniform semantic-feature stretch smears like waveform stretch is exactly the ear question | **PENDING OPERATOR** |
| No setting ≤2.0 reaches 160–180 wpm | **Triggered for the tested grid:** max 152.2 wpm @0.8 (the grid minimum). Interpolation suggests ≈0.70–0.75 would land in band — within range but untested | — |
| Word drops (coverage <0.85 / tail <0.6) | **Not triggered:** 1.00 / 1.00 on all 13 cells, L3 included | — |
| VRAM does not fit alone on 8 GB | **Not triggered:** sampled peak 6603 MiB used total during grid (≈6.3 GiB engine over desktop); fits alone, ~1.25 GiB headroom at peak sample. Would OOM next to a ~5.9 GiB occupant (upstream claims ~6 GB) | — |
| Timbre metallic/artefacted at ear | Not measurable by ASR/energy/F0 metrics | **PENDING OPERATOR** |

## Licence obligations checklist (adoption decision input)

Upstream licence: **bilibili Model Use License Agreement** (full text in
`models/IndexTTS-2.5/LICENSE`, SHA-256 `cc7da9ea…a87b`; code repo
`LICENSE`/`LICENSE_ZH.txt` under the same terms — `pyproject.toml`:
`LicenseRef-Bilibili-IndexTTS`). This is **not** Apache/MIT.

- [x] **Download/test authorised by operator** (2026-12-13); this prototype
  tests, it does not adopt.
- [x] **§2.2 thresholds inapplicable at this scale:** free use below
  100M MAU / RMB 1B annual revenue; we are far below both. A separate
  licence would be needed only above them.
- [x] **§3.4b retain notices:** upstream `LICENSE` copied into
  `models/IndexTTS-2.5/` alongside the weights (done in T1); any future
  copy/derivative shipped from voice-forge must keep it + copyright notices.
- [ ] **§3.4c no improving other AI models:** the model/derivatives may not
  be used to improve any AI model except IndexTTS itself, its derivatives,
  or non-commercial models. Any future plan to e.g. distil IndexTTS outputs
  into another engine must be checked against this clause first.
- [ ] **§4.1a disclaimer if distributing derivatives:** outputs/derivatives
  distributed onwards need the prescribed disclaimer; all liability sits
  with the user (§3.1–3.2), licence revocable on breach.
- [ ] **§3.4a downstream compliance:** recipients of any distributed copy
  must be bound to the agreement; breach by a recipient is our problem.
- [ ] **Operator waiver decision:** voice-forge's rule is Apache/MIT-only.
  Adopting IndexTTS-2.5 into voice-forge (beyond this throwaway prototype)
  needs the operator's explicit waiver of that rule for this licence —
  **not granted by this prototype**; pending the ear verdict.

## Risks and divergences

- **Single take per cell, no seed knob:** upstream exposes no seed; the
  caller-side `torch.manual_seed(1986)` per cell makes comparisons cleaner
  but CFM/GPT sampling still consumes RNG in cell-dependent amounts (the
  α1.0 length explosion shows conditioning changes the sampling path).
  Failure rates over texts/seeds are unbounded by this run — though 13/13
  coverage-perfect cells (incl. L3) is a much stronger start than CosyVoice.
- **Uniform-stretch mechanism:** `duration_factor` stretches semantic
  features pre-CFM (`:829`), so pauses stretch with speech and none are
  added. At 0.8 (or the extrapolated ~0.7 band cell) every phoneme is
  compressed ×0.8/×0.7 before flow-matching — the same smearing risk class
  as Cosy's mel resize, one stage earlier. Only the ear can pass/fail it.
- **Low-VRAM segmentation is part of the measured behaviour:** on this
  8 GB card every line was rendered as ≤40-char punctuation segments joined
  by 200 ms silences (`:510-547`). Pause numbers include those joins; on a
  ≥10 GB card the same engine would render single-pass and pause structure
  would differ. An adapter must decide whether to keep or disable
  `low_vram` (`tts.low_vram=False` exists as an attribute).
- **Emotion direction:** sad α1.0 *raises* median F0 (+20%) and doubles its
  std, and triples pause count — numerically a large move, semantically
  questionable until heard. α0.3 ≈ neutral on every F0 statistic.
- **Reference:** 10.2 s clip of an already-generated voice (clone of a
  clone); the v2.5 API ignores transcripts, so the suspect ASR word in the
  derived transcript cannot mislead the clone here (unlike CosyVoice).
  Spanish is upper-cased + NeMo-normalised upstream (`:703-710`) — behaviour
  on user text with digits/abbreviations is untested by these clean lines.
- **VRAM/latency:** fits alone (peak sampled 6603 MiB used) but with only
  ~1.25 GiB headroom; RTF ~0.9 per segment, ~15 s/cell wall — fine for
  offline narration, not real-time streaming. First-ever load also pulls
  ~5 GB of aux models (HF or ModelScope routing — see T1 gotcha).
- **Licence:** bilibili custom terms (§3.4c in particular) constrain future
  uses beyond Apache/MIT norms; adoption needs the operator waiver above.

## Verdict

**Measured; both levers are real, neither is proven adoptable yet.** The
duration dial works arithmetically exactly (speech ∝ factor, +29% at 1.3,
pauses stretched proportionally, none added) and the emotion alpha moves
F0 decisively on the proxy (median +19–21%, std ×2.3, 2/2 lines) — the two
questions this candidate was picked for both answer YES numerically.
Against the shared pace benchmark, however, **no tested cell lands in
160–180 wpm**: the grid minimum (0.8) tops out at 152 wpm with perfect
coverage, and the interpolated band point (≈0.70–0.75) is untested. Coverage
is flawless (13/13, L3 complete — where CosyVoice truncated), VRAM fits
alone on 8 GB, and renders are fast. What remains is entirely the operator's
column: timbre/artefact quality at 0.8-and-below compression, whether the
α1.0 sad rendering *sounds* sad (and not just longer/higher), and the
licence waiver vs the Apache/MIT rule. If the ear passes, the honest
follow-ups are: a d≈0.7 band probe with coverage, an α1.0 listening
comparison, then a separate `SpeechSynthesizer` adapter decision in
voice-forge gated on both. Not done here.

## Evidence and cleanup

Committed: `README.md` (this file), `lines.yaml`, `render.py`, `measure.py`.
Gitignored (verified with `git check-ignore` on a matrix wav —
`.gitignore:22:*.wav`): all wavs (`index-*.wav`, `ref10.wav`),
`measurements.json`, `render-log.txt`, `vram.txt`, `vram-during.txt`,
`*stdout.txt`, `ref10-transcript.txt`. Reproduce with the invocation above
(`USE_MODELSCOPE=false`, engine venv python; one engine at a time, GPU must
be free of other large occupants). Delete the prototype with
`rm -rf tests/e2e/index-tts-prototype` plus
`/mnt/1TB/IA/voice-forge/models/IndexTTS-2.5` and
`/mnt/1TB/IA/voice-forge/engines/index-tts` — nothing tracked was written
into voice-forge.

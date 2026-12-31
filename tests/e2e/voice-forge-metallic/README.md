# E2E Diagnosis — `voice-forge` Metallic Artifact (`res-m-calida-125`)

Date: `2026-12-26`  
Scope: isolate why `en-contexto` Pilot #1 (`nvidia-chips-ia-china`) exhibits metallic coloration in some lines (`line-0037.wav`, `line-0027.wav`), testing the operator's EQ hypothesis against `emo_vector`, `s2mel` precision/diffusion steps/CFG, and reference audio quality.

## Findings (measured on `line-0037.wav` — 22,050 Hz IndexTTS-2.5)

- **Pipeline post-processing is NOT the culprit:** `fragments_long` → `long-voices.wav` (`soxr` resample to 48 kHz) → `long-master.wav` preserves band balance within `±0.5 dB` and has `0` clipped samples.
- **`bf16` in the vocoder is NOT the culprit:** `indextts/infer_v2_5.py` already runs both `s2mel` (`dtype = None`, line 822) and `BigVGAN` (`vc_target.float()`, line 846) in FP32. Full FP32 (`use_bf16=False`) OOMs on the 8 GB RTX 4060 Laptop (`7.35 GiB` + 36 MiB).
- **Primary causes ranked by measured impact:**
  1. **Reference audio (`res-m-calida-125/ref.wav`) + cloning inheritance:** `ref.wav` has `HNR = 4.12 dB` (vs `5.81 dB` on `res-f-joven-gruesa-152/ref.wav`). Switching *only* `ref.wav` (same `steps=25, cfg=0.7, calm 0.26`) raised `HNR` **`2.15 → 5.44 dB` (`+3.29 dB`)**, cut `sf_hf (4–8 kHz)` **`0.352 → 0.267` (`-24%`)**, and dropped `pres`/`hi` by **`-3.9 / -4.5 dB`**.
  2. **`emo_vector` (`calm 0.26`) + `inference_cfg_rate = 0.7`:** Removing `emo_vector` (`neutral`) raised `HNR` **`2.15 → 3.42 dB` (`+1.27 dB`)** and lowered `line-0027` `Crest 2–6 kHz` **`21.6 → 20.1 dB`**. Lowering `cfg=0.3` + `steps=50` on `calm` raised `HNR` **`2.15 → 3.05 dB`**.
  3. **EQ (`highpass 70`, `-3.5 dB @ 2.8 kHz`, `-3.0 dB @ 5.2 kHz`, `LP 9.8 kHz`):** Reduces harshness (`pres`/`hi` **`-2 dB`**) but barely changes `HNR` (`+0.30 dB`). Helpful polish, not root fix.

| Sample | Dur | `HNR` (↑ cleaner) | `Crest 2–6k` (↓) | `sf_hf` 4–8k (↓) | `pres` 1.5–4k | `hi` 4–8k |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `line-0037_A_actual.wav` (`res-m-calida-125`, `s25`, `c0.7`, `calm`) | 6.71 s | 2.15 dB | 18.8 dB | 0.352 | -20.6 dB | -21.8 dB |
| `line-0037_C_eq_deharsh.wav` (A + EQ de-harsh) | 6.71 s | 2.45 dB | 18.9 dB | 0.360 | -22.7 dB | -23.6 dB |
| `line-0037_G_s50_c05_calm.wav` (`s50`, `c0.5`, `calm`) | 7.74 s | 2.86 dB | 19.2 dB | 0.353 | -21.6 dB | -23.1 dB |
| `line-0037_H_s50_c03_calm.wav` (`s50`, `c0.3`, `calm`) | 7.74 s | 3.05 dB | 19.3 dB | 0.357 | -21.9 dB | -23.2 dB |
| `line-0037_B_neutral_bf16.wav` (`s25`, `c0.7`, `neutral`) | 8.46 s | 3.42 dB | 18.5 dB | 0.357 | -21.4 dB | -22.1 dB |
| `line-0037_F_s50_c05_neutral.wav` (`s50`, `c0.5`, `neutral`) | 8.46 s | 3.35 dB | 18.2 dB | 0.356 | -21.6 dB | -22.6 dB |
| `line-0037_I_refF_s25_c07_calm.wav` (`res-f-joven-gruesa-152`, `s25`, `c0.7`, `calm`) | 7.14 s | **5.44 dB** | **17.4 dB** | **0.267** | -24.5 dB | -26.3 dB |

## Listening Artifacts
Open `tests/e2e/voice-forge-metallic/audicion.html` (serves local files in `evidence/`, gitignored).

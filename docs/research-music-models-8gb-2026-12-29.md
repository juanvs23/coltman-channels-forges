# Local Music Generation Models for 8 GB VRAM (2026)

**Scope:** Open-source / open-weights local AI music-audio generation models comparable to ACE-Step 1.5, evaluated for an NVIDIA RTX 4060 Laptop GPU (8 GB VRAM / 7.7 GB usable, CUDA, Linux).  
**Optimization target:** Instrumental horror, suspense, documentary underscore, and climax cues (not pop vocals).  
**Verification date:** 2026-12-29 (web-verified primary sources).  
**Constraint:** No GPU jobs run, no weights downloaded, no repo files modified except this document. Unverified items are marked `GAP`.

## Comparison Table

| Model | Org/Repo | Release/Status | Params | Quant/Offload for 8 GB | Peak VRAM | Max Clip Duration | Sample Rate | Instrumental / Cinematic Score Fit | LoRA / Fine-Tuning | License (Commercial YT) | Primary Source URL |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ACE-Step 1.5 (2B turbo/sft/base) | ACE Studio + StepFun / `ACE-Step/ACE-Step-1.5` | 2026 (arXiv 2602.00744, 2026-02-02; HF created 2026-01-23 per demo video metadata) | DiT 2B; LM options 0.6B / 1.7B / 4B | Yes (official): ≤6GB DiT-only + INT8 + full CPU offload; 6-8GB uses 0.6B LM (pt backend); 8-16GB 0.6B/1.7B (vllm) | Official tier: 6-8GB for turbo + 0.6B LM; ≤6GB DiT-only (source: README VRAM table). Real-world 8GB floor reported by third-party testers (GAP for exact peak on 4060 laptop) | 10 s to 10 min (600 s) | 48 kHz stereo (diffusers pipeline docs / inference discussion) | Good candidate: text2music + instrumental tags/styles; supports cover/repaint/track separation; not vocal-only. Cinematic/horror prompt adherence not formally benchmarked (GAP) | Yes (LoRA training; Gradio one-click; Side-Step CLI). README states 8 songs, 1 hour on 3090 12GB VRAM | MIT (code+weights per repo README "licensed under MIT"). Commercial YouTube monetization: YES (permissive) | https://github.com/ace-step/ACE-Step-1.5 |
| ACE-Step 1.5 XL (4B turbo/sft/base) | ACE Studio + StepFun / same repo | 2026-04-02 (README news) | DiT 4B; LM 0.6B/1.7B/4B compatible | Partial: requires ≥12GB VRAM (with offload + quantization) or ≥20GB without offload (official) | ~9GB bf16 for DiT weights alone (README); 12GB+ with offload/quantization | 10 s to 10 min | 48 kHz stereo | Same as 1.5, higher quality claim; but 8GB laptop is below official minimum | Yes (same ecosystem) | MIT. Commercial YT: YES, but 8GB hardware fit is NO/unsafe | https://github.com/ace-step/ACE-Step-1.5 |
| YuE (original, full-precision) | HKUST / M-A-P / `multimodal-art-projection/YuE` | 2025-01-26 release; paper arXiv 2503.08638 (2025-03-12); license moved to Apache 2.0 on 2025-01-30 | 7B-class dual-stage (stage1+stage2; HF/README describes series) | Not practical at full precision; quantized exllamav2 path exists (community) | Official full-song generation recommends 80GB-class GPUs (H800/A100/multi-4090); 24GB or less for up to 2 sessions (README). 8GB only via community quantization (exllamav2 Issue #44) | "Several minutes" / full songs (multi-segment) | 44.1 kHz (commonly reported by ecosystem; exact in paper/model config GAP) | Mixed: can produce instrumental sections, but model is lyrics-to-song (vocals+backing) oriented; weak fit for clean instrumental underscore | Fine-tune code mentioned in README ("Example finetune code..."); practical on 8GB: GAP | Apache 2.0 (repo license moved 2025-01-30). Commercial YT: YES (with attribution requested "YuE by HKUST/M-A-P") | https://github.com/multimodal-art-projection/YuE |
| YuE-ExllamaV2 (community quantized YuE inference) | sgsdxzy / `sgsdxzy/YuE-exllamav2` (linked from YuE Issue #44) | 2025 (community, Issue #44) | Same YuE model; 4.25bpw quantized stage1 tested | Yes (community): exllamav2 bf16 direct + 4.25bpw quantization; `--stage1_use_exl2 --stage2_use_exl2` | "minimum of 8GB vram" claimed in YuE Issue #44; benchmark tables show 8GB GPU entries (4/6 segments). Real 4060 laptop peak: GAP | 30s segments; multi-segment full songs possible (slower) | GAP (inherits YuE) | Same as YuE (vocal/song-oriented) | Inherits YuE; not a separate training stack | Apache 2.0 inherited from YuE (verify fork). Commercial YT: YES if YuE license respected | https://github.com/multimodal-art-projection/YuE/issues/44 |
| YuE2-3B | M-A-P / `m-a-p/YuE2-3B` (HF) | 2026 (reported by siliconnoon 2026; HF model family) | 3B | Yes (community GGUF Q4 via audio.cpp dev branch): ~7.8GB peak VRAM reported | ~7.8GB peak VRAM for Q4 quant (siliconnoon report; third-party measurement) | 221-second song demo reported at ~0.20 RTF (Q4, third-party) | GAP | Songwriting/performance model (vocals+accompaniment) with symbolic planning; not primarily instrumental underscore | GAP | CC-BY-NC 4.0 (reported by siliconnoon; commercial license "watch" / not granted). Commercial YT: NO (NC) | https://siliconnoon.com/yue2-3b-a-3-billion-parameter-music-model-that-runs-on-8gb-of-vram |
| DiffRhythm (v1, base/full) | ASLP-lab / `ASLP-lab/DiffRhythm` | 2025 (arXiv 2503.01183, Mar 2025; repo active 2025) | ~1.1B (third-party model summaries) | Yes for base: `--chunked` decoding for 8GB minimum (official README note in forks/docs) | "Minimum 8GB VRAM" for base with chunked decoding (DiffRhythm README/forks/chimitdorzhi/builderai). Full model higher (GAP) | Base: 1m35s; Full: 4m45s | GAP (not explicit in fetched sources) | Medium: full-song lyrics-to-song latent diffusion; can do instrumental mode per some summaries, but primary design is song with vocals. Prompt adherence for horror/suspense underscore: GAP | Training code "coming soon" (historical README claim) | Code+DiT weights: Apache 2.0 (README). VAE/decoder: Stability AI Community License (reported by Moneylab/repoquarry/chimitdorzhi) => $1M annual revenue cap + registration; commercial YT: CONDITIONAL (must satisfy SAI CL terms for VAE) | https://github.com/ASLP-lab/DiffRhythm |
| DiffRhythm 2 | ASLP-lab / Xiaomi Research / `ASLP-lab/DiffRhythm2` | 2025-10-30 (paper/demo/weights released) | GAP (not stated in README) | GAP (no 8GB claim found) | GAP (no VRAM requirement stated in README) | "Full-length songs" (exact max GAP) | GAP | Song generation with lyrics alignment; instrumental generation marked TODO in README | No LoRA/fine-tune path documented | Apache 2.0 (README). Commercial YT: YES by code/weights license, BUT 8GB viability unknown | https://github.com/ASLP-lab/DiffRhythm2 |
| Stable Audio Open 1.0 | Stability AI / `stabilityai/stable-audio-open-1.0` | 2024-06 (Stable Audio Open release; model card 2024) | ~1.21B params (voicevideoradar model audit) | Possible with offload/quantized runtime (third-party); not officially tuned for 8GB laptop | Third-party estimate: FP16/BF16 ~12GB VRAM, FP8/Int8 ~8GB, Q4+CPU offload ~8GB (voicevideoradar). Official consumer-GPU claim general; exact 4060 laptop peak GAP | Up to 47 s (variable length) | 44.1 kHz stereo | Strong fit for sound design / textures / drones / SFX; weaker for "music with structure" and no realistic vocals (model card). Good for horror/suspense underscore textures | Fine-tune possible via `stable-audio-tools` ecosystem (general), but no official LoRA workflow documented on card | Stability AI Community License. Commercial YT: YES only for individuals/orgs with <$1,000,000 annual revenue; enterprise license required above $1M. Registration/use terms apply | https://huggingface.co/stabilityai/stable-audio-open-1.0 |
| Stable Audio Open Small | Stability AI + Arm / `stabilityai/stable-audio-open-small` | 2025-05 (paper arXiv 2506.01167; Stability AI announcement) | 341M | Yes by design (CPU/Arm optimized; small model) | Designed for on-device/mobile Arm CPUs; can run on smartphone (<8s for 11s audio). GPU VRAM on 4060 laptop: GAP (likely low given 341M) | Up to 11 s | 44.1 kHz stereo | Good for short SFX/riffs/ambient textures; too short for long underscore cues. No realistic vocals. | Fine-tune via stable-audio-tools possible in principle (GAP for documented recipe) | Stability AI Community License (same $1M revenue cap). Commercial YT: YES only under <$1M annual revenue / license terms | https://huggingface.co/stabilityai/stable-audio-open-small |
| MusicGen (AudioCraft) | Meta AI (FAIR) / `facebookresearch/audiocraft` | 2023 (paper NeurIPS 2023; weights still used 2024-2026) | 300M (small), 1.5B (medium), 3.3B (large) | Small/medium can run on 8-16GB class GPUs; 8GB possible for small (third-party/local-ai summaries) | Official VRAM not published by Meta (local-ai.net states "Meta does not publish VRAM figures"). Practical: 8GB+ for small/medium (third-party). 4060 laptop: likely feasible for small/medium, GAP for exact peak | ~30 s generation window (model card); 8s default examples | 32 kHz mono (EnCodec tokenizer 32kHz) | Instrumental only (no realistic vocals) — good for underscore textures/loops; 30s limit and mono 32kHz reduce cinematic polish. Prompt adherence decent for generic styles | Code MIT; training code available in AudioCraft. Fine-tune possible but heavy; LoRA not standard in repo | Code: MIT. Model weights: CC-BY-NC 4.0 (NON-COMMERCIAL). Commercial YT: NO for weights as released | https://github.com/facebookresearch/audiocraft |
| AudioLDM2 | Haohe Liu et al. / `haoheliu/AudioLDM2` | 2023-2024 (AudioLDM2 paper/TASLP 2024) | GAP (checkpoint-dependent; not clearly summarized in README) | 8GB VRAM listed as hardware requirement in AudioLDM README (AudioLDM 1); AudioLDM2 similar class but exact 8GB confirmation GAP | AudioLDM (v1) README states "GPU with 8GB of dedicated VRAM". AudioLDM2: GAP (likely similar for 10s 16k/48k depending checkpoint) | Typically 10 s; longer possible with diffusers/params (GAP) | 16 kHz or 48 kHz depending checkpoint (`audioldm_48k`, `audioldm2-full` etc.) | General audio/sfx/music; can do cinematic textures but quality less music-structured than ACE-Step. Good for SFX/ambience layers | Training code referenced (AudioLDM training repo) | CC-BY-NC-SA 4.0 (LICENSE in AudioLDM2 repo). Commercial YT: NO (NC) | https://github.com/haoheliu/AudioLDM2 |
| MusicLDM | UCSD / IRCAM-ISMIM / `RetroCirce/MusicLDM` (code) + `ucsd-reach/musicldm` (weights) | 2023 (arXiv/ICASSP era; diffusers support 2023) | GAP (not stated in README snippet) | Likely similar to AudioLDM class; exact 8GB fit GAP | GAP (not explicitly documented on fetched sources) | 10 s default; variable-length support noted as possible/TODO historically | 16 kHz (README states "generate music samples of 16 kHz"; 44.1kHz planned historically) | Music-focused but low sample rate (16kHz) and short clips; weak for modern cinematic underscore quality | No official fine-tune script in repo (README says training script not provided) | CC-BY-NC-SA 4.0 (model card states "Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International"; README also states CC BY-NC-SA). Commercial YT: NO (NC) | https://github.com/RetroCirce/MusicLDM |
| Riffusion v1 (riffusion-model-v1) | Seth Forsgren & Hayk Martiros / `riffusion/riffusion` | 2022 (hobby project); repo marked no longer actively maintained | Stable Diffusion v1.5 fine-tune (SD1.5-scale, ~1B class) | Usually runnable on 8GB as SD1.5 image model; audio conversion is lightweight | GAP (not formally benchmarked as music model; SD1.5-class generally fits 8GB) | Short spectrogram clips (real-time loop oriented; typically ~5s) | Audio produced via spectrogram inversion (not a native 44.1/48k music waveform model; exact output rate GAP) | Low fit for cinematic underscore: spectrogram-image hack, loopy/artefactual, not long-form coherent music | Fine-tune possible as SD1.5 derivative (historical) | Code: MIT. Weights: CreativeML OpenRAIL-M (allows commercial use with use restrictions; user accountable). Commercial YT: POSSIBLE with OpenRAIL-M restrictions, but quality/maintenance poor | https://github.com/riffusion/riffusion |
| SongBloom | Tencent AI Lab / Cypress Yang et al. / `tencent-ailab/SongBloom` | 2025 (arXiv 2506.07634; model releases Jun-Oct 2025) | 2B (model table) | ComfyUI/Windows forks claim 8GB+ VRAM float32 or 6GB bfloat16 (third-party). Official README suggests bfloat16 for low VRAM (RTX4090 example) but no 8GB guarantee | GAP (official). Third-party claim: 8GB+ float32 / 6GB bfloat16 (xuchenxu168/SongBloom_ComfyUI). 4060 laptop: uncertain | Up to 2m30s (150s models) or 4m (240s model) | 48 kHz prompt audio expected (README: "prompt wav should be a 10-second, 48kHz audio clip"); output sample rate GAP | Lyrics-to-song (vocals+accompaniment) with style prompt; not instrumental underscore focused. Could generate instrumental sections only with prompt control (GAP) | No fine-tune instructions in README | LICENSE file not retrievable via raw URL checked (404 on master/main paths attempted); repo states "released under the LICENSE" only. Commercial YT: GAP (license text not verified) | https://github.com/tencent-ailab/SongBloom |
| SongGen (LiuZH-19) | LiuZH-19 et al. / `LiuZH-19/SongGen` | 2025 (ICML 2025; HF checkpoint releases 2025) | GAP (not stated in README extract) | GAP (no VRAM figure in README) | GAP | ~30s clips in demo examples (paper/demo oriented; exact max GAP) | GAP | Text-to-song (vocals+accompaniment), research/demo oriented; not a cinematic underscore tool | Training code released per README | Apache License 2.0 (LICENSE.txt in repo). Commercial YT: YES by license, but 8GB viability/quality for underscore unknown | https://github.com/LiuZH-19/SongGen |
| HeartMuLa-oss-3B | HeartMuLa / MuLa Labs / `HeartMuLa/heartlib` | 2026 (arXiv 2601.10547; model releases Jan 2026 onward) | 3B (language model) + HeartCodec | Yes with constraints: lazy loading on single GPU; split modules across GPUs recommended; README says "lazy_load true" to save GPU memory on single GPU | Official: "10-12GB for both models simultaneously" when both loaded upfront; lazy_load recommended for limited VRAM (e.g., single 8GB GPU) but slower (README/third-party fork). 4060 8GB: borderline/possible with lazy_load, GAP for exact peak | Up to 240000 ms (240 s / 4 min) by default CLI arg | 48 kHz stereo output (README states HeartCodec reconstructs 48 kHz stereo; model ecosystem) | Song generation with vocals+lyrics/tags. Can be prompted by tags; instrumental-only control is limited/unclear (GAP). Not optimized for instrumental horror underscore | No official LoRA/fine-tune workflow documented; research checkpoints | Apache 2.0 (README/license update 2026-01-20). Commercial YT: YES | https://github.com/HeartMuLa/heartlib |

## Deep-Dive Notes

### ACE-Step 1.5 (2B, recommended family baseline)
- **Prompt adherence / control:** Hybrid LM + DiT architecture; LM plans blueprint/metadata/lyrics/captions via chain-of-thought; supports text2music, cover, repaint/edit, track separation, vocal2BGM, metadata control (BPM/key/scale/time signature), query rewriting, audio understanding. This is unusually control-rich for local open music models (source: ACE-Step README).
- **Cinematic horror/suspense fit:** Potentially good for instrumental underscore because it supports text-to-music without requiring vocals, metadata control, and repaint/edit for cue refinement. No official horror/suspense benchmark was found (GAP). 48 kHz stereo and up to 10-minute duration are strong for underscore beds.
- **Known weaknesses:** 8GB is at the lower tier; LM quality/features depend on VRAM tier. The official table recommends DiT-only or 0.6B LM on <=8GB. XL is not 8GB-safe. Windows/ROCm and some setups have had community-reported issues (not exhaustively validated here).
- **Install path (official):** `git clone https://github.com/ACE-Step/ACE-Step-1.5.git && cd ACE-Step-1.5 && uv sync && uv run acestep` (or `uv run acestep-api`). Models auto-download on first run. Python 3.11-3.12, CUDA recommended.

### ACE-Step 1.5 XL (4B)
- **Prompt adherence / control:** Same interface/capabilities as 1.5 family, higher quality target (README).
- **Cinematic horror/suspense fit:** Better quality potential, but hardware-incompatible for 8GB target.
- **Known weaknesses:** Official minimum is >=12GB VRAM with offload+quantization, >=20GB without offload; DiT weights ~9GB bf16 alone.
- **Install path:** Same repo/commands as ACE-Step 1.5, select `acestep-v15-xl-*` config on suitable GPU.

### YuE (original + quantized)
- **Prompt adherence / control:** Lyrics-to-song full-song generation (vocals + backing) with genre/language/vocal control. Strong for song structure; weaker for precise instrumental-only cinematic underscore.
- **Cinematic horror/suspense fit:** Limited for this project's use case (needs instrumental underscore/climax cues). Could produce dark songs, but vocals/lyrics orientation adds friction.
- **Known weaknesses:** Full model is VRAM-hungry (24GB limited; 80GB recommended for full song). Community exllamav2 quantization claims 8GB minimum but is non-official, slower/complex, and quality may degrade.
- **Install path (official):** clone `multimodal-art-projection/YuE`, install Python 3.8+/PyTorch + FlashAttention, run inference per README. Quantized path: see YuE issue #44 (`sgsdxzy/YuE-exllamav2`).

### YuE2-3B
- **Prompt adherence / control:** Symbolic planning (score first: melody/rhythm/chords/lyrics) then audio performance; interesting controllability concept.
- **Cinematic horror/suspense fit:** Still song-oriented (vocals+accompaniment), not an instrumental underscore specialist.
- **Known weaknesses:** License is non-commercial (CC-BY-NC 4.0 per siliconnoon). Community GGUF path is early.
- **Install path:** HF model `m-a-p/YuE2-3B`; community GGUF via audio.cpp dev branch (third-party, evolving).

### DiffRhythm (v1)
- **Prompt adherence / control:** Latent diffusion song generation with lyrics and style prompt; full-song lengths (1m35s base, 4m45s full).
- **Cinematic horror/suspense fit:** Moderate-low for this use case. It is a song generator; instrumental mode is mentioned in some summaries but not the core documented workflow. May be usable for dark backing tracks if prompted carefully (GAP).
- **Known weaknesses:** 8GB only with chunked decoding (base). VAE license is a commercial trap (Stability AI Community License). README/quality not comparable to newer 2026 models.
- **Install path:** clone `ASLP-lab/DiffRhythm`, install espeak-ng + requirements, run inference scripts with `--chunked` for low VRAM.

### DiffRhythm 2
- **Prompt adherence / control:** Improved block-flow-matching semiautoregressive design for full-length song generation with lyric alignment (paper/README).
- **Cinematic horror/suspense fit:** Song-oriented; instrumental generation listed as TODO.
- **Known weaknesses:** No VRAM specs published in README (GAP), so 8GB viability is unknown. Newer but less deployment-documented.
- **Install path:** clone `ASLP-lab/DiffRhythm2`, install espeak-ng + requirements, run `bash inference.sh` (weights auto-download).

### Stable Audio Open 1.0
- **Prompt adherence / control:** Text prompt + timing conditioning (`seconds_start`, `seconds_total`) via stable-audio-tools/diffusers. Good for sound design prompts.
- **Cinematic horror/suspense fit:** Good for drones, hits, risers, textures, ambience; weak for structured musical cues and no realistic vocals. 47s max means stitching for long underscores.
- **Known weaknesses:** $1M revenue cap license. Not equally good for all music styles; better at sound effects/field recordings than music (model card). 8GB feasibility depends on quantization/offload path.
- **Install path:** use `stabilityai/stable-audio-tools` or diffusers; download weights from HF (gated/terms). `pip install stable-audio-tools` / clone + `uv sync`.

### Stable Audio Open Small
- **Prompt adherence / control:** Text prompt + total seconds (up to 11s). Optimized for fast on-device generation.
- **Cinematic horror/suspense fit:** Useful for short SFX/stingers/risers, not for long underscore beds. 11s max is a major limitation.
- **Known weaknesses:** Short duration, no realistic vocals, English-biased, $1M revenue cap.
- **Install path:** stable-audio-tools with `stabilityai/stable-audio-open-small`; Arm-optimized deployment path also documented by Stability/Arm.

### MusicGen (AudioCraft)
- **Prompt adherence / control:** Text-to-music and melody-conditioned variant; simple API. Good for short instrumental loops.
- **Cinematic horror/suspense fit:** Decent for short instrumental textures/loops, but 32kHz mono and ~30s window limit cinematic use. No vocals (a plus for underscore).
- **Known weaknesses:** CC-BY-NC 4.0 weights block commercial YouTube monetization. Old (2023) compared to 2025/2026 models. No long-form structure.
- **Install path:** `pip install git+https://github.com/facebookresearch/audiocraft.git` (Python 3.9, PyTorch 2.1.0 per README), or Transformers.

### AudioLDM2
- **Prompt adherence / control:** Text-to-audio/music/speech; prompt + negative prompt support in diffusers; 10s default.
- **Cinematic horror/suspense fit:** Can produce atmospheres/SFX; less coherent for musical underscore than ACE-Step/MusicGen.
- **Known weaknesses:** CC-BY-NC-SA 4.0 license blocks commercial YouTube. Quality/age behind 2025-2026 models.
- **Install path:** `pip3 install git+https://github.com/haoheliu/AudioLDM2.git` or diffusers.

### MusicLDM
- **Prompt adherence / control:** Text-to-music latent diffusion; beat-synchronous mixup for diversity.
- **Cinematic horror/suspense fit:** Weak for production underscore (16kHz, 10s, older quality).
- **Known weaknesses:** Non-commercial license, 16kHz output, training script not provided, limited maintenance.
- **Install path:** clone `RetroCirce/MusicLDM`, configure `musicldm.yaml`, run `python infer_musicldm.py --text "..."`.

### Riffusion v1
- **Prompt adherence / control:** Text prompt interpolation over spectrogram images; real-time loop feel.
- **Cinematic horror/suspense fit:** Poor for professional underscore (artifact-prone, short loops, spectrogram conversion).
- **Known weaknesses:** No longer actively maintained; not a true waveform music model; quality limited.
- **Install path:** clone `riffusion/riffusion`, `pip install -r requirements.txt`, run CLI/streamlit/server.

### SongBloom
- **Prompt adherence / control:** Lyrics + 10s style prompt audio; interleaved autoregressive sketching + diffusion refinement. Strong for coherent song generation with vocals.
- **Cinematic horror/suspense fit:** Low for instrumental underscore (lyric/song-centric). Could be used for dark vocal tracks, not for clean documentary underscore beds.
- **Known weaknesses:** 8GB viability not officially confirmed; license text not retrievable from checked raw paths (GAP); prompt requires reference audio.
- **Install path:** clone `tencent-ailab/SongBloom`, `source set_env.sh`, run `python3 infer.py --input-jsonl ...` (HF models auto-download).

### SongGen (LiuZH-19)
- **Prompt adherence / control:** Text-to-song with lyrics, descriptive text, optional reference voice; mixed/dual-track modes.
- **Cinematic horror/suspense fit:** Low (song generation, short demo clips, not underscore-oriented).
- **Known weaknesses:** Research repo; VRAM/length not clearly documented for consumer 8GB; setup complexity.
- **Install path:** clone `LiuZH-19/SongGen`, conda env Python 3.9.18, install torch/flash-attn, `pip install -e .`.

### HeartMuLa-oss-3B
- **Prompt adherence / control:** Lyrics + tags conditioning, multilingual; 4-min output; high-fidelity 48kHz codec. Strong song control but tag/lyrics driven.
- **Cinematic horror/suspense fit:** Low-medium for this use case. It is a song-with-vocals model. Instrumental-only workflow is not clearly documented (GAP). Could be useful for dark songs, not clean underscore.
- **Known weaknesses:** 8GB is borderline (official says 10-12GB both loaded; lazy_load for single 8GB GPU possible but slower). Inference speed around RTF ~1.0 currently (TODO says acceleration pending).
- **Install path:** clone `HeartMuLa/heartlib`, `pip install -e .`, download HF/modelscope checkpoints, run `python ./examples/run_music_generation.py --model_path=./ckpt --version="3B"`.

## Rejected / Over-8GB Models

| Model | Reason rejected for 8 GB / this use case | Evidence |
|---|---|---|
| ACE-Step 1.5 XL (4B) | Officially requires >=12GB VRAM with offload+quantization, >=20GB without offload; DiT weights ~9GB bf16 | https://github.com/ace-step/ACE-Step-1.5 (README VRAM table / XL notes) |
| YuE (original full-precision) | Full-song generation recommends 80GB-class GPUs; <=24GB only for up to 2 sessions. 8GB only via non-official quantized hack | https://github.com/multimodal-art-projection/YuE |
| YuE2-3B | Community 8GB GGUF exists, but license is CC-BY-NC 4.0 (non-commercial) | https://siliconnoon.com/yue2-3b-a-3-billion-parameter-music-model-that-runs-on-8gb-of-vram |
| MusicGen (all weights) | Small/medium may run on 8GB, but model weights are CC-BY-NC 4.0 (non-commercial) => blocks commercial YouTube monetization | https://github.com/facebookresearch/audiocraft (LICENSE_weights) |
| AudioLDM2 | 8GB may be possible for some checkpoints, but license is CC-BY-NC-SA 4.0 (non-commercial) | https://github.com/haoheliu/AudioLDM2 (LICENSE) |
| MusicLDM | 16kHz/10s older model; license CC-BY-NC-SA 4.0 (non-commercial) | https://github.com/RetroCirce/MusicLDM |
| DiffRhythm 2 | License Apache 2.0 but no VRAM requirement published; 8GB viability unknown (GAP) => cannot recommend for 8GB | https://github.com/ASLP-lab/DiffRhythm2 |
| SongBloom | Promising capability, but license text not verified from official repo (GAP) and 8GB only claimed by third-party forks | https://github.com/tencent-ailab/SongBloom |
| SongGen (LiuZH-19) | Apache 2.0 but no VRAM/consumer hardware evidence; research demo clips; 8GB viability GAP | https://github.com/LiuZH-19/SongGen |
| HeartMuLa-oss-3B (strict 8GB safety) | Apache 2.0 and lazy-load may work on 8GB, but official simultaneous-load footprint is 10-12GB; 8GB is borderline and slow. Also vocal/song-oriented, not instrumental underscore | https://github.com/HeartMuLa/heartlib |
| Riffusion v1 | Technically light/usable, but unmaintained, low quality for cinematic underscore, and OpenRAIL-M use restrictions apply | https://github.com/riffusion/riffusion |
| Riffusion FUZZ (product/model) | "FUZZ" checked: Riffusion company product; no verifiable open weights/repo/model card for local 8GB deployment found during this audit. Open-weights claim: GAP/unverified => cannot recommend | https://riffusion.com / https://github.com/riffusion/riffusion (v1 only) |

## Ranked Recommendation for channel-studio

**Use case reminder:** instrumental horror, suspense, documentary underscore, and climax cues; 8GB VRAM / 7.7GB usable; Linux; commercial YouTube.

| Rank | Option | Why | Main risk / caveat |
|---|---|---|---|
| 1 | **ACE-Step 1.5 2B turbo/sft (DiT-only or 0.6B LM, INT8/offload) — keep as primary** | Best fit on constraints: MIT license (commercial YT clear), official 6-8GB tier, 48kHz stereo, 10s-10min, instrumental text2music, repaint/edit/cover, LoRA path. Already the current stack; no better verified 8GB+commercial+instrumental replacement found. | 8GB is entry tier (use DiT-only or 0.6B LM, not 1.7B/4B). Prompt adherence for horror/suspense needs local prompt testing (GAP). |
| 2 | **Stable Audio Open 1.0 (for SFX/texture layer only, via stable-audio-tools/diffusers with 8GB-safe settings)** | Best open option for horror textures/drones/hits/risers; 44.1kHz stereo; variable up to 47s; clear provenance/training disclosure. Useful as a complement to ACE-Step, not a replacement. | Stability AI Community License has $1M annual revenue cap + enterprise threshold; 8GB needs quantization/offload and is not an official "guaranteed" laptop profile. 47s max. |
| 3 | **Stable Audio Open Small (for short stingers/SFX only)** | Smallest/most deployable (341M, on-device design), same 44.1kHz stereo quality target for short sounds; good for quick risers/hits under 11s. | Same $1M revenue cap. 11s max makes it unsuitable for underscore beds/cues. |

**Options not ranked (do not adopt now):** DiffRhythm v1 (license trap in VAE + song-oriented), YuE quantized (complex hack + song-oriented), HeartMuLa (borderline 8GB + song-oriented), SongBloom (license unverified), MusicGen/AudioLDM/MusicLDM/YuE2-3B (non-commercial licenses).

## Audit Counts

- Total model families evaluated: 12 (ACE-Step 1.5/XL, YuE/YuE2, DiffRhythm/DiffRhythm2, SongBloom, SongGen, Stable Audio Open 1.0, Stable Audio Open Small, MusicGen/AudioCraft, HeartMuLa, MusicLDM, AudioLDM2, Riffusion v1). Required checks covered: ACE-Step 1.5/XL, YuE, DiffRhythm, SongGen/SongBloom, Stable Audio Open 1.0/Small, MusicGen/AudioCraft, HeartMuLa, MusicLDM/AudioLDM2, Riffusion v1; FUZZ also checked (no verifiable open weights found).
- Viable on 8 GB with commercial YT license (practical, documented or strongly evidenced): 3 (ACE-Step 1.5 2B turbo/sft/base with 0.6B-LM/DiT-only tier; Stable Audio Open 1.0 under Stability AI Community License <=$1M revenue; Stable Audio Open Small under same license). *Conditional/borderline excluded from this count: HeartMuLa lazy-load 8GB borderline, YuE exllamav2 community hack, DiffRhythm 1 base chunked but VAE license caveat.*
- Rejected: 10 entries in rejection table (includes over-8GB, non-commercial, unknown-8GB, poor-fit, or unverifiable-open-weights items; some are family variants).
- Primary URLs cited: 25
- GAP entries: 28

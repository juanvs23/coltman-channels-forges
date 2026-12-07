# E2E · fframes renders the chapter-2 hook, the same composition HyperFrames rendered

## What this run proves

`fframes` (Rust, `dmtrKovalenko/fframes` v1.4.4) can fill the render socket for a
real channel composition on this machine: the same three stills and the same
45.2 s narration that `tests/e2e/render-cap2-v2/` rendered with HyperFrames,
with measured time, determinism, loudness checks and ducking. It does **not**
prove the full chapter, motion, captions or a replacement gate.

## Date

2026-12-07.

## Scope

The hook of `render-cap2-v2` (three 1536×864 stills at 0–22 s, 22–36 s and
36–45.2 s; narration `hook-v2-con-silencios.wav`, 45.2 s), composed in
`evidence/composition/` as a workspace example of the clone at
`/mnt/1TB/IA/fframes/examples/channel-hook`. Music: the 75 s
`epic-orchestral-heroic` bed from the music library, trimmed to 45.2 s, −18 dB,
with fades. 1920×1080, 30 fps, x264 `crf 23`.

## Results (raw numbers in `evidence/results.log`, produced by `evidence/run-tests.sh`)

**Baseline, HyperFrames, same inputs:** 43.8 s wall, 6.86 MB, AAC 48 kHz.

| x264 preset | fframes run A | fframes run B (load average 14) | size |
| --- | --- | --- | --- |
| ultrafast | 6.3 s | 8.9 s | 27.5 MB |
| veryfast | 7.3 s | 11.8 s | 12.9 MB |
| medium | 15.5 s | 21.5 s | 16.4 MB |
| slow | 20.3 s | 28.0 s | 16.8 MB |

Run A was timed by hand with the machine quiet; run B is the script, taken while
Chrome and the desktop were busy (load average 14 on 12 threads). Both are
reported because the spread (about 35 %) is the honest uncertainty. **Against
the 43.8 s baseline that is 1.6× to 7× faster, depending on the preset and the
load.** (The project's advertised 30× is against Remotion, a different baseline,
and was not reproduced.) The files are 2–4× larger than
HyperFrames' at the same `crf`; picture quality was not compared.

| Renderer (veryfast) | wall | CPU time | GPU |
| --- | --- | --- | --- |
| `cpu` (tiny-skia) | 7.4 s / 11.2 s | 51 s / 65 s | — |
| `skia-cpu` | 31.3 s / 43.1 s | 54 s / 75 s | — |
| `gpu`, default | 9.1 s / 9.4 s | 31 s / 33 s | NVIDIA 0 % (apparently the Intel iGPU) |
| `gpu`, NVIDIA forced | 7.5 s / 8.6 s | 30 s / 32 s | NVIDIA 22–30 % |

## Findings

1. **It builds and renders here.** First build 4 min 28 s; the FFmpeg source
   build after the x264 mismatch 7 min 35 s; an edit to the composition rebuilds
   in 3 s.
2. **The GPU backend lowers CPU load by about half and does not change the wall
   time**: the CPU x264 encode is the bottleneck. To use the NVIDIA card set
   `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/nvidia_icd.x86_64.json`; otherwise
   the default run left the NVIDIA at 0 % (Vulkan lists the Intel iGPU first;
   inferred from that and from the forced run).
3. **Deterministic:** two renders with the same settings are byte-identical
   (same sha256 of the MP4).
4. **The checks the port asks for exist:** `inspect --fail-on warning` (195
   frames, no problems), `timeline`, `audio analyze` (the narration is
   −12.5 LUFS integrated, true peak −1.4 dBTP: 1.5 LU above the −14 LUFS the
   tool's own guide recommends for the web, a voice-forge mastering matter) and
   `frame`/`strip` (the contact sheet in `evidence/strip.png` was read to confirm
   the order and timing of the three scenes).
5. **Ducking works as declared, with one catch.** The engine reports the bed at
   −30 dB, ducked −12 dB, under the voice. Measured where the voice is silent
   (the two 0.9 s authored pauses), the bed drops exactly **12.0 dB with a single
   voice file** (the whole file counts as voice, so the authored silences never
   release the duck) and **9.7 and 8.6 dB with one track per paragraph** (a
   partial release: the duck holds 0.3 s and releases over 0.8 s). The level
   *during* the voice was not independently measured: subtracting the voice-only
   mix from the full mix failed, most likely from a sample offset between the two
   renders.
6. **Music at −18 dB under this voice is inaudible in the numbers**: integrated
   loudness is −12.5 LUFS with or without it. The bed needs to sit higher, or the
   voice be mastered lower, before ducking matters.
7. **A trap on this system:** a build that enables only `h264` links the
   prebuilt FFmpeg, which expects x264 build 163 while Nobara ships 165
   (`undefined symbol: x264_encoder_open_163`). It needs
   `FFMPEG_FORCE_BUILD=1` plus `cargo clean -p ffmpeg-sys-fframes`.

## Corrects the earlier spike entry

The first measurement of the repo's `audio-announce` example (47 s for 47 s) was
dominated by that example's own `preset slower`, not by the renderer, and its
"no GPU gain" was the Intel iGPU being picked. Both statements are superseded by
the table above.

## Still outstanding, honestly

- Only the hook, with static stills: no motion (Ken Burns), no captions, no
  transitions, no second voice. The chapter is ~20 minutes over 8 scenes.
- Quality was not compared with HyperFrames, only time and size.
- No `tools/gate.sh` equivalent: `inspect` and `audio analyze` are the raw
  material, but nothing wires them as a gate yet.
- The composition is Rust. Whether an agent writes it as reliably as HTML was not
  tested.
- Ducking *during* the voice, and the release over pauses longer than 1 s, are
  unmeasured.

## Evidence

- `evidence/results.log` — the raw output of `evidence/run-tests.sh`.
- `evidence/run-tests.sh` — repeats every measurement; run it from
  `/mnt/1TB/IA/fframes/examples/channel-hook`.
- `evidence/strip.png` — six frames across the 45.2 s render.
- `evidence/composition/` — `Cargo.toml`, `channel_hook.rs`, `main.rs`.
- The rendered videos and mixes (192 MB) stay outside the repository, in
  `/mnt/1TB/IA/fframes/examples/channel-hook/out/` (`hook_veryfast.mp4`,
  `mix_*.wav`).

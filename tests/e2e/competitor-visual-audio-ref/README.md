# Competitor visual/audio reference dissection

- Date: 2026-12-28
- Scope: read-only dissection. No changes to `catalogs/`, `agents/`, `workers/`, or channel profiles.
- Evidence (gitignored): `tests/e2e/competitor-visual-audio-ref/evidence/` (rule 11). Reproduce by re-running the same yt-dlp/ffmpeg/python commands.

## 1) Source (competitor) — downloaded/measured

Source URL: https://www.youtube.com/watch?v=cWUvWBzxaag

Downloaded asset (yt-dlp, <=1080p MP4): `evidence/competitor.mp4`
Subtitles (yt-dlp auto-subs, converted to SRT): `evidence/competitor.es-orig.srt`, `evidence/competitor.es.srt`
Metadata dumps: `evidence/competitor.meta.json` (yt-dlp -J), `evidence/competitor.ffprobe.json` (ffprobe).

| Field | Value (yt-dlp metadata) |
|---|---|
| Title | GPT-6.3 Astra vs Qwen 4 Local Para Programar |
| Channel | Jorge Marfil (`UCeHLJ4KCTC9GT5afsl9DY7A`) |
| Upload date | 20261222 (2026-12-22) |
| Duration | 2534 s (42:14) |
| View count (at fetch) | 7383 |
| Like count (at fetch) | 125 |
| Source format reported by yt-dlp | 3840x2160, 30 fps, av01.0.12M.08 + opus, webm (filesize_approx 235056487) |
| Subtitles | manual: none; auto-captions available (160 langs incl. `es-orig`, `es`, `en`) |

| Field | Value (ffprobe on downloaded `competitor.mp4`) |
|---|---|
| Container/size | MP4, 132877737 bytes (127 MiB), bit_rate 419477 b/s |
| Video | av1, 1920x1080, 30/1 fps, yuv420p, bit_rate 284705 b/s |
| Audio | aac, 44100 Hz, 2 ch, bit_rate 127999 b/s |
| Duration | 2534.156190 s |

## 2) Our reference (en-contexto pilot) — measured

Asset: `channels/en-contexto/nvidia-chips-ia-china/renders/pilot-delivery.mp4` (96M, local)

| Field | Value (ffprobe `evidence/en_contexto.ffprobe.json`) |
|---|---|
| Container/size | MP4, 100562031 bytes (96 MiB), bit_rate 1805693 b/s |
| Video | hevc, 1920x1080, 30/1 fps, yuv420p, bit_rate 1593238 b/s |
| Audio | aac, 48000 Hz, 2 ch, bit_rate 203600 b/s |
| Duration | 445.533008 s (7:25.53) |

## 3) Visual dissection (objective)

### 3.1 Frame extraction

Competitor (`evidence/competitor.mp4`):
- Interval frames (ffmpeg `fps=1/15,scale=1280:-2`, q:v 3): `evidence/comp_frames/comp_0001.jpg`..`comp_0169.jpg` (169 frames, every 15 s).
- Scene-change frames (ffmpeg `select='gt(scene,0.35)',showinfo`, vfr): `evidence/comp_frames_scene/scene_00001.jpg`..`scene_00053.jpg` (53 frames). Timestamps parsed from `evidence/comp_scene_detect.log`.
- Contact sheet: `evidence/comp_sheet.jpg` (13x13 tile of interval frames).

En-contexto pilot (`pilot-delivery.mp4`):
- Interval frames (every 15 s): `evidence/en_contexto_frames/pilot_0001.jpg`..`pilot_0030.jpg` (30 frames).
- Contact sheet: `evidence/en_contexto_sheet.jpg` (6x5 tile).

### 3.2 Visual change / shot duration (measured)

Scene-detect threshold: `gt(scene,0.35)` (ffmpeg). This is a coarse slide/scene-change detector; lower thresholds would catch smaller changes.

Competitor scene-change timestamps (53, seconds): 25.33, 52.20, 115.73, 146.90, 161.77, 282.67, 305.17, 312.33, 329.97, 384.47, 448.43, 474.53, 501.63, 536.20, 549.23, 561.40, 586.73, 620.50, 638.83, 757.03, 847.93, 1054.87, 1085.97, 1111.87, 1241.07, 1286.33, 1336.77, 1385.87, 1411.53, 1419.90, 1429.63, 1477.30, 1491.13, 1540.87, 1646.10, 1671.27, 1683.80, 1703.10, 1732.50, 1794.27, 1818.60, 1853.00, 1862.43, 1894.20, 2085.17, 2124.67, 2169.53, 2180.00, 2197.80, 2211.97, 2231.47, 2268.00, 2287.37.

Intervals between scene changes (n=52): min 7.17s, median 24.68s, mean 43.50s, max 190.97s, p10/p90 not computed separately (raw log available).

Interpretation (measured): visual changes are infrequent; median hold ~24.7s, with long holds up to ~191s. This is slide/presentation pacing, not fast-cut pacing.

En-contexto pilot: no scene-detect run executed (only interval frames/contact sheet extracted). **[NOT MEASURED]** for pilot scene-change distribution.

### 3.3 Frame signal metrics (objective proxies, Python/PIL/numpy)

Script output: `evidence/frame_metrics.json` (per-frame grayscale edge/contrast/brightness metrics).

Metrics (proxies, not semantic labels):
- `edge_mean`: mean absolute gradient (Sobel-like diff) — proxy for visual detail/edges.
- `high_edge_ratio`: proportion of pixels with gradient > 30 — rough proxy for text/line/graphic density.
- `contrast`: stddev of luminance.
- `bright`: mean luminance (0-255).

| Metric | Competitor (n=169 interval frames) | En-contexto pilot (n=30) |
|---|---:|---:|
| edge_mean mean / median | 3.049 / 2.803 | 5.201 / 5.053 |
| edge_mean p10 / p90 | 1.280 / 5.030 | 3.658 / 6.661 |
| high_edge_ratio mean / median | 0.0434 / 0.0403 | 0.0781 / 0.0759 |
| high_edge_ratio p10 / p90 | 0.0185 / 0.0747 | 0.0577 / 0.1013 |
| brightness mean / median | 42.43 / 32.21 | 208.36 / 208.07 |
| contrast mean / median | 57.69 / 48.52 | 71.33 / 72.48 |

Observation (measured): competitor frames are much darker (median luminance 32.2 vs 208.1) with lower edge-density proxy (0.040 vs 0.076). Pilot is consistently bright/high-contrast with higher edge proxy.

### 3.4 Layout varieties / intro-outro / text density (limits)

**NOT MEASURED (semantic classification unavailable):** no vision/OCR model used in this run (`tesseract`/`pytesseract` not installed). Cannot reliably classify "flowchart segments, icons/logos, comparison bars, photos/images, terminal/code, text cards" or exact text density by semantic category.

Evidence provided for manual review: `evidence/comp_sheet.jpg`, `evidence/comp_frames/*.jpg`, `evidence/comp_frames_scene/*.jpg`, `evidence/en_contexto_sheet.jpg`, `evidence/en_contexto_frames/*.jpg`.

Factual cues only (from measured signals, not semantic classification):
- Competitor: dark presentation-like frames dominate (median brightness 32.2/255). Scene changes are infrequent (median 24.7s). Some frames are near-black/very low edge (min edge_mean 0.055, min high_edge_ratio 0.00071), consistent with dark slides or fades; others higher edge (max 7.25) consistent with denser UI/text screens. Exact layout taxonomy requires manual/vision pass.
- En-contexto pilot: uniformly bright (median 208.1) and more consistent edge density (p10-p90 0.058-0.101), consistent with a persistent bright canvas/template; semantic layout types still require manual classification.

## 4) Audio/voice dissection (objective)

### 4.1 Extracted audio samples

Full mono 48k WAVs (ffmpeg): `evidence/audio_samples/competitor_full_48k.wav` (42:14.16), `evidence/audio_samples/en_contexto_pilot_full_48k.wav` (7:25.60).

Competitor segments (ffmpeg, from `competitor.mp4`):
- `evidence/audio_samples/intro_hook_10-60.wav` (ss=10, t=50)
- `evidence/audio_samples/middle_technical_1200-1260.wav` (ss=1200, t=60)
- `evidence/audio_samples/conclusion_2445-2495.wav` (ss=2445, t=50)

### 4.2 WPM (subtitle-based, measured with dedupe)

Source: `competitor.es-orig.srt` (auto-captions). Raw auto-captions are rolling/overlapping (2156 caption entries, 23105 raw words) which would overcount badly. A dedupe pass (overlap/suffix merge) was applied in Python (see `evidence/subtitle_stats_dedup.json`).

| Metric | Value |
|---|---:|
| Raw caption entries | 2156 |
| Deduped entries | 1079 |
| Deduped words | 7707 |
| Subtitle span | 4.129s -> 2535.818s (2531.689s) |
| Global WPM (deduped words / span) | 182.65 WPM |

Segment window stats (deduped subtitle words in window):
| Segment | Window | Words | WPM | Subtitle-covered seconds |
|---|---|---:|---:|---:|
| intro_hook | 10-60s (50s) | 176 | 211.20 | 49.77s |
| middle_technical | 1200-1260s (60s) | 190 | 190.00 | 59.74s |
| conclusion | 2445-2495s (50s) | 162 | 194.40 | 49.79s |

**Caveat:** auto-subtitles are not ground-truth transcript; dedupe is heuristic. Numbers are measured from that source, not manually verified.

### 4.3 Pauses / speech rhythm (ffmpeg silencedetect)

Tool: ffmpeg `silencedetect=noise=-35dB:d=0.3` (threshold and min duration reported). Logs: `evidence/silence_detect_-35dB_0.3s.txt`, `evidence/pilot_silence_-35dB_0.3s.txt`.

| Metric | Competitor (42:14.16) | En-contexto pilot (7:25.53) |
|---|---:|---:|
| Silence threshold / min silence | -35 dB / 0.3 s | -35 dB / 0.3 s |
| Silence intervals | 162 | 12 |
| Total silence | 74.084 s (2.92%) | 5.531 s (1.24%) |
| Speech time (total-silence) | 2460.072 s | 440.015 s |
| Pause median / p10 / p90 | 0.440 s / 0.320 s / 0.609 s | 0.436 s / 0.310 s / 0.556 s |
| Pause min / max | 0.300 s / 0.679 s | ~0.30 s / 0.872 s |
| Pause buckets | 0.3-0.6s: 141; 0.6-1.5s: 21; >=1.5s: 0 | n=12 (small sample) |
| Global WPM (deduped subtitle words / total duration) | 182.47 WPM | [NOT MEASURED - no transcript/subtitles] |
| Articulation WPM (deduped words / speech-only time) | 187.97 WPM | [NOT MEASURED - no transcript/subtitles] |

Observation (measured): competitor delivery is near-continuous; no detected pause >=1.5s at -35dB/0.3s, only 2.92% silence.

### 4.4 Loudness (ffmpeg loudnorm measurement pass)

Tool: `ffmpeg -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -` (measurement output).

| Metric | Competitor full | En-contexto pilot full |
|---|---:|---:|
| input_i (integrated LUFS) | -20.39 | -21.04 |
| input_tp (dBTP) | -2.91 | -3.98 |
| input_lra (LU) | 3.30 | 2.50 |
| input_thresh | -30.67 | -31.34 |

### 4.5 Pitch / F0 (librosa.pyin)

Tool: `librosa.pyin` (librosa 1.0.0), `fmin=C2 fmax=C7`, sr=22050, aggregated over 3 competitor segments (160s). Raw: `evidence/pitch_stats.json`.

| Metric | Aggregate (3 segments) |
|---|---:|
| Voiced frames / total | 5837 / 6892 (84.7%) |
| Median F0 | 130.81 Hz |
| p10 / p90 F0 | 102.63 Hz / 170.63 Hz |
| Min / max F0 | 65.41 Hz / 283.66 Hz |
| Range (p10-p90) | 8.80 semitones |
| Range (min-max) | 25.40 semitones |

Per-segment medians: intro 128.57 Hz, middle 130.81 Hz, conclusion 133.87 Hz.

### 4.6 Music/SFX presence

**NOT MEASURED (no source separation).** No Demucs/Spleeter/source-separation run. Objective indirect cues: low LRA (3.3 LU) and very low silence ratio (2.9%) are consistent with compressed continuous speech and/or continuous bed; this is not proof of music bed. Manual listening of `evidence/audio_samples/intro_hook_10-60.wav`, `middle_technical_1200-1260.wav`, `conclusion_2445-2495.wav` is required for confirmation.

## 5) Concrete proposed checklist (infographic + voice-rhythm rules)

Grounded in measured competitor signals + en-contexto pilot measurements. Items marked [PROPOSAL] are rules to test, not measured facts.

### Visual / infographic (persistent-canvas aligned)
- [PROPOSAL] **Change-state cadence:** target a meaningful visual state change every 15-30s (competitor median scene-change 24.7s; max hold 191s is too long for retention). No >45s static hold except deliberate proof moment.
- [PROPOSAL] **One canvas per pillar, not disposable slides:** keep a persistent world; changes are zoom/pan/highlight/state transitions, not full slide swaps.
- [PROPOSAL] **Text density cap:** max 1 claim + 1 number + 1 label on screen at once; avoid dense UI walls (use high-edge moments only for proof frames).
- [PROPOSAL] **Layout variety per segment:** alternate comparison bar / flow-step / entity card / proof frame; avoid one flat mind-map layout for whole episode.
- [PROPOSAL] **Dark/light intentionality:** competitor is dark (median luminance 32.2); our pilot is very bright (208.1). Choose per-channel tokenized palette deliberately; verify contrast/readability, not default brightness.
- [PROPOSAL] **Intro/outro structure:** first 5s = claim+stakes visual; last 10-15s = recap card + CTA (measure in next QA pass).

### Voice rhythm
- [MEASURED BASELINE] Competitor: 182.7 WPM global (deduped auto-sub), 188.0 WPM articulation, pauses median 0.44s / p90 0.61s / max 0.68s, silence 2.9%, LRA 3.3 LU.
- [PROPOSAL] **Target WPM band (ES):** 165-195 WPM for technical explainer; avoid <150 (drag) and >210 sustained (fatigue) unless short hype burst.
- [PROPOSAL] **Pause shape:** median 0.35-0.60s micro-pauses; insert intentional 0.8-1.2s beat every 20-35s before key claim; avoid >1.5s dead air except dramatic beat.
- [PROPOSAL] **Loudness:** integrated -16 LUFS +/-1, TP <= -1.0 dBTP, LRA 3-6 LU (competitor 3.3 LU = tight; allow slightly more breath for clarity).
- [PROPOSAL] **Pitch/naturalness check:** keep F0 range natural (competitor p10-p90 ~8.8 semitones); flag robotic monotone (<5 st p10-p90 over long span) or unstable spikes.
- [PROPOSAL] **Music/SFX:** if bed used, keep under voice (ducking) and preserve pause intelligibility; verify with listening pass (no automated separation in this audit).

## 6) Repro commands (exact)

```bash
mkdir -p tests/e2e/competitor-visual-audio-ref/evidence/{comp_frames,comp_frames_scene,en_contexto_frames,audio_samples}
yt-dlp -J "https://www.youtube.com/watch?v=cWUvWBzxaag" > evidence/competitor.meta.json
yt-dlp -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/best[height<=1080]" \
  -o "evidence/competitor.%(ext)s" --write-auto-subs --sub-langs "es-orig,es" --sub-format vtt --convert-subs srt \
  "https://www.youtube.com/watch?v=cWUvWBzxaag"
ffprobe -v quiet -print_format json -show_format -show_streams evidence/competitor.mp4 > evidence/competitor.ffprobe.json
ffmpeg -i evidence/competitor.mp4 -vf "fps=1/15,scale=1280:-2" -q:v 3 evidence/comp_frames/comp_%04d.jpg
ffmpeg -i evidence/competitor.mp4 -vf "select='gt(scene,0.35)',scale=1280:-2,showinfo" -vsync vfr -q:v 3 evidence/comp_frames_scene/scene_%05d.jpg 2> evidence/comp_scene_detect.log
ffmpeg -i evidence/comp_frames/comp_%04d.jpg -vf "scale=320:-2,tile=13x13:padding=4:margin=4" -q:v 3 evidence/comp_sheet.jpg
ffmpeg -i evidence/competitor.mp4 -vn -ac 1 -ar 48000 -c:a pcm_s16le evidence/audio_samples/competitor_full_48k.wav
ffmpeg -i evidence/audio_samples/competitor_full_48k.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -
ffmpeg -i evidence/audio_samples/competitor_full_48k.wav -af silencedetect=noise=-35dB:d=0.3 -f null - 2> evidence/silence_detect_-35dB_0.3s.txt
# Python (numpy/PIL/librosa/soundfile) used for deduped WPM, frame metrics, pitch stats; outputs in evidence/*.json
```

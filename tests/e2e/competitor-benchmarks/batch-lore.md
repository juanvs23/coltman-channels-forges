# Competitor benchmarks — lore-canon add-on (batch-lore)

- Date: 2026-12-28
- Scope: 3 lore-canon videos (representative long videos >=10 min). Evidence + metrics only; no vision/audio semantic audit (agent cannot see/hear).
- Evidence: `tests/e2e/competitor-benchmarks/evidence/lore/<slug>/` (gitignored per rule 11).
- Tools: yt-dlp (download/meta), ffmpeg/ffprobe (frames/sheet/scene/silencedetect/loudnorm), Python+numpy+PIL (frame proxies), librosa.pyin (F0), Python SRT rolling-caption dedupe (WPM).
- No catalogs/agents/workers/profiles modified. Null = unavailable/not measured; no fabricated values.
- Note: 3Huntle0 WPM corrected to `video.es-orig.srt` (original Spanish); auto-picked `en-orig` preserved in `metrics.json` as `subtitles_en_orig`. Luetin09/Baldermort use `en-orig` (original English).

## Summary table

| regime | slug | channel | duration_s | scenes | shot_med_s | shot_p10_s | shot_p90_s | shot_max_s | wpm_global | wpm_artic | silence_% | pause_med_s | pause_p90_s | LUFS | TP | LRA | F0_med_Hz | F0_p10 | F0_p90 | F0_st_p10p90 | bright_med | edge_med | highEdge_med | frames | sheet |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lore | 3huntle0 | 3Huntle0 | 1047 | 24 | 16.52 | 0.35 | 91.39 | 228.38 | 124.88 | 135.58 | 8.02 | 0.519 | 0.871 | -26.30 | -2.02 | 7.40 | 113.2 | 76.0 | 173.6 | 14.30 | 49.7 | 2.81 | 0.0213 | 80 | sheet.jpg |
| lore | luetin09 | Luetin09 | 3957 | 50 | 1.80 | 0.23 | 15.70 | 2662.27 | 157.07 | 166.01 | 7.30 | 0.390 | 0.674 | -15.88 | 0.28 | 3.10 | 127.8 | 89.3 | 159.2 | 10 | 52.8 | 2.59 | 0.0150 | 81 | sheet.jpg |
| lore | baldermort | Baldermort's Guide to Warhammer | 1096 | 9 | 2.20 | 0.07 | 6.46 | 15.84 | 143.33 | 155.39 | 8.58 | 0.523 | 0.870 | -16.37 | 0.53 | 4.90 | 103.8 | 70.9 | 142.7 | 12.10 | 66.4 | 3.25 | 0.0116 | 84 | sheet.jpg |

## Per-video details

### lore/3huntle0
- Title: El Reflejo Agrietado | Warhammer 40k Lore
- Channel: 3Huntle0
- URL: https://www.youtube.com/watch?v=Wwq3QcBXsnA
- Upload date: 20261211 | Duration: 1047s | Views (fetch): 49342 | Resolution: 1280x720
- Artifacts: `evidence/lore/3huntle0/sheet.jpg`, `evidence/lore/3huntle0/frames/` (80 frames), `evidence/lore/3huntle0/audio_samples/`, `evidence/lore/3huntle0/metrics.json`
- Subtitles used for WPM: video.es-orig.srt

### lore/luetin09
- Title: THE EMPEROR WAS DEFEATED - BEFORE - THE SIEGE OF TERRA | Warhammer 40,000 Lore/History
- Channel: Luetin09
- URL: https://www.youtube.com/watch?v=HUdsrOD3iBs
- Upload date: 20260522 | Duration: 3957s | Views (fetch): 423174 | Resolution: 1280x720
- Artifacts: `evidence/lore/luetin09/sheet.jpg`, `evidence/lore/luetin09/frames/` (81 frames), `evidence/lore/luetin09/audio_samples/`, `evidence/lore/luetin09/metrics.json`
- Subtitles used for WPM: video.en-orig.srt

### lore/baldermort
- Title: NO AI WARHAMMER 40000 LORE THE NAMES OF A CUSTODIAN GUARD!
- Channel: Baldermort's Guide to Warhammer
- URL: https://www.youtube.com/watch?v=Vy9EawFW64U
- Upload date: 20261127 | Duration: 1096s | Views (fetch): 28794 | Resolution: 1280x720
- Artifacts: `evidence/lore/baldermort/sheet.jpg`, `evidence/lore/baldermort/frames/` (84 frames), `evidence/lore/baldermort/audio_samples/`, `evidence/lore/baldermort/metrics.json`
- Subtitles used for WPM: video.en-orig.srt


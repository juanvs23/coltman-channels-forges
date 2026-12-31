# Competitor benchmarks — batch 1/2 (oc-peso)

- Date: 2026-12-28
- Scope: 7 videos (1 representative long video >=5 min per channel). Evidence + metrics only; no vision/audio semantic audit (agent cannot see/hear).
- Evidence: `tests/e2e/competitor-benchmarks/evidence/<regime>/<slug>/` (gitignored per rule 11).
- Tools: yt-dlp (download/meta), ffmpeg/ffprobe (frames/sheet/scene/silencedetect/loudnorm), Python+numpy+PIL (frame proxies), librosa.pyin (F0), Python SRT rolling-caption dedupe (WPM).
- No catalogs/agents/workers/profiles modified. Null = unavailable/not measured; no fabricated values.
- Note: for 3 Spanish-language videos (memorias-de-pez, visualpolitik, user-infog-wwT75YcyVa8) WPM was corrected to `video.es-orig.srt` (original language); the auto-picked `en-orig` is preserved in `metrics.json` as `subtitles_en_orig`.

## Summary table

| regime | slug | channel | duration_s | scenes | shot_med_s | shot_p10_s | shot_p90_s | shot_max_s | wpm_global | wpm_artic | silence_% | pause_med_s | pause_p90_s | LUFS | TP | LRA | F0_med_Hz | F0_p10 | F0_p90 | F0_st_p10p90 | bright_med | edge_med | highEdge_med | frames | sheet |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tech | bytebytego | ByteByteGo | 541 | 1 | null | null | null | null | 158.26 | 184.33 | 14.81 | 0.463 | 0.717 | -18.65 | -0.91 | 2.50 | 125.6 | 101.2 | 159.2 | 7.85 | 42.4 | 1.15 | 0.0183 | 90 | sheet.jpg |
| tech | fireship | Fireship | 384 | 72 | 3.21 | 1.13 | 9.43 | 53.89 | 206.26 | 205.85 | 0.55 | 2.092 | 2.092 | -25.39 | -2.99 | 2.70 | 100.3 | 88.3 | 119.3 | 5.20 | 74.7 | 4.11 | 0.0470 | 77 | sheet.jpg |
| affairs | economia-para-monos | Los Ecomonos | 626 | 162 | 2.84 | 1.16 | 7.08 | 26.88 | 138.31 | 140.16 | 1.45 | 0.328 | 0.426 | -22.11 | -3.19 | 4.30 | 83.4 | 70.5 | 98.0 | 5.70 | 201.5 | 2.35 | 0.0384 | 89 | sheet.jpg |
| affairs | memorias-de-pez | Memorias de Pez | 924 | 95 | 6 | 0.52 | 19.70 | 64.04 | 199.09 | 213.77 | 7.29 | 0.425 | 0.555 | -27.54 | -3.41 | 6.40 | 122.1 | 96.9 | 161.0 | 8.80 | 123.2 | 1.71 | 0.0103 | 84 | sheet.jpg |
| affairs | visualpolitik | VisualPolitik | 952 | 166 | 2.56 | 1.26 | 16.87 | 39.56 | 211.83 | 210.38 | 0.12 | 0.402 | 0.404 | -23.01 | -3.86 | 5.80 | 151.1 | 83.8 | 225.1 | 17.10 | 61.5 | 1.91 | 0.0209 | 87 | sheet.jpg |
| affairs | user-infog-wwT75YcyVa8 | Cognix | 1016 | 0 | null | null | null | null | 164.90 | 183.16 | 10.08 | 0.419 | 0.640 | -17.14 | -0.15 | 1.50 | 124.9 | 100.3 | 162.9 | 8.40 | 43.4 | 2.41 | 0.0438 | 85 | sheet.jpg |
| facts | kurzgesagt | Kurzgesagt – In a Nutshell | 959 | 35 | 15.82 | 3.93 | 51.95 | 100.08 | 129.44 | 128.95 | 0.39 | 1.877 | 2.419 | -18.99 | -3.03 | 3.10 | 122.8 | 73.8 | 154.7 | 12.80 | 52.0 | 1.19 | 0.0129 | 87 | sheet.jpg |

## Per-video details

### tech/bytebytego
- Title: What Is Redis Really About? Why Is It So Popular?
- Channel: ByteByteGo
- URL: https://www.youtube.com/watch?v=z_NbVtbgBJw
- Upload date: 20260218 | Duration: 541s | Views (fetch): 161960 | Resolution: 1280x720
- Artifacts: `evidence/tech/bytebytego/sheet.jpg`, `evidence/tech/bytebytego/frames/` (90 frames), `evidence/tech/bytebytego/audio_samples/`, `evidence/tech/bytebytego/metrics.json`
- Subtitles used for WPM: video.en-orig.srt

### tech/fireship
- Title: Anthropic's best model now comes with a very long naughty list...
- Channel: Fireship
- URL: https://www.youtube.com/watch?v=aPqG5OIbiJo
- Upload date: 20261222 | Duration: 384s | Views (fetch): 2735338 | Resolution: 1280x720
- Artifacts: `evidence/tech/fireship/sheet.jpg`, `evidence/tech/fireship/frames/` (77 frames), `evidence/tech/fireship/audio_samples/`, `evidence/tech/fireship/metrics.json`
- Subtitles used for WPM: video.en-orig.srt

### affairs/economia-para-monos
- Title: ¿Qué es la inflación? Explicado con plátanos
- Channel: Los Ecomonos
- URL: https://www.youtube.com/watch?v=8w_1GdNZvDw
- Upload date: 20250808 | Duration: 626s | Views (fetch): 299511 | Resolution: 1280x720
- Artifacts: `evidence/affairs/economia-para-monos/sheet.jpg`, `evidence/affairs/economia-para-monos/frames/` (89 frames), `evidence/affairs/economia-para-monos/audio_samples/`, `evidence/affairs/economia-para-monos/metrics.json`
- Subtitles used for WPM: video.es-orig.srt

### affairs/memorias-de-pez
- Title: TODOS los CONFLICTOS ACTIVOS en el mundo: ACTUALIZACIÓN
- Channel: Memorias de Pez
- URL: https://www.youtube.com/watch?v=KPqwPgcbOkg
- Upload date: 20261226 | Duration: 924s | Views (fetch): 66863 | Resolution: 1280x720
- Artifacts: `evidence/affairs/memorias-de-pez/sheet.jpg`, `evidence/affairs/memorias-de-pez/frames/` (84 frames), `evidence/affairs/memorias-de-pez/audio_samples/`, `evidence/affairs/memorias-de-pez/metrics.json`
- Subtitles used for WPM: video.es-orig.srt

### affairs/visualpolitik
- Title: El MAR de ARAL perdió el 90 % de su AGUA… y los TALIBANES van a por el mismo río @VisualPolitik
- Channel: VisualPolitik
- URL: https://www.youtube.com/watch?v=RdFiJx2WXkU
- Upload date: 20261227 | Duration: 952s | Views (fetch): 226056 | Resolution: 1280x720
- Artifacts: `evidence/affairs/visualpolitik/sheet.jpg`, `evidence/affairs/visualpolitik/frames/` (87 frames), `evidence/affairs/visualpolitik/audio_samples/`, `evidence/affairs/visualpolitik/metrics.json`
- Subtitles used for WPM: video.es-orig.srt

### affairs/user-infog-wwT75YcyVa8
- Title: NVIDIA acaba de crear su propio QWEN 4 35B… ¿ADIÓS a las GPU tradicionales?
- Channel: Cognix
- URL: https://www.youtube.com/watch?v=wwT75YcyVa8
- Upload date: 20261226 | Duration: 1016s | Views (fetch): 6211 | Resolution: 1280x720
- Artifacts: `evidence/affairs/user-infog-wwT75YcyVa8/sheet.jpg`, `evidence/affairs/user-infog-wwT75YcyVa8/frames/` (85 frames), `evidence/affairs/user-infog-wwT75YcyVa8/audio_samples/`, `evidence/affairs/user-infog-wwT75YcyVa8/metrics.json`
- Subtitles used for WPM: video.es-orig.srt

### facts/kurzgesagt
- Title: The Most Terrifying Virus on Earth
- Channel: Kurzgesagt – In a Nutshell
- URL: https://www.youtube.com/watch?v=h_eoe--f5Jk
- Upload date: 20261215 | Duration: 959s | Views (fetch): 10670456 | Resolution: 1280x720
- Artifacts: `evidence/facts/kurzgesagt/sheet.jpg`, `evidence/facts/kurzgesagt/frames/` (87 frames), `evidence/facts/kurzgesagt/audio_samples/`, `evidence/facts/kurzgesagt/metrics.json`
- Subtitles used for WPM: video.en-orig.srt


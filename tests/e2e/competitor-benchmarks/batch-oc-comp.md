# Competitor benchmarks (batch-oc-comp)

- Generated: 2026-12-28 (local)
- Scope: 7 targets (1 representative long video >=5 min each; no Shorts/livestreams)
- Evidence root: `tests/e2e/competitor-benchmarks/evidence/` (gitignored)
- Methods (per video): yt-dlp metadata; <=720p mp4 + m4a; auto/manual subs best-effort; frames sampled to ~64-100 + 8x8/10x10 sheet (`scale=320:-2,q:v 3`); ffmpeg scene-detect `gt(scene,0.35)`; 2 audio samples (intro/mid, 30-45s, 16k mono); silencedetect `noise=-35dB:d=0.3`; loudnorm `I=-16:TP=-1.5:LRA=11:print_format=json` (measured input_*); librosa.pyin (`sr=22050,fmin=C2,fmax=C7`) on intro sample; WPM from deduped subtitle cues (global=words/span, artic_silenceadj=words/(span-silence)); frame brightness/contrast/edge proxies (mean/std/Laplacian-gradient mean) over sampled frames.
- Notes: `null` = unavailable (reason in metrics.json/notes). No data fabricated.

## Summary

| regime/slug | channel | video title | url | duration_s | views | scene_cuts | shot_median_s | silence_ratio | LUFS_I | LRA | F0_median_hz | F0_range_st | WPM_global | WPM_artic | brightness_mean | contrast_std | notes |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|

| facts/curiosamente | CuriosaMente | ¿Qué le hacen las "Bebidas Energéticas" a tu cuerpo? | https://www.youtube.com/watch?v=YZEmzuqlAnw | 499 | 914836 | 48 | 10.333 | 0.0021 | -16.30 | 2.30 | 168.67 | 15.1 | 297.71 | 298.34 | 128.13 | 61.83 | subs=subs.es-orig.vtt (201 dedup cues); pyin=intro |
| facts/quantumfracture | QuantumFracture | La Velocidad de Este Chorro es MAYOR que la de la LUZ | https://www.youtube.com/watch?v=eLpXKTgEEbE | 802 | 1426612 | 11 | 51.76 | 0.0318 | -21.16 | 5.40 | 142.65 | 20.9 | 339.75 | 351.14 | 44.572 | 38.732 | subs=subs.es-orig.vtt (341 dedup cues); pyin=intro; audio 403 on separate dl; extracted from video |
| history/guerra-brutal |  Brutal War | El Peor Enemigo que el Imperio Español Crió en sus PROPIAS Filas: José de San Martín | https://www.youtube.com/watch?v=fPbvI9XRGmE | 3027 | 450896 | 359 | 5.483 | 0.0005 | -20.26 | 2.90 | 82.884 | 10.7 | 263.32 | 263.45 | 74.973 | 50.155 | subs=subs.es-orig.vtt (1159 dedup cues); pyin=intro; audio 403 on separate dl; extracted from video; yt-dlp n-challenge warnings (js runtime node used) |
| history/pero-eso-es-otra-historia | Pero eso es otra Historia | Los 16 TERREMOTOS más DESTRUCTIVOS de la HISTORIA 🌎 ¿Y qué pasa con el BIG ONE y Yellowstone? 🌋 | https://www.youtube.com/watch?v=58oh13TZcV0 | 3336 | 2127561 | 866 | 3.08 | 0.0006 | -22.53 | 2.80 | 193.75 | 18.066 | 343.82 | 344.03 | 120.79 | 50.408 | subs=subs.es-orig.vtt (1561 dedup cues); pyin=intro; yt-dlp n-challenge warnings (js runtime node used) |
| mystery/relatos-de-la-noche | Relatos de la Noche | LA VIRGEN DE LOS NIÑ0S MUERT0S (HISTORIA DE HORROR PARANORMAL) | https://www.youtube.com/watch?v=LMkNcOZHqO4 | 2333 | 502682 | 3 | 28.717 | 0.0026 | -19.21 | 8.40 | 69.296 | 8.14 | 242.53 | 243.16 | 11.669 | 4.488 | subs=subs.es-orig.vtt (890 dedup cues); pyin=intro; audio 403 on separate dl; extracted from video; yt-dlp n-challenge warnings (js runtime node used) |
| narration/user-narr-C3crA6fnNwk | Skymead Español | El pueblo de Skyrim donde nadie puede dormir | https://www.youtube.com/watch?v=C3crA6fnNwk | 910 | 2011 | 46 | 9.767 | 0.0144 | -15.57 | 2.70 | 105.64 | 11.2 | 315.99 | 320.61 | 87.389 | 31.9 | subs=subs.es-orig.vtt (366 dedup cues); pyin=intro; yt-dlp n-challenge warnings (js runtime node used) |
| narration/user-narr-MEt42xxNxpY | Maratonazo | El Silmarillion completo, contado fácil (animada) | https://www.youtube.com/watch?v=MEt42xxNxpY | 3566 | 218607 | 443 | 4.938 | 0.0421 | -14.64 | 3.80 | 111.28 | 14.6 | 311.17 | 324.87 | 86.356 | 38.523 | subs=subs.es-orig.vtt (1311 dedup cues); pyin=intro; yt-dlp n-challenge warnings (js runtime node used) |

## Selection notes
- `history/guerra-brutal`: searched "Guerra Brutal YouTube canal historia"; selected `fPbvI9XRGmE` (Guerra Brutal, 450,900 views, 3027s) as representative popular long (>=5min). Other channel candidates seen: `BXY7iUeig_8`, `mPawe2rP5-M`.
- `facts/curiosamente`: resolved via `@Curiosamente` (channel display name "CuriosaMente").
- Narration targets used the exact provided URLs.

## Failures / caveats
- `history/guerra-brutal`: separate audio-only download returned HTTP 403 (yt-dlp n-challenge warning); audio extracted from downloaded video (`ffmpeg -i video.mp4 -vn -acodec copy audio.m4a`). All measurements completed.
- yt-dlp reported `n challenge solving failed` / JS runtime warnings on several downloads; downloads succeeded using `--js-runtimes node --remote-components ejs:github` (node v26.9.0 available). No other download failures.
- WPM uses subtitle cue dedupe (overlap/prefix rolling-caption heuristic); auto-caption timing can inflate/deflate articulation slightly. `WPM_artic` uses silence-adjusted span (`span - silencedetect total silence`).
- Scene-detect uses `gt(scene,0.35)` on full video; shot intervals computed from cut timestamps including 0/duration boundaries.

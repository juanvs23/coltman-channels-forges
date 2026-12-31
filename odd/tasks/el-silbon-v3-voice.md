# El Silbón v3 — segmentación y síntesis de voz

## Objetivo
Segmentar y sintetizar la voz del guion aprobado `channels/el-umbral/el-silbon/script/el-silbon-v3-draft.md` (v3) para El Umbral, sin mezclar música/SFX, sin render de video, sin upload y sin modificar git.

## Por qué
El guion v3 está aprobado para lectura/producción de voz; se necesita el YAML segmentado, el guion para voice-forge y la narración sintetizada con métricas de calidad.

## Alcance
- Entrada: `channels/el-umbral/el-silbon/script/el-silbon-v3-draft.md`
- Salidas nuevas: `channels/el-umbral/el-silbon/script/el-silbon-v3-segmented.yaml`, `channels/el-umbral/el-silbon/script/el-silbon-v3-guion.yaml`, `channels/el-umbral/el-silbon/audio-v3/` (fragments + narration.wav + timings.json + manifest)
- No tocar: `audio/`, `audio-v2/`, git state, video, música/SFX

## Restricciones / decisiones
- Narrador único: guardian-del-umbral-v2 (slug mapeado en workers/voice-slugs.yaml).
- <= 240 chars por línea; emoción contextual por línea (`emotion_context` siempre presente).
- Ejes cerrados: happy, angry, sad, afraid, disgusted, melancholic, surprised, calm o null.
- Rampa emoción: max_step <= 0.25, puente <= 0.15 al cambiar eje.
- Pausas escaladas por acto de habla según `reports/prosodia-ritmos-tts-2026-12-27.md`.
- Sin voces no aprobadas; sin invención de contenido.

## Checklist
- [x] T1: Segmentar el draft v3 a `el-silbon-v3-segmented.yaml` (verbatim, líneas <=240 chars, emotion+emotion_context por línea, pausas por acto de habla).
- [x] T2: Pasar `emotion_lint.py` y `narration_lint.py --channel el-umbral` hasta limpio.
- [x] T3: Generar `el-silbon-v3-guion.yaml` con `tools/guion.py`.
- [x] T4: Sintetizar narración en `audio-v3/` (fragments+trim+join) produciendo narration.wav, timings.json, fragments/.
- [x] T5: Correr prosody-check / artifact checks y reportar métricas.

## Criterios de aceptación
- Linters limpios (emotion_lint, narration_lint). ✅
- Guion generado con voz guardian-del-umbral-v2. ✅
- `audio-v3/narration.wav`, `audio-v3/timings.json`, `audio-v3/fragments/` existen. ✅
- Métricas reportadas: líneas, palabras, duración, WPM, distribución de emociones, flags TAIL_BURST/CLIPPING/HF_HARSHNESS/FLAT_EMOTION. ✅
- No se modificó audio/ ni audio-v2/ ni git. ✅ (worker no tocó git; audio/audio-v2 intactos)

## Verificación
- `python3 tools/emotion_lint.py ...` → 0 violaciones
- `python3 tools/narration_lint.py ... --channel el-umbral` → 0 violaciones
- `voice-forge prosody-check` → ejecutado (ver reporte)
- Conteo: 378 fragments wav + manifest, narration.wav, timings.json

## Estado
- Completado 2026-12-29. Render+join+prosody-check OK. Flags: TAIL_BURST 2, HF_HARSHNESS 1, CLIPPING(clip_count>0) 1, FLAT_EMOTION 37.

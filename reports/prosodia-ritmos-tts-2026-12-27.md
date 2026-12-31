# Prosodia, ritmos y controles reales TTS — investigación estricta (2026-12-27)

- `retrieved_at`: 2026-12-27
- Alcance: inspección read-only de `/mnt/1TB/IA/voice-forge` (motor/adapter/schema/servicio) y `/mnt/1TB/IA/video-channels/channel-studio/tools/emotion_lint.py`, contrastada con fuentes académicas/técnicas verificables.
- Regla: sin datos de memoria no trazables; controles listados solo con evidencia de código; correlatos acústicos solo con fuente viva citada (autor, año, URL).

## 1) Controles REALES que acepta hoy nuestro motor TTS

### 1.1 Identidad del motor (evidencia)

- Motor narración: **IndexTTS-2.5** host HTTP (speech-only). `engines/index_tts_host.py` L2-L4 ("HTTP host for IndexTTS-2.5 narration"), L437-L444 (`engine: indextts`, `sample_rate: 22050`, `supports_emotion/cloning: true`, `languages: es,en,zh,ja,yue,ko`).
- Carga upstream: `IndexTTS2` de `indextts.infer_v2_5` (`engines/index_tts_host.py` L351-L361), `use_bf16=device.startswith("cuda")`, `device=cuda:0` o CPU fallback (L353-L361). Modelo por defecto `<repo>/models/IndexTTS-2.5` (`L88-L90`, `L318-L346`).
- Wiring: `engines.yaml` indextts `role:speech`, `isolation:http-host`, `supports_emotion/cloning:true`, `min_vram_gb:6.0` (L101-L118). `src/voiceforge/config.py` default `speech_engine="indextts"` (L119,L180-L186). `container.py` selecciona `IndexTTSHttpEngine` (L81-L103).
- No existe `schema guion.yaml` en voice-forge (búsqueda de `*schema*guion*` sin resultados). La "schema" del guion se aplica en código: `src/voiceforge/domain/script.py` + `src/voiceforge/domain/models.py`.

### 1.2 API host `/synthesize` (contrato real)

Fuente: `engines/index_tts_host.py` (allowlist/validación L111-L120,L152-L199; build kwargs L214-L241; infer L385-L409). La validación se duplica en cliente (`src/voiceforge/adapters/secondary/index_tts_mapping.py`).

| Control (nombre exacto) | Tipo | Rango / default / permitido | Dónde se aplica | ¿Afecta prosodia/duración/emoción/audio real? |
|---|---|---|---|---|
| `text` | string (requerido) | no vacío | host L164-L167, L218; mapping L99-L100 | **Sí**. Texto sintetizado (`model.infer(**kwargs)`). |
| `ref_audio` | string (requerido) | no vacío (path) | host L164-L167, L217 (`spk_audio_prompt`) | **Sí**. Audio de referencia para clonación/timbre. |
| `out_path` | string (requerido) | no vacío (path) | host L119,L164-L167,L219,L386-L410 | **Sí (I/O/salida)**. Dónde se escribe el WAV; no es knob acústico del modelo, pero requerido para producir resultado. |
| `ref_transcript` | string o null/ausente (opcional) | si presente debe ser string; null se descarta | host L116,L168-L173; mapping L113-L114 | **Aceptado pero NO-OP para audio/prosodia**. El host lo acepta por homogeneidad y lo ignora: "no transcript arg upstream" (L33-L35,L168-L171). Nunca pasa a `infer`. |
| `language` | string o null/ausente (opcional) | normalizado a `ES/EN/ZH/JA/KO/YUE` (`_LANGUAGE_CODES` L122-L129); default `ES` si falta (L204-L211); no soportado => 400 | host L174-L178,L204-L211,L220 | **Sí (reenviado)**. Se pasa como `lang` a `infer` (L220). El efecto fonético/prosódico depende del engine upstream; el host sí lo transmite. |
| `emo_vector` | secuencia de 8 números o ausente | exactamente 8 valores, cada uno `0..1`; orden fijo `[happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]` (L106-L109,L183-L189) | host L179-L189,L235-L241; mapping L26-L35,L59-L70 | **Condicional**. Vector no-cero => se envía como `emo_vector` + `emo_alpha` a `infer` (L235-L239). Vector todo-cero/ausente => se omite para tomar la ruta neutral medida (L239-L241,L107-L110). |
| `emo_alpha` | número o ausente | `0..1`; default `0.6` cuando se aplica emoción (L233,L238) | host L190-L194,L233,L238 | **Sí cuando se aplica emoción**. Se pasa a `infer`. No tiene efecto en ruta neutral (vector cero omitido). |
| `emo_text` | string o null/ausente (opcional) | texto libre; **solo usable si host arrancó con QwenEmotion habilitado** (`VF_INDEXTTS_USE_QWEN_EMO=1`). Si llega con QwenEmotion apagado => 400 (no silent drop) | host L174-L178,L223-L235; env gate L327-L330 | **Sí cuando está habilitado**: activa `use_emo_text=True`, envía `emo_text` y `emo_alpha`, y tiene precedencia sobre `emo_vector` (L231-L235). **Rechazado** si QwenEmotion desactivado (default off por OOM en 8GB, L40-L46). |
| `duration_factor` | número o ausente | `0.5..2.0`; default `1.0` (L195-L199,L221) | host L195-L199,L221 | **Sí, duración/prosodia global**. Se pasa a `infer` como `duration_factor` (L221). Doc: upstream redimensiona mel uniformemente tras GPT — estiramiento uniforme, no modelo de pace (L47-L48). |

### 1.3 Controles de runtime/entorno que sí afectan (no campos por línea del payload)

| Control | Tipo/rango/default | Dónde | Efecto real |
|---|---|---|---|
| `VF_INDEXTTS_TEMPERATURE`, `VF_INDEXTTS_TOP_P`, `VF_INDEXTTS_TOP_K` | temp `(0,2.0]`, top_p `(0,1.0]`, top_k `>=1`; omitidos si no están/empty | `engines/index_tts_host.py` L276-L294,L385 | Se pasan a `infer(**kwargs)` (evidencia tests L163-L179). Efecto acústico final depende de que upstream los consuma; el host sí los reenvía. |
| Semilla fija | constante `SEED=1986` (L97), sin control API | L298-L305,L390 | **Sí** sobre reproducibilidad/no determinismo. No hay control por request. |
| `VF_INDEXTTS_USE_QWEN_EMO` | bool env (`1/true/yes/on`), default `0` off | L327-L330,L355-L361,L224-L231 | **Sí**. Carga o no modelo de emoción por texto; habilita/rechaza `emo_text`. |
| Modo low-VRAM + `FULL_LINE_MAX_CHARS` | `FULL_LINE_MAX_CHARS=240` (L104); activo si `model.low_vram` true y texto <=240 chars | L391-L405,L428-L447 | **Sí** sobre estructura temporal/pausas. En low-VRAM upstream segmenta textos largos (split >40 chars en puntuación) y une con 200 ms de silencio; para textos <=240 chars el host fuerza inferencia de una pieza (quita/restaura `low_vram`) para evitar reseteos/picos de pausa (L49-L61,L73-L84). |
| Fade-out cola | fijo 25 ms coseno, WAV 16-bit mono | L252-L273,L408 | **Sí**. Modifica muestras finales (anti-click). |
| `VOICEFORGE_INDEXTTS_MODEL` / `VF_INDEXTTS_MODEL_DIR`, `VF_INDEXTTS_SRC` | paths | L318-L347 | Qué modelo/código carga; no control prosódico por línea. |
| `VF_LOCK_PATH` | path, default `out/engine.lock` | L510-L527 | Operacional (singleton), sin efecto audio. |

### 1.4 Controles de schema/guion (voice-forge) que alimentan o rodean el TTS

Fuente: `src/voiceforge/domain/models.py`, `src/voiceforge/domain/script.py`, `src/voiceforge/application/dialogue_service.py`, `src/voiceforge/adapters/secondary/index_tts_mapping.py`.

| Control (nombre exacto) | Tipo | Rango / default | Dónde se valida | Efecto real |
|---|---|---|---|---|
| `lines[].voice` | string requerido | no vacío | script L144-L147; modelo/service L117-L124 | **Sí**. Resuelve voz catálogo (`ref_audio`, `language`, `ref_transcript`). |
| `lines[].text` | string o null | requiere `text` o `source` (no ambos) | models L180-L186; script L153 | **Sí**. Contenido a sintetizar; también se parsean marcadores `[pause]`. |
| `lines[].source` | string/path o null | mutuamente excluyente con `text` | models L180-L186; script L154; service L142-L162 | **Sí, pero NO TTS**. Línea "actuada": se convierte timbre (`timbre.timbre`) y se ignoran `emotion`/`speed` (L81-L85,L154-L162). |
| `lines[].emotion` | mapping (`axis -> 0..1`, opcional `intensity`, opcional `hint`) o string hint o null | `intensity` default `0.6`, rango `0..1`; axes 0..1; axis desconocido rechaza | script L100-L122; models L48-L56 | **Sí en líneas sintetizadas**. Se mapea a `emo_vector/emo_alpha/emo_text` (mapping L59-L117). Ignorado en líneas actuadas. |
| `lines[].emotion.hint` | string libre | opcional | script L115-L117; mapping L111-L112 | **Sí (si QwenEmotion activo)**. Se convierte en `emo_text`. Si host sin QwenEmotion => error 400. |
| `lines[].speed` | número | default `1.0`; `0.5..2.0` | models L187-L188; script L156; mapping L79-L86 | **Sí en líneas sintetizadas**. No va al host como `speed`; se convierte a `duration_factor = 1/speed` clamp `0.5..2.0`. Ignorado en líneas actuadas. |
| `lines[].tempo` | número o null | default `None`; `0.5..1.5` si se fija | models L191-L192; script L158; service L126-L136,L176-L180 | **Sí post-síntesis** (solo líneas sintetizadas). Time-stretch externo manteniendo pitch (`TimeStretcher`); no lo consume IndexTTS. Sin stretcher configurado y tempo !=1 => error. |
| `lines[].pause_after_ms` | int | default `350`; `0..10000` | models L189-L190; script L157; service L153,L185,L200-L235 | **Sí en montaje/ensamblado**, no en el modelo TTS. Se aplica como silencio en assembler/manifest. |
| Marcador `[pause]` dentro de `text` | `[pause]`, `[pause 500]`, `[pause 500ms]`, `[pause 0.5s]` | default 350 ms; clamp `0..10000`; adyacentes se suman; marcador malformado pasa como texto | script L26-L97; service L164-L168,L189-L235 | **Sí en ensamblado** (líneas sintetizadas). Parte el texto en spans, sintetiza por span, inserta silencio exacto; el stretch nunca toca el silencio. No es control del modelo TTS. |
| `## chapter:` (marcador de capítulo) | texto crudo YAML/comment | header solo puede tener `title` | script L24,L180-L279 | **No** afecta audio/prosodia; solo estructura. |

### 1.5 Lo que NO existe hoy como control real del motor (gaps explícitos)

- **No hay control directo de F0/contorno entonativo** (ni picos, ni final rise/fall por acto de habla) en API host IndexTTS. Solo emoción por vector/texto y `duration_factor`.
- **No hay control directo de energía/loudness/intensidad acústica** por request (solo `emo_alpha` como peso de emoción; no dB/LUFS de síntesis).
- **No hay control directo de calidad vocal** (breathy/creaky/whispery/jitter/shimmer) en payload.
- **No hay control directo de pausas internas por ms en el modelo TTS**. Las pausas se hacen fuera del motor: `pause_after_ms` y `[pause]` en script/assembler; además low-VRAM puede insertar ~200 ms al unir segmentos (efecto colateral, no control fino).
- **No hay control de velocidad fonética real (WPM/sílabas/s)**: `speed` (dominio) solo mapea a `duration_factor` (estiramiento uniforme mel, 0.5..2.0) y `tempo` es post-stretch externo.
- **`emo_text` está apagado por defecto** (`VF_INDEXTTS_USE_QWEN_EMO=0`); si se envía sin habilitarlo, falla 400.
- **`ref_transcript` es aceptado pero ignorado**.
- **No hay seed por request** (seed fija 1986).
- **Sin campo `emotion_context` en voice-forge**: existe en channel-studio lint, no en schema/modelo de voz-forja.

## 2) Validación local de emoción/pausa en este repo (`tools/emotion_lint.py`)

Fuente: `/mnt/1TB/IA/video-channels/channel-studio/tools/emotion_lint.py` (leído 2026-12-27).

| Control/regla (nombre exacto) | Tipo/rango | Dónde se aplica | Efecto real |
|---|---|---|---|
| `emotion.emotion` (axis) | enum cerrado: `happy, angry, sad, afraid, disgusted, melancholic, surprised, calm` | `AXES` L26-L27; `_extract_emotion` L57-L74 | Rechaza eje desconocido. (`null` se acepta como ausencia total de emoción, L57-L60). |
| `emotion.intensity` | numérico `0..1`; techo por defecto `0.60` (`--max-intensity`) | L71-L76,L91-L92 | Rechaza fuera de 0..1 o sobre techo. |
| Forma de `emotion` | objeto con **exactamente** claves `emotion`, `intensity` (o `null`) | L61-L64 | Rechaza esquema malformado. |
| Rampa por hablante (`max_step`) | delta abs entre líneas adyacentes del mismo hablante `<= 0.25` por defecto | `lint_emotions` L106-L125, CLI L150-L153 | Rechaza saltos bruscos de intensidad. |
| Puente en cambio de eje | si cambia eje y par no compatible, `min(prev,curr) <= 0.15` (bridge) | `BRIDGE_MAX` L28,L32-L39,L126-L136 | Rechaza cambio de familia emocional sin pasar por neutral/bajo. |
| `emotion_context` (gate perspectiva) | string no vacío requerido solo cuando `happy` + lexema de pérdida/tragedia | L40-L45,L96-L104 | **Sí**: evita `happy` plano sobre texto de muerte/tragedia salvo contexto explícito de perspectiva. No evalúa verdad semántica profunda, solo presencia de contexto. |
| `--max-step`, `--max-intensity` | CLI | L150-L153 | Ajustan umbrales de lint. |

**Lo que emotion_lint NO controla:** pausas (`pause_after_ms`), velocidad/WPM, puntuación, F0, energía, calidad vocal, duración de oración, contorno interrogativo/exclamativo. Solo valida emoción/estructura en `segmented.yaml`.

## 3) Correlatos acústicos en español (fuentes verificables) — 6 actos de habla

> Nota de evidencia: los valores numéricos exactos disponibles provienen sobre todo de habla emocional actuada en español (Montero 1999) y de estudios de entonación (preguntas/declarativas) con foco en contorno/F0. Donde no hay número ms/F0 robusto verificado para un acto específico en español, se marca **GAP**.

### Fuentes (todas verificadas vivas, 2026-12-27)

1. **Montero, J. M.; Gutiérrez-Arriola, J.; Colás, J.; Enríquez, E.; Pardo, J. M. (1999).** "Analysis and modelling of emotional speech in Spanish". *Proceedings of the XIVth International Congress of Phonetic Sciences (ICPhS 99)*, San Francisco, pp. 957-960. URL: https://oa.upm.es/98620/1/59_Ponencia_Pardo.pdf
2. **Montero, J. M.; Gutiérrez-Arriola, J.; Colás, J.; Macías-Guarasa, J.; Enríquez, E.; Pardo, J. M. (1999).** "Development of an Emotional Speech Synthesiser in Spanish". *6th European Conference on Speech Communication and Technology (Eurospeech 1999)*, Budapest. URL: https://www.isca-archive.org/eurospeech_1999/montero99_eurospeech.pdf
3. **Armstrong, Meghan E. (2010).** "Intonational Encoding of Pragmatic Meaning in Puerto Rican Spanish Interrogatives". *Speech Prosody 2010*, Chicago, IL, USA. URL: https://www.isca-archive.org/speechprosody_2010/armstrong10_speechprosody.pdf
4. **García, Miguel (2016).** "The Intonational Phonology of Peruvian Amazonian Spanish: Rising Pitch Accents and Peak Alignment in Declarative Utterances". PhD thesis, The Ohio State University. URL: https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1468797244&disposition=inline

### Datos concretos extraídos (con locator)

**Montero et al. 1999 (ICPhS, oa.upm.es) — español, actor profesional, emociones simulated: happy/sad/cold anger/surprise/neutral.**
- Diseño/corpus: "Two sessions (3 passages and 15 sentences of neutral-content text)... simulating four emotions (happiness, sadness, cold anger and surprise) and a neutral speaking style" (p.957, §2.1). "Up to 2000 phonemes per emotion..." 
- F0 (tabla 4, p.959, enunciados, Hz, media ± sd): Neutral 1st syllable 135 (±10.5), peaks slope 38.8; Happy 175 (±25.2), slope 70.9; Sad 113 (±14.8), slope 29.6; Cold anger 130 (±19), slope 127; Surprise 217 (±32.2), slope -56. Último pico (interrogativa): Neutral 124, Happy 192, Sad 113, Cold anger 166, Surprise 146.
- Duración (tabla 2, ratios vs neutral): Sad alarga vocales/consonantes/diptongos (1.10/1.17/1.53) y sílabas (1.13, duración intrínseca 1.26); Happy acorta ligeramente consonante (0.92) pero no de forma uniforme; Angry acorta vocal 0.91 y acelera/suena más tenso en patrón global. 
- Pausas (tabla 3, ms): pausa antes de '.' Neutral 910 ms, Happy 420 ms, Sad 1176 ms, Surprise 547 ms, Angry 578 ms. Otras pausas: Neutral 514 ms, Happy 316 ms, Sad 697 ms, Surprise 346 ms, Angry 376 ms.
- Calidad vocal: cold anger "presence of a pitch-correlated noise..." / glotis forzada (p.957 §2.2); happiness mostró variabilidad de contorno por foco (p.957).
- Reconocimiento (tabla 1): Neutral 76.2%, Happy 61.9%, Sad 81.0%, Angry 95.2%, Surprise 90.5% (copy-synthesis).

**Montero et al. 1999 (Eurospeech, ISCA) — mismo dataset/modelado.**
- Confirma: "prosodic elements such as pitch, tempo and stress are not the only acoustic correlates..." (p.1, Intro); para cold anger hubo dificultad por calidad vocal; pre-pause lengthening y subida F0 en sorpresa (p.2-3). No da tabla numérica nueva más allá de reconocimiento, pero respalda correlatos multimodales.

**Armstrong (2010, Speech Prosody, ISCA) — preguntas PR español.**
- Actos/condiciones: information-seeking questions (ISQ), confirmation-seeking questions (CSQ), biased negative questions, counter-expectation questions (p.1-2).
- Contornos nucleares observados (PRS): `H* L%` (caída final con pico alto en tónica nuclear), `(H+)L* HL%` (tono bajo/plano en tónica + subida corta y caída final en postónica; común en contra-expectativa/incredulidad), `H+L* L%` (caída desde tono alto líder), `L+¡H* L%` (upstepped). 
- Distribución reportada: `H+L* L%` 52% en ISQ y menos preferido para contextos sesgados; `H* L%` 41% en ISQ; `(H+)L* HL%` 18% total y consistente para incredulidad/contra-expectativa (p.2-3). Preguntas PRS suelen mostrar **caída final a tono bajo** (no rise final típico inglés) (p.1).
- Implicación: el acto/pragmática (información vs confirmación vs incredulidad) cambia configuración nuclear F0; no hay una sola "entonación de pregunta" en español.

**García (2016, Ohio State thesis) — declarativas en español amazónico peruano.**
- Foco: alineamiento de picos F0 en declarativas (broad/narrow/contrastive focus). Hallazgo: "F0 peaks are realized within the boundaries of the lexically stressed syllable" (abstract/§4.2) y "F0 rise time is not temporally fixed" (abstract). Aporta evidencia de contorno declarativo (subida prenuclear/postnuclear y pico ligado a sílaba tónica), no de exclamación/ironía.

## 4) Matriz accionable (Acto -> reglas) con mapeo a controles existentes

Leyenda de mapeo a motor actual (IndexTTS vía voice-forge):
- `emotion`: eje + `intensity` (0..1) + `hint` (solo si QwenEmotion activo).
- `pause_after_ms`: silencio de ensamblado (0..10000 ms, default 350). No es pausa interna del modelo.
- `speed` (dominio) -> `duration_factor` = `1/speed` clamp 0.5..2.0 (uniforme). `tempo` = post-stretch 0.5..1.5.
- **No disponible:** control directo de contorno F0, energía dB, voice quality, pausa fonética interna, WPM exacto.

| Acto de habla | Correlatos acústicos en español (evidencia) | Reglas de texto/puntuación (guion) | Rango `emotion` sugerido (motor actual) | `pause_after_ms` sugerido | Largo de oración sugerido | Gaps / cautelas |
|---|---|---|---|---|---|---|
| Declarativa / informe (neutra) | Español declarativo: picos F0 alineados dentro de sílaba tónica; rise time no fijo (García 2016). Base neutral en Montero 1999: F0 inicial ~135 Hz, slope 38.8, pausas pre-punto 910 ms / otras 514 ms (actuado). | Punto final; evitar signos de exclamación/interrogación; sintaxis SVO clara; una idea por oración; comas solo para respiración sintáctica. | `calm` 0.05-0.20 o `null`; `intensity` baja (<=0.20). Sin `hint` emocional fuerte. | 300-500 ms entre oraciones; 700-1000 ms en cambio de bloque (fuera del modelo, en guion). | 8-18 palabras / 45-110 caracteres. | No hay control de contorno declarativo; `duration_factor` no garantiza ritmo natural. Pausa real puede variar por low-VRAM/segmentación. |
| Pregunta sí/no | En PR español ISQ: contornos frecuentes `H+L* L%` (52%) y `H* L%` (41%), caída final a bajo; contorno depende de pragmática (Armstrong 2010). (No generalizar a todo el español sin más datos.) | Signos `¿...?`; pregunta directa cerrada; evitar oración larga antes del núcleo interrogativo. | `surprised` 0.05-0.20 para curiosidad leve, o `calm` 0.05-0.15 para pregunta neutra; `intensity` <=0.25. | 250-450 ms (pregunta seguida de respuesta); 500-800 ms si queda abierta. | 6-14 palabras. | **GAP crítico:** el motor no controla rise/fall final. `surprised` no equivale a entonación interrogativa. Dialecto PR != castellano. |
| Pregunta parcial (wh-) | Armstrong 2010 trata interrogativas pragmáticas (ISQ/CSQ) pero no separa métricas acústicas wh- vs sí/no con tabla ms/F0. García 2016 no cubre wh-. | Signos `¿...?`; pronombre interrogativo al inicio (`qué/cuándo/dónde/cómo/por qué`); foco al final. | `calm` 0.05-0.15 o `surprised` 0.05-0.15 según tono; `intensity` <=0.20. | 250-450 ms. | 6-16 palabras. | **GAP:** sin fuente numérica verificada aquí para wh- en español (F0/pausa/velocidad). No hay control de contorno wh-. |
| Exclamación | Sorpresa (Montero 1999, español actuado): F0 inicial alto 217 Hz, rango/slope marcado (-56 en parámetro de slope modelado), pausas medias cortas (547/346 ms); mayor excitación/variabilidad. Happy también sube F0 (175) y slope (70.9) con pausas cortas (420/316 ms). | `¡...!` solo para exclamación real; frases cortas; evitar encadenar muchas exclamaciones (fatiga). | `surprised` 0.20-0.45 para asombro; `happy` 0.20-0.40 para alegría; `angry` 0.20-0.40 para indignación. Respetar techo de lint 0.60 y rampa 0.25. | 150-350 ms (alta energía) o 300-500 ms si se quiere respiro. | 3-12 palabras. | `!` no fuerza contorno exclamativo en IndexTTS; la emoción es aproximación por vector. Riesgo de sobreactuación si intensidad alta sostenida. |
| Llanto / duelo / tristeza | Tristeza (Montero 1999): F0 más bajo (113 Hz inicial), slope bajo (29.6), más alargamiento (vocales 1.10, diptongos 1.53, sílabas 1.13, duración intrínseca 1.26), pausas más largas (1176 ms antes de punto; 697 ms otras). Cualidad menos excitada. | Frases cortas/medias; puntos y puntos suspensivos con moderación; evitar signos de exclamación; dejar espacio textual entre ideas dolorosas. | `sad` 0.20-0.45 o `melancholic` 0.20-0.40; `intensity` 0.20-0.45. Para llanto contenido evitar >0.50. | 600-1200 ms entre frases cargadas; 1200-1800 ms en quiebre de escena (ensamblado). | 5-14 palabras; permitir frases breves (2-5) en quiebre. | El motor no modela llanto/sollozo/creak real; `duration_factor`/`tempo` solo estiran uniforme. Sin control de voice quality. `pause_after_ms` no añade respiración audible real, solo silencio. |
| Suspense / miedo contenido | No hay tabla numérica específica "miedo contenido" en estas fuentes. Proxy parcial: miedo suele asociarse a mayor activación/variabilidad en literatura emocional; en Montero 1999 no hay eje "fear" (sí angry/surprise/happy/sad). En lint, `afraid` existe como eje. | Oraciones cortas; puntos suspensivos puntuales (`...`) o punto corto; preguntas retóricas escasas; evitar párrafos largos. | `afraid` 0.15-0.35 (contenido), `surprised` 0.10-0.25 si sobresalto; `calm` bajo como puente. `intensity` <=0.35 para "contenido". | 500-900 ms antes de revelación; 250-400 ms en tensión sostenida. | 4-12 palabras. | **GAP:** falta fuente numérica española verificada para "suspense/miedo contenido" (F0, ms, energía). `afraid` en motor no garantiza temblor/contención. |
| Ironía / sarcasmo | No se encontró en las 4 fuentes verificadas una tabla acústica española para ironía/sarcasmo con F0/pausas/energía. | Depende de contexto semántico (no de puntuación). Marcar con `emotion_context` y guion; usar contraste texto/actitud; evitar caricatura. | Sin eje dedicado. Aproximación prudente: `calm` 0.10-0.25 con `hint` descriptivo (solo si QwenEmotion activo) o `surprised` muy bajo; evitar `happy` literal. | 250-500 ms (timing cómico depende de edición). | 6-16 palabras. | **GAP mayor:** no hay control/modelo de ironía en motor; no hay eje `irony/sarcasm`; hint textual puede ser rechazado por default (QwenEmotion off). Riesgo alto de lectura literal. |

## 5) Reglas operativas concretas (para pipeline actual)

1. **Control real de ritmo hoy = texto + `pause_after_ms` + `[pause]` + `speed/duration_factor` + `tempo` post.** No confiar en que el modelo "entienda" puntuación como pausa exacta.
2. **Pausas:** usar `pause_after_ms` por línea (default 350) y `[pause]` intra-línea para respiraciones intencionales; en low-VRAM esperar pausas extra ~200 ms en segmentos largos (>240 chars o segmentación upstream).
3. **Velocidad:** preferir `tempo` (post-stretch, 0.5..1.5) para cambio real; `speed` solo mapea a `duration_factor` uniforme (0.5..2.0) y su efecto es limitado.
4. **Emoción:** usar ejes cerrados del schema; mantener intensidad <=0.60 por lint; cambios graduales (max_step 0.25) y puente en cambios de familia.
5. **Preguntas/exclamaciones:** la puntuación ayuda al texto, pero **no hay garantía de contorno entonativo** en IndexTTS actual. Revisar en audio.
6. **Miedo/suspense/ironía:** tratar como dirección aproximada; requerir validación auditiva humana.
7. **`emo_text`**: no usar salvo que el host esté arrancado con `VF_INDEXTTS_USE_QWEN_EMO=1`.

## 6) Gaps accionables (qué falta para cumplir la intención prosódica)

- Exponer/medir control real de contorno interrogativo/exclamativo (hoy inexistente).
- Control explícito de pausa fonética interna y duración por frase en ms (hoy ensamblado externo).
- Control de energía/voice quality (breathiness, creak, llanto) — no disponible.
- Habilitar/evaluar `emo_text` con presupuesto VRAM o alternativa liviana.
- Calibración por dialecto español (castellano vs PR/latino) antes de fijar presets.
- Fuente académica verificada adicional para wh-questions e ironía/sarcasmo en español con métricas acústicas numéricas (F0 ms energía) — pendiente.

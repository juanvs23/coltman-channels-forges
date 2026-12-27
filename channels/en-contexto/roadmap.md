# Roadmap — En Contexto (ACTIVO)

Estado: **ACTIVO** (definición base creada; pendiente piloto E2E).
Régimen: `current-affairs`. Idioma: `es`. Un canal = un idioma (versión EN sería canal gemelo).

## Concepto (fijado)

- **Cadencia y duración fijadas (operador, 2026-12-27):** videos regulares **`~15 min`** (`2–3/sem`, reutilizando gráficos/datos verificados) + **especial resumen semanal los domingos (`~28 min`)**.

- **Alcance (corregido 2026-12-26):** NO es un canal de geopolítica — cubre **cualquier noticia relevante** (economía, tecnología/IA, política, sociedad, ciencia, conflictos/mundo) siempre desde el mismo ángulo.
- **Promesa (repetible):** "Tomamos una noticia como base referencial y te explicamos qué pasó, cómo funciona y a quién afecta y cómo."
- **Gancho = noticia/hecho** (actual o efeméride/histórico/investigativo) con ancla temporal clara ("hoy se conmemora..." / fecha del hecho). La noticia ancla; la explicación queda viva (evergreen).
- **Formato fijo (analítico, modular):** ancla-noticia → contexto completo (antecedentes y piezas omitidas) → cómo funciona (mecanismo/incentivos) → a quién afecta y cómo (ganadores, perdedores, efecto práctico) → qué vigilar / cierre. Sin 5 actos.
- **Tono (fijado 2026-12-26):** ameno, ágil y con sarcasmo fino nacido de contradicciones e incentivos verificables (sin sensacionalismo; tono sobrio/épico cuando hay víctimas/guerra/crisis). **No es noticiero:** desmenuza la noticia editorialmente (referentes: *VisualPolitik*, *OnlyFonseca*, *Memorias de Pez*, *Vox*).
- **Cadencia (fijada 2026-12-26):** **1 video largo/semana, todos los domingos (`19:00` Panamá / `00:00Z` lunes)** + 3 Shorts (`85–88 s`, `≤ 90 s`) escalonados.
- **Política de media real (fijada 2026-12-26):** mínimo uso de fotos externas; **cero caricaturas HTML/SVG para figuras reales o hechos históricos icónicos**. Fotos reales `PD`/`CC0`/`CC BY`/`CC BY-SA` vía `tools/editorial_media.py` (Openverse primero + fallback Wikimedia, `CREDITS.md` obligatorio). En extractos de terceros: badge `.ec-credit-tag` **`Cortesía: <Medio> · <fecha>`** + transformación real y recorte mínimo (el crédito solo aporta transparencia, no permiso legal).
- **Ejemplos de encaje:** salto o regulación de IA (qué pasó / cómo funciona / a quién afecta y cómo); subida de tasas o aranceles (noticia / mecanismo económico / impacto en tu bolsillo); elecciones o reforma legal; bloqueo de Ormuz (cuando toque geografía, se usa mapa; cuando toque economía, gráficos; cuando toque IA, flujos).

## Voz (cerrado 2026-12-26)

- **Única voz (narrador masculino):** `en-contexto-narrador` → mapeada en `workers/voice-slugs.yaml` a **`res-m-calida-125`** (aprobada por oído del operador `2026-12-26`, `v2/take-0`, `124.5 Hz`, `span 10.80 st`). Amena, ágil, sarcástica con medida.
- **Regla emocional verificada en Piloto #1 (2026-12-26):** NO usar `happy` (`0.36–0.44` sube `F0` a `151 Hz` y suena demasiado alegre/comercial) ni `surprised` alto (`0.34–0.40` dispara `F0` a `176–193 Hz` y frena a `120 wpm`). El sarcasmo seco nace del **texto + ritmo** usando **`calm 0.22–0.36`** (`F0` mediana **`130.5 Hz`**, **`153.4 wpm`**, `0/69 flagged`).
- **Contrapunto / doble voz BLOQUEADO** para `en-contexto` (ya se usa en `dato-a-dato`). `en-contexto-contraparte.yaml` fue eliminada el 2026-12-26.

## Bases (hechas)

- [x] Perfil de canal: `channels/en-contexto/profile.yaml` (actualizado 2026-12-26: voz única masculina amena/ágil/sarcástica, contrapunto bloqueado).
- [x] Voz catálogo (identidad definitiva): `catalogs/voices/en-contexto-narrador.yaml` (`en-contexto-contraparte.yaml` eliminada el 2026-12-26).
- [x] Régimen `current-affairs` (fijado) con estructura `modular-blocks`.
- [x] Dirección/música/estilo base: `observational` + `hard-shadows` + `tense` (provisionales, afinables).

## Pendientes (orden)

- [x] **Canal YouTube creado/verificado + alias `youtube-multi`** (canal_id `UCzvF7EI0u0_qZHATSyBtq9g`, alias `en-contexto`, nombre YouTube "En Contexto Explica", @encontextoexplica). (Fundamental)
- [x] **Configuración del canal (SEO/setup, fundamental)** (completada/verificada):
  - [x] País PA + idioma es, descripción, keywords (API)
  - [x] Avatar/banner cargados (verificado API)
  - [ ] Links/email contacto, trailer, secciones Home, marca de agua, defaults (Studio)
  - [ ] Nombre/handle (@) claro, buscable y consistente (marca + tema).
  - [ ] Avatar/logo (cuadrado, legible a 98px) y banner (>=2048x1152, safe area 1235x338; promesa + cadencia).
  - [ ] Descripción/About (primeras 2 líneas: para quién / qué obtiene / por qué confiar) + temas, cadencia, CTA; enlaces (web/redes/landing) con el principal primero; email de contacto.
  - [ ] Palabras clave de canal (YouTube Studio > Ajustes > Canal) + país + idioma; nombre/descripción coherentes con keywords.
  - [ ] Marca de agua de video; trailer para no suscritos + video destacado para suscritos; secciones/playlists en Home ("empieza aquí"/pilares).
  - [ ] Defaults de subida (plantilla descripción/hashtags/categoría), audiencia (no infantil salvo aplique), verificación teléfono (features).
- [x] **Ángulo y voz definidos (2026-12-26):** voz única masculina amena/ágil/sarcástica (sin contrapunto); noticia como base referencial → contexto completo → cómo funciona → a quién afecta y cómo.
- [ ] **Plantilla analítica formal** (M3): cerrar plantilla `current-affairs` (ancla-noticia→contexto completo→cómo funciona→a quién afecta y cómo→qué vigilar) como pieza de estructura reutilizable; alinear kind/template/arc.
- [ ] **Disciplina de fuentes (current-affairs):** separar record vs afirmación; locator (url+posición+sha256); ancla temporal; corrección visible. Definir flujo de verificación/corrección operativo.
- [x] **Voz real única aprobada y mapeada (2026-12-26):** `en-contexto-narrador` → **`res-m-calida-125`** en `workers/voice-slugs.yaml` (`124.5 Hz`, `span 10.80 st`, aprobada por oído desde audición `branding/audio/audicion-reservas.html`). `reading_rate_wpm: 152`. *(Probar ambos registros Editorial + Modo Crisis en el piloto.)*
- [x] **Branding + logo universal + kit visual animado (aprobado 2026-12-26):** Logo **Modelo C (Lupa / Foco, 0% letras, reutilizable en gemelo EN)** en `branding/logos/logo-mark.svg` + `avatar-800.png` + `banner-2560x1440.png` (zona segura `1235×338` verificada), `branding/brand.yaml` (`pizarra-editorial`, bordes redondeados `6/10/14/18px`, sombras `#14191F`/`#1E5B84`, punto `REC` rojo, `data-mood="crisis"`), y kit en `templates/components/` (`tokens.css`, `components.css`, `svg-kits.js`, `preview.html` con controles flotantes). *(Subida de nuevo avatar/banner a YouTube pendiente de orden explícita.)*
- [x] **Música aprobada (2026-12-26, `bed_db: -6`, `music_gain_db: -10.46`, `status: approved`):**
  - **3 Editorial** *(reutilizadas de `dato-a-dato`, sin duplicar WAVs)*: `electronica-downtempo` (`E2`, 106 BPM), `electronica-suave-4x4` (`E1`, 100 BPM), `electronica-sobria` (72 BPM, D minor).
  - **3 Crisis / guerra / conflicto**: `epica-crisis-a-60s.wav` (`96 BPM`, D minor, `LRA 5.6`), `epica-crisis-b-60s.wav` (`108 BPM`, C minor, `LRA 8.1`), y `epica-estridente` (`pasado-oscuro`, 96 BPM, D minor, referenciada sin duplicar).
  - *Nota:* `marcha-editorial-crisis.yaml` + `electronica-sobria.yaml` marcadas `approved`. *(Audición: `branding/audio/audicion-musica.html`.)*
- [x] **Piloto E2E #1 (`nvidia-chips-ia-china`, Editorial, 2026-12-26) SUBIDO PRIVADO/PROGRAMADO EN `En Contexto Explica` (`UCzvF7EI0u0_qZHATSyBtq9g`):**
  - Elegido por SEO real (`seo-research-2026-12-26.md`: #1 demanda 30d, 0 explainers ES en top 10).
  - Fuentes auditadas (`verifier` `pass_with_gaps`, 0 cifras inventadas), guiones humanizados (`0 emotion violation(s)`), voz `res-m-calida-125` en registro seco `calm 0.22–0.36` + **`Q (greedy)`** (`temp=0.1, top_p=0.2, top_k=1`) + `25 ms` fade-out (`129.7 Hz`, `155.0 wpm`, `0/69 flagged`, `0 tail_burst`, `0 clips`, `-18.00 LUFS`), camas Editorial (`electronica-downtempo`/`suave-4x4`/`sobria`).
  - **Pizarra Polaroid integrada:** 9 fotos reales PD/CC (`tools/editorial_media.py`, `media/CREDITS.md` + créditos en `publication.json`), 7 beats Polaroid/hilos curvos revisados frame a frame.
  - `hyperframes check` `ok: true` (`0` errores). Render `8M → H.265 NVENC cq 23`: largo **`445.5 s`** (`95.9 MiB`, `1920×1080`), Shorts **`78.5 s`**, **`83.7 s`**, **`82.3 s`** (verificados con `ffprobe`), miniatura `thumb-1280x720.png`.
  - **YouTube IDs (`private`, `uses_ai: true`, `containsSyntheticMedia: true`):**
    - Largo: **`Zr7lcDdrz_A`** (`https://youtu.be/Zr7lcDdrz_A`, `2026-12-28T00:00:00Z` / dom `19:00` Panamá)
    - Short 1: **`ZtrspC765Uk`** (`2026-12-29T00:00:00Z`) · Short 2: **`6u_FpjJepSg`** (`2026-12-30T00:00:00Z`) · Short 3: **`X0Xj4j7gtaE`** (`2027-01-01T00:00:00Z`)
  - **Pasos manuales en Studio:** (1) verificar teléfono en *En Contexto Explica* y subir `thumbnail/thumb-1280x720.png` (API devolvió `403 forbidden` por falta de verificación); (2) vincular **«Video relacionado»** en los 3 Shorts → `Zr7lcDdrz_A`; (3) decidir si se suben avatar/banner nuevos (`branding/logos/`).
- [x] **Roadmap de fixes — [DEBT] `VOICE-FORGE-METALLIC` mitigado (2026-12-26, `docs/roadmap.md`):** `voice-forge` endurecido (`Q greedy`, fade-out `25 ms`, `_EOS_SILENCE_DB=-65.0`, `_EOS_MIN_PEAK=0.003`, detector `TAIL_BURST`/`CLIPPING`/`HF_HARSHNESS`, `51/51` tests verdes). `VoxCPM2` probado y descartado/borrado por oído (ronco y emociones alteradas). Vigilancia activa en próximos episodios.
- [ ] **Ep #2 (próxima semana — domingo):** **SpaceX Starship Vuelo 16 (doble captura)** o **Fed desafía a Trump y sube tasas** (de `seo-research-2026-12-26.md`).
- [ ] **Convención gemelo de idioma** (M5): cuando exista versión EN, canal gemelo separado; reusar assets agnósticos (imagen/música/timeline) y regenerar solo texto+voz.

## Notas

- "Noticia" = ancla, no breaking-news que caduque: el valor es la explicación del mecanismo.
- Sin sensacionalismo; si no hay locator, la duda se marca (no se vende como hecho).
- Política de imagen: bulk nano2-lite/2.1 (400/día compartido), héroes nano3 (150/día), máx 180 imgs/ep; preferir secciones HTML/maquetadas (HyperFrames) para datos/cronología/recap.

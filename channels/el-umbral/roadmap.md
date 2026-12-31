# Roadmap — El Umbral (`el-umbral`)

Estado: base plantada (perfil + voz). Canal en preparación; sin primer episodio producido.
Fecha base: 2026-12-20.

## Estrategia (acordada)

- Plantar las bases hoy; preparar cada canal por etapas.
- Probar con los agentes de escritura actuales; si no convencen, se cambian por otros.
- **3 categorías fijadas (2026-12-27):**
  1. **Mitos:** cuentos basados en personajes populares/folclore (ej. *El Silbón*). **NO mitología griega.**
  2. **Sci-Fi:** ciencia ficción en general (anomalías, futuro, espacio, *«¿qué pasaría si?»*).
  3. **Terror / Suspense:** relatos oscuros autoconclusivos con giro y eco.
- **Voz (decisión operador, 2026-12-27):** basada en modificación/inspiración de la cadencia y timbre de `Nuestro Insólito Universo — Huevo y el equinoccio.wav` (filtrada con `voice-forge voice-screen`, `metal_db <= -14 dB`).
- **Música:** variada según la ambientación de cada episodio/categoría (folclore nocturno oscuro, synth sci-fi atmosférico, terror/suspense contenido).
- **Duración objetivo largo (decisión operador, 2026-12-27):** **`~36 min`** (`35–38 min`, promedio recortado de la competencia `36.8 min` excluyendo mínimo `14.8` y máximo `52.7`). Ningún episodio se rellena con paja: la duración se sostiene con investigación folclórica/histórica profunda, contexto real y escenas dramatizadas multi-voz.
- **Estructura base principal:** 5 secciones = **prólogo + 3 capítulos + epílogo** (arco `prologue/act1/act2/act3/epilogue` ya definido en el perfil). Es la base, no una camisa de fuerza: se valida por régimen.

## Bases ya plantadas

- [x] Perfil de canal creado (`channels/el-umbral/profile.yaml`, validado).
- [x] Voz del narrador creada y registrada (`catalogs/voices/guardian-del-umbral.yaml` + voice-forge `guardian-del-umbral`, slug mapeado). Smoke test IndexTTS OK.
- [x] **Voz v2 aprobada en contexto (oído operador, 2026-12-27):** **`take-2-radio-dark`** (`F0_med 106.2 Hz`, `F0_p10 87.4 Hz`, `metal -19.6 dB`, `sib -24.3 dB`, `cent 1409 Hz`, curva mic dinámico SM7B) en `branding/audio/selected/`. Pendiente: importar/registrar slug definitivo en `voice-forge` + `workers/voice-slugs.yaml`.
- [x] **Identidad visual v1 aprobada (2026-12-27):** avatar arco ámbar conservado, banner `2560×1440` (`Mitos · Sci-Fi · Terror & Suspense`, `VIE Y DOM`) en `branding/brand.yaml`, y demo parallax 2.5D (`templates/components/preview.html`).
- [x] **Excepción multi-voz teatral habilitada** en `agents/segmenter/SKILL.md` solo para `fiction-original` con `planning.anchors` + `--cast` explícito.
- [x] Régimen resuelto: `fiction-original` (flujo: research/storytelling → write/screenwriter → retention → segmentation → produce → montage → seo → publish).
- [x] Narrador-marco fijo decidido (El Guardián del Umbral) + cast de diálogo opcional por episodio.

## Pendientes (siguientes)

- [x] **Canal YouTube creado/verificado + alias `youtube-multi`** (canal_id `UCrTqmNjwyq_OyQ2FPeCImnA`, alias `el-umbral`, handle `@el-Umbral-desconocido`). (Fundamental)
- [x] **Configuración del canal (SEO/setup, fundamental)** (completada):
  - [x] Nombre/handle definido (El Umbral / @el-Umbral-desconocido).
  - [x] Avatar/logo y banner cargados.
  - [x] Descripción/About + keywords cargados. Pendiente: enlaces/email en Studio.
  - [x] Palabras clave + país PA + idioma es (por API).
  - [ ] Marca de agua de video; trailer para no suscritos + video destacado para suscritos; secciones/playlists en Home ("empieza aquí"/pilares).
  - [ ] Defaults de subida (plantilla descripción/hashtags/categoría), audiencia (no infantil salvo aplique), verificación teléfono (features).
1. **Personalidad del narrador (cerrar en datos).** Endurecer `narrator.instruct` / `narrative.tone` con reglas concretas (2ª persona medida; nunca explica el giro; cierra con eco; no sermonea; no informa como boletín). Confirmar `arc` por episodio-tipo (terror / "qué pasaría si" / mito recontado).
2. **Biblia narrativa del canal.** Reglas de giro/moraleja, umbrales de intensidad, qué cuenta como "historia autoconclusiva", manejo de mito/folclore (re-narrar con palabras propias, anclar fuente cuando exista).
3. **Estilo musical propio.** Hoy placeholder `epica-estridente` (proposed). Definir estilo "umbral/misterio" (instrumentación, BPM, curva de tensión, prohibidos) + muestra ACE y escucha del operador.
4. **Estilo visual / identidad de imagen.** Confirmar `default_style` (hoy `dark-fantasy-animated`) y roster para antología (terror/sci-fi/mito) sin perder identidad única.
5. **Convención de elenco multi-voz.** Definir cómo se declaran voces de personaje (cast por episodio vía `tools/guion.py --cast`), y si se crea repertorio fijo de voces base.
   - **[PENDIENTE — Catálogo de voces por perfil, 2026-12-27]:** construir/madurar el sistema de catálogo de voces para elegir fácilmente entre **voces masculinas, femeninas y creación/diseño de voces infantiles** (filtradas con `voice-forge voice-screen` antes de audición). Hasta que exista, los episodios usan **narrador único (`guardian-del-umbral-v2`)** modulando emoción/ritmo por línea.
6. **Plantilla de estructura (alinear).** `structure.template` = `narrative-history` (3 segmentos: prologue/timeline/resolution) pero el arco es de 5 actos; decidir si se crea template `narrative-anthology-5` o se mantiene la desalineación consciente (template grueso + arco fino).
7. **Primer episodio de prueba.** Elegir premisa (terror / "qué pasaría si" / mito recontado), correr flujo completo con agentes actuales, evaluar: voz, guion, pacing, giro, retención.
8. **Evaluación de agentes de escritura.** Si el guion no convence (tono, giro, voz del Guardián, ritmo), probar oficio alternativo/ajuste de brief; registrar criterio de aceptación.

## Análisis: ¿dónde puede fallar la estructura base de 5 secciones?

Base evaluada: **prólogo + 3 capítulos + epílogo** (arco dramático con escalada y cierre).

| Régimen (flujo) | ¿Encaja 5 secciones? | Riesgo / por qué puede fallar | Forma que encaja mejor |
|---|---|---|---|
| `dramatic-history` | Sí | Bajo. La escalada histórica (contexto → tensión → clímax → consecuencia) mapea natural. | 5 actos o 3 actos con epílogo. |
| `lore-canon` | Sí | Bajo-medio. Funciona para relatos; puede quedar forzado si el episodio es "explicación de lore/sistema" (enciclopédico) más que historia. | 5 actos para relato; bloques temáticos para lore expositivo. |
| `fiction-original` | Sí | Bajo. Autoconclusivo con giro: planteo → escalada → crisis → giro/consecuencia → eco. (Caso El Umbral). | 5 actos / beat de cuento corto. |
| `curious-facts` | **Falla a menudo** | Alto. Contenido modular/lista ("N hechos") no tiene arco dramático único; forzar 3 capítulos crea relleno, transiciones falsas y diluye cada dato. | Hook + bloques temáticos independientes + cierre/recap (o "top N" con micro-ganchos por ítem). |
| `current-affairs` | **Falla a menudo** | Alto. La actualidad pide claridad y jerarquía (qué pasó / por qué importa / qué sigue), no escalada dramática artificial; además envejece rápido. | Pirámide invertida o contexto → hechos → implicaciones → qué vigilar/cierre. |
| `technical-documentation` | **Falla** | Muy alto. Lo procedimental (cómo hacer) es secuencial por pasos, no por tensión dramática; 3 "capítulos" dramáticos rompen la tarea. | Problema → prerrequisitos → pasos → verificación/troubleshooting → resumen. |

**Conclusión operativa:** mantener 5 secciones como base para regímenes **narrativos** (`dramatic-history`, `lore-canon`, `fiction-original`). Para regímenes **modulares/expositivos/procedimentales** (`curious-facts`, `current-affairs`, `technical-documentation`) usar plantillas de estructura propias (modular, analítica, procedural) y reservar la de 5 actos solo cuando el episodio sea deliberadamente una historia.

## Dependencias / notas

- `el-umbral` es narrativo (`fiction-original`): la base de 5 secciones aplica bien.
- Cambios de voz real = voice-forge (catálogo/slug) + `workers/voice-slugs.yaml`; cambios de personalidad = perfil (datos).
- Cast multi-voz: convención de producción (no esquema de perfil hoy).
- Nada de esto publica nada; publicación sigue siendo decisión humana (privado por defecto).

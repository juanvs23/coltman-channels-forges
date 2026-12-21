# Roadmap — El Umbral Desconocido (`el-umbral`)

Estado: base plantada (perfil + voz). Canal en preparación; sin primer episodio producido.
Fecha base: 2026-12-20.

## Estrategia (acordada)

- Plantar las bases hoy; preparar cada canal por etapas.
- Probar con los agentes de escritura actuales; si no convencen, se cambian por otros.
- **Estructura base principal:** 5 secciones = **prólogo + 3 capítulos + epílogo** (arco `prologue/act1/act2/act3/epilogue` ya definido en el perfil). Es la base, no una camisa de fuerza: se valida por régimen.

## Bases ya plantadas

- [x] Perfil de canal creado (`channels/el-umbral/profile.yaml`, validado).
- [x] Voz del narrador creada y registrada (`catalogs/voices/guardian-del-umbral.yaml` + voice-forge `guardian-del-umbral`, slug mapeado). Smoke test IndexTTS OK.
- [x] Régimen resuelto: `fiction-original` (flujo: research/storytelling → write/screenwriter → retention → segmentation → produce → montage → seo → publish).
- [x] Narrador-marco fijo decidido (El Guardián del Umbral) + cast de diálogo opcional por episodio.

## Pendientes (siguientes)

- [ ] **Crear canal en YouTube + alias `youtube-multi`** (fundamental; prerequisito de publicación/M5).
- [ ] **Configuración del canal (SEO/setup, fundamental)**:
  - [ ] Nombre/handle (@) claro, buscable y consistente (marca + tema).
  - [ ] Avatar/logo (cuadrado, legible a 98px) y banner (>=2048x1152, safe area 1235x338; promesa + cadencia).
  - [ ] Descripción/About (primeras 2 líneas: para quién / qué obtiene / por qué confiar) + temas, cadencia, CTA; enlaces (web/redes/landing) con el principal primero; email de contacto.
  - [ ] Palabras clave de canal (YouTube Studio > Ajustes > Canal) + país + idioma; nombre/descripción coherentes con keywords.
  - [ ] Marca de agua de video; trailer para no suscritos + video destacado para suscritos; secciones/playlists en Home ("empieza aquí"/pilares).
  - [ ] Defaults de subida (plantilla descripción/hashtags/categoría), audiencia (no infantil salvo aplique), verificación teléfono (features).
1. **Personalidad del narrador (cerrar en datos).** Endurecer `narrator.instruct` / `narrative.tone` con reglas concretas (2ª persona medida; nunca explica el giro; cierra con eco; no sermonea; no informa como boletín). Confirmar `arc` por episodio-tipo (terror / "qué pasaría si" / mito recontado).
2. **Biblia narrativa del canal.** Reglas de giro/moraleja, umbrales de intensidad, qué cuenta como "historia autoconclusiva", manejo de mito/folclore (re-narrar con palabras propias, anclar fuente cuando exista).
3. **Estilo musical propio.** Hoy placeholder `epica-estridente` (proposed). Definir estilo "umbral/misterio" (instrumentación, BPM, curva de tensión, prohibidos) + muestra ACE y escucha del operador.
4. **Estilo visual / identidad de imagen.** Confirmar `default_style` (hoy `dark-fantasy-animated`) y roster para antología (terror/sci-fi/mito) sin perder identidad única.
5. **Convención de elenco multi-voz.** Definir cómo se declaran voces de personaje (cast por episodio vía `tools/guion.py --cast`), y si se crea repertorio fijo de voces base.
6. **Plantilla de estructura (alinear).** `structure.template` = `narrative-history` (3 segmentos: prologue/timeline/resolution) pero el arco es de 5 actos; decidir si se crea template `narrative-anthology-5` o se mantiene la desalineación consciente (template grueso + arco fino).
7. **Primer episodio de prueba.** Elegir premisa (terror / "qué pasaría si" / mito recontado), correr flujo completo con agentes actuales, evaluar: voz, guion, pacing, giro, retención.
8. **Evaluación de agentes de escritura.** Si el guion no convence (tono, giro, voz del Guardián, ritmo), probar oficio alternativo/ajuste de brief; registrar criterio de aceptación.

## Análisis: ¿dónde puede fallar la estructura base de 5 secciones?

Base evaluada: **prólogo + 3 capítulos + epílogo** (arco dramático con escalada y cierre).

| Régimen (flujo) | ¿Encaja 5 secciones? | Riesgo / por qué puede fallar | Forma que encaja mejor |
|---|---|---|---|
| `dramatic-history` | Sí | Bajo. La escalada histórica (contexto → tensión → clímax → consecuencia) mapea natural. | 5 actos o 3 actos con epílogo. |
| `lore-canon` | Sí | Bajo-medio. Funciona para relatos; puede quedar forzado si el episodio es "explicación de lore/sistema" (enciclopédico) más que historia. | 5 actos para relato; bloques temáticos para lore expositivo. |
| `fiction-original` | Sí | Bajo. Autoconclusivo con giro: planteo → escalada → crisis → giro/consecuencia → eco. (Caso El Umbral Desconocido). | 5 actos / beat de cuento corto. |
| `curious-facts` | **Falla a menudo** | Alto. Contenido modular/lista ("N hechos") no tiene arco dramático único; forzar 3 capítulos crea relleno, transiciones falsas y diluye cada dato. | Hook + bloques temáticos independientes + cierre/recap (o "top N" con micro-ganchos por ítem). |
| `current-affairs` | **Falla a menudo** | Alto. La actualidad pide claridad y jerarquía (qué pasó / por qué importa / qué sigue), no escalada dramática artificial; además envejece rápido. | Pirámide invertida o contexto → hechos → implicaciones → qué vigilar/cierre. |
| `technical-documentation` | **Falla** | Muy alto. Lo procedimental (cómo hacer) es secuencial por pasos, no por tensión dramática; 3 "capítulos" dramáticos rompen la tarea. | Problema → prerrequisitos → pasos → verificación/troubleshooting → resumen. |

**Conclusión operativa:** mantener 5 secciones como base para regímenes **narrativos** (`dramatic-history`, `lore-canon`, `fiction-original`). Para regímenes **modulares/expositivos/procedimentales** (`curious-facts`, `current-affairs`, `technical-documentation`) usar plantillas de estructura propias (modular, analítica, procedural) y reservar la de 5 actos solo cuando el episodio sea deliberadamente una historia.

## Dependencias / notas

- `el-umbral` es narrativo (`fiction-original`): la base de 5 secciones aplica bien.
- Cambios de voz real = voice-forge (catálogo/slug) + `workers/voice-slugs.yaml`; cambios de personalidad = perfil (datos).
- Cast multi-voz: convención de producción (no esquema de perfil hoy).
- Nada de esto publica nada; publicación sigue siendo decisión humana (privado por defecto).

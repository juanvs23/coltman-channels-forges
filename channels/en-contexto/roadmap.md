# Roadmap — En Contexto (ACTIVO)

Estado: **ACTIVO** (definición base creada; pendiente piloto E2E).
Régimen: `current-affairs`. Idioma: `es`. Un canal = un idioma (versión EN sería canal gemelo).

## Concepto (fijado)

- **Promesa (repetible):** "Tomamos una noticia (de hoy o de una fecha que se conmemora) y te explicamos qué pasó, cómo funciona y qué puede venir."
- **Gancho = noticia/hecho** (actual o efeméride/histórico/investigativo) con ancla temporal clara ("hoy se conmemora..." / fecha del hecho). La noticia ancla; la explicación queda viva (evergreen).
- **Formato fijo (analítico, modular):** gancho-noticia → qué pasó (hechos) → cómo funciona (mecanismo) → resultado / qué puede ocurrir / qué vigilar. Sin 5 actos. Cada episodio responde: ¿cómo ocurrió? y ¿cómo funciona?
- **Ejemplos de encaje:** bloqueo de Ormuz (qué pasó / cómo funciona el estrecho / qué puede ocurrir); elecciones de España (qué pasó / cómo funciona el sistema / resultado-escenarios); efeméride tipo Tiananmén (hoy se conmemora / qué pasó ese día / cómo funciona / resultado).

## Voces (opción 1, fijada)

- **Principal (narrador, identidad del canal):** `en-contexto-narrador` — MASCULINA, sobria/analítica/clara. (Voz real pendiente de diseñar/registrar en voice-forge + slug.)
- **Secundaria canon (matiz/contraparte):** `en-contexto-contraparte` — FEMENINA, firme/incisiva/respetuosa. Entra como `dialogue/cast` cuando se defiende un punto; **nunca reemplaza al narrador**. (Voz real pendiente.)

## Bases (hechas)

- [x] Perfil de canal: `channels/en-contexto/profile.yaml` (validado).
- [x] Voces catálogo (identidad provisional): `catalogs/voices/en-contexto-narrador.yaml`, `catalogs/voices/en-contexto-contraparte.yaml`.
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
- [ ] **Ángulo preciso** (regla de selección de noticias): eje "poder/dinero/conflicto: el mecanismo detrás de un hecho" + criterio de qué entra/no entra.
- [ ] **Plantilla analítica formal** (M3): cerrar plantilla `current-affairs` (gancho-noticia→qué pasó→cómo funciona→resultado/qué puede venir) como pieza de estructura reutilizable; alinear kind/template/arc.
- [ ] **Disciplina de fuentes (current-affairs):** separar record vs afirmación; locator (url+posición+sha256); ancla temporal; corrección visible. Definir flujo de verificación/corrección operativo.
- [ ] **Voz real principal (masculina)**: diseñar (VoiceDesign) + registrar en voice-forge + `workers/voice-slugs.yaml` + muestra aprobada.
- [ ] **Voz real secundaria (femenina, contraparte)**: diseñar/registrar + slug (para uso como cast).
- [ ] **Estilo visual/animación**: paleta/línea (mapas, cronologías, gráficos, documentos) y decisión de motion graphics (HyperFrames/Blender) vs imagen generada; respetar presupuesto ≤180 imgs/ep.
- [ ] **Música**: muestra ACE-Step aprobada (mood tenso/sobrio) y loop.
- [ ] **Piloto E2E (M1)**: 1 episodio (ej. efeméride o noticia actual) corriendo cadena completa; probar agentes de escritura y cambiar si no convencen.
- [ ] **Convención gemelo de idioma** (M5): cuando exista versión EN, canal gemelo separado; reusar assets agnósticos (imagen/música/timeline) y regenerar solo texto+voz.

## Notas

- "Noticia" = ancla, no breaking-news que caduque: el valor es la explicación del mecanismo.
- Sin sensacionalismo; si no hay locator, la duda se marca (no se vende como hecho).
- Política de imagen: bulk nano2-lite/2.1 (400/día compartido), héroes nano3 (150/día), máx 180 imgs/ep; preferir secciones HTML/maquetadas (HyperFrames) para datos/cronología/recap.

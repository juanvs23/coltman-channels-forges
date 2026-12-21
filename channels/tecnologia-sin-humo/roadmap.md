# Roadmap — Tecnología Sin Humo (ACTIVO)

Estado: **ACTIVO** (definición base creada; pendiente piloto E2E).
Régimen: `technical-documentation`. Idioma: `es`. Un canal = un idioma (versión EN sería canal gemelo).

## Concepto (fijado)

- **Promesa (repetible):** "Tomamos una herramienta o sistema y te mostramos cómo funciona por dentro y para qué te sirve de verdad. Sin FOMO, sin humo."
- **Alcance:** tecnología y herramientas (no solo IA): IA/modelos, git, VPN, protocolos, sistemas, software, etc.
- **Ángulo:** "cómo funciona por dentro" + "para qué te sirve en tu día a día" — reduciendo FOMO y humo (ej.: "todos dicen que Qwen4 es lo mejor; aquí te lo contamos sin humo").
- **Formato fijo (modular/procedural):** gancho (mito/humo vs realidad) → qué es / cómo funciona por dentro (doc/spec/versión) → para qué te sirve (tarea real demostrada) → límites/costo real → cierre claro.

## Regla dura (régimen technical-documentation)

- 1 episodio = 1 herramienta/sistema con nombre + versión (o spec/RFC). 
- Comportamiento documentado; locator `url + versión + sha256`; fecha/`retrieved_at`; entidades (versiones, comandos, flags, outputs, errores, benchmarks).
- "Sin humo" es **tono sustentado en evidencia** (mostrar doc/resultado), no opinión. Sin noticia/hype sin ancla a doc. Precisión versionada/plataforma rígida.

## Voz (fijada)

- **Principal (masculina):** `tecnologia-sin-humo-narrador` — clara, directa, escéptico-sana/anti-humo, con gracia y sarcasmo leve (sin burlas). Cercana: tema denso, no sonar frío/distante. (Voz real pendiente de diseñar/registrar en voice-forge + slug.)

## Bases (hechas)

- [x] Perfil de canal: `channels/tecnologia-sin-humo/profile.yaml` (validado).
- [x] Voz catálogo (identidad provisional): `catalogs/voices/tecnologia-sin-humo-narrador.yaml`.
- [x] Régimen `technical-documentation` (fijado) con estructura `modular-blocks`.
- [x] Dirección/música/estilo base: `observational` + `charcoal` + `curious/calm` (provisionales).

## Pendientes (orden)

- [x] **Canal YouTube creado/verificado + alias `youtube-multi`** (canal_id `UCoUIoCazce33j4OPs5TY-9Q`, alias `tecnologia-sin-humo`, @tecnologia-sinhumo). (Fundamental)
- [x] **Configuración base (verificada API)**: PA/es, descripción, keywords, playlists, banner/avatar cargados.
  - [x] Sección Home: Subidas recientes (API).
  - [ ] Pendiente Studio: enlaces/email contacto, marca de agua, trailer, secciones por playlist cuando haya actividad (API limita `channelNotActive`), defaults.
  - [ ] Nombre/handle (@) claro, buscable y consistente (marca + tema).
  - [ ] Avatar/logo (cuadrado, legible a 98px) y banner (>=2048x1152, safe area 1235x338; promesa + cadencia).
  - [ ] Descripción/About (primeras 2 líneas: para quién / qué obtiene / por qué confiar) + temas, cadencia, CTA; enlaces (web/redes/landing) con el principal primero; email de contacto.
  - [ ] Palabras clave de canal (YouTube Studio > Ajustes > Canal) + país + idioma; nombre/descripción coherentes con keywords.
  - [ ] Marca de agua de video; trailer para no suscritos + video destacado para suscritos; secciones/playlists en Home ("empieza aquí"/pilares).
  - [ ] Defaults de subida (plantilla descripción/hashtags/categoría), audiencia (no infantil salvo aplique), verificación teléfono (features).
- [ ] **Acotar nicho de arranque** (para no volver genérico): elegir 1–2 carriles iniciales (ej. herramientas IA en práctica + dev-tools como git/docker) y criterio de selección.
- [ ] **Plantilla formal technical-documentation** (M3): gancho-mito → cómo funciona (doc) → demo/tarea → límites → cierre.
- [ ] **Flujo de verificación de fuentes**: captura doc/spec + versión + sha256 + fecha; regla de “expira con versión”.
- [ ] **Voz real (masculina)**: diseñar (VoiceDesign) + registrar en voice-forge + `workers/voice-slugs.yaml` + muestra aprobada.
- [ ] **Estilo visual/animación**: capturas/diagramas/HTML (HyperFrames) para flujos y “por dentro”; presupuesto ≤180 imgs/ep.
- [ ] **Música**: muestra ACE-Step aprobada (curious/calm) y loop.
- [ ] **Piloto E2E (M1)**: 1 episodio (ej. “cómo funciona git por dentro” o “VPN: cómo funciona realmente”) corriendo cadena completa.
- [ ] **Convención gemelo de idioma** (M5).

## Notas

- Anti-humo no es opinión: se demuestra con doc/comportamiento real.
- Evitar “noticias tech” sueltas y claims no verificables; anclar siempre a versión/doc.
- Política de imagen: bulk nano2-lite/2.1 (400/día compartido), héroes nano3 (150/día), máx 180 imgs/ep; preferir secciones HTML/maquetadas.

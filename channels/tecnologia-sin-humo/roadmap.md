# Roadmap — Tecnología Sin Humo (ACTIVO)

Estado: **ACTIVO** (definición base creada; pendiente piloto E2E).
Régimen: `technical-documentation`. Idioma: `es`. Un canal = un idioma (versión EN sería canal gemelo).

## Concepto (fijado)

- **Promesa (repetible):** "Tomamos una herramienta o sistema y te mostramos cómo funciona por dentro y para qué te sirve de verdad. Sin FOMO, sin humo."
- **Alcance:** tecnología en general (no solo IA): herramientas, lenguajes, protocolos, sistemas, dev-tools y software.
- **Ángulo:** "cómo funciona por dentro" + "para qué te sirve en tu día a día" — reduciendo FOMO y humo.
- **Formato fijo largo (1 episodio = 1 herramienta/lenguaje/sistema, `mínimo 15 min`):** qué es → cómo funciona y para qué sirve → cuánto te cuesta implementarlo → cómo puedes utilizarlo y cómo te afecta.
- **Formato fijo Shorts (1:3, `85–88 s`, máx `90 s`):**
  - **Short 1:** qué es `<herramienta>`.
  - **Short 2:** cómo funciona `<herramienta>` (con referencia breve de qué es).
  - **Short 3:** cómo puedes utilizarla y cómo te afecta (con referencia breve de qué es + costo/límite clave si aplica).

## Regla dura (régimen technical-documentation)

- 1 episodio = 1 herramienta/sistema con nombre + versión (o spec/RFC). 
- Comportamiento documentado; locator `url + versión + sha256`; fecha/`retrieved_at`; entidades (versiones, comandos, flags, outputs, errores, benchmarks).
- "Sin humo" es **tono sustentado en evidencia** (mostrar doc/resultado), no opinión. Sin noticia/hype sin ancla a doc. Precisión versionada/plataforma rígida.

## Voz (fijada)

- **Voz principal (masculina):** `tecnologia-sin-humo-narrador` — clara, directa, escéptico-sana/anti-humo, con gracia y sarcasmo leve (sin burlas). Cercana: tema denso, no sonar frío/distante.
- **Reglas de narración y prosodia (fijadas 2026-12-27 tras auditoría de WireGuard v2):**
  1. **Prólogo que vende + Intro del canal (OBLIGATORIO):** abrir en `0–8 s` con golpe/pregunta provocadora (*«¿Sabes qué es una VPN y que por mucho no te vuelve invisible? Y peor… WireGuard. Hoy te lo explicamos en…»*) → disparar el **intro oficial CRT (`logo bc4-8pads-breakout` + nombre `TECNOLOGÍA SIN HUMO` + SFX)** → recién ahí abrir **Bloque `00 · Base`** (si el tema requiere conceptos previos como IP, conexión normal vs VPN o firewall). **Prohibido** abrir con índice o saltarse el intro del canal.
  2. **Aire real entre conceptos (+10% aprobado 2026-12-27):** líneas cortas (`12–25 palabras`); pausas de **`715–935 ms`** entre ideas densas, **`990–1,210 ms`** antes de un remate o sarcasmo, y **`1,980–2,420 ms`** en cada cambio de pilar (`01→02→03→04`).
  3. **Rango emocional real (sin voz plana):** prohibido `>50%` de líneas en `calm ≤ 0.25` (WireGuard v2 tuvo `78%`, máx `0.30`). Usar contraste real (`0.40–0.60` en ironía, riesgo y hallazgos, aprobado al oído en `audio-v3-samples/muestras-v3-todas.wav`) respetando la rampa `max_step ≤ 0.25`.
  4. **SFX en animaciones:** sincronizar `bounce`, `shake`, `whoosh`, `check`, tachaduras y escritura con `assets/sfx/` (`sfx-map.yaml`), subordinado a la voz.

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
- [ ] **Plantilla formal technical-documentation** (M3): qué es → cómo funciona y para qué sirve → cuánto te cuesta implementarlo → cómo puedes utilizarlo y cómo te afecta (+ 3 Shorts fijados).
- [ ] **Flujo de verificación de fuentes**: captura doc/spec + versión + sha256 + fecha; regla de “expira con versión”.
- [x] **Voz diseñada (oído operador, 2026-12-27):** **`Take 0`** aprobada (`metal_db -16.8 dB`, `2156 Hz`, `24.4 s`, `branding/audio/selected/`). `Take 4` en reserva casual. Pendiente: importar/registrar slug en `voice-forge` + `workers/voice-slugs.yaml`.
- [x] **Identidad visual oficial v1 (`branding/brand.yaml`):** logo `bc4-8pads-breakout` (núcleo blanco `#F2F5F3` con borde negro `2.5px`, 8 pads lima gruesos, check breakout `#8BE02C`, sin anillo en estático), banner **Banco Técnico** `2560×1440` limpio (`safe area 1235×338` verificada), e **intro CRT** aceptados. **Cierre** = reverso por partes del intro (anillo se vacía → check sale → 8 patas se retraen → colapso CRT), sin tarjetas fijas de YouTube.
- [x] **Kit visual animado (`templates/components/`):** aprobado (pilares, sellos, flujo SVG, timeline, donut %, trazo/tachadura, benchmarks, código/spec, matriz de costo, lower-third). Muestra Pro extra: `preview-infografias-pro.html` (stack por capas, mapa VRAM/RAM, secuencia, diff, comparativa, curva SVG).
- **Política visual fijada:** **cero fotos de personas**; canal principalmente infográfico (HTML/CSS/SVG animado) + **logos oficiales de proyectos/productos** cuando se nombren (GitHub, Qwen, Linux, Android, Windows, Apple, WireGuard, etc.).
- **Regla anti-láminas-perezosas (fijada 2026-12-27 tras QA de WireGuard v3):**
  1. **Cero texto duplicado:** nunca repetir la frase hablada dentro de la tarjeta y en el subtítulo a la vez. El subtítulo lleva la narración; la pantalla lleva **solo diagrama + etiquetas cortas (`≤ 6` palabras por nodo)**.
  2. **1 concepto = 1 diagrama visual real (SVG/HTML animado):** si se habla de VPN, dibujar el túnel cifrado + atacante/ISP; si se habla de firewall, dibujar paquetes bloqueados vs permitidos; si se habla de CGNAT, dibujar el muro de IP compartida; si se habla de precios, barras comparativas reales.
  3. **Logos reales obligatorios:** cada herramienta, SO o proveedor nombrado (`Linux`, `Android`, `iOS`, `Windows`, `macOS`, `WireGuard`, `OpenVPN`, `Tor`, `Hetzner`, `DigitalOcean`, `Mullvad`, `Raspberry Pi`) aparece con su icono/logo vectorial reconocible.
  4. **Cero tarjetas de párrafo:** prohibido convertir una diapositiva en texto de lectura.
- [x] **Música aprobada (2026-12-27):** `tech-pulse-clean` (A, default, `114 BPM`, `LRA 3.1`) + `synth-dry-minimal` (B, `118 BPM`, `LRA 4.9`), nivel bajo fijo (`bed_db -6`, `music_gain_db -10.46`).
- [x] **SFX mapeados (reutilización global, cero duplicados):** `channels/tecnologia-sin-humo/assets/sfx/sfx-map.yaml` apunta a `assets/sfx/` (Pixabay CC) alineado al intro/cierre CRT y a la gramática de infografías (`pop`, `chime`, `click`, `typing`, `key-press`, `whoosh-short`, `riser`, `error`, `impact-bass-1`).
- [x] **Piloto E2E (M1)**: **`WireGuard v6`** (`wireguard-vpn/`, `CQgigpOeAUc`, `48 MB` HEVC) y sus 3 Shorts aprobados, subidos y programados (`2026-12-29 19:00 -05:00`). Pendiente: limpieza `qa-v3/`/`qa-v4/` y archivo a Drive (y espejar IDs de Shorts en `publication.json` si se desea).
- [ ] **Convención gemelo de idioma** (M5).

## Notas

- Anti-humo no es opinión: se demuestra con doc/comportamiento real.
- Evitar “noticias tech” sueltas y claims no verificables; anclar siempre a versión/doc.
- Política de imagen: bulk nano2-lite/2.1 (400/día compartido), héroes nano3 (150/día), máx 180 imgs/ep; preferir secciones HTML/maquetadas.

# Roadmap — Dato vs Dato (`dato-a-dato`)

Estado: ACTIVO (base plantada). Los otros 2 canales de curiosidades (`la-historia-rara`, `mente-en-corto`) están creados y PAUSADOS.
Fecha base: 2026-12-20.

## Estrategia

- Empezar por Dato vs Dato; pausar los otros 2 y abrirlos solo cuando haya hueco/validación.
- Plantar bases → preparar flujo → probar agentes de escritura actuales; si no convencen, cambiar.
- **Estructura base de este régimen:** modular (NO 5-actos dramáticos). Plantilla `modular-blocks` (hook + bloques + cierre), con micro-gancho por bloque.

## Posición y fórmula fijada (operador, 2026-12-24)

- **Cadencia y duración fijadas (operador, 2026-12-27):** **`2 largos/sem` de `12–15 min`** (+ Shorts `85–88 s`).

- **Categoría:** Educación con **interacción amena** (cercana, clara, inteligente; nunca lista inflada ni clickbait).
- **Por qué NO somos genéricos:** el nicho muere por compilaciones repetitivas y sin alma. **Dato vs Dato** dedica **1 episodio = 1 tema educativo random profundo**, nunca una lista de 100 curiosidades sueltas.
- **Fórmula narrativa:** **iniciar con un mito popular → someterlo a pruebas y datos científicos (con interacción amena) → cerrar explicando lo real.**
  - *Ejemplo ilustrativo (no es el piloto fijado):* «El hombre no llegó a la Luna» → mostrar con datos verificables que sí ocurrió.
- **Regla de selección de temas (SEO-first, no negociable, 2026-12-24):**
  - **Sin demanda no hay oferta.** Oferta sin demanda = *AI slop*.
  - Ningún episodio (ni el piloto) se elige por gusto ni al azar: **sale de demanda SEO real verificada** (búsquedas activas, brecha oferta/demanda, *People Also Ask*, tendencias).
- **Stack visual propio (anti-genérico, actualizado 2026-12-25):**
  - **Principal (85–90%):** **HTML + SVG** (GSAP) en HyperFrames (diagramas, comparativas, escalas, física visual, fuentes en pantalla).
  - **3D y animaciones:** **Three.js + `THREE.Box3`** (+ `.glb` CC0, `RoundedBoxGeometry` y Rapier WASM bajo demanda) dentro de HyperFrames (`186×` más rápido que Blender en benchmark 1:1).
  - **Excepcional:** **Blender 5.2** solo para modelado orgánico extremo o simulaciones pesadas; **Godot** fuera de momento.
  - **Imágenes generadas:** **muy pocas** (solo soporte puntual; nada de slideshow de stills).
- **Branding v3 (cerrado, 2026-12-24):** `channels/dato-a-dato/branding/brand.yaml` — **modo oscuro siempre** (`#222326` / `#15171A`), logo doble-D oficial (`logo-dd-transparent.png`, `avatar-800.png`), cyan **`#03F7FD`** (`DATO`) vs naranja **`#FD8B03`** (`MITO`), verde `VERIFICADO` (`#18A87A`), ámbar `¿TÚ QUÉ CREES?` (`#F5A623`), fuentes integradas `Outfit` + `IBM Plex Mono` + `Inter`. Banner `2560×1440` regenerado con el logo DD.
- **Duración objetivo:** **8–14 min** (largo, habilita *mid-roll* sin fatiga) · **3 Shorts** por episodio (**`90 s` autoconclusivos**, 1 mito/prueba completa por Short → cierre que apunta al canal).
- **Regla de verdad:** cada dato verificable; si la fuente tiene matiz o límite, se declara. Sin cifras infladas, sin burlarse de quien creyó el mito.

**Anti-patrón (mar rojo a evitar):** compilaciones de 1–3 h «400/900 datos» genéricos, listas sin fuente, miniatura grito, slideshow genérico de imágenes IA.

## Proyecto (fases)

### Fase A — Base del canal (ahora)
- [x] Perfil creado y validado (`channels/dato-a-dato/profile.yaml`, régimen `curious-facts`).
- [x] Estructura modular `modular-blocks` creada.
- [x] Identidad de voz `dato-narrador` creada (provisional, **femenina**). Slug/voz real pendiente.
- [x] **Definir ángulo, formato fijo y promesa explícita** (mito → datos científicos → lo real; 1 tema random educativo por episodio; interacción amena; 2026-12-24).
- [x] **Definir stack visual y branding v3** (`branding/brand.yaml`: modo oscuro siempre `#222326`/`#15171A` — diferenciación total frente al papel claro de Pasado Oscuro —, logo DD oficial, banner `2560×1440` **aprobado por el operador**, fuentes `Outfit`+`IBM Plex Mono`+`Inter`; 2026-12-24).
- [x] **Subir banner nuevo `2560×1440` (DD) a YouTube** *(completado vía YouTube Data API 2026-12-24, `UCEkX9kpk9QY8WRvDxEmUwqw`)*. Pendiente manual Studio: subir `avatar-800.png` (DD) si quieres reemplazar el avatar en vivo.
- [x] **Voces aprobadas, registradas y validadas (2026-12-24):** dúo **`dato-narradora`** (femenina `DATO`, `v2/take-4`, `218.1 Hz`, `cent 2307 Hz`) + **`dato-mito`** (masculina `MITO`, `v1/take-3`, `149.0 Hz`, `11.14 st`, `cent 2252 Hz`, vía `--cast MITO=dato-mito`). Catalogadas en `catalogs/voices/`, mapeadas en `workers/voice-slugs.yaml` y en `profile.yaml` (`validate.py` OK). **6 voces extra** guardadas en reserva (`tag: reserve` en `voice-forge`, inventario en `branding/audio/voice-bank.md`).
- [x] **Música electrónica suave aprobada (2026-12-24):** ambas pistas registradas en `catalogs/music-styles/` — **`electronica-downtempo`** (`E2`, `106 BPM`, `D major`, `LRA 7.9`, default) y **`electronica-suave-4x4`** (`E1`, `100 BPM`, `C major`, `LRA 12.9`, secundaria) — con `bed_db: -6`, `music_gain_db: -10.46`, `status: approved` en `profile.yaml` y captions documentados en `workers/music.md`.
- [x] **Catálogo global de SFX promovido a la fábrica (2026-12-25):** 19 efectos reutilizables (Pixabay Content License) en `assets/sfx/` + `catalogs/sfx/` (`python3 tools/load.py sfx <name>`) + mezclador `tools/sfx_mix.py` + `workers/sfx.md`. En `dato-a-dato` queda solo el mapa semántico [`assets/sfx/sfx-map.yaml`](assets/sfx/sfx-map.yaml) (sin MP3s duplicados). Demo completa con SFX: `branding/audio/demo-final-con-sfx.wav`.
- [x] **Agente escritor dual-voz creado (2026-12-24):** `agents/facts-dual-writer/SKILL.md` (`python3 tools/load.py oficio facts-dual-writer`) — sirve para **cualquier** contraste educativo de 2 voces (mito vs dato, intuición vs mecanismo, hipótesis A vs B, duda vs hecho), preservando `dramatisation: may_not` y dejando `facts-writer` intacto para canales de una sola voz.
- [x] **Filtro `humanizer` obligatorio en guiones (2026-12-24):** conectado en `agents/facts-dual-writer/SKILL.md` y ampliado `agents/humanizer/SKILL.md` con calcos IA en español (p. ej. nunca *«matiz honesto»* → *«allí está el detalle»*).

### Fase B — Formato y SEO (antes del 1er episodio)
- [x] **Referentes analizados en vivo (2026-12-25):** `CuriosaMente`, `Te lo Pinto` (`@telopintofacil`), `Los Ecomonos` (`@ecomonos`) y `Ambos Bandos` (`@ambosbandos`) en [`branding/reference-channels-2026-12-25.md`](branding/reference-channels-2026-12-25.md).
- [x] **Guía visual 3D y animaciones v2 aprobada (2026-12-25):** [`branding/visual-motion-spec.md`](branding/visual-motion-spec.md) — 1 tema, explicación lineal paso a paso, contrapunto dual-voz y **ambiente especial por episodio** (`AIRE` + `AMBIENTE` + `MOMENTO`); **Three.js + `THREE.Box3`** oficial (con herramientas bajo demanda), Blender solo casos extremos, Godot fuera; ritmo `145–160 wpm`, largos `8–12 min`, Shorts **`90 s` autoconclusivos** (apuntan al canal).
- [x] **P0.1 `segmenter` alineado a dual-voz (2026-12-25):** `agents/segmenter/SKILL.md` admite `turns[]` con `speaker` de `facts-dual-writer` (incl. apertura de escena por contraparte de encuadre); `test_speaker_frontier.py` `5/5 OK`.
- [x] **P0.2 Benchmark 3D 1:1 y smoke Three.js + `THREE.Box3` en HyperFrames (2026-12-25):** `templates/threejs/hf-smoke/renders/three-smoke.mp4` (`150 frames`, `5.6 s` render, `2.8 MB`, hex `L1 = 1`, `CLEAR 0.048m`) vs Blender 5.2 `bench_10/` (`6.95 s/frame`, `~17.4 min` / 150 frames, `~186×` más lento). Kit `templates/blender/` queda archivado para casos extremos.
- [x] **P0.3 Plantilla HyperFrames (`templates/components/`, 2026-12-25):** `tokens.css`, `components.css`, `svg-kits.js` (`drawTimeline`, `drawSeismicWaves`, `drawComparisonBars`, `drawDoorwaySection`), `box3-guard.js` (multi-instante `THREE.Box3`), `preview.html` (incl. miniatura `16:9 VS` y marco Short `9:16`).
- [x] **Investigación SEO real (lote inicial, 2026-12-24):** 11 búsquedas YouTube Data API registradas en `channels/dato-a-dato/seo-research-2026-12-24.md`.

### Fase C — Prueba de producción (lote 1 fijado por SEO, 2026-12-24)
- [x] **Episodio #1 (Piloto):** **Sismos — «Triángulo de la vida» vs realidad sísmica** (hueco azul ES: `162.8K`, solo 1 resultado fuerte; ondas P/S y geometría de derrumbe en SVG 16:9 v3). **SUBIDO Y PROGRAMADO (TRUE v3, 2026-12-25):** largo [`xPmJ3m1GUMc`](https://youtu.be/xPmJ3m1GUMc) (`2026-12-26 17:00 Panamá`, reemplazó a `agOSzI4dogc`), Shorts [`cbhTklq1vRI`](https://youtu.be/cbhTklq1vRI) (`27-dic`), [`ot_hIxZr60Y`](https://youtu.be/ot_hIxZr60Y) (`28-dic`), [`uzL_c5wYNDc`](https://youtu.be/uzL_c5wYNDc) (`30-dic`).
- [x] **Episodio #2:** **Triángulo de las Bermudas** — **SUBIDO Y PROGRAMADO (2026-12-25, privado, `uses_ai: true`, `containsSyntheticMedia: true`, `category_id: "27"`):** largo [`vknMX7FyWn0`](https://youtu.be/vknMX7FyWn0) (`124 MB` HEVC, `497.63 s` / `8:17.6`, `thumb-1280x720.png`, `2027-01-02T22:00:00Z`), Shorts [`lXa6KPk2tUs`](https://youtu.be/lXa6KPk2tUs) (`03-ene`, `78.90 s`), [`3h6P-4x6yL4`](https://youtu.be/3h6P-4x6yL4) (`04-ene`, `70.70 s`), [`-a93q3JsoR0`](https://youtu.be/-a93q3JsoR0) (`06-ene`, `78.27 s`) — todos `17:00 Panamá` y enlazados al largo en descripción. Pendiente manual Studio: selector **«Video relacionado»** en los 3 Shorts → `vknMX7FyWn0`. *(Alternativas en reserva: Pirámides / Orión, Microondas / aluminio.)*
- [ ] **Episodio #3:** **Tierra plana vs esférica** (clásico evergreen: `1.94M` en 2024-12; curvatura, Eratóstenes y bóveda celeste en SVG + Blender).
- [ ] Evaluar agentes de escritura actuales (claridad, veracidad, ritmo, gancho por bloque). Cambiar si no convence.
- [ ] Ajustar pacing/retención (CTA policy ya definida; medir).

### Fase D — Publicación
- [x] **Canal YouTube creado/verificado + alias `youtube-multi`** (canal_id `UCEkX9kpk9QY8WRvDxEmUwqw`, alias `dato-a-dato`, nombre "Dato vs Dato"). (Fundamental)
- [x] **Configuración del canal (SEO/setup, fundamental)** (completada en Studio):
  - [x] Nombre/handle (@) claro, buscable y consistente (marca + tema).
  - [x] Avatar/logo y banner cargados.
  - [x] Descripción/About + enlaces + email de contacto (provisional).
  - [x] Palabras clave de canal + país PA + idioma es.
  - [ ] Marca de agua de video; trailer para no suscritos + video destacado para suscritos; secciones/playlists en Home ("empieza aquí"/pilares).
  - [ ] Defaults de subida (plantilla descripción/hashtags/categoría), audiencia (no infantil salvo aplique), verificación teléfono (features).
- [ ] Primer lote (3-5 episodios) y cadencia.

## Riesgos

- Deriva a "genérico de compilación" → se contrarresta con formato fijo + regla de verdad.
- Datos falsos/virales → research obligatorio (curious-facts) + marcar duda.
- Solapamiento con "La Historia Rara" → Dato vs Dato es mix; Historia Rara es solo historia puntual (y está pausada).

## Notas

- 1 canal = 1 idioma, 1 voz, 1 oficio, 1 voz SEO.
- Publicación siempre privada por defecto; subir/publicar es decisión humana.
- Cambios de voz real = voice-forge + `workers/voice-slugs.yaml`; personalidad = perfil.

## Contacto (provisional)
- Email de contacto: `juanvs23@gmail.com` (temporal; cambiar luego por correo de marca).

## Pendientes


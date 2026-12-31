# La Peste Negra — remake v3 (crónica de expediente)

**Feature:** `peste-negra-remake-v3`
**Branch:** `feat/voice-music-catalog` (worktree actual)
**Status:** DONE — R0–R10 completos (4 uploads v3 privados/programados con `containsSyntheticMedia=True`, 4 viejos borrados, `old_remaining=0`)
**Route:** delegated/direct por fases (generación de imágenes en lote + reescritura de builders + renders). No SDD.
**Delivery strategy:** `ask-on-risk` (no subir/publicar sin confirmación explícita; reemplazo de uploads programadas pendiente)

## Objetivo

Rehacer La Peste Negra desde cero con el branding v3 «crónica de expediente» aprobado. Reutilizar **solo** el audio de narración+música (`narracion-peste-negra.wav`, `peste-musica.wav`, manifest/fragments existentes). Generar **imágenes nuevas** para todas las escenas; no reutilizar `images/line-*.png`, composiciones ni renders viejos. Cablear de forma automática: imágenes → composición larga v3 + 3 shorts v3 → renders → export 8M/H.265 → payloads de upload.

## Restricciones (no negociables)

- Audio intacto: mismo timing, mismos fragments/manifest; no re-sintetizar voz ni música.
- Nada viejo se pisa: `images/`, `composition/`, `shorts/render/old`, renders y uploads programadas quedan intactos hasta que el reemplazo esté listo y el operador confirme qué hacer con los videos programados viejos.
- Estilo de imagen: `dark-fantasy-animated` (cargar por `tools/load.py style dark-fantasy-animated`) + era/lugar declarados por escena. Ancla: Europa medieval 1346–1353; sin anacronismos (sin máscaras de pico s. XVII, sin ropa moderna, sin libros impresos, sin cañones, sin objetos modernos).
- La IA solo pinta escenas. **Nunca** texto, letras, números, mapas, diagramas, logos ni UI en imágenes generadas. Mapas/cronologías/facsímiles se dibujan en HTML/SVG con fuentes locales (Cormorant Garamond + Special Elite).
- Branding v3: `channels/pasado-oscuro/branding/brand.yaml` es la fuente de verdad. Papel/tinta, sin HUD, sin dorado, una sola luz por pieza (ember = leyenda, slate = registro), sangre solo en sello de veredicto, sin elementos always-on, auditoría de exclusividad de texto obligatoria.
- Export: master H.264 con tope `--video-bitrate 8M` → `tools/recode_h265_nvenc.sh` (H.265 NVENC, cq 23 default) → subir el delivery H.265. Nunca publicar directo: privado/programado; `publish_at` nunca pasado (guard de `tools/publish_episode.py`).
- Subidas: requieren confirmación explícita del operador por acción. YouTube no reemplaza media: IDs nuevos en los mismos slots.
- Catálogos/crafts: leer solo por `python3 tools/load.py <kind> <name>`. No glob/lectura directa de catálogos.

## Plan A / Plan B — muestras para revisión

Muestras HyperFrames (revisables): `channels/pasado-oscuro/peste-negra/remake-v3/samples/`
- `frames/frame-00-at-2s.png` — portada Plan A
- `frames/frame-01-at-12s.png` — **Plan A**: Carta de derrota (página completa), Caffa→Constantinopla→Egeo→Mesina, papel frío + slate, ruta animada `stroke-dashoffset`, puertos estampados.
- `frames/frame-02-at-28s.png` — **Plan A**: Hoja de cronología (página completa), eje 1346–1352, hitos escalonados, corchete "primera oleada".
- `frames/frame-03-at-34s.png` — portada Plan B
- `frames/frame-04-at-48s.png` — **Plan B**: recorte de ruta pegado sobre la escena (integrado), misma ruta pero sin cortar a lámina completa.
- `frames/frame-05-at-58s.png` — **Plan B**: cronología compacta como franja sobre la escena.
- `frames/contact-sheet.jpg` — hoja de contacto.
- Fuente: `remake-v3/samples/index.html` (HyperFrames, GSAP timeline, fuentes locales, SVG Natural Earth dominio público).

### Plan A — Registro completo (recomendado para claridad)
- 6 cartas de mapa de página completa + 2 hojas de cronología + fichas de evidencia.
- Luz de registro: `paper_cool` + slate. Corta a lámina cuando la geografía/secuencia es el punto.
- Más claro para seguir la ruta; más interrupciones (controladas por la regla de exclusividad).

### Plan B — Registro integrado (más ligero)
- 3 mapas clave de página completa + 1 cronología + recortes de ruta sobre la escena.
- Menos cortes a página completa; la ruta aparece como tira pegada en beats de travesía.
- Menos interrupción; menos contexto geográfico en pantalla.

**Decisión R0 (operador, 2026-12-24):**
- **Formato:** **Plan Híbrido** — 4 cartas de mapa completas (`L024`, `L045`, `L074`, `L170`) + 2 cronologías completas (`L179`, `L212–L213`) + recortes de ruta integrados sobre escena (`L022`, `L123`, `L126`, sellos de escala en `L029`/`L055`/`L071`/`L075`) + fichas de evidencia.
- **Documentos (`L85`, `L183`):** **Pergamino facsímil HTML/SVG** (fuentes locales Cormorant Garamond + Special Elite, sin texto generado por IA).
- **Presupuesto de imágenes:** **mínimo 80, máximo 100** (`AGENTS.md §9`). Plan fijado en **92 imágenes únicas** (8 smoke + 84 restantes), cubriendo las 228 líneas mediante reencuadre/paneo motivado en grupos contiguos + láminas HTML/SVG.
- **Fechas / uploads viejos:** **mantener las fechas programadas iguales** (`publish_at: 2026-12-27T19:00:00-05:00` en `publication.json`). No tocar los videos viejos hasta confirmar el reemplazo.

## Plan de imágenes (común a A y B)

### Prompt (estructura)
1. **Estilo** (literal del catálogo `dark-fantasy-animated`, cargado por `tools/load.py style dark-fantasy-animated`).
2. **Época/lugar** por línea: año + lugar concreto (ej. "14th-century Mediterranean, Messina, Sicily, October 1347"). Materiales/ropa/naves/arquitectura del siglo XIV y región. Sin anacronismos.
3. **Escena**: reescritura concreta del `visual.shot` (sujeto + acción + entorno + luz/encuadre). Sin conceptos abstractos como sujeto ("la peste"); representar con carreta, plaza vacía, rata, muro, etc.
4. **Composición**: 16:9 1280×720. Sujeto en tercio vertical central (seguro para recorte 9:16 de shorts). Zona inferior y lateral izquierda tranquilas (captions/recortes/fichas).
5. **Negativos**: `no text, no lettering, no numbers, no captions, no watermark, no logo, no border, no map, no chart, no diagram, no collage, no modern objects, no photorealistic 3D, no deformed hands`.

### Reglas de reescritura
- Multitud/puerto/combate/interior: plano concreto con hora y clima.
- Shots de **mapa/documento** (L22, L24, L45, L74, L123, L170, L179, L212, L213): no se piden al modelo; se cubren con láminas HTML/SVG (y su still de fondo será una escena contigua o textura de papel, según diseño final).
- L85 (pergamino médico), L183 (registro parroquial): **pendiente decisión** — facsímil HTML o escena generada (objeto con tinta ilegible, sin texto legible).
- Microescala (L154–L165, Yersinia/rata/pulga/ganglio): variante "lámina científica ilustrada" en la misma paleta ink-wash, sin diagramas/texto.
- Semilla determinista `7100 + línea`, guardada en el plan. Máx. 2 reintentos por línea (texto visible/anacronismo/recorte roto/manos). Salida: `remake-v3/images/line-XXX.png`.

### Validación de imagen
- Smoke de 8 prompts (puerto, multitud, interior, cortejo, close-up, macro científica, barco, ciudad) antes del lote. Motor a validar: `coltman moss-dmd-int8` (servicio local) vs `gflow nano2-lite` 16:9; elegir por calidad/consistencia/latencia. GPU serializada.
- Hoja de contacto por lotes: anacronismos, texto colado, encuadre overlays, recorte 9:16.
- Conteo objetivo: **92 imágenes únicas** (estrictamente dentro de **80–100**, `AGENTS.md §9`). Las 228 líneas se cubren combinando esas 92 escenas (paneo/reencuadre motivado en grupos de 2–3 líneas) + láminas HTML/SVG (4 mapas completos, 2 cronologías, recortes de ruta, facsímiles de pergamino L85/L183, fichas de evidencia y 6 portadillas).

## Gráficos de ruta y cronología (HyperFrames/HTML/SVG)

### Ruta (Carta de Derrota)
- Geografía real simplificada (Natural Earth 1:110m, dominio público; anotar en `PROVENANCE.md` al integrar). Costa tinta + hachurado suave, grano de papel.
- Puertos como punto de tinta + rótulo Special Elite + fecha en sello; itinerario numerado lateral.
- Ruta: trazo de tinta animado (`stroke-dashoffset`), puntos estampados (120 ms, escala 1.15→1), luego quieto.
- Texto fuera del 15% inferior (zona caption) y dentro del 80% title-safe. Una sola pieza dominante en pantalla.

**Storyboard de cartas (Plan A):**
| # | Línea/tiempo | Lámina | Cobertura |
|---|---:|---|---|
| 01 | L22 3:04 (9.1s) | El camino desde Mesina | Mesina origen; ramas a Génova y Marsella |
| 02 | L24 3:21 (6.4s) | El mar, una autopista | Mediterráneo/Mar Negro: Génova, Venecia, Caffa, Constantinopla |
| 03 | L45 6:02 (7.4s) | La derrota del regreso | Caffa→Constantinopla→Egeo→Mesina, 12 galeras, oct 1347 |
| 04 | L74 10:04 (9.0s) | El desvío | Mesina→Cerdeña/Córcega→Génova rechazada (dic 1347)→Marsella→Ródano→Aviñón |
| 05 | L123 16:59 (7.4s) | La mitad del camino | 1348: Italia/Francia golpeadas; flechas punteadas a Inglaterra/Rin |
| 06 | L170 23:54 (9.0s) | Tierras heladas | 1349 Noruega/Báltico; Moscú 1351 |

**Plan B** usa cartas 03, 04, 06 como láminas completas y convierte el resto en recortes de ruta.

**Recortes de ruta (reemplazan banner en beats de travesía, no suman overlay):** L29 Caffa · L55 Sicilia · L71 Génova · L75 Marsella/Ródano/Aviñón · L126 Inglaterra (Canal) · L171 Noruega. L1 sin banner (regla: no lower-third en primeros 15 s); apertura = portadilla prólogo.

### Cronología (Hoja de cronología)
- Marco de página `paper_cool` + slate, líneas de libro de registro, margen rojo, eje horizontal años Special Elite, hitos Cormorant alternados arriba/abajo.
- Animación: eje se dibuja izq→der (~1.8 s), años se estampan, hitos escalonados.
- Contenido (solo del guion): 1346 Caffa/catapulta; 1347 Constantinopla/Mesina/Génova rechaza; 1348 Aviñón/Toscana/Venecia/Milán/Inglaterra/París; 1349 flagelantes/Estrasburgo/Noruega; 1350 hueco; 1351 Moscú/cede oleada; 1352 "otro mundo"; cierre 1347–1351 1/3–1/2 (>30M de 80M).

**Apariciones:** L178 ficha de evidencia "El saldo demográfico" (3–4 s) → L179 Cronología I "Cuatro años" (sin solaparse). L212–L213 Cronología II "Las olas" (corchete 1347–1351 → 1361 → "más de tres siglos"). Portadillas llevan rango de años en eyebrow; cartas llevan regla de años al pie.

## Roadmap de ejecución (video)

- [x] **R0 — Decisión de plan (operador).** Híbrido; L85/L183 pergamino facsímil HTML; 80–100 imágenes (objetivo 92); mantener fechas programadas iguales.
- [x] **R1 — ODD/task + estructura.** Doc actualizado. `remake-v3/` (`images/`, `composition/`, `shorts/`, `renders/`) creada.
- [x] **R2 — Smoke de prompts/imágenes.** 8/8 PASS (`smoke-contact-sheet.jpg`, `gflow nano2-lite` 16:9, `1376×768`, 37–44 s/img). Cero texto, cero anacronismos, consistencia `dark-fantasy-animated` y encuadre 9:16 validados.
- [x] **R3 — Plan de prompts completo.** `build_image_plan.py` → `image-plan.json` / `batch-prompts.json` (`92` imágenes únicas: 8 smoke + 84 batch, estrictamente en `80..100`; `16` láminas HTML; `missing=0` sobre las 228 líneas).
- [x] **R4 — Generación de imágenes (lote serializado).** `92/92` completadas en `remake-v3/images/line-XXX.jpg` (`84+8`, `failed=0`, `58m59s`). QA visual en 4 hojas de contacto: 85/92 ok + 7 regeneradas (`retry-7-sheet.jpg`, `7/7` PASS sin texto, sin bordes ni divisores verticales).
- [x] **R5 — Datos/cartas/cronologías SVG.** Natural Earth 1:110m extraído (`assets-map-land.svg`, proyección verificada ≤0.5 px, registrado en `PROVENANCE.md`), librería compartida `v3_components.py` (portadilla, recorte, ficha rayada, marcapáginas CTA, mapa completo, tira de ruta, cronología y facsímiles L85/L183). **Aprobado visualmente por el operador en `qa-svgs/gallery.html` (2026-12-24).**
- [x] **R6 — Composición larga v3.** Rebuild final completado con `92/92` imágenes reales (`0 placeholders`, `39` overlays, `4` CTAs, `0` overlaps, `first_15s_clear=True`).
- [x] **R7 — Shorts v3.** Rebuild final completado para Shorts 1–3 (`0 placeholders` en los 3; 1080×1920, cortes de audio intactos).
- [x] **R8 — QA.** `hyperframes check --json` completo en los 4 videos (`qa-checks/*.json`): **`ok=True`, `errors=0`** en largo (`layout/motion/contrast/audio` CLEAN) y Shorts 1–3 (`outside_safe_zone` corregido antes del render). Conteos verificados: `92/92` imágenes (`80..100`), `4` CTAs largo + CTA cierre en cada short, `39` overlays, `0` overlaps, `first_15s_clear=True`. Duración largo `1956.79s` (audio intacto, `32.6 min`), shorts `50.18s / 50.14s / 49.92s` (audio intacto).
- [x] **R9 — Render + export (serializado).**
  - Largo: master H.264 `8M` (`1.9G`) → H.265 NVENC `cq 23` **`peste-negra-v3.mp4`** (`431M`, `1280×720`, `30 fps`, `1956.80s`, `1.84 Mbps`, `aac`).
  - Short 1: `50M` → **`short-1.mp4`** (`14M`, `1080×1920`, `50.20s`, `2.23 Mbps`).
  - Short 2: `51M` → **`short-2.mp4`** (`12M`, `1080×1920`, `50.17s`, `1.91 Mbps`).
  - Short 3: `50M` → **`short-3.mp4`** (`14M`, `1080×1920`, `49.93s`, `2.25 Mbps`).
- [x] **R10 — Publicación (autorizada por operador, 2026-12-24).** Subidos privados/programados (`containsSyntheticMedia=True`, mismas fechas `19:00 -05:00`), miniatura copiada al largo y **4 viejos borrados** (`old_remaining=0`).
  - Largo: `yslbQ5fuGyk` (`2026-12-28T00:00:00Z`) — reemplazó `Z6Dpqg66VuU`.
  - Short 1: `Vt1HGCxi0es` (`2026-12-29T00:00:00Z`) — reemplazó `AZi24_wZouw`.
  - Short 2: `wIl-YdQeloA` (`2026-12-31T00:00:00Z`) — reemplazó `t0zmIuIhqTg`.
  - Short 3: `-xjmR0m9m10` (`2027-01-02T00:00:00Z`) — reemplazó `egn7U-6NtOc`.
  - Pendiente manual Studio: vincular tarjeta **Related video** en los 3 shorts → `yslbQ5fuGyk`.

## Verificación (definición de listo)

- [ ] Imágenes nuevas en `remake-v3/images/` (ninguna reutilizada de `images/`).
- [ ] Composición v3 pasa `hyperframes check --json` sin errores de contrato.
- [ ] Auditoría de exclusividad de texto OK (una pieza dominante; sin colisiones).
- [ ] Largo 28–32 min; 3 shorts 2:35–3:00; 80–100 imágenes objetivo (máx 100) o conteo real justificado.
- [ ] Largo con ≥3 CTAs; cada short con cierre CTA explícito.
- [ ] Master 8M + delivery H.265 NVENC; tamaños/duración verificados.
- [ ] Uploads solo privados/programados, fechas futuras, con confirmación del operador.

## Riesgos / notas

- Servicio `coltman-images` estaba caído; `gflow image batch` falló antes con `FlowHostMigratedError` (usar flujo serializado y smoke primero).
- Engram session registration no disponible en este entorno (mirror best-effort).
- Los renders/stills/composiciones viejos de Peste Negra no se tocan.
- Shorts actuales (blur+hook+pointer) deben migrar a lenguaje v3 (marcapáginas CTA, portadilla), manteniendo la regla: payoff en primeros segundos, destino existe antes del link.

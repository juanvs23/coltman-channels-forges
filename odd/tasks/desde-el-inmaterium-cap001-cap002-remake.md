# Desde el Inmaterium — Cap 001/002 remake (long + shorts)

## Objective
Rehacer `cap-001-la-inquisicion` y `cap-002-herejia-de-horus` (videos largos + Shorts) para cumplir calidad/estructura de canal y dejar fuentes trazables.

## Problem / why
- Largos muy por debajo del presupuesto de imágenes (cap-001: 27, cap-002: 11; objetivo 80-100, máx 100).
- Faltan CTAs en guion (keep_watching / subscribe / end_screen) y cierre con CTA explícito.
- No hay escenas del protagonista del canal (inquisidor/archivero narrador, biblioteca/archivo) integradas en los capítulos.
- Shorts cap-001: guion fuente mínimo, poco arco/CTA; cap-002: sin YAML fuente (solo renders), sin trazabilidad.
- Cap-001 está programado para publicar hoy (2026-12-23 19:00:00 -05:00, video_id kVrEyi4BMGM); rehacer implica reemplazo/reprogramación.

## Scope
- Canales/episodios: `channels/desde-el-inmaterium/cap-001-la-inquisicion/`, `channels/desde-el-inmaterium/cap-002-herejia-de-horus/`.
- Artefactos: guion largo, plan de imágenes, imágenes, composición HyperFrames, render largo, guiones Shorts YAML, renders Shorts 9:16, manifests/publication updates.
- Fuera de alcance: otros canales; cambiar identidad del canal.

## Constraints / rules
- Hook timing: visual 0s, música 0.2s, voz 0.5-0.8s, promesa 3-7s (AGENTS/prod craft).
- Imágenes 80-100, máx 100 por largo. No entregar por entregar.
- CTAs: keep_watching/subscribe/end_screen según retention craft; largos >=3 CTAs efectivos.
- Shorts 2:35-3:00? (guardarraíl AGENTS dice short 2:35-3:00; shorts actuales ~55s) — CONFIRMAR objetivo real con operador antes de regenerar shorts.
- 9:16 safe-zone (craft/platform.md), re-authored, no crop.
- Protagonista (inquisidor/archivista en biblioteca/archivo) debe aparecer en escenas recurrentes (apertura, transiciones de relato, cierre/moraleja).
- Declaración IA en metadata/publication y toggle manual Studio post-upload.

## Tasks
- [x] T1 Confirmar alcance: operador confirmó remake+subida hoy, Shorts 55s (no 2:35-3:00), y aprobó subida de videos uno a uno (video 1 = cap-002 largo).
- [x] T2 Auditar guion cap-001: insertar CTAs (retention) + beats de protagonista (prólogo/3 relatos/epílogo) sin romper canon/fidelidad.
- [x] T3 Auditar guion cap-002: insertar CTAs + beats de protagonista.
- [x] T4 Crear plan de imágenes cap-001 (80-100) con escenas de protagonista + cobertura por beat.
- [x] T5 Crear plan de imágenes cap-002 (80-100) con escenas de protagonista + cobertura por beat.
- [x] T6 Definir estructura/guiones fuente Shorts cap-001 (YAML) con hook+arco+CTA+cierre y link a largo.
- [x] T7 Crear guiones fuente Shorts cap-002 (YAML) (actualmente faltantes).
- [x] T8 Generar imágenes faltantes (loteado) y registrar manifiesto. (cap-001: 73 nuevas, cap-002: 80 nuevas; nano2-lite.)
- [x] T9 Reconstruir composición HyperFrames largos (efectos, ritmo, overlays, escenas protagonista, 80-100 imgs). (cap-001: 84 cortes, cap-002: 79 cortes.)
- [x] T10 Reconstruir Shorts 9:16 (safe-zone) con guion fuente y CTA final. (6 compositions en hyperframes/shorts/, audio voice-forge, renders 45-54s 1080x1920.)
- [x] T11 Render + QA. Largos renderizados (remake-cap-001.mp4 2.1G, remake-cap-002.mp4 2.3G). 6 shorts renderizados + QA (9:16, h264+aac, duración OK).
- [x] T12 Actualizar publication manifests y subir. TODOS SUBIDOS y visibles en canal: cap-001 largo Ricj5_Z3Ap8 (público), cap-002 largo mN3H5kQm8KQ (público), 6 shorts privados programados 2026-12-25→2027-01-05.

## Verification (per task)
- Conteos reales: imágenes usadas/plan, CTAs, duración, escenas protagonista presentes.
- `npx hyperframes check --json` / snapshots donde aplique.
- `python3 tools/narration_lint.py --ctas ...` cuando haya guion+ctas.

## Progress
- 2026-12-23: 73 imágenes cap-001 + 80 cap-002 generadas (nano2-lite, script tools/generate_remake_images.py). Timelines HyperFrames cableados: cap-001=84 cortes, cap-002=79 cortes, refs verificadas 0 faltantes. Cap-002 usa mix-cap-002-remix-v2.wav. / evidence
- 2026-12-23: Branding WH40K registrado (branding/brand.yaml + profile ref + schema). Emblemas originales generados (nano3). Preview móvil marquesinas.
- 2026-12-23/24: Largos renderizados (remake-cap-001.mp4, remake-cap-002.mp4). Cap-002 largo SUBIDO (mN3H5kQm8KQ). Audio 6 shorts renderizado (voice-forge bibliotecario-negro-v3). Compositions 9:16 shorts creadas (hyperframes/shorts/), renders en curso.
- IDs viejos de publication.json borrados (videos anteriores eliminados por fallas).

## Next step
Remake COMPLETO y subido. Pendiente manual (operador, Studio): toggle de contenido sintético/IA en los 8 videos (la API no lo expone; manifests llevan uses_ai:true + declaración en descripción). Opcional: revisar captions/sync de shorts y ajustar programación si el operador prefiere otro calendario.

## Follow-up (system adaptation, 2026-12-24)
Operador: videos actuales quedan como están; buscar solución de peso para PRÓXIMOS videos y adaptarla al sistema; nunca publicar directo (revisión del operador); ≥7 días entre largos salvo orden contraria.
- Peso: medido en cap-002 (60s) — delivery ~10.9Mbps/2.3GB, master 8M ~7.7Mbps/1.75GB, looks/CRF16 ~13.2Mbps (peor). Culpable: grano de film.
- Decisión de códec (RTX 4060, mismo master 8M): GPU NVENC hevc 10s/38MB (cq23, −31%, ~6x realtime) vs CPU libx265 medium 321s/15MB (pero CRF22/QP27 suaviza grano; ~32x más lento). Eligio **GPU NVENC** (sostenible + grano fiel + YouTube acepta H.265).
- Pipeline transversal (3 pasos serializados): master 8M H.264 → `tools/recode_h265_nvenc.sh` (NVENC cq23) → subir delivery H.265. Script creado + bug pipefail/grep-SIGPIPE arreglado.
- Sistema: AGENTS.md §9 +2 guardarrailes (pipeline 8M→NVENC; nunca publicar directo). `tools/publish_episode.py` +`_check_schedule` (rechaza publish_at pasado salvo --force-immediate; probado 5 casos). Changelog 2026-12-24.
- Pendiente manual (operador): revisar el grano del primer video recodificado; ajustar cq (22 más fiel / 24 más chico). Toggle contenido sintético/IA en Studio para los 8 videos ya subidos.

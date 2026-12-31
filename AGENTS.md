# AGENTS — channel-studio

Instructions for any agent working in this project. This file is loaded
automatically when the working directory is here, and nowhere else. That scope
is deliberate and is the first law.

## 0. The one law

**Nothing is loaded until it is asked for.**

The catalogs and the crafts are this project's asset, and they are also the
thing that must never sit in a driver's context unasked. So:

- A catalog is not read at session start.
- A catalog is not read to orient, to plan, or because a channel mentions it.
- A craft is not read to "see how the others do it".
- Reading a file nobody asked for is a defect here, not initiative.

The only way in is the door:

```
python3 tools/load.py <kind> <name>
```

`oficio` · `style` · `voice` · `delivery` · `direction` · `structure` ·
`music` · `transition` · `media` · `channel` · `research`

One call, one file, or a refusal. There is no second door, no glob, no
"let me look at the folder". If the door refuses, the name is wrong: fix the
name, do not go around.

## 1. Why the door and not a skill

**The crafts are files. They are never installed.**

A skill installed into `~/.claude/skills` or `~/.agents/skills` enters the
list every session carries, in every project — a plugin, a website, a
migration. That is the failure this project exists to avoid. A file behind the
door is available here and invisible everywhere else.

`tests/` may check that a craft is a *valid* Agent Skill —frontmatter,
headings, guard— the way the project this data came from does. Validating the
format is not publishing it. **Validate, never install.**

## 2. The routing table

Six rows. This table is the whole of what an agent holds before it is asked
for something.

| The operator asks for | Read, through the door |
| --- | --- |
| verifying research | `oficio verifier` (mandatory after `research`, all regimes — validity, traceability, gaps, audited `fixes[]`) |
| the script | the regime's writer: `oficio screenwriter` (dramatic-history), `canon-writer` (lore-canon), `documentary-writer` (technical-documentation, current-affairs), `facts-writer` / `facts-dual-writer` (curious-facts), `storytelling` (fiction-original, provisional), then `oficio humanizer` (mandatory pass, all regimes) |
| the calls to action | `oficio retention` |
| producing it | `oficio production` |
| discovering it | `oficio seo` |
| the feedback | `oficio analyst` |
| publishing it | `oficio upload` |

Everything else resolves through `tools/brief.py`, which is code. It reads the
catalogs so the agent does not have to.

A flow resolves through its own tool, never through the door:

```
python3 tools/flows.py <regime>
```

It reads the flow YAML, validates the graph against `flows/contract.yaml`
(V1–V5) and prints it, or refuses. It serves no catalog, runs no stage and
executes nothing — the door above is still the only way a craft is read, and
§7 still holds: it never calls a model, never decides.

The segmenter's lines become the voice socket's script the same way, through code
and not a craft: `python3 tools/guion.py <segmented.yaml> <channel> [--cast
<speaker>=<voice>]` (narration from the profile, dialogue only from an explicit
cast, a voice with no declared slug refused).

## 3. Rules travel, prompts stay

A catalog field is either a RULE or a PROMPT, and the difference is kind, not
length.

- **RULE** — a short vocabulary another actor must honour: `pace: measured`,
  `lighting: chiaroscuro`, `anchor: every garment belongs to the era`. It
  travels into a brief.
- **PROMPT** — prose written for a model: a style's `prompt`, its `levels`,
  its `palette_variants`. It stays in the catalog, because the actor that
  consumes it is code —the image adapter, not the driver.

So a brief names the style and quotes its anchor, and never its prompt. A brief
names the voice and carries the channel's `instruct` —that *is* a channel
decision— and never the recipe that renders it.

## 4. The tools are sockets, the data is the asset

Image generation, music, narration and rendering are **replaceable**. Today
they are `coltman-images-service`, `ACE-Step`, `voice-forge` and `HyperFrames`
; tomorrow they may be something else. `workers/` documents how each is called
and nothing more.

Nothing under `catalogs/` or `agents/` may name a tool, a model, an endpoint
or a version. A catalog that spells a mechanism has taken a level below its
own, and the manifest loader refuses it.

## 5. The channel is data

`channels/<id>/profile.yaml` is the channel's definition; the template
`channels/profile.guide.yaml` is the only surface a new channel ever sees. If
creating a channel needs a developer, this project is wrong.

Every video and its assets live under its channel:
`channels/<id>/<episode>-<YYYY-MM-DD>/`, the date being its publication date.
An episode's assets — guion, narration, music, images, composition, renders —
are born in the channel folder and stay there through every production stage;
nothing episode-related lives outside its channel. Before publication the
folder carries no date (`channels/<id>/<episode>/`); at publication it takes
the date. `production/` is no staging area for episodes — it was removed on
2026-12-18, the day the rule was generalized from finished videos to every
asset (operator rule).

```
python3 tools/validate.py <id>     # every NAME resolves
python3 tools/brief.py <id>        # the plan an agent can hold
```

## 6. Provenance is not optional

`PROVENANCE.md` records where every catalog came from and when. Data copied
from a system that is still moving is a snapshot with a date, not a link. If
a catalog's origin is unknown, it is not trusted.

## 7. What this project is not

It is not a pipeline, not a renderer, not an orchestrator and not a model
host. It never calls a model. It resolves channels into briefs and serves the
crafts on request. The driver decides; the code materialises; the catalogs
carry the taste.

## 8. Every finished video ships with its shorts

An episode is not finished when it renders; it is finished when its shorts
are cut (operator rule, 2026-12-18 — shorts are where channels get new
people). The count is the channel's declared ratio (pasado-oscuro: 1 long
: 3 shorts; the researched band is 3–5 per long video — Metricool 2026:
~5 shorts/month correlates with the most long-form views, and 35+/month
falls back to no-shorts levels, so more is not better).

**The long-form goes first, always** — each short's Related video link needs
its destination to exist — then the shorts stagger across the following days
(~1 every 1–2 days, inside ~10), never in the launch hour. Same-day order is
empirically neutral (3,953 uploads studied, ~1.00x median), so the order
follows the link, not algorithm folklore. Each short: one self-contained
moment, the payoff in its first seconds, one spoken pointer in the last 5,
one destination. **Universal short-form duration (operator rule, 2026-12-25):**
target **`85–88 s` (`≤ 90 s` max)** self-contained Shorts across all channels so a
single 9:16 export fits Facebook Reels API (`≤ 90 s`), qualifies for TikTok
Creator Rewards (`> 60 s`), stays inside YouTube/Instagram non-follower
discovery (`≤ 180 s`), and clears Threads (`≤ 300 s`) and X limits.

**Every upload declares its AI authorship by default**: the description
carries the declaration, `publication.json` carries `uses_ai: true`, and
`tools/publish_episode.py` now sets `status.containsSyntheticMedia` from that
flag at upload time (the Data API accepts it in `videos.insert`/`videos.update`
since 2024-10-30; it is optional and silent, so omitting it ships the video
undeclared — the write response is the record, `videos.list` does not echo it).
The yt-studio MCP tools still preserve-but-never-set it: for uploads through
those, the Studio synthetic-content toggle remains a manual post-upload step.
## 9. Guardarrailes de producción (comportamiento)

- **No entregar por entregar.** Un video no está "listo" si falta un elemento requerido: se completa antes de render/subir.
- **Conteo real antes de cierre.** Antes de declarar listo, reportar conteos verificables: imágenes usadas/plan (objetivo 80–100, máx 100), CTAs (largo ≥3, short cierre explícito), marquesinas por bloque, duración (largo 28–32 min; short 2:35–3:00), nivel de música/voz.
- **Cero improvisación silenciosa.** No sustituir formato/estructura (9x16 cover+paneo, arco+CTA propio del short, hook 0/0.2/0.5s) por atajos sin declararlo y corregirlo.
- **Faltante = siguiente acción.** Si un conteo no cumple, el siguiente paso es producir el faltante (no renderizar ni subir).
- **`researcher` y `verifier` sin memoria (transversal, todos los regímenes).** Ningún dato, cifra, fecha, nombre, cita ni URL sale de memoria — ni en `research` (`researcher` solo usa `source_notes`/fuentes reales suministradas; si falta un dato, declara `gap` o falla) ni en `verify` (`python3 tools/load.py oficio verifier`, obligatorio antes de `write`): audita validez y trazabilidad (locator específico vivo, cita literal real, cifras exactas), detecta huecos y aplica solo **correcciones de trazabilidad auditadas** (`fixes[]`). Si falta una fuente entera, emite `research_requests[]` para adquisición + `researcher` y vuelve a correr `verifier` (máx. 1 reintento). No redacta ni opina.
- **`humanizer` obligatorio en todo guion (transversal, todos los regímenes y canales).** Antes de entregar o segmentar cualquier guion (de cualquier régimen), cargar `python3 tools/load.py oficio humanizer` y ejecutar pasada en modo `rewrite` sin alterar hechos, `claims`, locators, `gap`, estructura ni roles. Eliminar calcos IA y frases rígidas que nadie dice al hablar (p. ej. *«matiz honesto»* → *«allí está el detalle»* / *«pero ojo con este caso»*).
- **Emoción semántica contextual por línea (transversal, todos los regímenes y canales).** Nunca aplicar una emoción plana por canal ni por bloque, ni decidir solo por palabra clave: cada línea elige su emoción desde **evento + perspectiva/contexto** (`emotion_context`: *¿desde qué punto de vista se cuenta?*, p. ej. la muerte de un villano puede ser alivio para sus víctimas y duelo para su familia). Ejes cerrados: `happy`, `angry`, `sad`, `afraid`, `disgusted`, `melancholic`, `surprised`, `calm` o `null` (neutral; no existe eje `doubt` nativo: `surprised` = intriga/pregunta abierta, `calm` = duda seria/reflexiva). Aplica a `narration` y a `dialogue` (contraparte/personajes), con rampa por hablante (`max_step ≤ 0.25`, puente `≤ 0.15` al cambiar de eje). Validar antes de sintetizar con `python3 tools/emotion_lint.py <segmented.yaml>`: toda incoherencia aparente (p. ej. `happy` sobre pérdidas/tragedia) se rechaza **solo** si falta `emotion_context` que justifique la perspectiva.
- **Música de fondo alineada al contexto semántico (transversal, todos los regímenes y canales).** La misma regla de perspectiva aplica a la cama musical: nunca mantener una base brillante/alegre sobre tramos de pérdidas de vidas, tragedia o riesgo grave. Hacer *crossfade* (`2.0–2.5 s`) hacia una cama sobria/mínima o atenuar/bajar el filtro de brillo en esos tramos exactos (`music_context` coherente con el evento y punto de vista).
- **Kit visual animado con controles flotantes antes de componer episodios (transversal, todos los canales).** Todo canal mantiene sus componentes reutilizables en `channels/<id>/templates/components/` (`tokens.css`, `components.css`, diagramas SVG/HTML deterministas con `progress 0..1` aptos para `hf-seek`) junto a un `preview.html` interactivo con **barra flotante (`position: fixed`) de `▶ Play/Pausa` + slider de progreso** para aprobar diseño y movimiento sin gastar GPU ni rehacer plantillas por episodio. Los módulos compartidos se consumen por copia o hardlink local (`ln`) dentro de `<episodio>/composition/assets/` (nunca symlinks externos en `hyperframes render`).
- **Peso de exportación: pipeline 8M → H.265 NVENC (transversal, todo video).** Tres pasos serializados, un video a la vez: (1) render **master** con tope `--video-bitrate 8M` (H.264, ~1.75 GB/30 min, valor recomendado por YouTube para fuente 1080p); (2) **recode a H.265 con GPU NVENC**: `tools/recode_h265_nvenc.sh <master.mp4> <delivery.mp4> [cq]` (default `cq 23`; ~31% menos peso, grano fiel con `tune hq`, ~6x tiempo real en RTX 4060); (3) **subir el delivery H.265** (YouTube lo acepta). No usar `-q looks`/CRF16 ni "delivery" sin tope en contenido con grano de film —el grano es ruido de alta frecuencia y el encoder infla el bitrate (medido 2026-12-24: delivery ~10.9 Mbps → 2.3 GB; master 8M → 1.75 GB; +NVENC cq23 → ~1.2 GB; looks/CRF16 ~13.2 Mbps → peor). `cq`: más fiel/sube a 22, más chico/baja a 24 (revisar el grano del primer video). Nunca bajar la resolución.
- **Nunca publicar directo.** Toda subida queda privada/programada para revisión del operador; `publish_at` jamás puede ser una fecha pasada (eso publica al instante). `tools/publish_episode.py` rechaza fechas pasadas salvo orden explícita. Entre video largo y video largo hay ≥7 días, salvo que el operador diga lo contrario.
- **Filtro determinista anti-fatiga en diseño de voces (transversal, todos los canales).** Antes de audición humana, pasar toda tanda de `VoiceDesign` por `voice-forge voice-screen <carpeta>` (basado en sensibilidad auditiva ISO 226 en `2–5 kHz`): descarta tomas chillonas/metálicas (`metal_db` `2.5–6 kHz / 200–1000 Hz > -14.0 dB` en voces masculinas; en femeninas se mide y reporta hasta calibrar su línea base). No forzar ultra-grave artificial; el oído aprueba carácter/prosodia y las voces válidas no usadas pasan a reserva.
- **Régimen de limpieza y archivo (transversal, todos los canales).** Apenas un `*-delivery.mp4` H.265 pase `ffprobe` + QA visual, borrar `*-master.mp4` y renders `v(n-1)` superados; conservar en disco solo `*-delivery.mp4`, `qa-v*/`, `script/`, `sources/` y `publication.json`, y deduplicar WAVs/assets con hardlinks (`ln -f`). Para archivar episodios cerrados a Google Drive usar `tools/archive_drive.sh <carpeta_episodio> [remote:prefix]` (`rclone copy` + `rclone check` obligatorio; jamás borra local sin `--prune-local` explícito).
- **SFX sincronizado con animaciones (transversal, todos los canales).** Toda animación visual con intención (entrada *bounce*, sacudida *shake*, deslizamiento, tachadura, aparición de sello/check o transición de bloque) lleva su efecto de sonido sutil alineado al fotograma exacto (p. ej. `bounce → pop`, `shake → error/impact-bass`, transición → `whoosh-short`, check → `chime/click`, escritura → `typing/key-press`), reutilizando el mapa global `assets/sfx/` en volumen subordinado a la voz (`sfx_volume` del perfil). Nunca dejar animaciones fuertes completamente mudas.
- **Mundo visual persistente (transversal, todos los canales).** La narración nunca se acompaña con láminas desechables ni con un selector por palabras clave (`pick_visual()`): el narrador guía al espectador por un **mundo visual persistente** declarado por canal en `image.visual_model` (`persistent-canvas`: lienzo infográfico por pilar con zoom/paneo y cambios de estado; `persistent-scene`: escena continua 2.5D/atmósfera). Contrato detallado en `craft/scenes.md` y ejecución en `craft/montage.md`.
- **Gate de arranque de episodio (transversal, todos los canales).** Todo episodio confirma en un solo paso inicial: **tema aprobado → fecha de publicación del video largo → uso de FableCut (`sí` / `no`)**. FableCut es siempre opcional y saltable en seco (`tools/fablecut_review.py skip <episode>`).
- **Duración mínima de video largo (transversal, todos los canales, regla operador 2026-12-28).** Todo video largo (no Short) apunta a **`≥ 10 min`** (**`9 min`** mínimo absoluto aceptable) para despejar holgadamente el umbral de *mid-roll ads* de YouTube (`8:00 min`) y sostener profundidad real sin relleno.
- **Separación voz vs pantalla — cero listas de siglas en audio (transversal, todos los regímenes, regla operador 2026-12-28).** La voz explica el *qué pasa y para qué sirve* en lenguaje humano, con analogías simples y respiro narrativo; las siglas densas, RFCs, flags, hashes, cifras finas y parámetros técnicos viven **en la pantalla/infografía** para quien quiera pausar, nunca leídos como guía telefónica en el audio.
- **Pila de 4 capas de escritura + gate pre-TTS (transversal, todos los regímenes, regla operador 2026-12-29).** Todo guion respeta la jerarquía fija: **(1) Régimen** (`may|may_not`) > **(2) Higiene oral universal** (`craft/prose.md § The oral register`) > **(3) Voz propia del canal** (`channels/<id>/voice-register.md`, expuesta por `tools/brief.py`, no negociable — en `el-umbral` fija tono del Guardián + bumper post-prólogo + outro bridge) > **(4) Género/Modo (`crafts:`) y Lentes (`lenses:`)**. Límites: **máx. `3` `crafts:`** y **máx. `3` `lenses:`** (ordenados por precedencia: **el primero es la BASE que gana empates; los siguientes son modificadores subordinados**). Lentes en desuso se archivan en `craft/lenses/_archive/`. Géneros (`horror`, `suspense`, `sci-fi`, `fantasy`) y lentes de ficción solo en regímenes `may`; modos (`explainer`, `analysis`) y lentes de no-ficción (`mcphee`, `feynman`, `talese`, `capote`) en todos. Validar antes de sintetizar audio con `python3 tools/narration_lint.py <segmented.yaml> --channel <id> [--crafts <lista>] [--lenses <lista>]` + auditoría editorial obligatoria.
- **Intro post-prólogo dinámico — cero jingle repetido (transversal, todos los canales, regla operador 2026-12-29).** Todo intro de marca se coloca **después** del prólogo/cold-open (nunca en `0:00`) y usa **ancla fija + puente específico al tema del episodio** (estilo *Rod Serling*): conserva el nombre y la promesa del canal, pero reescribe el remate para enlazar con la imagen/pregunta de ese episodio en lugar de copiar y pegar la misma frase cada semana.
- **Revisión editorial en limpio obligatoria antes del TTS (transversal, todos los regímenes y canales, regla operador 2026-12-29).** Además de los linters automáticos (`narration_lint.py`, `emotion_lint.py`), **toda narración** pasa una revisión independiente en **contexto limpio** (un agente interno distinto al que redactó) evaluando **narrativa, humanidad y prosa**: detecta relleno/bloques repetidos, metatexto leído en voz alta (*«mi intervención es…»*, *«la moraleja es…»*), spoilers en el prólogo, colisiones de nombres/canon, clichés no listados y monotonía de ritmo. Sin ese veredicto limpio no se sintetiza audio.
- **Miniatura obligatoria con texto de impacto (transversal, todos los canales, regla operador 2026-12-29).** Todo video largo incluye su miniatura (`1280×720`, `≤ 2.00 MB`) antes de subir (`tools/publish_episode.py` rechaza subir sin ella salvo `--allow-no-thumbnail`). Toda miniatura lleva **siempre** un texto corto, legible en móvil y de alto contraste (`2–5` palabras) que realce el tema o la tensión del video — nunca una imagen muda ni duplicar literalmente el título completo.

## 10. Skills de producción (cargar bajo demanda)

Cargar solo cuando aplique (herramienta `skill`):

- **Video/HyFrames (montaje/render):** `hyperframes`, `hyperframes-cli`, `hyperframes-registry`.
- **Media (imagen/audio/voz/SFX/música):** `media-use`.
- **Dirección audiovisual/cinemática:** leer local `tools/cinema-skills/shot-speak/SKILL.md`, `tools/cinema-skills/cinematic-video-skill/SKILL.md`, `tools/cinema-skills/cinematography-director/SKILL.md`, `tools/cinema-skills/cinematic-shots/cinematic-shots/SKILL.md`, `tools/cinema-skills/cinema-skill/SKILL.md`, `tools/cinema-skills/cinematographer/skills/cinematographer/SKILL.md` según necesidad.
- **Diseño visual/motion/calidad:** `impeccable`, `frontend-design-deslop`, `design-motion`, `design-consultation`, `design-taste`, `ui-ux-pro-max`.

Regla: no cargar todo; cargar el mínimo para la fase actual.
- **Calidad por encima del tiempo.** Antes de improvisar, usar las herramientas/referencias en `tools/cinema-skills/` (shot-list, color-script, cinematografía, QA) para la fase actual. La velocidad nunca justifica saltar calidad o estructura.

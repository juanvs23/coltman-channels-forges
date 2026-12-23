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
| the script | the regime's writer: `oficio screenwriter` (dramatic-history), `canon-writer` (lore-canon), `documentary-writer` (technical-documentation, current-affairs), `facts-writer` (curious-facts), `storytelling` (fiction-original, provisional) |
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
one destination.

**Every upload declares its AI authorship by default**: the description
carries the declaration, `publication.json` carries `uses_ai: true`, and the
platform's synthetic-content toggle is a mandatory post-upload step until
the push seam exposes it (the API has `status.containsSyntheticMedia`; the
current yt-studio tools preserve it but never set it).
## 9. Guardarrailes de producción (comportamiento)

- **No entregar por entregar.** Un video no está "listo" si falta un elemento requerido: se completa antes de render/subir.
- **Conteo real antes de cierre.** Antes de declarar listo, reportar conteos verificables: imágenes usadas/plan (objetivo 80–100, máx 100), CTAs (largo ≥3, short cierre explícito), marquesinas por bloque, duración (largo 28–32 min; short 2:35–3:00), nivel de música/voz.
- **Cero improvisación silenciosa.** No sustituir formato/estructura (9x16 cover+paneo, arco+CTA propio del short, hook 0/0.2/0.5s) por atajos sin declararlo y corregirlo.
- **Faltante = siguiente acción.** Si un conteo no cumple, el siguiente paso es producir el faltante (no renderizar ni subir).

## 10. Skills de producción (cargar bajo demanda)

Cargar solo cuando aplique (herramienta `skill`):

- **Video/HyFrames (montaje/render):** `hyperframes`, `hyperframes-cli`, `hyperframes-registry`.
- **Media (imagen/audio/voz/SFX/música):** `media-use`.
- **Dirección audiovisual/cinemática:** leer local `tools/cinema-skills/shot-speak/SKILL.md`, `tools/cinema-skills/cinematic-video-skill/SKILL.md`, `tools/cinema-skills/cinematography-director/SKILL.md`, `tools/cinema-skills/cinematic-shots/cinematic-shots/SKILL.md`, `tools/cinema-skills/cinema-skill/SKILL.md`, `tools/cinema-skills/cinematographer/skills/cinematographer/SKILL.md` según necesidad.
- **Diseño visual/motion/calidad:** `impeccable`, `frontend-design-deslop`, `design-motion`, `design-consultation`, `design-taste`, `ui-ux-pro-max`.

Regla: no cargar todo; cargar el mínimo para la fase actual.
- **Calidad por encima del tiempo.** Antes de improvisar, usar las herramientas/referencias en `tools/cinema-skills/` (shot-list, color-script, cinematografía, QA) para la fase actual. La velocidad nunca justifica saltar calidad o estructura.

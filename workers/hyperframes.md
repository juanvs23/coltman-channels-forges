# hyperframes — HTML-to-video render (project composition tool)

**Tool:** HyperFrames CLI (`npx hyperframes ...` / plugin-cli) · skills: `hyperframes`, `hyperframes-cli`, `hyperframes-registry`.
**Status:** external tool; replaceable as a render socket (catalogs never name it).

**Project convention (decoupled from orchestrator):**
- **Skills = on-demand (instruction).** Load `hyperframes` / `hyperframes-cli` / `hyperframes-registry` only when composing/rendering. Do not install channel-studio crafts globally; HyperFrames skills are external tool skills, not channel crafts.
- **Compositions/assets = project-owned.** Render sources live with the episode/project (`index.html`, `compositions/`, `assets/`). Registry blocks/components adopted via `add` are vendored into the project (`compositions/<name>.html`, `compositions/components/<name>.html`) and versioned — portable across OpenCode/Claude/Antigravity/manual runs.
- **CLI = harness-agnostic.** Run via the documented plugin-cli form; no dependency on a specific orchestrator.

**Use for (per production policy):** HTML/CSS/SVG sections and animations (typographic cards, timelines, maps, quotes, chapter/data cards, lower thirds per `docs/marquesinas.md`), motion graphics; prefer over per-frame AI image generation. Registry (~450 blocks/components) before hand-building.

**Not a catalog concern.** No catalog/craft/channel names this tool.

# En Contexto — Visual Component Kit (`v1`)

Reusable animated HTML/SVG templates mirroring the approved **Model C (Lens / Focus)** logo and **Pizarra Editorial** branding (`channels/en-contexto/branding/brand.yaml`).

## Files
- `tokens.css` — Color, typography, rounded-square radius (`6/10/14/18px`), hard offset shadows (`#14191F` / `#1E5B84`), and `[data-mood="crisis"]` override.
- `components.css` — Rounded editorial cards, topbar with mini logo + REC dot, multi-line highlighter sweep (`.ec-hl`), source locator badge, impact cards (`win`/`lose`/`direct`), caption bar, and 9:16 safe-zone container.
- `svg-kits.js` — Deterministic `progress (0..1)` SVG renderers suitable for HyperFrames `hf-seek`: `brandMarkSvg`, `drawFlowDiagram`, `drawBarChart`, `drawTimeline`, `drawNetworkNodes`, and optional `drawRouteMap`.
- `preview.html` — Interactive showcase with floating **Play/Pause + progress slider** and **Editorial / Modo Crisis** toggle (zero GPU).

## Consumption Rule
Copy or hardlink (`ln`) these files into `<episode>/composition/assets/` — never reference external symlinks during `hyperframes render`.

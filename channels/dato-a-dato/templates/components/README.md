# Dato vs Dato — Reusable Component Kit (`P0.3`)

Single source of truth for HTML/SVG components, design tokens, and the multi-instant `THREE.Box3` collision guard used by every `dato-a-dato` episode.

## Files

- `tokens.css` — Official `dark_always` palette (`#222326`, `#15171A`, `#03F7FD`, `#FD8B03`, `#18A87A`, `#F5A623`), bundled fonts (`Outfit`, `IBM Plex Mono`, `Inter`), floor `>= 19 px`, measuring-instrument easing.
- `components.css` — Myth/Data cards, `¿TÚ QUÉ CREES?` A/B prompt, SVG evidence plate, verdict stamps, lower-third, 3-step closure cards, safe-zone caption bar.
- `svg-kits.js` — Deterministic (`progress` `0..1`, `hf-seek` safe) SVG generators: `drawTimeline`, `drawSeismicWaves`, `drawComparisonBars`, `drawDoorwaySection`.
- `box3-guard.js` — Multi-instant `THREE.Box3` collision checker (`evaluateBox3Timeline`), verifying rest clearance **and** animated frames before rendering.
- `preview.html` — Local interactive showcase (components, SVG progress slider, 16:9 VS thumbnail template, 9:16 Short shell).

## HyperFrames Gotcha

`hyperframes render` blocks symlinks pointing outside the project folder (`404` silent blank canvas). Copy or hardlink (`ln`) `three.module.min.js` (and any imported ES module) inside `<episode>/assets/`.

# `tools/stage/` — Channel-Agnostic Mother Rendering Engine

Reusable ES-module rendering engine for **all** `channel-studio` channels (`persistent-canvas` full-frame AND `persistent-scene` overlays/bumpers/QA). Zero channel names, colors, or copy are hardcoded inside `tools/stage/`.

## Provenance (all MIT License, cloned to `/mnt/1TB/IA/vendor/` on `2027-01-01`)
- **`doorlessai/explainer-video`** (`v4.0.0`, MIT): core runtime blueprints (`motion.js`, `stage.js`, `primitives.js`, `cinema.js`, `cinema-fx.js`, `sketch-fx.js`, `shaders.js`, `physical-world.js`, `three-helpers.js`, `glb-loader.js`, `player.js`).
- **`AkashKhairal/ink-signal`** (MIT): `vendor/gsap.min.js`, `vendor/CustomEase.min.js`, `vendor/LICENSE-gsap.txt`.
- **`sirioberati/YouTube-AI-Motion-Graphics`** (MIT): mother-template layout patterns implemented cleanly in `registry.js` (`venn`, `matrix_2x2`, `gauge`, `odometer`, `cycle_loop`, `slope_chart`, `heatmap`, `waterfall`, `code_diff`, `magnifier_lens`).
- **`bangtutorial/bang-motion`** (MIT): anti-PPT continuous-world & opener framing rules applied to `bumpers.js`.
- **`vincentsch/explainroo`** (MIT): `vendor/lucide.json`, `vendor/lucide-tags.json`, `vendor/LICENSE-lucide.txt`, and WCAG contrast check pattern in `render.py`.
- **`channels/dato-a-dato/templates/threejs/vendor/`**: local offline `three.module.min.js` (r170) & `OrbitControls.js`.
- Voice synthesis stays strictly on local **`voice-forge`** (external TTS scripts from upstream repos were **not** imported).

## Registered Mother Templates (`registry.js`, 23 `kind:` entries)
`intro_bumper`, `outro_bumper`, `headline`, `bar_chart`, `line_chart`, `donut`, `split_compare`, `flow_graph`, `iso_stack`, `world_map`, `quote_highlight`, `timeline`, `dossier_stamp`, `venn`, `matrix_2x2`, `gauge`, `odometer`, `cycle_loop`, `slope_chart`, `heatmap`, `waterfall`, `code_diff`, `magnifier_lens`.

## Admission Rules for New Templates (from any future repo)
1. **Deterministic `render(t)`:** zero `Math.random()`, zero mutable frame-to-frame state.
2. **Channel-agnostic & compatible license (MIT / Apache / CC0):** reads `theme` tokens, zero baked-in brands or colors.
3. **Verified by `readcheck`:** registers text/obstacle bounds and passes clean in both `16:9` and `9:16`.

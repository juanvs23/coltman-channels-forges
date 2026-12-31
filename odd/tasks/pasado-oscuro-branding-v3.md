# Pasado Oscuro branding v3 — «crónica de expediente»

**Feature:** `pasado-oscuro-branding-v3`
**Branch:** `feat/voice-music-catalog` (uncommitted worktree)
**Status:** approved by operator 2026-12-24; v3 now the active branding
**Route:** direct inline (branding artefacts; no source code, no SDD state)
**Delivery strategy:** n/a (channel branding, no PR)

## Objective

Operator rejected v2 "crónica en papel" as a recolour: it kept Desde el
Inmaterium's overlay skeleton (centered card, lower-third band with left
accent bar + framed emblem, top-right data card). v3 must differ
structurally — surface, geometry, typography, hierarchy and motion.

## Direction

The brand is not a HUD over the scene; it is a printed chronicle laid on
the scene. Two paper stocks for the two lights (warm `paper #F0E6D2` +
ember = leyenda; archival cool `paper_cool #E2E5DF` + slate = registro),
sepia ink, blood only in verdict stamps, no gold. Type: Cormorant Garamond
(titles/body/italic) + Special Elite (typewriter labels), Arial fallback
for UI; Arial Black covers only. Vendored under `branding/fonts/` with
OFL 1.1 / Apache 2.0 licences.

## Tasks

- [x] **T1 — Fonts + licences.** Downloaded Cormorant Garamond (normal +
      italic, latin + latin-ext) and Special Elite (latin + latin-ext) woff2
      into `branding/fonts/`; fixed the 404 Special Elite OFL by fetching the
      Apache 2.0 `LICENSE.txt` (`fonts/LICENSE-specialelite.txt`);
      `fonts/OFL-cormorantgaramond.txt` for Cormorant.
- [x] **T2 — `brand.yaml` v3.** Version 3, `style: cronica-expediente`;
      palette adds `paper_cool`, `paper_cool_shade`, `ember_ink`, `tape`;
      typography switched; marquesinas rewritten (portadilla, recorte pegado,
      ficha de evidencia, teletipo, marcapáginas CTA, serif captions); motion
      notes (page slide/turn, paste settle, stamp press); emblems unchanged
      (by narration/theme, never era).
- [x] **T3 — `brand-sheet.html` rebuilt.** Hero (avatar + seal, two lights),
      "qué cambia" vs Inmaterium comparison, two-lights banner, palette,
      typography specimens, real 16:9 frames (portadilla, recorte, ficha,
      ticker+data, CTA short), covers, emblem row, rules.
- [x] **T4 — `preview-mobile-layout.html` rebuilt.** Same system with local
      `@font-face`: 4 long frames (portadilla, recorte, ficha+teletipo,
      emblem-by-narration) + 2 shorts (portadilla, CTA marcapáginas) + emblem
      row; verified at 1400 and 420 px.
- [x] **T5 — Visual QA.** Headless renders at 1400/420; fixed stamp/header
      collision in portadilla, short portadilla narrower to respect right UI
      column, CTA ribbon moved beside emblem photo (visible), mini-clip tape
      visible, distinct short caption. Contrast: ember_ink 5.01:1, slate
      5.01:1, ink_soft 8.48:1 on paper; raw ember (2.92:1) decoration only.
- [x] **T6 — Validation + changelog.** `python3 tools/validate.py
      pasado-oscuro` → OK (7 names); `docs/changelog.md` v3 entry added,
      superseding v2 skeleton.

## Verification evidence

- `python3 tools/validate.py pasado-oscuro` → `OK pasado-oscuro — 7 names declared, all resolve; styles and moods checked`.
- Renders: `/tmp/opencode/po-v3-sheet2.png` (1400×8000, content height 6308),
  `/tmp/opencode/po-v3-preview-desk.png` (1400), `/tmp/opencode/po-v3-preview-mob.png` (420×3400, no horizontal overflow).
- Fonts load in Chrome headless (`document.fonts.check` true for both).

## Post-approval cleanups (2026-12-24)

- `catalogs/styles/dark-fantasy-animated.yaml` anchor: "authentic medieval era" → the era/place each scene declares (timeless identity; the era rotates per story).
- `channels/pasado-oscuro/roadmap.md`: rewritten to real state (Báthory published 2026-12-20; Peste Negra scheduled 2026-12-27; v3 approved; export pipeline; open items).
- `docs/changelog.md`: approval noted in the v3 entry.

## Next

- Apply v3 components to real episode compositions (`build_composition.py` still emits the old gold `#c8a86a` banner + medallion + Georgia).
- Operator decision: re-render La Peste Negra (scheduled 12-27) with v3 or leave its old overlays.
- Engram mirror pending (Engram session registration unavailable in this environment).

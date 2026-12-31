# Pasado Oscuro — Channel Templates & Brand v3 Kit

Single reusable source of truth for **Pasado Oscuro** ("crónica de expediente").
Promoted on `2026-12-29` from `peste-negra/remake-v3/composition/`.

## Where everything lives

| Asset | Path | Purpose |
| --- | --- | --- |
| Brand spec | `../branding/brand.yaml` | Authoritative palette (`leyenda` / `registro`), typography, rules (`#7A332C` blood ONLY on verdict stamps) |
| Fonts | `../branding/fonts/` | Local `Cormorant Garamond` + `Special Elite` (`.woff2`, offline-safe) |
| Woodcut emblems | `../branding/logos/` | `emblema-{archivo,crimen,guerra,leyenda,luz}-papel-v1.jpg` |
| Brand sheet | `../branding/brand-sheet.html` | Visual reference |
| CSS tokens | `components/tokens.css` | Official Brand v3 CSS custom properties + `@font-face` |
| CSS components | `components/components.css` | Marquee, dossier frame, tape, verdict stamp, post-prologue bumper |
| Python HTML/SVG builders | `components/v3_components.py` | `build_portadilla_html`, `build_lower_third_html`, `build_data_card_html`, `build_cta_bookmark_html`, `build_map_plate_html`, `build_route_strip_html`, `build_timeline_plate_html`, `build_parchment_facsimile_html` |
| Real coastlines | `components/assets-map-land.svg` | Natural Earth polygons with verified linear `lonlat_to_xy` projection |

## Rules for every new episode

1. Import from `channels/pasado-oscuro/templates/components/` (hardlink or copy locally into `<episode>/composition/assets/`; never external symlinks for `hyperframes render`).
2. Use `registro` (cool paper `#E2E5DF` / `#CAD2CF`) for archival/forensic evidence and `leyenda` (warm paper `#F0E6D2` / `#DED0B3`) for legend/context beats.
3. Reserve `#7A332C` (`--blood`) strictly for verdict stamps.
4. Keep dynamic post-prologue intro (fixed anchor + episode-specific bridge, never at `0:00`).

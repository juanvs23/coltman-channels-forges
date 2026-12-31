# Visual Grammar by Channel — Marks, Timing & Animations

Date: `2026-12-29`
Purpose: Single canonical reference defining **when, where, and how** visual marks, location callouts, archival prints, maps, and animations appear across all 6 active channels. Eliminates ad-hoc episode layouts.

## Universal Placement & Timing Rules

| Element | Screen Zone | Timing | Rule |
| --- | --- | --- | --- |
| Channel bug | **Avoid top-right** (YouTube info-card zone); bottom-right low-opacity only if needed, or omit for clean archival frame | Optional / subtle | Never collides with YouTube UI or focal subject |
| Act marquee | Top-left (`64px` margin) | Act start, `6.5–7.0 s`, fade in `0.35 s` / out `0.55 s` | Eyebrow (`ACT`) + serif/display title + hairline rule |
| Location / source callout | Bottom-left (`64–84px` margin) | On scene change (`7.5 s`, delayed `+7.2 s` if act marquee is active) | Date/place/source credit; never overlaps act marquee |
| Post-prologue intro bumper | Center full-frame | Right **after** cold-open prologue (never at `0:00`), `4.0–5.0 s` | Dynamic anchor + episode-specific bridge (no repeated jingle) |
| Map / forensic diagram | Full-frame persistent canvas | Held for full explanation beat (`30–60 s`) | Deterministic `progress 0..1` SVG+HTML; zero full-screen subtitles over maps |
| Verdict stamp / badge | Top-right of card or corner | Triggered on reveal word with subtle `sfx` (`impact-bass`/`click`) | Channel-specific accent color (never generic rainbow) |
| Outro bridge | Last `15–20 s` | Clean end screen | **2 elements only** (manual next video + subscribe) |
| Short-form (`9:16`) | Center hook `0–3.6 s`, bug top-center, CTA bottom `last 5.4 s` | `85–88 s` (`≤ 90 s` max) | Spoken subscribe + related-video pointer in last 5 s |

## Channel-Specific Visual Grammar

| Channel | Visual Surface / Motif | Still Photo Treatment | Animations & Signature Marks | Maps / Diagrams | Accent Rule |
| --- | --- | --- | --- | --- | --- |
| **`pasado-oscuro`** | **Crónica de expediente** (`registro` cool paper `#E2E5DF` / `leyenda` warm paper `#F0E6D2`, SVG paper grain) | **Polaroid / archival print** for real historical & noir stills: warm-white border, slight tilt (`-2°` to `+2°`), masking tape corners, handwritten/typewriter caption strip (`Special Elite`) over paper desk; full-bleed only for rare wide landscapes | Slide-in dossier cards, typewriter reveal on dates, rubber-stamp slam (`rotate(-3deg)` + subtle `impact-bass`), slow push-in zoom | Natural Earth coastlines (`assets-map-land.svg`), contour profiles, 4-point forensic site maps | **`#7A332C` (blood) ONLY on verdict stamps** |
| **`el-umbral`** | Dark atmospheric mist / shadow theater (`#0C0B0A` / moonlight teal / ember) | Full-bleed atmospheric 2.5D stills with parallax pan & vignette | Animated SVG `.eu-bumper` (never duplicate logo), eerie slow marquee rule, soft fade-only reveals (no bouncy UI) | Rare minimalist route/house floorplan only if plot demands it | Warm amber/gold for threshold cues; muted cyan for night |
| **`desde-el-inmaterium`** | Grimdark archive / parchment & obsidian Immaterium | Full-bleed mythic/editorial plates with dark edge vignette & slow drift | Slow monumental act titles, carved divider rules, subtle ash/dust drift, solemn moraleja callout card between anthology tales | Star-sector / campaign maps with faction territory overlays | Muted antique gold / crimson only on faction/verdict marks |
| **`tecnologia-sin-humo`** | Clean high-contrast technical blueprint / dark UI grid | Minimal screenshots/diagrams; zero decorative stock filler | Crisp slide/snap reveals, terminal typing (`typing` SFX), checkmarks (`click`/`chime`), shake on failure (`error` SFX), architecture flow arrows | **Primary visual:** persistent network/architecture canvas (`persistent-canvas`) with zoom/pan | High-contrast single signal accent per diagram |
| **`dato-a-dato`** | Editorial light/clean data studio | Framed evidence cards with source citations | Animated bars, counters, step-by-step comparison cards, source stamp bottom-left | Charts, timelines, geographic comparisons | One highlight color per key metric |
| **`en-contexto`** | Calm analytical press desk | Framed newsroom plates with publication date & outlet | Lower-third attribution strips, timeline progression, side-by-side claims cards | Geopolitical maps, supply-chain flows, regulatory timelines | Restrained slate/amber editorial palette |

## Enforcement Checklist (Before Final Render)

1. Confirm every episode uses **its channel's promoted template kit** (`channels/<id>/templates/` + `branding/`), never ad-hoc colors/fonts.
2. Confirm **act marquees** (`V3`) AND **location/source callouts** are present in the final rendered MP4 (verify with extracted QA frames, not just `project.json`).
3. Confirm **`pasado-oscuro`** episodes frame real/noir archival stills with **Polaroid / pinned-dossier print treatment** at key evidentiary beats (never 100% raw naked full-bleed slides).
4. Confirm **SFX** align only with emphatic animations (stamps, transitions, slams) — never spam gentle fades.

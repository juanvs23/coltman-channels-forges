# Short-Form "VE A YOUTUBE" Funnel Design Spec (All Active Channels)

Goal: make every 9:16 Short (`85–88 s`, `≤ 90 s`) **unmistakably point viewers to the full YouTube episode** — inside safe areas, matching each channel's `brand.yaml`, and obeying platform rules (TikTok/IG forbid clickable captions, so the visual + spoken CTA does the work).

## 1. Visual Architecture (Last `5.5 s` + Persistent Micro-Header)
- **Persistent safe header (`0.0 → end`, top-left, above `y=155 px`):** small branded pill (`<Canal>` + episode marker). Never sits in the top-right YouTube/TikTok icons zone.
- **Last `5.5 s` "VE A YOUTUBE" End-Card Band (bottom safe zone `y=1300–1500 px`, `left=56 px`, `right=170 px`):**
  1. High-contrast **YouTube red play glyph (`#FF0000`)** + channel emblem/avatar.
  2. Bold headline (**`3–4 words max`**, readable in `0.3 s` on a `390 px` phone):
     - **`VIDEO COMPLETO EN YOUTUBE`** (or **`MIRA EL CASO COMPLETO`**)
  3. Exact searchable channel name underneath (critical for TikTok & IG where links aren't clickable!):
     - **`Búscalo: <Nombre del Canal>`**
  4. **Synced audio:** subtle `whoosh-short` (`0.20`) on card entrance + existing spoken subscribe/related-video CTA in the last `5 s`.

## 2. Per-Channel Brand Styling

| Channel | Accent / Card Background | Font | Exact Last-5s Headline |
|---|---|---|---|
| **`desde-el-inmaterium`** | `#1E1B18` + left border `#D4AF37` + `#FF0000` play badge | `Cinzel` | `CRÓNICA COMPLETA EN YOUTUBE` |
| **`pasado-oscuro`** | Torn paper `#F0E6D2` + ink `#14110C` + `#7A332C` stamp | `Cormorant Garamond` + `Special Elite` | `EXPEDIENTE COMPLETO EN YOUTUBE` |
| **`el-umbral`** | `#121110` + amber glow `#FF9500` | `Georgia` / `Inter` | `HISTORIA COMPLETA EN YOUTUBE` |
| **`en-contexto`** | `#FFFFFF` + `#1E5B84` hard shadow + `#F2C94C` highlight | `Montserrat` | `ANÁLISIS COMPLETO EN YOUTUBE` |
| **`tecnologia-sin-humo`** | `#141A1F` + lime `#8BE02C` badge | `Inter` + `JetBrains Mono` | `PRUEBA COMPLETA EN YOUTUBE` |
| **`dato-a-dato`** | `#222326` + cyan `#03F7FD` vs orange `#FD8B03` split | `Outfit` + `IBM Plex Mono` | `DATO COMPLETO EN YOUTUBE` |

## 3. Platform Safe-Area Law (`1080×1920`)
- Keep **all** CTA text inside **`x: [56, 910]`**, **`y: [150, 1520]`** (clears right-hand like/comment/share rail `x > 910`, bottom title/audio bar `y > 1520`, and top chrome `y < 150`).
- **TikTok audit note:** never bake literal `https://...` URLs or competitor watermarks onto the video; use **clean channel name search** + native YouTube profile button.

"""Shared v3 'crónica de expediente' components for Pasado Oscuro.

Implements channels/pasado-oscuro/branding/brand.yaml v3:
- Surfaces: leyenda (paper + ember/ember_ink) | registro (paper_cool + slate)
- Blood (#7A332C) ONLY on verdict stamps
- Fonts: Cormorant Garamond + Special Elite (local woff2 in assets/fonts/)
- Paper grain (feTurbulence SVG @ multiply), torn edges, tape strips, woodcut emblems
- Real Natural Earth coastlines (assets-map-land.svg) with exact linear lon/lat projection
- Zero HUD, zero gold borders, zero network fetches
"""

from __future__ import annotations

import html
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAND_SVG_PATH = HERE / "assets-map-land.svg"

# Brand v3 palette (source: channels/pasado-oscuro/branding/brand.yaml)
PALETTE = {
    "paper": "#F0E6D2",
    "paper_shade": "#DED0B3",
    "paper_cool": "#E2E5DF",
    "paper_cool_shade": "#CAD2CF",
    "ink": "#14110C",
    "ink_soft": "#4A3D2F",
    "ember": "#B87843",
    "ember_ink": "#8E5226",
    "amber": "#E8CB88",
    "slate": "#45646D",
    "night": "#142F41",
    "blood": "#7A332C",
    "tape": "#D9C69A",
    "void": "#0B0A09",
    "caption": "#F6EDDA",
}

EMBLEMS = {
    "default": "assets/logos/emblema-luz-papel-v1.jpg",
    "leyenda": "assets/logos/emblema-leyenda-papel-v1.jpg",
    "archivo": "assets/logos/emblema-archivo-papel-v1.jpg",
    "crimen": "assets/logos/emblema-crimen-papel-v1.jpg",
    "guerra": "assets/logos/emblema-guerra-papel-v1.jpg",
}


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def lonlat_to_xy(lon: float, lat: float) -> tuple[float, float]:
    """Verified linear projection matching assets-map-land.svg (error <= 0.5 px)."""
    x = (lon - 12.0) * (1000.0 / 30.0)
    y = (48.0 - lat) * (360.0 / 10.3)
    return round(x, 1), round(y, 1)


def load_land_polygons() -> str:
    if LAND_SVG_PATH.exists():
        return LAND_SVG_PATH.read_text(encoding="utf-8")
    return ""


def base_css(width: int = 1280, height: int = 720) -> str:
    return f"""
@font-face {{ font-family: 'Cormorant Garamond'; src: url('assets/fonts/cormorantgaramond-normal-latin.woff2') format('woff2'); font-weight: 400 700; font-style: normal; font-display: block; }}
@font-face {{ font-family: 'Cormorant Garamond'; src: url('assets/fonts/cormorantgaramond-normal-latin-ext.woff2') format('woff2'); font-weight: 400 700; font-style: normal; font-display: block; unicode-range: U+0100-02AF, U+1E00-1EFF; }}
@font-face {{ font-family: 'Cormorant Garamond'; src: url('assets/fonts/cormorantgaramond-italic-latin.woff2') format('woff2'); font-weight: 400 700; font-style: italic; font-display: block; }}
@font-face {{ font-family: 'Cormorant Garamond'; src: url('assets/fonts/cormorantgaramond-italic-latin-ext.woff2') format('woff2'); font-weight: 400 700; font-style: italic; font-display: block; unicode-range: U+0100-02AF, U+1E00-1EFF; }}
@font-face {{ font-family: 'Special Elite'; src: url('assets/fonts/specialelite-400-normal-latin.woff2') format('woff2'); font-weight: 400; font-style: normal; font-display: block; }}
@font-face {{ font-family: 'Special Elite'; src: url('assets/fonts/specialelite-400-normal-latin-ext.woff2') format('woff2'); font-weight: 400; font-style: normal; font-display: block; unicode-range: U+0100-02AF, U+1E00-1EFF; }}

:root {{
  --paper: {PALETTE["paper"]};
  --paper-shade: {PALETTE["paper_shade"]};
  --paper-cool: {PALETTE["paper_cool"]};
  --paper-cool-shade: {PALETTE["paper_cool_shade"]};
  --ink: {PALETTE["ink"]};
  --ink-soft: {PALETTE["ink_soft"]};
  --ember: {PALETTE["ember"]};
  --ember-ink: {PALETTE["ember_ink"]};
  --amber: {PALETTE["amber"]};
  --slate: {PALETTE["slate"]};
  --night: {PALETTE["night"]};
  --blood: {PALETTE["blood"]};
  --tape: {PALETTE["tape"]};
  --void: {PALETTE["void"]};
  --caption: {PALETTE["caption"]};
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: var(--void); }}
#root {{ position: relative; width: {width}px; height: {height}px; overflow: hidden; background: var(--void); }}
.clip {{ position: absolute; inset: 0; pointer-events: none; }}
.scene-clip {{ z-index: 1; overflow: hidden; }}
.scene-img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transform-origin: center center; }}
.scrim-vignette {{ position: absolute; inset: 0; background: radial-gradient(ellipse at center, rgba(11,10,9,0) 48%, rgba(11,10,9,0.48) 100%); pointer-events: none; z-index: 4; }}
.scrim-bottom {{ position: absolute; top: auto; left: 0; right: 0; bottom: 0; height: 24%; background: linear-gradient(to top, rgba(11,10,9,0.72) 0%, rgba(11,10,9,0.22) 55%, rgba(11,10,9,0) 100%); pointer-events: none; z-index: 5; }}

/* Paper physics */
.grain {{ position: relative; }}
.grain::before {{
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  opacity: 0.16;
  mix-blend-mode: multiply;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23n)' opacity='0.65'/%3E%3C/svg%3E");
  z-index: 1;
}}
.torn-sheet {{
  clip-path: polygon(0.3% 0.6%, 14% 0.2%, 34% 0.7%, 58% 0.1%, 82% 0.6%, 99.6% 0.3%, 99.8% 28%, 99.3% 56%, 99.9% 83%, 99.5% 99.4%, 76% 99.8%, 52% 99.2%, 28% 99.7%, 0.4% 99.3%, 0.1% 72%, 0.6% 42%, 0.2% 16%);
}}
.torn-strip {{
  clip-path: polygon(0.4% 3%, 18% 0.5%, 44% 2.5%, 72% 0%, 99.5% 2%, 99.8% 36%, 99.1% 74%, 99.6% 97%, 78% 99.2%, 51% 96.8%, 24% 99.5%, 0.5% 97%, 0.2% 62%, 0.7% 28%);
}}
.tape {{
  position: absolute;
  width: 66px;
  height: 18px;
  background: rgba(217, 198, 154, 0.78);
  border: 1px solid rgba(20, 17, 12, 0.14);
  mix-blend-mode: multiply;
  box-shadow: 0 1px 0 rgba(20, 17, 12, 0.1);
  z-index: 8;
}}
.tape-tl {{ top: -9px; left: 26px; transform: rotate(-4deg); }}
.tape-tr {{ top: -8px; right: 26px; transform: rotate(5deg); }}

/* Stamps */
.ink-stamp {{
  display: inline-block;
  font-family: 'Special Elite', monospace;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  padding: 6px 12px;
  border: 2px solid currentColor;
  outline: 1px solid currentColor;
  outline-offset: -5px;
  mix-blend-mode: multiply;
  opacity: 0.92;
}}
.stamp-leyenda {{ color: var(--ember-ink); }}
.stamp-registro {{ color: var(--slate); }}
.stamp-verdict {{ color: var(--blood); }}
.postmark {{
  position: absolute;
  right: 14px;
  bottom: 10px;
  width: 64px;
  height: 44px;
  border-radius: 50%;
  border: 1.5px solid currentColor;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-family: 'Special Elite', monospace;
  font-size: 11px;
  letter-spacing: 0.08em;
  transform: rotate(-7deg);
  mix-blend-mode: multiply;
  opacity: 0.85;
}}
.postmark::before {{
  content: "";
  position: absolute;
  inset: 3px;
  border-radius: 50%;
  border: 1px solid currentColor;
}}

/* Full-page plates (portadilla / map / timeline / parchment) */
.plate-clip {{ z-index: 20; display: flex; align-items: center; justify-content: center; }}
.plate-backdrop {{ position: absolute; inset: 0; background: rgba(11, 10, 9, 0.72); opacity: 0; }}
.plate-sheet {{
  position: relative;
  width: 1100px;
  height: 552px;
  margin-bottom: 58px; /* keeps bottom 15% free for captions */
  padding: 26px 40px 22px;
  color: var(--ink);
  border: 1.5px solid rgba(20, 17, 12, 0.35);
  box-shadow: 0 3px 0 rgba(20, 17, 12, 0.14), 12px 16px 0 rgba(10, 8, 6, 0.36);
  overflow: hidden;
  z-index: 2;
}}
.stock-leyenda {{ background: var(--paper); }}
.stock-registro {{ background: var(--paper-cool); }}
.stock-leyenda .accent-text {{ color: var(--ember-ink); }}
.stock-registro .accent-text {{ color: var(--slate); }}
.stock-leyenda .accent-bg {{ background: var(--ember); }}
.stock-registro .accent-bg {{ background: var(--slate); }}

/* Portadilla */
.portadilla-sheet {{
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  transform: rotate(-0.7deg);
}}
.running-header {{
  position: absolute;
  top: 20px;
  left: 42px;
  right: 42px;
  display: flex;
  justify-content: space-between;
  font-family: 'Special Elite', monospace;
  font-size: 11px;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--ink-soft);
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(20, 17, 12, 0.26);
  z-index: 3;
}}
.roman-watermark {{
  position: absolute;
  right: 60px;
  bottom: 16px;
  font-family: 'Cormorant Garamond', serif;
  font-weight: 700;
  font-size: 260px;
  line-height: 0.8;
  color: var(--ink);
  opacity: 0.075;
  pointer-events: none;
  z-index: 1;
}}
.port-stamp {{ position: absolute; top: 56px; right: 44px; font-size: 12px; transform: rotate(4deg); z-index: 4; }}
.port-eyebrow {{ font-family: 'Special Elite', monospace; font-size: 14px; letter-spacing: 0.24em; text-transform: uppercase; margin-bottom: 14px; z-index: 3; }}
.port-title {{ font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 64px; line-height: 0.96; letter-spacing: 0.035em; text-transform: uppercase; max-width: 880px; color: var(--ink); z-index: 3; }}
.ornament {{ display: flex; align-items: center; gap: 12px; margin: 20px 0 18px; width: 320px; z-index: 3; }}
.orn-ink {{ flex: 1; height: 1px; background: var(--ink); opacity: 0.55; }}
.orn-diamond {{ width: 9px; height: 9px; transform: rotate(45deg); }}
.orn-acc {{ flex: 1; height: 1.5px; opacity: 0.85; }}
.port-epigraph {{ font-family: 'Cormorant Garamond', serif; font-style: italic; font-weight: 500; font-size: 24px; color: var(--ink-soft); max-width: 720px; line-height: 1.3; z-index: 3; }}
.port-folio {{ position: absolute; bottom: 18px; left: 0; right: 0; text-align: center; font-family: 'Special Elite', monospace; font-size: 12px; letter-spacing: 0.22em; color: var(--ink-soft); z-index: 3; }}

/* Lower third — recorte pegado */
.lt-clip {{ z-index: 14; }}
.lt-wrap {{
  position: absolute;
  left: 64px;
  bottom: 108px;
  max-width: 680px;
  min-width: 420px;
  padding: 14px 98px 14px 82px;
  color: var(--ink);
  border: 1.5px solid rgba(20, 17, 12, 0.34);
  box-shadow: 0 2px 0 rgba(20, 17, 12, 0.12), 8px 10px 0 rgba(10, 8, 6, 0.32);
  transform: rotate(-1.2deg);
}}
.lt-emblem-frame {{
  position: absolute;
  left: -24px;
  top: 50%;
  width: 82px;
  height: 82px;
  margin-top: -41px;
  background: var(--paper);
  padding: 5px;
  border: 1.5px solid rgba(20, 17, 12, 0.55);
  box-shadow: 4px 5px 0 rgba(10, 8, 6, 0.28);
  transform: rotate(3.6deg);
  z-index: 6;
}}
.lt-emblem-frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.lt-label {{ font-family: 'Special Elite', monospace; font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; margin-bottom: 4px; position: relative; z-index: 3; }}
.lt-title {{ font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 30px; line-height: 1.04; color: var(--ink); position: relative; z-index: 3; }}
.lt-sub {{ font-family: 'Cormorant Garamond', serif; font-style: italic; font-weight: 500; font-size: 17px; line-height: 1.2; color: var(--ink-soft); margin-top: 3px; position: relative; z-index: 3; }}

/* Data card — ficha de evidencia rayada */
.dc-clip {{ z-index: 15; }}
.dc-wrap {{
  position: absolute;
  right: 78px;
  top: 116px;
  width: 408px;
  padding: 24px 26px 48px 36px;
  color: var(--ink);
  border: 1.5px solid rgba(20, 17, 12, 0.36);
  box-shadow: 0 3px 0 rgba(20, 17, 12, 0.14), 10px 12px 0 rgba(10, 8, 6, 0.34);
  transform: rotate(1.4deg);
  background-image:
    linear-gradient(to right, transparent 22px, rgba(122, 51, 44, 0.42) 22px, rgba(122, 51, 44, 0.42) 23.5px, transparent 23.5px),
    repeating-linear-gradient(to bottom, transparent 0px, transparent 23px, rgba(20, 17, 12, 0.14) 23px, rgba(20, 17, 12, 0.14) 24px);
}}
.paperclip {{
  position: absolute;
  top: -14px;
  left: 34px;
  width: 18px;
  height: 36px;
  border: 2.5px solid #59554E;
  border-radius: 10px;
  box-shadow: 1px 2px 0 rgba(10, 8, 6, 0.2);
  z-index: 9;
}}
.dc-label {{ font-family: 'Special Elite', monospace; font-size: 11px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--ink-soft); margin-bottom: 8px; position: relative; z-index: 3; }}
.dc-value {{ font-family: 'Cormorant Garamond', serif; font-weight: 700; font-size: 56px; line-height: 0.95; color: var(--ink); position: relative; z-index: 3; }}
.dc-note {{ font-family: 'Cormorant Garamond', serif; font-style: italic; font-weight: 500; font-size: 19px; line-height: 1.25; color: var(--ink-soft); margin-top: 8px; position: relative; z-index: 3; }}
.dc-verdict {{ position: absolute; right: 16px; bottom: 14px; font-size: 10px; transform: rotate(-3.5deg); padding: 4px 8px; z-index: 4; }}

/* Integrated route strip (hybrid Plan B element) */
.rs-clip {{ z-index: 15; }}
.rs-wrap {{
  position: absolute;
  left: 64px;
  bottom: 112px;
  width: 680px;
  height: 244px;
  padding: 14px 18px 12px;
  border: 1.5px solid rgba(20, 17, 12, 0.34);
  box-shadow: 0 2px 0 rgba(20, 17, 12, 0.14), 10px 12px 0 rgba(10, 8, 6, 0.34);
  transform: rotate(-0.8deg);
}}
.rs-eyebrow {{ font-family: 'Special Elite', monospace; font-size: 10px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--slate); position: relative; z-index: 3; }}
.rs-title {{ font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 26px; line-height: 1.05; color: var(--ink); margin: 2px 0 6px; position: relative; z-index: 3; }}

/* Map & timeline inner layout */
.sheet-eyebrow {{ font-family: 'Special Elite', monospace; font-size: 11px; letter-spacing: 0.2em; text-transform: uppercase; color: var(--ink-soft); position: relative; z-index: 3; }}
.sheet-title {{ font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 46px; line-height: 0.96; color: var(--ink); margin-top: 6px; position: relative; z-index: 3; }}
.sheet-sub {{ font-family: 'Cormorant Garamond', serif; font-style: italic; font-size: 20px; color: var(--ink-soft); margin-top: 4px; position: relative; z-index: 3; }}
.sheet-rule {{ height: 1px; background: rgba(20, 17, 12, 0.24); margin: 10px 0 12px; position: relative; z-index: 3; }}
.sheet-stamp {{ position: absolute; right: 40px; top: 24px; font-size: 11px; transform: rotate(3.5deg); z-index: 4; }}
.sheet-folio {{ position: absolute; left: 40px; bottom: 12px; font-family: 'Special Elite', monospace; font-size: 10px; letter-spacing: 0.18em; text-transform: uppercase; color: var(--ink-soft); z-index: 3; }}
.map-frame {{ position: relative; width: 100%; height: 374px; border: 1px solid rgba(20, 17, 12, 0.28); overflow: hidden; background: var(--paper-cool-shade); z-index: 3; }}
.map-legend {{
  position: absolute;
  left: 14px;
  top: 14px;
  width: 244px;
  background: rgba(226, 229, 223, 0.94);
  border: 1px solid rgba(20, 17, 12, 0.28);
  padding: 10px 12px;
  font-family: 'Special Elite', monospace;
  font-size: 10.5px;
  line-height: 1.55;
  color: var(--ink);
  z-index: 5;
}}
.map-legend-title {{ color: var(--slate); letter-spacing: 0.16em; text-transform: uppercase; border-bottom: 1px solid rgba(20, 17, 12, 0.2); padding-bottom: 4px; margin-bottom: 6px; }}

/* Parchment facsimile */
.fac-sheet {{
  background-image:
    linear-gradient(to right, transparent 58px, rgba(122, 51, 44, 0.36) 58px, rgba(122, 51, 44, 0.36) 60px, transparent 60px),
    repeating-linear-gradient(to bottom, transparent 0px, transparent 35px, rgba(20, 17, 12, 0.12) 35px, rgba(20, 17, 12, 0.12) 36px);
  padding-left: 84px;
  padding-right: 60px;
}}
.map-legend-right {{ left: auto; right: 14px; top: 14px; }}
.map-legend-bl {{ left: 14px; top: auto; bottom: 14px; }}
.map-legend-br {{ left: auto; right: 14px; top: auto; bottom: 14px; }}
.fac-body {{ font-family: 'Cormorant Garamond', serif; font-style: italic; font-weight: 500; font-size: 38px; line-height: 1.38; color: var(--ink); position: relative; z-index: 3; margin-top: 38px; max-width: 820px; }}
.fac-entry {{ font-family: 'Special Elite', monospace; font-size: 16px; line-height: 2.25; color: var(--ink); position: relative; z-index: 3; display: flex; justify-content: space-between; border-bottom: 1px dashed rgba(20, 17, 12, 0.18); }}
.fac-strike {{ position: relative; display: inline-block; }}
.fac-strike-bar {{ position: absolute; left: -4px; right: -4px; top: 52%; height: 2.5px; background: var(--ink); transform-origin: left center; opacity: 0.85; }}

/* CTA marcapáginas */
.cta-clip {{ z-index: 16; }}
.cta-wrap {{
  position: absolute;
  right: 68px;
  bottom: 112px;
  width: 420px;
  padding: 16px 26px 16px 86px;
  border: 1.5px solid rgba(20, 17, 12, 0.34);
  box-shadow: 0 2px 0 rgba(20, 17, 12, 0.12), 8px 10px 0 rgba(10, 8, 6, 0.34);
  transform: rotate(0.9deg);
}}
.cta-ribbon {{
  position: absolute;
  right: 26px;
  top: -12px;
  width: 18px;
  height: 44px;
  clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 78%, 0 100%);
  z-index: 7;
}}
.cta-emblem {{
  position: absolute;
  left: -18px;
  top: 50%;
  width: 72px;
  height: 72px;
  margin-top: -36px;
  background: var(--paper);
  padding: 4px;
  border: 1.5px solid rgba(20, 17, 12, 0.55);
  box-shadow: 3px 4px 0 rgba(10, 8, 6, 0.25);
  transform: rotate(-3.2deg);
  z-index: 6;
}}
.cta-emblem img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.cta-label {{ font-family: 'Special Elite', monospace; font-size: 10.5px; letter-spacing: 0.18em; text-transform: uppercase; margin-bottom: 4px; position: relative; z-index: 3; }}
.cta-line {{ font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 26px; line-height: 1.08; color: var(--ink); position: relative; z-index: 3; }}
.cta-sub {{ font-family: 'Special Elite', monospace; font-size: 11px; color: var(--ink-soft); margin-top: 5px; position: relative; z-index: 3; }}

/* Captions — separate bottom system */
.caption-clip {{ z-index: 30; }}
.caption-box {{
  position: absolute;
  left: 10%;
  right: 10%;
  bottom: 4.5%;
  text-align: center;
  font-family: 'Cormorant Garamond', serif;
  font-weight: 600;
  font-size: 25px;
  line-height: 1.22;
  color: var(--caption);
  text-shadow: 0 2px 3px rgba(0, 0, 0, 0.96), 0 0 14px rgba(0, 0, 0, 0.85);
}}
"""


def build_portadilla_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    light: str,
    eyebrow: str,
    title: str,
    epigraph: str,
    roman: str,
    stamp_text: str,
    folio: str,
) -> tuple[str, list[str]]:
    stock = f"stock-{light}"
    stamp_cls = f"stamp-{light}"
    inner_id = f"{clip_id}-sheet"
    markup = f"""
  <div id="{clip_id}" class="clip plate-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="plate-backdrop" id="{clip_id}-bg"></div>
    <div class="plate-sheet portadilla-sheet grain torn-sheet {stock}" id="{inner_id}">
      <div class="running-header"><span>PASADO OSCURO · CRÓNICA DE EXPEDIENTE</span><span>{esc(eyebrow)}</span></div>
      <div class="ink-stamp {stamp_cls} port-stamp" id="{clip_id}-stamp">{esc(stamp_text)}</div>
      <div class="roman-watermark">{esc(roman)}</div>
      <div class="port-eyebrow accent-text">{esc(eyebrow)}</div>
      <div class="port-title">{esc(title)}</div>
      <div class="ornament"><span class="orn-ink"></span><span class="orn-diamond accent-bg"></span><span class="orn-acc accent-bg"></span></div>
      <div class="port-epigraph">{esc(epigraph)}</div>
      <div class="port-folio">— {esc(folio)} —</div>
    </div>
  </div>"""
    s0 = start
    s_out = start + dur - 0.28
    js = [
        f"tl.fromTo('#{clip_id}-bg', {{opacity:0}}, {{opacity:1, duration:0.24, ease:'power2.out'}}, {s0:.3f});",
        f"tl.fromTo('#{inner_id}', {{y:22, rotation:-2.2, opacity:0}}, {{y:0, rotation:-0.7, opacity:1, duration:0.30, ease:'power2.out'}}, {s0:.3f});",
        f"tl.fromTo('#{clip_id}-stamp', {{scale:1.18, opacity:0}}, {{scale:1, opacity:0.92, duration:0.12, ease:'power2.in'}}, {s0 + 0.34:.3f});",
        f"tl.to('#{inner_id}', {{y:-16, opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});",
        f"tl.to('#{clip_id}-bg', {{opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});",
    ]
    return markup, js


def build_lower_third_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    light: str,
    label: str,
    title: str,
    subtitle: str,
    year: str,
    emblem_key: str = "default",
) -> tuple[str, list[str]]:
    stock = f"stock-{light}"
    stamp_cls = f"stamp-{light}"
    emblem_src = EMBLEMS.get(emblem_key, EMBLEMS["default"])
    inner_id = f"{clip_id}-card"
    sub_html = f'<div class="lt-sub">{esc(subtitle)}</div>' if subtitle else ""
    pm_html = f'<div class="postmark {stamp_cls}" id="{clip_id}-pm"><span>{esc(year)}</span></div>' if year else ""
    markup = f"""
  <div id="{clip_id}" class="clip lt-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="lt-wrap grain torn-strip {stock}" id="{inner_id}">
      <div class="tape tape-tl"></div>
      <div class="tape tape-tr"></div>
      <div class="lt-emblem-frame"><img src="{esc(emblem_src)}" alt="" /></div>
      <div class="lt-label accent-text">{esc(label)}</div>
      <div class="lt-title">{esc(title)}</div>
      {sub_html}
      {pm_html}
    </div>
  </div>"""
    s_out = start + dur - 0.28
    js = [
        f"tl.fromTo('#{inner_id}', {{x:-22, rotation:-2.8, opacity:0}}, {{x:0, rotation:-1.2, opacity:1, duration:0.26, ease:'power2.out'}}, {start:.3f});",
    ]
    if year:
        js.append(
            f"tl.fromTo('#{clip_id}-pm', {{scale:1.2, opacity:0}}, {{scale:1, opacity:0.86, duration:0.12, ease:'power2.in'}}, {start + 0.30:.3f});"
        )
    js.append(f"tl.to('#{inner_id}', {{x:-18, opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    return markup, js


def build_data_card_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    light: str,
    label: str,
    value: str,
    note: str,
    verdict: str = "",
) -> tuple[str, list[str]]:
    stock = f"stock-{light}"
    inner_id = f"{clip_id}-card"
    verdict_html = f'<div class="ink-stamp stamp-verdict dc-verdict" id="{clip_id}-v">{esc(verdict)}</div>' if verdict else ""
    markup = f"""
  <div id="{clip_id}" class="clip dc-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="dc-wrap grain {stock}" id="{inner_id}">
      <div class="paperclip"></div>
      <div class="dc-label">{esc(label)}</div>
      <div class="dc-value">{esc(value)}</div>
      <div class="dc-note">{esc(note)}</div>
      {verdict_html}
    </div>
  </div>"""
    s_out = start + dur - 0.26
    js = [
        f"tl.fromTo('#{inner_id}', {{y:-18, rotation:3.0, opacity:0}}, {{y:0, rotation:1.4, opacity:1, duration:0.26, ease:'power2.out'}}, {start:.3f});",
    ]
    if verdict:
        js.append(
            f"tl.fromTo('#{clip_id}-v', {{scale:1.22, opacity:0}}, {{scale:1, opacity:0.94, duration:0.12, ease:'power2.in'}}, {start + 0.42:.3f});"
        )
    js.append(f"tl.to('#{inner_id}', {{y:-14, opacity:0, duration:0.22, ease:'power2.in'}}, {s_out:.3f});")
    return markup, js


def build_cta_bookmark_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    light: str,
    label: str,
    line: str,
    sub: str,
    emblem_key: str = "archivo",
) -> tuple[str, list[str]]:
    stock = f"stock-{light}"
    emblem_src = EMBLEMS.get(emblem_key, EMBLEMS["archivo"])
    inner_id = f"{clip_id}-bm"
    markup = f"""
  <div id="{clip_id}" class="clip cta-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="cta-wrap grain torn-strip {stock}" id="{inner_id}">
      <div class="cta-ribbon accent-bg"></div>
      <div class="tape tape-tl"></div>
      <div class="cta-emblem"><img src="{esc(emblem_src)}" alt="" /></div>
      <div class="cta-label accent-text">{esc(label)}</div>
      <div class="cta-line">{esc(line)}</div>
      <div class="cta-sub">{esc(sub)}</div>
    </div>
  </div>"""
    s_out = start + dur - 0.28
    js = [
        f"tl.fromTo('#{inner_id}', {{x:24, rotation:2.5, opacity:0}}, {{x:0, rotation:0.9, opacity:1, duration:0.28, ease:'power2.out'}}, {start:.3f});",
        f"tl.to('#{inner_id}', {{x:18, opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});",
    ]
    return markup, js


def _svg_route_d(lonlats: list[tuple[float, float]]) -> tuple[str, float]:
    pts = [lonlat_to_xy(lo, la) for lo, la in lonlats]
    d = f"M{pts[0][0]},{pts[0][1]}" + "".join(f" L{x},{y}" for x, y in pts[1:])
    length = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
    return d, round(length + 40.0, 1)


def build_map_plate_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    eyebrow: str,
    title: str,
    subtitle: str,
    folio: str,
    viewbox: tuple[float, float, float, float],
    routes: list[dict],
    ports: list[dict],
    legend_rows: list[str],
    land_svg: str,
    legend_pos: str = "tl",
) -> tuple[str, list[str]]:
    """Full-page nautical map plate using real Natural Earth coastlines."""
    vx, vy, vw, vh = viewbox
    scale_factor = max(vw / 1000.0, vh / 374.0)
    stroke_w = round(3.0 * scale_factor, 2)
    r_dot = round(5.5 * scale_factor, 2)
    r_ring = round(9.5 * scale_factor, 2)
    lbl_size = round(15.0 * scale_factor, 1)
    sub_size = round(11.5 * scale_factor, 1)
    lbl_off = round(11.0 * scale_factor, 1)

    route_svg = []
    js = []
    s0 = start
    s_out = start + dur - 0.28
    js.append(f"tl.fromTo('#{clip_id}-bg', {{opacity:0}}, {{opacity:1, duration:0.24, ease:'power2.out'}}, {s0:.3f});")
    js.append(f"tl.fromTo('#{clip_id}-sheet', {{y:20, opacity:0}}, {{y:0, opacity:1, duration:0.30, ease:'power2.out'}}, {s0:.3f});")

    for r_i, rt in enumerate(routes):
        d, total_len = _svg_route_d(rt["points"])
        dash = f'stroke-dasharray="{round(8*scale_factor,1)} {round(6*scale_factor,1)}"' if rt.get("dashed") else f'stroke-dasharray="{total_len}" stroke-dashoffset="{total_len}"'
        color = rt.get("color", PALETTE["slate"])
        rid = f"{clip_id}-rt-{r_i}"
        route_svg.append(
            f'<path id="{rid}" d="{d}" fill="none" stroke="{color}" stroke-width="{stroke_w}" '
            f'stroke-linecap="round" stroke-linejoin="round" {dash} {"opacity=\"0\"" if rt.get("dashed") else ""} />'
        )
        t_draw = s0 + 0.45 + r_i * 0.75
        if rt.get("dashed"):
            js.append(f"tl.to('#{rid}', {{opacity:0.88, duration:0.45, ease:'power1.out'}}, {t_draw:.3f});")
        else:
            draw_dur = min(2.4, max(1.1, dur * 0.34))
            js.append(f"tl.to('#{rid}', {{strokeDashoffset:0, duration:{draw_dur:.2f}, ease:'power1.inOut'}}, {t_draw:.3f});")

    port_svg = []
    step = min(0.68, max(0.35, (dur - 2.2) / max(1, len(ports))))
    for p_i, pt in enumerate(ports):
        px, py = lonlat_to_xy(pt["lon"], pt["lat"])
        anchor = pt.get("anchor", "start")
        dx = lbl_off if anchor == "start" else -lbl_off
        dy = pt.get("dy", -lbl_off * 0.6)
        pid = f"{clip_id}-pt-{p_i}"
        lid = f"{clip_id}-lb-{p_i}"
        port_svg.append(
            f'<g id="{pid}" opacity="0">'
            f'<circle cx="{px}" cy="{py}" r="{r_dot}" fill="{PALETTE["ink"]}"/>'
            f'<circle cx="{px}" cy="{py}" r="{r_ring}" fill="none" stroke="{PALETTE["slate"]}" stroke-width="{round(1.5*scale_factor,2)}"/>'
            f'</g>'
        )
        sub_txt = f'<tspan x="{px+dx}" dy="{round(lbl_size*1.12,1)}" font-size="{sub_size}" fill="{PALETTE["slate"]}">{esc(pt["date"])}</tspan>' if pt.get("date") else ""
        port_svg.append(
            f'<text id="{lid}" x="{px+dx}" y="{py+dy}" text-anchor="{anchor}" '
            f'font-family="\'Special Elite\', monospace" font-size="{lbl_size}" fill="{PALETTE["ink"]}" opacity="0">'
            f'{esc(pt["name"])}{sub_txt}</text>'
        )
        tp = s0 + 0.55 + p_i * step
        js.append(f"tl.to('#{pid}', {{opacity:1, duration:0.12, ease:'none'}}, {tp:.3f});")
        js.append(f"tl.fromTo('#{pid}', {{scale:1.25, transformOrigin:'{px}px {py}px'}}, {{scale:1, duration:0.18, ease:'power2.out'}}, {tp:.3f});")
        js.append(f"tl.to('#{lid}', {{opacity:1, duration:0.18, ease:'none'}}, {tp + 0.08:.3f});")

    legend_html = ""
    if legend_rows:
        rows = "".join(f"<div>{esc(r)}</div>" for r in legend_rows)
        pos_cls = {"right": " map-legend-right", "bl": " map-legend-bl", "br": " map-legend-br"}.get(legend_pos, "")
        legend_html = f'<div class="map-legend{pos_cls}"><div class="map-legend-title">Itinerario</div>{rows}</div>'

    markup = f"""
  <div id="{clip_id}" class="clip plate-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="plate-backdrop" id="{clip_id}-bg"></div>
    <div class="plate-sheet grain torn-sheet stock-registro" id="{clip_id}-sheet">
      <div class="ink-stamp stamp-registro sheet-stamp">REGISTRO</div>
      <div class="sheet-eyebrow">{esc(eyebrow)}</div>
      <div class="sheet-title">{esc(title)}</div>
      <div class="sheet-sub">{esc(subtitle)}</div>
      <div class="sheet-rule"></div>
      <div class="map-frame">
        {legend_html}
        <svg viewBox="{vx} {vy} {vw} {vh}" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" style="display:block;">
          <rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{PALETTE['paper_cool_shade']}"/>
          {land_svg}
          {''.join(route_svg)}
          {''.join(port_svg)}
        </svg>
      </div>
      <div class="sheet-folio">{esc(folio)} · Natural Earth 1:110m (dominio público)</div>
    </div>
  </div>"""
    js.append(f"tl.to('#{clip_id}-sheet', {{y:-14, opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    js.append(f"tl.to('#{clip_id}-bg', {{opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    return markup, js


def build_route_strip_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    eyebrow: str,
    title: str,
    viewbox: tuple[float, float, float, float],
    routes: list[dict],
    ports: list[dict],
    land_svg: str,
) -> tuple[str, list[str]]:
    """Integrated torn-paper route clipping pasted over the live scene (hybrid mode)."""
    vx, vy, vw, vh = viewbox
    scale_factor = max(vw / 640.0, vh / 172.0)
    stroke_w = round(3.4 * scale_factor, 2)
    r_dot = round(5.5 * scale_factor, 2)
    lbl_size = round(14.5 * scale_factor, 1)
    lbl_off = round(10.0 * scale_factor, 1)

    route_svg = []
    js = [
        f"tl.fromTo('#{clip_id}-strip', {{y:22, rotation:-2.0, opacity:0}}, {{y:0, rotation:-0.8, opacity:1, duration:0.28, ease:'power2.out'}}, {start:.3f});"
    ]
    for r_i, rt in enumerate(routes):
        d, total_len = _svg_route_d(rt["points"])
        dash = f'stroke-dasharray="{round(8*scale_factor,1)} {round(6*scale_factor,1)}"' if rt.get("dashed") else f'stroke-dasharray="{total_len}" stroke-dashoffset="{total_len}"'
        rid = f"{clip_id}-rt-{r_i}"
        route_svg.append(
            f'<path id="{rid}" d="{d}" fill="none" stroke="{PALETTE["slate"]}" stroke-width="{stroke_w}" '
            f'stroke-linecap="round" stroke-linejoin="round" {dash} {"opacity=\"0\"" if rt.get("dashed") else ""} />'
        )
        if rt.get("dashed"):
            js.append(f"tl.to('#{rid}', {{opacity:0.9, duration:0.45, ease:'power1.out'}}, {start + 0.6 + r_i*0.5:.3f});")
        else:
            js.append(f"tl.to('#{rid}', {{strokeDashoffset:0, duration:1.8, ease:'power1.inOut'}}, {start + 0.4 + r_i*0.5:.3f});")

    port_svg = []
    for p_i, pt in enumerate(ports):
        px, py = lonlat_to_xy(pt["lon"], pt["lat"])
        anchor = pt.get("anchor", "start")
        dx = lbl_off if anchor == "start" else -lbl_off
        pid = f"{clip_id}-pt-{p_i}"
        dy = pt.get("dy", -lbl_off * 0.5)
        port_svg.append(
            f'<g id="{pid}" opacity="0">'
            f'<circle cx="{px}" cy="{py}" r="{r_dot}" fill="{PALETTE["ink"]}"/>'
            f'<text x="{px+dx}" y="{py+dy}" text-anchor="{anchor}" font-family="\'Special Elite\', monospace" font-size="{lbl_size}" fill="{PALETTE["ink"]}">{esc(pt["name"])}</text>'
            f'</g>'
        )
        js.append(f"tl.to('#{pid}', {{opacity:1, duration:0.16, ease:'none'}}, {start + 0.55 + p_i*0.55:.3f});")

    s_out = start + dur - 0.28
    markup = f"""
  <div id="{clip_id}" class="clip rs-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="rs-wrap grain torn-strip stock-registro" id="{clip_id}-strip">
      <div class="tape tape-tl"></div>
      <div class="tape tape-tr"></div>
      <div class="rs-eyebrow">{esc(eyebrow)}</div>
      <div class="rs-title">{esc(title)}</div>
      <div style="position:relative;width:100%;height:172px;border:1px solid rgba(20,17,12,0.26);overflow:hidden;background:{PALETTE['paper_cool_shade']};z-index:3;">
        <svg viewBox="{vx} {vy} {vw} {vh}" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" style="display:block;">
          <rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{PALETTE['paper_cool_shade']}"/>
          {land_svg}
          {''.join(route_svg)}
          {''.join(port_svg)}
        </svg>
      </div>
    </div>
  </div>"""
    js.append(f"tl.to('#{clip_id}-strip', {{y:16, opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    return markup, js


def build_timeline_plate_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    eyebrow: str,
    title: str,
    subtitle: str,
    folio: str,
    milestones: list[tuple[str, str, bool]],
    bracket_label: str = "",
) -> tuple[str, list[str]]:
    """Full-page horizontal ledger timeline plate (paper_cool + slate)."""
    n = len(milestones)
    x0, x1 = 76, 944
    y_axis = 192
    step_x = (x1 - x0) / max(1, n - 1)
    dots_svg = []
    js = [
        f"tl.fromTo('#{clip_id}-bg', {{opacity:0}}, {{opacity:1, duration:0.24, ease:'power2.out'}}, {start:.3f});",
        f"tl.fromTo('#{clip_id}-sheet', {{y:20, opacity:0}}, {{y:0, opacity:1, duration:0.30, ease:'power2.out'}}, {start:.3f});",
        f"tl.to('#{clip_id}-axis', {{strokeDashoffset:0, duration:1.6, ease:'power1.inOut'}}, {start + 0.35:.3f});",
    ]
    t_step = min(0.65, max(0.28, (dur - 2.6) / max(1, n)))
    for i, (year, label, above) in enumerate(milestones):
        cx = round(x0 + i * step_x, 1)
        y_stem = y_axis - 56 if above else y_axis + 56
        y_yr = y_axis - 82 if above else y_axis + 88
        y_lbl = y_axis - 64 if above else y_axis + 108
        mid = f"{clip_id}-m-{i}"
        dots_svg.append(
            f'<g id="{mid}" opacity="0">'
            f'<line x1="{cx}" y1="{y_axis}" x2="{cx}" y2="{y_stem}" stroke="{PALETTE["slate"]}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{y_axis}" r="6.5" fill="{PALETTE["ink"]}" stroke="{PALETTE["paper_cool"]}" stroke-width="2"/>'
            f'<text x="{cx}" y="{y_yr}" text-anchor="middle" font-family="\'Special Elite\', monospace" font-size="18" fill="{PALETTE["slate"]}">{esc(year)}</text>'
            f'<text x="{cx}" y="{y_lbl}" text-anchor="middle" font-family="\'Cormorant Garamond\', serif" font-weight="600" font-size="18" fill="{PALETTE["ink"]}">{esc(label)}</text>'
            f'</g>'
        )
        tm = start + 0.55 + i * t_step
        js.append(f"tl.to('#{mid}', {{opacity:1, duration:0.22, ease:'power2.out'}}, {tm:.3f});")

    bracket_svg = ""
    if bracket_label:
        bid = f"{clip_id}-brk"
        bx0 = x0
        bx1 = round(x0 + max(1, min(n - 2, 4)) * step_x, 1)
        bxm = round((bx0 + bx1) / 2, 1)
        bracket_svg = (
            f'<g id="{bid}" opacity="0">'
            f'<path d="M{bx0},332 L{bx0},344 L{bx1},344 L{bx1},332" fill="none" stroke="{PALETTE["blood"]}" stroke-width="2"/>'
            f'<text x="{bxm}" y="364" text-anchor="middle" font-family="\'Special Elite\', monospace" font-size="13" letter-spacing="0.16em" fill="{PALETTE["blood"]}">{esc(bracket_label)}</text>'
            f'</g>'
        )
        js.append(f"tl.to('#{bid}', {{opacity:1, duration:0.30, ease:'power2.out'}}, {start + 0.75 + n*t_step:.3f});")

    s_out = start + dur - 0.28
    markup = f"""
  <div id="{clip_id}" class="clip plate-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="plate-backdrop" id="{clip_id}-bg"></div>
    <div class="plate-sheet grain torn-sheet stock-registro" id="{clip_id}-sheet" style="background-image:linear-gradient(to right,transparent 56px,rgba(122,51,44,0.34) 56px,rgba(122,51,44,0.34) 57.5px,transparent 57.5px),repeating-linear-gradient(to bottom,transparent 0px,transparent 31px,rgba(20,17,12,0.11) 31px,rgba(20,17,12,0.11) 32px);">
      <div class="ink-stamp stamp-registro sheet-stamp">CRONOLOGÍA</div>
      <div class="sheet-eyebrow">{esc(eyebrow)}</div>
      <div class="sheet-title">{esc(title)}</div>
      <div class="sheet-sub">{esc(subtitle)}</div>
      <div class="sheet-rule"></div>
      <svg viewBox="0 0 1020 380" width="100%" height="378" style="display:block;position:relative;z-index:3;">
        <line id="{clip_id}-axis" x1="{x0-16}" y1="{y_axis}" x2="{x1+16}" y2="{y_axis}" stroke="{PALETTE['ink']}" stroke-width="3" stroke-dasharray="920" stroke-dashoffset="920"/>
        {''.join(dots_svg)}
        {bracket_svg}
      </svg>
      <div class="sheet-folio">{esc(folio)}</div>
    </div>
  </div>"""
    js.append(f"tl.to('#{clip_id}-sheet', {{y:-14, opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    js.append(f"tl.to('#{clip_id}-bg', {{opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    return markup, js


def build_parchment_facsimile_html(
    clip_id: str,
    start: float,
    dur: float,
    track: int,
    light: str,
    eyebrow: str,
    title: str,
    stamp_text: str,
    folio: str,
    mode: str,
    quote: str = "",
    attribution: str = "",
    entries: list[tuple[str, str, bool]] | None = None,
) -> tuple[str, list[str]]:
    """HTML parchment facsimile (R0 decision: L085 Guy de Chauliac & L183 parish register)."""
    stock = f"stock-{light}"
    stamp_cls = f"stamp-{light}" if mode == "quote" else "stamp-verdict"
    js = [
        f"tl.fromTo('#{clip_id}-bg', {{opacity:0}}, {{opacity:1, duration:0.24, ease:'power2.out'}}, {start:.3f});",
        f"tl.fromTo('#{clip_id}-sheet', {{y:22, rotation:-1.8, opacity:0}}, {{y:0, rotation:-0.4, opacity:1, duration:0.32, ease:'power2.out'}}, {start:.3f});",
        f"tl.fromTo('#{clip_id}-stamp', {{scale:1.18, opacity:0}}, {{scale:1, opacity:0.9, duration:0.12, ease:'power2.in'}}, {start + 0.45:.3f});",
    ]
    if mode == "quote":
        body_html = (
            f'<div class="fac-body" id="{clip_id}-body">«{esc(quote)}»</div>'
            f'<div style="font-family:\'Special Elite\',monospace;font-size:13px;letter-spacing:0.16em;color:var(--ink-soft);margin-top:26px;text-transform:uppercase;position:relative;z-index:3;">— {esc(attribution)}</div>'
        )
        js.append(f"tl.fromTo('#{clip_id}-body', {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.45, ease:'power2.out'}}, {start + 0.35:.3f});")
    else:
        rows = []
        for idx, (label_e, count_e, crossed) in enumerate(entries or []):
            bar = f'<span class="fac-strike-bar" id="{clip_id}-bar-{idx}" style="opacity:0;"></span>' if crossed else ""
            rows.append(
                f'<div class="fac-entry"><span class="fac-strike">{esc(label_e)}{bar}</span>'
                f'<span style="color:var(--slate);">{esc(count_e)}</span></div>'
            )
            if crossed:
                js.append(
                    f"tl.fromTo('#{clip_id}-bar-{idx}', {{scaleX:0, opacity:0.85}}, {{scaleX:1, opacity:0.85, duration:0.36, ease:'power2.out'}}, {start + 0.8 + idx*0.55:.3f});"
                )
        body_html = f'<div style="margin-top:16px;position:relative;z-index:3;">{"".join(rows)}</div>'

    s_out = start + dur - 0.28
    markup = f"""
  <div id="{clip_id}" class="clip plate-clip" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{track}">
    <div class="plate-backdrop" id="{clip_id}-bg"></div>
    <div class="plate-sheet fac-sheet grain torn-sheet {stock}" id="{clip_id}-sheet">
      <div class="ink-stamp {stamp_cls} sheet-stamp" id="{clip_id}-stamp">{esc(stamp_text)}</div>
      <div class="sheet-eyebrow">{esc(eyebrow)}</div>
      <div class="sheet-title">{esc(title)}</div>
      <div class="sheet-rule"></div>
      {body_html}
      <div class="sheet-folio">{esc(folio)}</div>
    </div>
  </div>"""
    js.append(f"tl.to('#{clip_id}-sheet', {{y:-14, opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    js.append(f"tl.to('#{clip_id}-bg', {{opacity:0, duration:0.24, ease:'power2.in'}}, {s_out:.3f});")
    return markup, js

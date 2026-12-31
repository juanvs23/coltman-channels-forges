#!/usr/bin/env python3
"""Generate a dynamic, cinematic 1080x1920@30fps HyperFrames Short v3 (<= 90s).

Upgrades over v2:
  - Staging rule §5: hosts are NOT glued to the bottom 100% of the time.
    Alternates cleanly between `soloM`, `soloD`, full-screen `evidence`, and `duo`.
  - Word-by-word kinetic karaoke captions (`audio/words.json`, 3-5 word chunks).
  - Dedicated scene props per beat (no recycling `fxSofa`):
      * Fixed `fxWave` (`ONDA S` label strictly separated from wave trace, zero clipping)
      * `fxLogos` (official `usgs.svg` + `fema.svg` + neutral `Cruz Roja`, word-synced)
      * `fxMyth` (ceiling arrow + orange triangle diagram for L04)
      * `fxSofa` (sliding sofa crushing wedge at `foley.crash` for L07)
      * `fxHazards` (falling lamp, shattering glass, toppling bookshelf for L08)
      * `fxBars` (oversized hero stats 61% / 42% + 90% leves badge for L09)
      * `fxAdobe` (cracking adobe house + dust particles for L12)
      * `fxSteps` (01/02/03 word-synced cards + VERIFICADO stamp for L14)
  - Scene-specific ambient lighting palettes (`myth` orange, `science` cyan, `danger` amber/crimson).
  - Safe camera framing (`titleBox` pinned outside `#cam`, zero cropped shoulders/boxes).
"""

from __future__ import annotations

import json
import os
import sys
import wave
from pathlib import Path

import yaml

CHANNEL_DIR = Path(__file__).resolve().parents[1]
COMP_DIR = CHANNEL_DIR / "templates" / "components"
ORGS_DIR = CHANNEL_DIR / "assets" / "branding" / "orgs"
LOGO_PNG = CHANNEL_DIR / "assets" / "branding" / "logo-dd-transparent.png"


def _hardlink(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    os.link(src, dst)


def build_short(short_dir: Path, short_yaml: Path) -> Path:
    sd = short_dir.resolve()
    doc = yaml.safe_load(short_yaml.read_text(encoding="utf-8"))
    timings = json.loads((sd / "audio" / "timings.json").read_text(encoding="utf-8"))
    items = timings["items"]
    lines = doc["lines"]
    assert len(items) == len(lines), f"mismatch: {len(items)} timings vs {len(lines)} lines"

    comp = sd / "composition"
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for fname in ("tokens.css", "components.css", "character-rig.js", "cinema-motion.js"):
        _hardlink(COMP_DIR / fname, assets / fname)
    _hardlink(LOGO_PNG, assets / "logo-dd.png")
    for org_svg in ("usgs.svg", "fema.svg"):
        sp = ORGS_DIR / org_svg
        if sp.is_file():
            _hardlink(sp, assets / "orgs" / org_svg)

    master_wav = sd / "audio" / "short-master.wav"
    _hardlink(master_wav, assets / "short-master.wav")
    lipsync = json.loads((sd / "audio" / "lipsync.json").read_text(encoding="utf-8"))
    foley_p = sd / "audio" / "foley-sync.json"
    foley = json.loads(foley_p.read_text(encoding="utf-8")) if foley_p.is_file() else {}
    words_p = sd / "audio" / "words.json"
    words_lines = json.loads(words_p.read_text(encoding="utf-8")).get("lines", []) if words_p.is_file() else []

    with wave.open(str(master_wav), "rb") as wf:
        total_s = round(wf.getnframes() / float(wf.getframerate()), 2)

    rows = []
    for i, (ln, tm) in enumerate(zip(lines, items)):
        emo_obj = ln.get("emotion")
        emo_name = str(emo_obj["emotion"]) if isinstance(emo_obj, dict) and emo_obj.get("emotion") else "happy"
        wlist = words_lines[i] if i < len(words_lines) else []
        rows.append({
            "n": int(ln["n"]),
            "voice": str(ln["voice"]),
            "speaker": str(ln.get("speaker") or ("DATO" if ln["voice"] == "narration" else "MITO")),
            "emotion": emo_name,
            "text": str(ln["text"]),
            "start": round(float(tm["start_s"]), 3),
            "end": round(float(tm["end_s"]), 3),
            "words": wlist,
        })

    title = str(doc.get("title") or sd.name)
    ep_id = str(doc.get("episode") or sd.name)
    payload = json.dumps({
        "title": title,
        "duration": total_s,
        "rows": rows,
        "foley": foley,
        "fps": lipsync.get("fps", 30),
        "mouth": lipsync.get("mouth", []),
    }, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="stylesheet" href="assets/tokens.css">
<link rel="stylesheet" href="assets/components.css">
<style>
  html, body {{ margin: 0; padding: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0E1217; color: var(--dd-ink); font-family: var(--dd-font-body); }}
  #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0E1217; }}
  #cam {{ position: absolute; inset: 0; transform-origin: 540px 960px; will-change: transform; }}

  /* Scene-specific ambient lighting backdrops (crossfade smoothly per beat) */
  .bg-base {{ position: absolute; inset: -180px; background: #10141A; }}
  .bg-mood {{ position: absolute; inset: -180px; opacity: 0; }}
  #bgMyth {{ background: radial-gradient(circle at 28% 26%, rgba(253,139,3,0.34), transparent 52%), radial-gradient(circle at 80% 78%, rgba(214,88,18,0.20), transparent 50%), #151210; }}
  #bgScience {{ background: radial-gradient(circle at 72% 24%, rgba(3,247,253,0.28), transparent 52%), radial-gradient(circle at 20% 76%, rgba(24,168,122,0.18), transparent 50%), #0D1419; }}
  #bgDanger {{ background: radial-gradient(circle at 50% 34%, rgba(245,92,48,0.32), transparent 50%), radial-gradient(circle at 22% 80%, rgba(245,166,35,0.22), transparent 48%), #181010; }}
  .grid {{ position: absolute; inset: -180px; background-image: linear-gradient(rgba(255,255,255,0.032) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.032) 1px, transparent 1px); background-size: 68px 68px; }}
  .vignette {{ position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at 50% 48%, transparent 54%, rgba(0,0,0,0.58) 100%); z-index: 20; }}
  .flash {{ position: absolute; inset: 0; pointer-events: none; z-index: 40; opacity: 0; background: radial-gradient(circle at 50% 42%, rgba(255,255,255,0.58), rgba(253,139,3,0.16) 45%, transparent 75%); }}

  /* Fixed safe UI chrome */
  .top-bar {{ position: absolute; top: 82px; left: 68px; right: 68px; display: flex; justify-content: space-between; align-items: center; z-index: 30; }}
  .pill {{ font-family: var(--dd-font-mono); font-size: 28px; font-weight: 700; letter-spacing: 0.08em; padding: 10px 22px; border-radius: 999px; background: rgba(14,18,24,0.92); border: 2px solid var(--dd-dato); color: var(--dd-dato); }}
  .pill.myth {{ border-color: var(--dd-mito); color: var(--dd-mito); }}
  .pill.danger {{ border-color: #F5A623; color: #F5A623; }}
  .logo {{ width: 76px; height: 76px; }}
  .prog {{ position: absolute; top: 184px; left: 68px; right: 68px; height: 10px; border-radius: 999px; background: rgba(255,255,255,0.14); overflow: hidden; z-index: 30; }}
  .prog i {{ display: block; height: 100%; width: 0%; background: linear-gradient(90deg, var(--dd-mito), var(--dd-dato)); }}

  /* Headline pinned outside #cam so zooms NEVER clip it */
  .title-box {{ position: absolute; top: 214px; left: 68px; right: 68px; z-index: 28; }}
  .title-box h1 {{ margin: 0; font-family: var(--dd-font-title); font-size: 56px; line-height: 1.06; font-weight: 800; color: #FFFFFF; text-shadow: 0 8px 28px rgba(0,0,0,0.68); }}

  /* Evidence stage: expands to FULL center screen when hosts step off (§5) */
  .fx-stage {{ position: absolute; top: 382px; left: 64px; right: 64px; height: 960px; display: flex; align-items: center; justify-content: center; z-index: 16; }}
  .fx-stage.compact {{ height: 500px; }}
  .fx-layer {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 30px; opacity: 0; pointer-events: none; }}

  .kicker {{ font-family: var(--dd-font-mono); font-size: 30px; font-weight: 800; letter-spacing: 0.14em; color: #D7E2E8; background: rgba(16,20,26,0.92); border: 2px solid rgba(255,255,255,0.22); padding: 10px 24px; border-radius: 999px; text-transform: uppercase; }}
  .kicker.warn {{ border-color: #F5A623; color: #F5A623; }}
  .kicker.myth {{ border-color: #FD8B03; color: #FD8B03; }}
  .kicker.sci {{ border-color: #03F7FD; color: #03F7FD; }}
  .kicker.danger {{ border-color: #FF681D; color: #FF681D; }}

  /* Compact sizing when a visual card shares the frame with a solo/duo host */
  .fx-stage.compact .fx-layer {{ gap: 16px; }}
  .fx-stage.compact .stats-stack {{ gap: 14px; }}
  .fx-stage.compact .stat-card {{ padding: 16px 26px; border-radius: 20px; }}
  .fx-stage.compact .stat-top {{ margin-bottom: 10px; }}
  .fx-stage.compact .stat-num {{ font-size: 56px; }}
  .fx-stage.compact .stat-desc {{ font-size: 28px; }}
  .fx-stage.compact .bar-track {{ height: 22px; }}
  .fx-stage.compact .leves-pill {{ font-size: 28px; padding: 10px 26px; }}

  /* Logos full-screen layout */
  .org-grid {{ display: flex; flex-direction: column; gap: 26px; width: 100%; max-width: 780px; align-items: center; }}
  .org-row {{ display: flex; gap: 26px; width: 100%; justify-content: center; }}
  .org-plate {{ background: #F6F8F9; border-radius: 24px; padding: 26px 40px; display: flex; align-items: center; justify-content: center; box-shadow: 0 24px 56px rgba(0,0,0,0.58); height: 148px; min-width: 340px; }}
  .org-plate img {{ height: 88px; width: auto; max-width: 310px; display: block; }}
  .org-plate.neutral {{ background: rgba(24,29,36,0.96); border: 3px solid #D3DDE3; color: #F4F7F9; font-family: var(--dd-font-title); font-weight: 800; font-size: 52px; min-width: 440px; }}

  .stamp-big {{ font-family: var(--dd-font-mono); font-size: 52px; font-weight: 800; padding: 18px 42px; border-radius: 18px; border: 6px solid #FF681D; color: #FF681D; background: rgba(14,17,22,0.96); letter-spacing: 0.06em; box-shadow: 0 22px 54px rgba(0,0,0,0.62); text-align: center; }}
  .stamp-big.ok {{ border-color: #18A87A; color: #18A87A; font-size: 42px; padding: 14px 34px; }}
  .stamp-big.warn {{ border-color: #F5A623; color: #F5A623; font-size: 46px; }}

  /* Full-screen S-wave monitor card (zero clipping, header separated!) */
  .wave-card {{ width: 100%; max-width: 920px; background: #0E151C; border: 5px solid #FD8B03; border-radius: 28px; overflow: hidden; box-shadow: 0 26px 64px rgba(0,0,0,0.62); }}
  .wave-hdr {{ display: flex; justify-content: space-between; align-items: center; padding: 22px 34px; background: rgba(253,139,3,0.14); border-bottom: 3px solid rgba(253,139,3,0.45); font-family: var(--dd-font-mono); font-size: 32px; font-weight: 800; color: #FD8B03; letter-spacing: 0.08em; }}
  .wave-hdr span {{ color: #FFE1BD; font-size: 26px; }}
  .wave-sub {{ padding: 18px 34px 26px; text-align: center; font-family: var(--dd-font-title); font-size: 36px; font-weight: 700; color: #F3F6F8; }}

  /* Hero stats card (NZ data) */
  .stats-stack {{ display: flex; flex-direction: column; gap: 28px; width: 100%; max-width: 900px; }}
  .stat-card {{ background: rgba(16,22,28,0.95); border: 3px solid var(--dd-border-strong); border-radius: 28px; padding: 34px 40px; box-shadow: 0 22px 54px rgba(0,0,0,0.55); }}
  .stat-top {{ display: flex; align-items: baseline; justify-content: space-between; gap: 20px; margin-bottom: 18px; }}
  .stat-num {{ font-family: var(--dd-font-title); font-size: 96px; font-weight: 900; line-height: 0.95; color: #03F7FD; }}
  .stat-num.green {{ color: #18A87A; }}
  .stat-desc {{ font-family: var(--dd-font-title); font-size: 36px; font-weight: 700; color: #F2F6F7; text-align: right; max-width: 500px; line-height: 1.18; }}
  .bar-track {{ height: 34px; border-radius: 99px; background: rgba(255,255,255,0.10); overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 99px; }}
  .leves-pill {{ align-self: center; font-family: var(--dd-font-mono); font-size: 32px; font-weight: 800; color: #0b0d10; background: #18A87A; padding: 14px 32px; border-radius: 999px; }}

  /* Adobe warning panel */
  .adobe-panel {{ display: flex; flex-direction: column; align-items: center; gap: 24px; width: 100%; max-width: 900px; }}
  .adobe-caption {{ font-family: var(--dd-font-title); font-size: 40px; line-height: 1.24; text-align: center; color: #F6F8F9; max-width: 820px; }}
  .adobe-caption b {{ color: #F5A623; }}

  /* Steps closure (sits above duo hosts) */
  .steps-v {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; width: 100%; }}
  .step-v {{ background: rgba(16,22,28,0.95); border: 4px solid #18A87A; border-radius: 24px; padding: 30px 14px; text-align: center; box-shadow: 0 18px 40px rgba(0,0,0,0.5); }}
  .step-v b {{ display: block; font-family: var(--dd-font-mono); font-size: 54px; color: #18A87A; margin-bottom: 6px; }}
  .step-v span {{ font-family: var(--dd-font-title); font-size: 34px; font-weight: 800; color: #FFFFFF; }}

  /* Hosts layer: supports soloM, soloD, duo, and hidden (§5) */
  .cast-cam {{ position: absolute; left: 0; right: 0; top: 760px; height: 740px; z-index: 15; pointer-events: none; }}
  .host-wrap {{ position: absolute; width: 560px; height: 608px; top: 36px; filter: drop-shadow(0 28px 50px rgba(0,0,0,0.62)); transform-origin: 280px 304px; will-change: transform, opacity; }}

  /* Word-by-word kinetic karaoke caption zone */
  .cap-zone {{ position: absolute; left: 54px; right: 54px; bottom: 146px; z-index: 32; display: flex; flex-direction: column; align-items: center; gap: 12px; }}
  .role-chip {{ font-family: var(--dd-font-mono); font-size: 28px; font-weight: 800; letter-spacing: 0.1em; padding: 7px 22px; border-radius: 999px; background: rgba(14,18,24,0.94); border: 2.5px solid var(--dd-dato); color: var(--dd-dato); }}
  .role-chip.mito {{ border-color: var(--dd-mito); color: var(--dd-mito); }}
  .role-chip.sad {{ border-color: #F5A623; color: #F5A623; }}
  .karaoke-box {{ background: rgba(12,16,22,0.92); border: 3.5px solid rgba(255,255,255,0.16); border-radius: 26px; padding: 26px 34px; min-height: 154px; width: 100%; box-sizing: border-box; display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 10px 16px; box-shadow: 0 24px 56px rgba(0,0,0,0.68); }}
  .karaoke-box.mito {{ border-color: rgba(253,139,3,0.65); }}
  .karaoke-box.dato {{ border-color: rgba(3,247,253,0.60); }}
  .karaoke-box.sad {{ border-color: rgba(245,166,35,0.75); }}
  .kw {{ font-family: var(--dd-font-title); font-size: 56px; font-weight: 800; line-height: 1.12; color: rgba(255,255,255,0.34); display: inline-block; padding: 4px 10px; border-radius: 12px; transform-origin: center; }}
  .kw.past {{ color: #FFFFFF; }}
  .kw.act {{ color: #0B0E12; background: #03F7FD; transform: scale(1.08); box-shadow: 0 8px 24px rgba(3,247,253,0.38); }}
  .karaoke-box.mito .kw.act {{ background: #FD8B03; box-shadow: 0 8px 24px rgba(253,139,3,0.42); }}
  .karaoke-box.sad .kw.act {{ background: #F5A623; box-shadow: 0 8px 24px rgba(245,166,35,0.42); }}

  .cta-bar {{ position: absolute; left: 68px; right: 68px; bottom: 50px; z-index: 34; text-align: center; font-family: var(--dd-font-mono); font-size: 29px; font-weight: 800; color: #0b0d10; background: var(--dd-dato); padding: 18px 26px; border-radius: 18px; opacity: 0; box-shadow: 0 18px 44px rgba(3,247,253,0.28); }}
</style>
</head>
<body>
<div id="root" data-composition-id="{ep_id}" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{total_s}">
  <audio id="short-audio" src="assets/short-master.wav" data-start="0" data-duration="{total_s}" data-track-index="0"></audio>

  <div id="cam">
    <div class="bg-base"></div>
    <div class="bg-mood" id="bgMyth"></div>
    <div class="bg-mood" id="bgScience"></div>
    <div class="bg-mood" id="bgDanger"></div>
    <div class="grid" id="grid"></div>

    <!-- Action / Evidence stage -->
    <div class="fx-stage" id="fxStage">
      <!-- Beat L03: Full-screen Official USGS & FEMA SVGs + neutral Cruz Roja -->
      <div class="fx-layer" id="fxLogos">
        <div class="kicker sci">¿Qué dicen los organismos oficiales?</div>
        <div class="org-grid">
          <div class="org-row">
            <div class="org-plate" id="lgUsgs"><img src="assets/orgs/usgs.svg" alt="USGS"></div>
            <div class="org-plate" id="lgFema"><img src="assets/orgs/fema.svg" alt="FEMA"></div>
          </div>
          <div class="org-plate neutral" id="lgRedCross">Cruz Roja</div>
        </div>
        <div class="stamp-big" id="logoStamp">✕ DESCARTADO</div>
      </div>

      <!-- Beat L04: Clean myth diagram (ceiling drops straight?) -->
      <div class="fx-layer" id="fxMyth">
        <svg width="860" height="360" viewBox="0 0 860 360">
          <rect x="0" y="0" width="860" height="360" rx="28" fill="rgba(22,18,15,0.92)" stroke="#FD8B03" stroke-width="5"/>
          <g id="roofDropG">
            <rect x="90" y="54" width="680" height="38" rx="8" fill="#5B493D" stroke="#0B0E12" stroke-width="6"/>
            <path d="M230,104 V162 M430,104 V162 M630,104 V162" stroke="#FD8B03" stroke-width="8" stroke-linecap="round"/>
            <polygon points="215,156 245,156 230,180" fill="#FD8B03"/>
            <polygon points="415,156 445,156 430,180" fill="#FD8B03"/>
            <polygon points="615,156 645,156 630,180" fill="#FD8B03"/>
          </g>
          <line x1="90" y1="312" x2="770" y2="312" stroke="#7A8994" stroke-width="8" stroke-linecap="round"/>
          <polygon points="210,308 425,308 425,172" fill="rgba(253,139,3,0.34)" stroke="#FD8B03" stroke-width="7" stroke-linejoin="round"/>
          <text data-layout-ignore x="360" y="274" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="48" fill="#FD8B03">?</text>
          <rect x="438" y="200" width="236" height="106" rx="20" fill="#4C3B32" stroke="#0B0E12" stroke-width="7"/>
          <rect x="454" y="246" width="204" height="54" rx="14" fill="#765949" stroke="#0B0E12" stroke-width="6"/>
          <text x="430" y="42" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFC06E">LA IDEA DEL MITO</text>
        </svg>
      </div>

      <!-- Beat L06: Fixed full-screen S-wave seismograph (label cleanly separated!) -->
      <div class="fx-layer" id="fxWave">
        <div class="wave-card">
          <div class="wave-hdr">ONDA S <span>SACUDIDA LATERAL</span></div>
          <svg width="920" height="320" viewBox="0 0 920 320" style="display:block;width:100%;height:auto">
            <line x1="36" y1="150" x2="884" y2="150" stroke="rgba(255,255,255,0.16)" stroke-width="3" stroke-dasharray="10 10"/>
            <line x1="36" y1="74" x2="884" y2="74" stroke="rgba(255,255,255,0.06)" stroke-width="2"/>
            <line x1="36" y1="226" x2="884" y2="226" stroke="rgba(255,255,255,0.06)" stroke-width="2"/>
            <path id="wavePath" d="M36,150 L884,150" fill="none" stroke="#FD8B03" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
            <g id="shakeArrows">
              <path d="M280,280 L220,280 M220,280 L240,264 M220,280 L240,296" stroke="#FFC06E" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M640,280 L700,280 M700,280 L680,264 M700,280 L680,296" stroke="#FFC06E" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
              <text x="460" y="290" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFC06E">EMPUJE LATERAL</text>
            </g>
          </svg>
          <div class="wave-sub">Mueve el suelo y los muebles de lado a lado</div>
        </div>
      </div>

      <!-- Beat L07: Dedicated sliding sofa crushing wedge -->
      <div class="fx-layer" id="fxSofa">
        <div class="kicker danger">En la vida real</div>
        <svg id="sofaSvg" width="900" height="400" viewBox="0 0 900 400">
          <rect x="0" y="0" width="900" height="400" rx="28" fill="rgba(20,16,15,0.92)" stroke="#FF681D" stroke-width="5"/>
          <line x1="60" y1="322" x2="840" y2="322" stroke="#7A8994" stroke-width="10" stroke-linecap="round"/>
          <!-- Motion arrows under floor -->
          <g id="slideHint" opacity="0.9">
            <path d="M560,362 L350,362 M350,362 L380,344 M350,362 L380,380" stroke="#FF681D" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
          <g id="wedgeG">
            <polygon points="150,316 405,316 405,94" fill="rgba(253,139,3,0.34)" stroke="#FD8B03" stroke-width="8" stroke-linejoin="round"/>
            <text data-layout-ignore x="330" y="272" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="48" fill="#FD8B03">?</text>
          </g>
          <g id="dustG" opacity="0">
            <circle cx="670" cy="312" r="18" fill="rgba(220,196,170,0.45)"/>
            <circle cx="712" cy="304" r="24" fill="rgba(220,196,170,0.32)"/>
            <circle cx="754" cy="314" r="14" fill="rgba(220,196,170,0.28)"/>
          </g>
          <g id="sofaG">
            <rect x="425" y="168" width="295" height="148" rx="24" fill="#4C3B32" stroke="#0B0E12" stroke-width="8"/>
            <rect x="403" y="218" width="48" height="98" rx="14" fill="#634B3E" stroke="#0B0E12" stroke-width="8"/>
            <rect x="696" y="218" width="48" height="98" rx="14" fill="#634B3E" stroke="#0B0E12" stroke-width="8"/>
            <rect x="438" y="236" width="268" height="72" rx="16" fill="#765949" stroke="#0B0E12" stroke-width="7"/>
          </g>
        </svg>
        <div class="stamp-big" id="sofaStamp">✕ NO QUEDA QUIETO</div>
      </div>

      <!-- Beat L08: Dedicated falling hazards (glass, lamp, bookshelf) -->
      <div class="fx-layer" id="fxHazards">
        <div class="kicker warn">Peligro al cruzar la habitación</div>
        <svg width="920" height="540" viewBox="0 0 920 540">
          <rect x="0" y="0" width="920" height="540" rx="28" fill="rgba(18,16,18,0.92)" stroke="#F5A623" stroke-width="5"/>
          <line x1="40" y1="490" x2="880" y2="490" stroke="#7A8994" stroke-width="10" stroke-linecap="round"/>

          <!-- 1. Window + shattering glass shards -->
          <g id="hzWindow" transform="translate(65,120)">
            <rect x="0" y="0" width="210" height="230" rx="12" fill="#183242" stroke="#B7CED9" stroke-width="8"/>
            <line x1="105" y1="0" x2="105" y2="230" stroke="#B7CED9" stroke-width="6"/>
            <line x1="0" y1="115" x2="210" y2="115" stroke="#B7CED9" stroke-width="6"/>
            <path id="glassCrack" d="M22,22 L105,115 L186,40 M105,115 L70,210 M105,115 L176,186" fill="none" stroke="#E4FAFF" stroke-width="5" opacity="0"/>
          </g>
          <g id="glassShards" opacity="0">
            <polygon points="105,360 135,342 126,382" fill="#9CEFFF" stroke="#FFFFFF" stroke-width="2"/>
            <polygon points="165,390 198,376 184,418" fill="#63E4FF" stroke="#FFFFFF" stroke-width="2"/>
            <polygon points="220,355 246,348 238,386" fill="#B6F5FF" stroke="#FFFFFF" stroke-width="2"/>
            <polygon points="130,425 162,415 152,448" fill="#9CEFFF" stroke="#FFFFFF" stroke-width="2"/>
          </g>

          <!-- 2. Pendant lamp dropping -->
          <g id="hzLamp" transform="translate(460,20)">
            <line id="lampCord" x1="0" y1="0" x2="0" y2="115" stroke="#D5DFE4" stroke-width="5"/>
            <polygon points="-58,165 58,165 24,115 -24,115" fill="#F5A623" stroke="#0B0E12" stroke-width="7" stroke-linejoin="round"/>
            <circle cx="0" cy="176" r="16" fill="#FFF3C4"/>
          </g>

          <!-- 3. Bookshelf tilting + tumbling books -->
          <g id="hzShelf" transform="translate(650,486)">
            <rect x="0" y="-330" width="180" height="330" rx="10" fill="#543B2C" stroke="#0B0E12" stroke-width="8"/>
            <line x1="8" y1="-220" x2="172" y2="-220" stroke="#0B0E12" stroke-width="8"/>
            <line x1="8" y1="-110" x2="172" y2="-110" stroke="#0B0E12" stroke-width="8"/>
            <rect x="24" y="-305" width="32" height="80" rx="4" fill="#03F7FD" stroke="#0B0E12" stroke-width="5"/>
            <rect x="64" y="-295" width="28" height="70" rx="4" fill="#FD8B03" stroke="#0B0E12" stroke-width="5"/>
            <rect x="100" y="-310" width="36" height="85" rx="4" fill="#18A87A" stroke="#0B0E12" stroke-width="5"/>
            <rect x="30" y="-195" width="34" height="80" rx="4" fill="#F5A623" stroke="#0B0E12" stroke-width="5"/>
            <rect x="74" y="-185" width="44" height="70" rx="4" fill="#D9534F" stroke="#0B0E12" stroke-width="5"/>
          </g>

          <!-- Labels below hazards -->
          <text x="170" y="528" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#9CEFFF">VIDRIOS</text>
          <text x="460" y="528" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFC06E">LÁMPARAS</text>
          <text x="740" y="528" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#F2F6F7">ESTANTERÍAS</text>
        </svg>
      </div>

      <!-- Beat L09: Oversized hero stats (NZ commercial buildings) -->
      <div class="fx-layer" id="fxBars">
        <div class="kicker sci">Nueva Zelanda · Edificios comerciales</div>
        <div class="stats-stack">
          <div class="stat-card" id="sc1">
            <div class="stat-top">
              <div class="stat-num" id="num1">61%</div>
              <div class="stat-desc">de las lesiones por<br>daño no estructural</div>
            </div>
            <div class="bar-track"><div class="bar-fill" id="b1" style="width:0%;background:#03F7FD"></div></div>
          </div>
          <div class="stat-card" id="sc2">
            <div class="stat-top">
              <div class="stat-num green" id="num2">42%</div>
              <div class="stat-desc">causadas por objetos<br>y contenidos que caen</div>
            </div>
            <div class="bar-track"><div class="bar-fill" id="b2" style="width:0%;background:#18A87A"></div></div>
          </div>
        </div>
        <div class="leves-pill" id="levesPill">~90 % fueron lesiones leves</div>
      </div>

      <!-- Beat L12: Dedicated cracking adobe house warning -->
      <div class="fx-layer" id="fxAdobe">
        <div class="stamp-big warn">! CON MATIZ · ADOBE</div>
        <svg width="860" height="400" viewBox="0 0 860 400">
          <rect x="0" y="0" width="860" height="400" rx="28" fill="rgba(26,18,16,0.92)" stroke="#F5A623" stroke-width="5"/>
          <line x1="60" y1="348" x2="800" y2="348" stroke="#7A8994" stroke-width="10" stroke-linecap="round"/>
          <!-- Adobe wall house -->
          <polygon points="190,152 430,54 670,152" fill="#8C4832" stroke="#0B0E12" stroke-width="8" stroke-linejoin="round"/>
          <rect x="220" y="152" width="420" height="194" fill="#B57B52" stroke="#0B0E12" stroke-width="8"/>
          <rect x="385" y="238" width="90" height="108" rx="6" fill="#462B1E" stroke="#0B0E12" stroke-width="7"/>
          <rect x="265" y="198" width="76" height="72" rx="6" fill="#231D1A" stroke="#0B0E12" stroke-width="6"/>
          <rect x="520" y="198" width="76" height="72" rx="6" fill="#231D1A" stroke="#0B0E12" stroke-width="6"/>
          <!-- Animated cracks -->
          <path id="adobeCrack1" d="M310,154 L336,204 L302,256 L342,344" fill="none" stroke="#180E0C" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="280" stroke-dashoffset="280"/>
          <path id="adobeCrack2" d="M565,154 L538,214 L578,272 L536,344" fill="none" stroke="#180E0C" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="280" stroke-dashoffset="280"/>
          <path id="adobeCrack3" d="M430,154 L416,200 L452,238" fill="none" stroke="#180E0C" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="140" stroke-dashoffset="140"/>
          <!-- Dust puffs -->
          <g id="adobeDust" opacity="0">
            <circle cx="230" cy="336" r="24" fill="rgba(218,186,154,0.48)"/>
            <circle cx="628" cy="332" r="28" fill="rgba(218,186,154,0.42)"/>
            <circle cx="340" cy="340" r="18" fill="rgba(218,186,154,0.40)"/>
          </g>
        </svg>
        <div class="adobe-caption">En muros sin refuerzo, el riesgo real es el <b>colapso total</b>.</div>
      </div>

      <!-- Beat L14-L15: 3-step verified closure above duo hosts -->
      <div class="fx-layer" id="fxSteps">
        <div class="steps-v">
          <div class="step-v" id="st1"><b>01</b><span>Agáchate</span></div>
          <div class="step-v" id="st2"><b>02</b><span>Cúbrete</span></div>
          <div class="step-v" id="st3"><b>03</b><span>Sujétate</span></div>
        </div>
        <div class="stamp-big ok" id="okStamp">✓ VERIFICADO</div>
      </div>
    </div>

    <!-- Hosts layer (hidden on full-screen evidence beats!) -->
    <div class="cast-cam" id="castCam">
      <div class="host-wrap" id="hMitoWrap"><div id="hMito"></div></div>
      <div class="host-wrap" id="hDatoWrap"><div id="hDato"></div></div>
    </div>
  </div>

  <!-- Safe foreground chrome -->
  <div class="vignette"></div>
  <div class="flash" id="flash"></div>
  <div class="top-bar">
    <span class="pill" id="badge">DATO VS DATO</span>
    <img class="logo" src="assets/logo-dd.png" alt="DD">
  </div>
  <div class="prog"><i id="progFill"></i></div>
  <div class="title-box" id="titleBox"><h1>{title}</h1></div>

  <!-- Kinetic word-by-word karaoke caption -->
  <div class="cap-zone">
    <div class="role-chip" id="roleTag">MITO</div>
    <div class="karaoke-box" id="kBox"></div>
  </div>

  <div class="cta-bar" id="ctaBar">▶ MÁS MITOS VERIFICADOS EN EL CANAL</div>
</div>

<script src="assets/character-rig.js"></script>
<script src="assets/cinema-motion.js"></script>
<script>
const DATA = {payload};
const CM = window.DDCinema;
const FOLEY = DATA.foley || {{}};

const cam = document.getElementById('cam');
const grid = document.getElementById('grid');
const flash = document.getElementById('flash');
const bgMyth = document.getElementById('bgMyth');
const bgScience = document.getElementById('bgScience');
const bgDanger = document.getElementById('bgDanger');
const titleBox = document.getElementById('titleBox');
const progFill = document.getElementById('progFill');
const badge = document.getElementById('badge');
const ctaBar = document.getElementById('ctaBar');
const fxStage = document.getElementById('fxStage');
const castCam = document.getElementById('castCam');
const hMitoWrap = document.getElementById('hMitoWrap');
const hDatoWrap = document.getElementById('hDatoWrap');
const roleTag = document.getElementById('roleTag');
const kBox = document.getElementById('kBox');

const fxMap = {{
  logos: document.getElementById('fxLogos'),
  myth: document.getElementById('fxMyth'),
  wave: document.getElementById('fxWave'),
  sofa: document.getElementById('fxSofa'),
  hazards: document.getElementById('fxHazards'),
  bars: document.getElementById('fxBars'),
  adobe: document.getElementById('fxAdobe'),
  steps: document.getElementById('fxSteps'),
}};

const lgUsgs = document.getElementById('lgUsgs');
const lgFema = document.getElementById('lgFema');
const lgRedCross = document.getElementById('lgRedCross');
const logoStamp = document.getElementById('logoStamp');
const wavePath = document.getElementById('wavePath');
const sofaG = document.getElementById('sofaG');
const wedgeG = document.getElementById('wedgeG');
const dustG = document.getElementById('dustG');
const sofaStamp = document.getElementById('sofaStamp');
const hzLamp = document.getElementById('hzLamp');
const hzShelf = document.getElementById('hzShelf');
const glassCrack = document.getElementById('glassCrack');
const glassShards = document.getElementById('glassShards');
const b1 = document.getElementById('b1');
const b2 = document.getElementById('b2');
const sc1 = document.getElementById('sc1');
const sc2 = document.getElementById('sc2');
const levesPill = document.getElementById('levesPill');
const adobeCrack1 = document.getElementById('adobeCrack1');
const adobeCrack2 = document.getElementById('adobeCrack2');
const adobeCrack3 = document.getElementById('adobeCrack3');
const adobeDust = document.getElementById('adobeDust');
const st1 = document.getElementById('st1'), st2 = document.getElementById('st2'), st3 = document.getElementById('st3');
const okStamp = document.getElementById('okStamp');

const rigM = window.DDCharacterRig.mount(document.getElementById('hMito'), {{ role: 'mito', blinkSeed: 1.3 }});
const rigD = window.DDCharacterRig.mount(document.getElementById('hDato'), {{ role: 'dato', blinkSeed: 0.0 }});

// Pre-build 3-5 word karaoke chunks for every line so DOM swaps stay fast & deterministic
const CHUNK_CACHE = DATA.rows.map(r => {{
  const ws = r.words && r.words.length ? r.words : r.text.split(/\\s+/).map((w, i, arr) => {{
    const d = (r.end - r.start) / Math.max(1, arr.length);
    return {{ w, s: r.start + i * d, e: r.start + (i + 1) * d }};
  }});
  const chunks = [];
  let cur = [];
  for (let i = 0; i < ws.length; i++) {{
    cur.push(ws[i]);
    const chars = cur.reduce((a, x) => a + x.w.length + 1, 0);
    const punct = /[.,!?;:]$/.test(ws[i].w);
    if (cur.length >= 5 || (cur.length >= 3 && (punct || chars >= 24)) || i === ws.length - 1) {{
      chunks.push({{ words: cur, s: cur[0].s, e: cur[cur.length - 1].e }});
      cur = [];
    }}
  }}
  return chunks;
}});

let lastChunkKey = '';
let lastWordIdx = -2;
function renderKaraoke(rowIdx, row, t, isMito, emo) {{
  const chunks = CHUNK_CACHE[rowIdx] || [];
  if (!chunks.length) return;
  let ci = chunks.findIndex(c => t < c.e + 0.08);
  if (ci < 0) ci = chunks.length - 1;
  const ch = chunks[ci];
  let wi = ch.words.findIndex(w => t >= w.s - 0.03 && t < w.e + 0.03);
  if (wi < 0) wi = t >= ch.e ? ch.words.length : -1;

  const key = `${{rowIdx}}-${{ci}}`;
  kBox.className = 'karaoke-box ' + (emo === 'sad' ? 'sad' : isMito ? 'mito' : 'dato');
  roleTag.className = 'role-chip ' + (emo === 'sad' ? 'sad' : isMito ? 'mito' : '');
  roleTag.textContent = emo === 'sad' ? 'CON MATIZ · RIESGO REAL' : isMito ? 'MITO' : 'DATO';

  if (key !== lastChunkKey || wi !== lastWordIdx) {{
    lastChunkKey = key;
    lastWordIdx = wi;
    kBox.innerHTML = ch.words.map((w, idx) => {{
      const cls = idx < wi ? 'kw past' : idx === wi ? 'kw act' : 'kw';
      return `<span class="${{cls}}">${{w.w.replace(/</g,'&lt;')}}</span>`;
    }}).join('');
  }}
  CM.applyTransform(kBox, CM.enterStyle(t, Math.max(row.start, ch.s - 0.04), 0.14, {{ fromY: 16, fromScale: 0.96, back: true }}));
}}

function mouthAt(t) {{
  const arr = DATA.mouth || [];
  if (!arr.length) return 0;
  return arr[Math.max(0, Math.min(arr.length - 1, Math.floor(t * (DATA.fps || 30))))] || 0;
}}

// §5 Staging plan per line: layout, optional fx, mood backdrop, and safe camera preset
const PLAN = {{
  1:  {{ layout: 'soloM',    fx: null,      mood: 'myth',    cam: {{ x: 0,  y: 8,  scale: 1.03, rot: -0.4 }} }},
  2:  {{ layout: 'soloD',    fx: null,      mood: 'science', cam: {{ x: 0,  y: 6,  scale: 1.02, rot: 0.3 }} }},
  3:  {{ layout: 'evidence', fx: 'logos',   mood: 'science', cam: {{ x: 0,  y: 0,  scale: 1.01, rot: 0 }} }},
  4:  {{ layout: 'soloM',    fx: 'myth',    mood: 'myth',    cam: {{ x: 0,  y: 6,  scale: 1.02, rot: -0.3 }} }},
  5:  {{ layout: 'soloD',    fx: null,      mood: 'science', cam: {{ x: 0,  y: 8,  scale: 1.04, rot: 0.4 }} }},
  6:  {{ layout: 'evidence', fx: 'wave',    mood: 'danger',  cam: {{ x: 0,  y: 0,  scale: 1.0,  rot: 0 }} }},
  7:  {{ layout: 'evidence', fx: 'sofa',    mood: 'danger',  cam: {{ x: 0,  y: 0,  scale: 1.01, rot: 0 }} }},
  8:  {{ layout: 'evidence', fx: 'hazards', mood: 'danger',  cam: {{ x: 0,  y: 0,  scale: 1.0,  rot: 0 }} }},
  9:  {{ layout: 'evidence', fx: 'bars',    mood: 'science', cam: {{ x: 0,  y: 0,  scale: 1.01, rot: 0 }} }},
  10: {{ layout: 'soloD',    fx: 'bars',    mood: 'science', cam: {{ x: 0,  y: 4,  scale: 1.02, rot: 0.2 }} }},
  11: {{ layout: 'soloM',    fx: null,      mood: 'myth',    cam: {{ x: 0,  y: 8,  scale: 1.04, rot: -0.4 }} }},
  12: {{ layout: 'evidence', fx: 'adobe',   mood: 'danger',  cam: {{ x: 0,  y: 0,  scale: 1.01, rot: 0 }} }},
  13: {{ layout: 'soloD',    fx: null,      mood: 'danger',  cam: {{ x: 0,  y: 6,  scale: 1.03, rot: 0.3 }} }},
  14: {{ layout: 'duo',      fx: 'steps',   mood: 'science', cam: {{ x: 0,  y: 0,  scale: 1.0,  rot: 0 }} }},
  15: {{ layout: 'duo',      fx: 'steps',   mood: 'science', cam: {{ x: 0,  y: 4,  scale: 1.02, rot: 0 }} }},
}};

function moodTarget(m) {{
  return m === 'myth' ? [1, 0, 0] : m === 'danger' ? [0, 0, 1] : [0, 1, 0];
}}

function renderAt(t) {{
  const p = CM.clamp01(t / Math.max(0.1, DATA.duration));
  progFill.style.width = `${{(p * 100).toFixed(1)}}%`;

  let rowIdx = DATA.rows.findIndex(r => t < r.end + 0.34);
  if (rowIdx < 0) rowIdx = DATA.rows.length - 1;
  const row = DATA.rows[rowIdx];
  const prev = rowIdx > 0 ? DATA.rows[rowIdx - 1] : row;
  const lt = Math.max(0, t - row.start);
  const pl = PLAN[row.n] || PLAN[1];
  const plPrev = PLAN[prev.n] || pl;
  const isMito = row.voice === 'dialogue';
  const emo = row.emotion || 'happy';
  const mVal = mouthAt(t);

  // Smooth mood backdrop crossfade
  const mt = moodTarget(pl.mood);
  const mp = moodTarget(plPrev.mood);
  const mMix = CM.easeOutCubic(Math.min(1, lt / 0.55));
  bgMyth.style.opacity = CM.lerp(mp[0], mt[0], mMix).toFixed(3);
  bgScience.style.opacity = CM.lerp(mp[1], mt[1], mMix).toFixed(3);
  bgDanger.style.opacity = CM.lerp(mp[2], mt[2], mMix).toFixed(3);

  // Safe camera move + foley-synced decaying shake
  const cBase = CM.lerpCamera(plPrev.cam, pl.cam, lt / 0.38);
  const drift = Math.sin(t * 0.65) * 0.008;
  const skR = CM.hitShake(t, FOLEY.reject && FOLEY.reject.at_s, 0.45, 16);
  const skQ = CM.hitShake(t, FOLEY.quake && FOLEY.quake.at_s, 2.1, 16);
  const skC = CM.hitShake(t, FOLEY.crash && FOLEY.crash.at_s, 0.85, 22);
  const skG = CM.hitShake(t, FOLEY.glass && FOLEY.glass.at_s, 0.55, 18);
  const skS = CM.hitShake(t, FOLEY.shelf && FOLEY.shelf.at_s, 0.65, 18);
  const sx = skR.x + skQ.x + skC.x + skG.x + skS.x;
  const sy = skR.y + skQ.y + skC.y + skG.y + skS.y;
  cam.style.transform = `translate3d(${{(cBase.x + sx).toFixed(1)}}px, ${{(cBase.y + sy).toFixed(1)}}px, 0) scale(${{(cBase.scale + drift).toFixed(4)}}) rotate(${{cBase.rot.toFixed(2)}}deg)`;
  grid.style.transform = `translate3d(${{(-cBase.x * 0.14).toFixed(1)}}px, 0, 0)`;
  flash.style.opacity = Math.max(skR.env * 0.55, skG.env * 0.72, skC.env * 0.45).toFixed(2);

  CM.applyTransform(titleBox, CM.enterStyle(t, 0, 0.35, {{ fromY: -22, back: true }}));

  // Staging layout (§5): hide hosts on full-screen evidence, enlarge on solo!
  const lay = pl.layout;
  fxStage.className = lay === 'evidence' ? 'fx-stage' : 'fx-stage compact';
  if (lay === 'evidence') {{
    castCam.style.opacity = '0';
  }} else if (lay === 'soloM') {{
    castCam.style.opacity = '1';
    const topOff = pl.fx ? 170 : -10;
    const sc = pl.fx ? 0.90 : 1.18;
    hMitoWrap.style.left = '260px';
    hMitoWrap.style.top = `${{topOff}}px`;
    hMitoWrap.style.opacity = '1';
    hMitoWrap.style.transform = `scale(${{sc}})`;
    hDatoWrap.style.opacity = '0';
  }} else if (lay === 'soloD') {{
    castCam.style.opacity = '1';
    const topOff = pl.fx ? 170 : -10;
    const sc = pl.fx ? 0.90 : 1.18;
    hDatoWrap.style.left = '260px';
    hDatoWrap.style.top = `${{topOff}}px`;
    hDatoWrap.style.opacity = '1';
    hDatoWrap.style.transform = `scale(${{sc}})`;
    hMitoWrap.style.opacity = '0';
  }} else {{
    // duo (closure / CTA)
    castCam.style.opacity = '1';
    hMitoWrap.style.left = '12px';
    hMitoWrap.style.top = '110px';
    hMitoWrap.style.opacity = '1';
    hMitoWrap.style.transform = 'scale(0.92)';
    hDatoWrap.style.left = '508px';
    hDatoWrap.style.top = '110px';
    hDatoWrap.style.opacity = '1';
    hDatoWrap.style.transform = 'scale(0.92)';
  }}

  const calmPose = (emo === 'calm' || emo === 'sad') ? 'idle' : 'point';
  window.DDCharacterRig.setState(rigM, {{
    t, emotion: isMito ? emo : (row.n >= 14 ? 'happy' : 'surprised'),
    speaking: isMito, mouth: isMito ? mVal : 0,
    gesture: row.n >= 14 ? 'cheer' : (isMito ? 'point' : 'idle'),
  }});
  window.DDCharacterRig.setState(rigD, {{
    t, emotion: !isMito ? emo : 'surprised',
    speaking: !isMito, mouth: !isMito ? mVal : 0,
    gesture: row.n >= 14 ? 'cheer' : (!isMito ? calmPose : 'think'),
  }});

  // Active FX layer with crisp entrance
  Object.entries(fxMap).forEach(([k, el]) => {{
    if (k === pl.fx) {{
      el.style.opacity = '1';
      CM.applyTransform(el, CM.enterStyle(t, row.start, 0.24, {{ fromY: 36, fromScale: 0.94, back: true }}));
    }} else {{
      el.style.opacity = '0';
    }}
  }});

  // Word-synced animations inside active FX layers
  if (pl.fx === 'logos') {{
    const lg = FOLEY.logos || {{}};
    CM.applyTransform(lgUsgs, CM.stampPop(t, lg.usgs != null ? lg.usgs : row.start + 0.1, 0.24));
    CM.applyTransform(lgFema, CM.stampPop(t, lg.fema != null ? lg.fema : row.start + 1.4, 0.24));
    CM.applyTransform(lgRedCross, CM.stampPop(t, lg.red != null ? lg.red : row.start + 2.2, 0.24));
    CM.applyTransform(logoStamp, CM.stampPop(t, (FOLEY.reject && FOLEY.reject.at_s) || row.start + 3.4, 0.20));
  }} else if (pl.fx === 'myth') {{
    const bob = Math.sin(t * 2.8) * 10;
    document.getElementById('roofDropG').setAttribute('transform', `translate(0,${{bob.toFixed(1)}})`);
  }} else if (pl.fx === 'wave') {{
    const pts = [];
    for (let x = 36; x <= 884; x += 12) {{
      const u = (x - 36) / 848;
      const y = 150 + Math.sin(u * 26 - t * 20) * 66 * Math.sin(u * Math.PI);
      pts.push(`${{x}},${{y.toFixed(1)}}`);
    }}
    wavePath.setAttribute('d', 'M' + pts.join(' L'));
  }} else if (pl.fx === 'sofa') {{
    const hitAt = (FOLEY.crash && FOLEY.crash.at_s) || (row.start + 0.5);
    const hp = CM.clamp01((t - hitAt) / 0.55);
    const slideX = -175 * CM.easeOutExpo(hp) + (hp > 0 && hp < 1 ? Math.sin(t * 42) * 10 : 0);
    sofaG.setAttribute('transform', `translate(${{slideX.toFixed(1)}},0)`);
    wedgeG.setAttribute('opacity', String(Math.max(0.18, 1 - hp * 0.85)));
    dustG.setAttribute('opacity', String(hp > 0.05 ? Math.max(0, 1 - (t - hitAt) * 0.7) : 0));
    CM.applyTransform(sofaStamp, CM.stampPop(t, hitAt + 0.15, 0.22));
  }} else if (pl.fx === 'hazards') {{
    const gT = (FOLEY.glass && FOLEY.glass.at_s) || (row.start + 2.0);
    const lT = (FOLEY.lamp && FOLEY.lamp.at_s) || (row.start + 2.9);
    const sT = (FOLEY.shelf && FOLEY.shelf.at_s) || (row.start + 3.7);
    const gp = CM.clamp01((t - gT) / 0.6);
    glassCrack.setAttribute('opacity', gp > 0 ? '1' : '0');
    glassShards.setAttribute('opacity', gp > 0 ? '1' : '0');
    glassShards.setAttribute('transform', `translate(0,${{(gp * gp * 38).toFixed(1)}})`);
    const lp = CM.clamp01((t - lT) / 0.65);
    const lSwing = Math.sin(t * 5.2) * (lp > 0 ? 12 : 4);
    const lDrop = lp * lp * 210;
    hzLamp.setAttribute('transform', `translate(460,${{(20 + lDrop).toFixed(1)}}) rotate(${{lSwing.toFixed(1)}})`);
    const sp = CM.clamp01((t - sT) / 0.7);
    const sRot = -18 * CM.easeOutBack(sp, 1.3);
    hzShelf.setAttribute('transform', `translate(650,486) rotate(${{sRot.toFixed(1)}})`);
  }} else if (pl.fx === 'bars') {{
    const barStart = DATA.rows[8].start;
    const bp = CM.easeOutCubic(CM.clamp01((t - barStart) / 1.15));
    b1.style.width = `${{(61 * bp).toFixed(1)}}%`;
    b2.style.width = `${{(42 * bp).toFixed(1)}}%`;
    CM.applyTransform(sc1, CM.enterStyle(t, barStart, 0.28, {{ fromX: -36, back: true }}));
    CM.applyTransform(sc2, CM.enterStyle(t, barStart + 0.35, 0.28, {{ fromX: 36, back: true }}));
    CM.applyTransform(levesPill, CM.stampPop(t, DATA.rows[9].start, 0.24));
  }} else if (pl.fx === 'adobe') {{
    const ap = CM.clamp01((t - row.start) / 1.8);
    adobeCrack1.setAttribute('stroke-dashoffset', (280 * (1 - CM.easeOutCubic(ap))).toFixed(1));
    adobeCrack2.setAttribute('stroke-dashoffset', (280 * (1 - CM.easeOutCubic(Math.max(0, ap - 0.2) / 0.8))).toFixed(1));
    adobeCrack3.setAttribute('stroke-dashoffset', (140 * (1 - CM.easeOutCubic(Math.max(0, ap - 0.4) / 0.6))).toFixed(1));
    adobeDust.setAttribute('opacity', String(Math.min(1, ap * 1.4)));
  }} else if (pl.fx === 'steps') {{
    const st = FOLEY.steps || {{}};
    const sBase = DATA.rows[13].start;
    CM.applyTransform(st1, CM.stampPop(t, st.s1 != null ? st.s1 : sBase + 2.4, 0.20));
    CM.applyTransform(st2, CM.stampPop(t, st.s2 != null ? st.s2 : sBase + 3.2, 0.20));
    CM.applyTransform(st3, CM.stampPop(t, st.s3 != null ? st.s3 : sBase + 4.0, 0.20));
    CM.applyTransform(okStamp, CM.stampPop(t, st.ok != null ? st.ok : sBase + 4.7, 0.22));
  }}

  // Kinetic karaoke captions
  renderKaraoke(rowIdx, row, t, isMito, emo);

  // Top pill & CTA
  badge.className = 'pill ' + (pl.mood === 'myth' ? 'myth' : pl.mood === 'danger' ? 'danger' : '');
  badge.textContent = p > 0.88 ? 'SIGUE AL CANAL' : (pl.mood === 'danger' ? 'ALERTA FÍSICA' : pl.mood === 'myth' ? 'MITO POPULAR' : 'DATO VS DATO');
  ctaBar.style.opacity = p > 0.88 ? '1' : '0';
}}

window.addEventListener('hf-seek', (e) => renderAt(e.detail.time));
renderAt(0);
window.__hf = window.__hf || {{}};
window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady['{ep_id}'] = Promise.resolve(true);
</script>
</body>
</html>
"""
    out = comp / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"WROTE SHORT v3 {out} ({len(rows)} lines, {total_s}s, {len(foley)} foley groups)")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 build_short_composition.py <short-dir> <short-yaml>")
    build_short(Path(sys.argv[1]), Path(sys.argv[2]))

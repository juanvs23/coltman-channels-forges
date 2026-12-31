#!/usr/bin/env python3
"""Generate native 1920x1080@30fps HyperFrames v3 Episode #2 (`triangulo-de-las-bermudas`).

Shares the approved v3 engine (`cinema-motion.js`, `character-rig.js`, slim top bar,
faint giant watermarks, mood lighting, single-line widescreen karaoke bar), while
building 100% UNIQUE theme-native props & structure for Bermuda Triangle:
  - Fast close-up greeting: `L1` MITO ("¡Hola! Yo soy Mito.") -> `L2` DATO ("¡Y yo Dato!...")
  - `fxMapTriangle`: Atlantic map silhouette (Miami–Bermuda–Puerto Rico) + NOAA official badge
  - `fxTimeline`: 1964 Gaddis / 1974 Berlitz / 1975 Kusche
  - `fxWwf`: WWF 2013 real hotspots vs Bermuda Triangle outside Top 10
  - `fxHighway`: congested highway analogy (count vs rate)
  - `fxFlight19`: solemn radar track (5 TBM Avengers + PBM Mariner, 27 lives lost)
  - `fxCyclops`: solemn naval silhouette (USS Cyclops AC-4, 306 NHHC, unknown cause)
  - `fxDraupner`: Jan 1, 1995 North Sea laser wave (25.6 m)
  - `fxWaveTank`: Southampton 2018 TV demo (~30 m converging storms, NOT proof)
  - `fxStorms`: hurricanes + Gulf Stream current + shallow reefs
  - `fxMethane`: cautious methane-bubble hypothesis card
  - `fxAgonic`: compass & drifting agonic line (0° declination)
  - `fxSummary` / `fxQuestion` / `fxCtaNext`: flanking `duo` ONLY at closure & CTAs
"""

from __future__ import annotations

import json
import os
import sys
import wave
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CHANNEL_DIR = HERE.parent
COMP_DIR = CHANNEL_DIR / "templates" / "components"
LOGO_PNG = CHANNEL_DIR / "assets" / "branding" / "logo-dd-transparent.png"


def _hardlink(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    os.link(src, dst)


def build_ep2(ep_dir: Path | None = None) -> Path:
    ep = (ep_dir or (CHANNEL_DIR / "triangulo-de-las-bermudas")).resolve()
    seg = yaml.safe_load((ep / "segmented.yaml").read_text(encoding="utf-8"))
    timings = json.loads((ep / "audio" / "timings.json").read_text(encoding="utf-8"))
    items = timings["items"]
    lines = seg["lines"]
    assert len(items) == len(lines)

    comp = ep / "composition"
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for fname in ("tokens.css", "components.css", "character-rig.js", "cinema-motion.js"):
        _hardlink(COMP_DIR / fname, assets / fname)
    _hardlink(LOGO_PNG, assets / "logo-dd.png")
    master_wav = ep / "audio" / "episode-master.wav"
    _hardlink(master_wav, assets / "episode-master.wav")
    lipsync = json.loads((ep / "audio" / "lipsync.json").read_text(encoding="utf-8"))
    foley = json.loads((ep / "audio" / "foley-sync.json").read_text(encoding="utf-8"))
    words_lines = json.loads((ep / "audio" / "words.json").read_text(encoding="utf-8"))["lines"]
    with wave.open(str(master_wav), "rb") as wf:
        total_s = round(wf.getnframes() / float(wf.getframerate()), 2)

    rows = []
    for i, (ln, tm) in enumerate(zip(lines, items)):
        eo = ln.get("emotion")
        rows.append({
            "n": int(ln["n"]),
            "scene": str(ln["scene"]),
            "voice": str(ln["voice"]),
            "emotion": str(eo["emotion"]) if isinstance(eo, dict) and eo.get("emotion") else "happy",
            "text": str(ln["text"]),
            "start": round(float(tm["start_s"]), 3),
            "end": round(float(tm["end_s"]), 3),
            "words": words_lines[i] if i < len(words_lines) else [],
        })

    title = str(seg.get("title") or ep.name)
    payload = json.dumps({"title": title, "duration": total_s, "rows": rows, "foley": foley, "fps": lipsync.get("fps", 30), "mouth": lipsync.get("mouth", [])}, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="stylesheet" href="assets/tokens.css">
<link rel="stylesheet" href="assets/components.css">
<style>
  html, body {{ margin:0; padding:0; width:1920px; height:1080px; overflow:hidden; background:#0D1218; color:var(--dd-ink); font-family:var(--dd-font-body); }}
  #root {{ position:relative; width:1920px; height:1080px; overflow:hidden; background:#0D1218; }}
  #cam {{ position:absolute; inset:0; transform-origin:960px 540px; will-change:transform; }}

  /* Scene moods (oceanic palette tailored to Bermuda Triangle) */
  .bg-base {{ position:absolute; inset:-160px; background:#0D1218; }}
  .bg-mood {{ position:absolute; inset:-160px; opacity:0; }}
  #bgMyth {{ background:radial-gradient(circle at 24% 38%, rgba(253,139,3,0.30), transparent 52%), radial-gradient(circle at 82% 72%, rgba(190,82,22,0.18), transparent 48%), #15120F; }}
  #bgOcean {{ background:radial-gradient(circle at 74% 30%, rgba(3,247,253,0.24), transparent 52%), radial-gradient(circle at 18% 76%, rgba(14,120,148,0.24), transparent 50%), #0A141B; }}
  #bgSolemn {{ background:radial-gradient(circle at 50% 44%, rgba(110,132,162,0.20), transparent 55%), #0D1116; }}
  #bgDanger {{ background:radial-gradient(circle at 50% 42%, rgba(245,108,42,0.28), transparent 52%), radial-gradient(circle at 18% 80%, rgba(245,166,35,0.18), transparent 46%), #161010; }}
  .grid {{ position:absolute; inset:-160px; background-image:linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px); background-size:72px 72px; }}
  .vignette {{ position:absolute; inset:0; pointer-events:none; background:radial-gradient(ellipse at 50% 50%, transparent 56%, rgba(0,0,0,0.56) 100%); z-index:20; }}
  .flash {{ position:absolute; inset:0; pointer-events:none; z-index:40; opacity:0; background:radial-gradient(circle at 50% 48%, rgba(255,255,255,0.48), rgba(3,247,253,0.16) 45%, transparent 74%); }}

  .prog-edge {{ position:absolute; top:0; left:0; right:0; height:8px; background:rgba(255,255,255,0.12); z-index:36; }}
  .prog-edge i {{ display:block; height:100%; width:0%; background:linear-gradient(90deg, var(--dd-mito), var(--dd-dato)); }}
  .top-bar {{ position:absolute; top:32px; left:76px; right:76px; height:68px; display:flex; justify-content:space-between; align-items:center; gap:28px; z-index:30; }}
  .top-left {{ display:flex; align-items:center; gap:24px; min-width:0; }}
  .pill {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.08em; padding:9px 22px; border-radius:999px; background:rgba(12,16,22,0.92); border:2px solid var(--dd-dato); color:var(--dd-dato); white-space:nowrap; }}
  .pill.myth {{ border-color:var(--dd-mito); color:var(--dd-mito); }}
  .pill.solemn {{ border-color:#9EB3C7; color:#C9D7E3; }}
  .pill.danger {{ border-color:#F5A623; color:#F5A623; }}
  .top-title {{ margin:0; font-family:var(--dd-font-title); font-size:30px; font-weight:800; color:#FFFFFF; text-shadow:0 6px 20px rgba(0,0,0,0.65); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .logo {{ width:62px; height:62px; flex-shrink:0; }}

  .bg-word {{ position:absolute; left:50%; top:44%; transform:translate(-50%, -50%); font-family:var(--dd-font-title); font-weight:900; font-size:320px; letter-spacing:0.06em; color:rgba(255,255,255,0.036); pointer-events:none; white-space:nowrap; z-index:8; opacity:0; }}

  .fx-stage {{ position:absolute; top:128px; left:86px; right:86px; bottom:184px; display:flex; align-items:center; justify-content:center; z-index:16; }}
  .fx-stage.split-left {{ left:86px; right:690px; }}
  .fx-stage.center-band {{ left:488px; right:488px; top:148px; bottom:268px; }}
  .fx-layer {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:26px; opacity:0; pointer-events:none; }}

  .kicker {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.12em; color:#D7E2E8; background:rgba(14,18,24,0.92); border:2px solid rgba(255,255,255,0.22); padding:10px 26px; border-radius:999px; text-transform:uppercase; white-space:nowrap; }}
  .kicker.sci {{ border-color:#03F7FD; color:#03F7FD; }}
  .kicker.warn {{ border-color:#F5A623; color:#F5A623; }}
  .kicker.solemn {{ border-color:#9EB3C7; color:#C9D7E3; }}
  .kicker.danger {{ border-color:#FF681D; color:#FF681D; }}

  .stamp-big {{ font-family:var(--dd-font-mono); font-size:48px; font-weight:800; padding:16px 42px; border-radius:18px; border:6px solid #FF681D; color:#FF681D; background:rgba(14,17,22,0.96); letter-spacing:0.06em; box-shadow:0 22px 54px rgba(0,0,0,0.62); white-space:nowrap; }}
  .stamp-big.ok {{ border-color:#18A87A; color:#18A87A; font-size:40px; padding:12px 34px; }}
  .stamp-big.warn {{ border-color:#F5A623; color:#F5A623; font-size:42px; padding:14px 36px; }}
  .stamp-big.solemn {{ border-color:#9EB3C7; color:#DCE6EF; font-size:40px; padding:14px 36px; }}

  .tl-row {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:28px; width:100%; max-width:1540px; }}
  .tl-card {{ background:rgba(14,20,26,0.95); border:4px solid #FD8B03; border-radius:26px; padding:38px 30px; text-align:center; }}
  .tl-card.cyan {{ border-color:#03F7FD; }}
  .tl-card.green {{ border-color:#18A87A; }}
  .tl-card b {{ display:block; font-family:var(--dd-font-mono); font-size:50px; color:#FD8B03; margin-bottom:14px; }}
  .tl-card.cyan b {{ color:#03F7FD; }}
  .tl-card.green b {{ color:#18A87A; }}
  .tl-card span {{ font-family:var(--dd-font-title); font-size:32px; font-weight:700; color:#F2F6F7; line-height:1.22; }}

  .poll-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:36px; width:100%; max-width:1360px; }}
  .poll-card {{ background:rgba(14,20,26,0.95); border:4px solid #FD8B03; border-radius:28px; padding:42px 36px; text-align:center; }}
  .poll-card.b {{ border-color:#03F7FD; }}
  .poll-card b {{ display:block; font-family:var(--dd-font-title); font-size:90px; color:#FD8B03; line-height:1; margin-bottom:14px; }}
  .poll-card.b b {{ color:#03F7FD; }}
  .poll-card span {{ font-family:var(--dd-font-title); font-size:38px; font-weight:800; color:#FFFFFF; }}
  .poll-timer {{ width:100%; max-width:1360px; height:14px; border-radius:99px; background:rgba(255,255,255,0.12); overflow:hidden; }}
  .poll-timer i {{ display:block; height:100%; width:0%; background:linear-gradient(90deg, #FD8B03, #03F7FD); }}

  .wwf-grid {{ display:grid; grid-template-columns:1.2fr 0.8fr; gap:34px; width:100%; max-width:1580px; align-items:stretch; }}
  .panel-card {{ background:rgba(12,18,24,0.95); border:3.5px solid #03F7FD; border-radius:28px; padding:34px 40px; display:flex; flex-direction:column; justify-content:center; gap:20px; }}
  .panel-card.warn {{ border-color:#F5A623; }}
  .bar-item {{ display:flex; flex-direction:column; gap:8px; }}
  .bar-lbl {{ display:flex; justify-content:space-between; font-family:var(--dd-font-title); font-size:30px; font-weight:700; color:#F2F6F7; }}
  .bar-track {{ height:26px; border-radius:99px; background:rgba(255,255,255,0.10); overflow:hidden; }}
  .bar-fill {{ height:100%; border-radius:99px; }}
  .hero-num {{ font-family:var(--dd-font-title); font-size:108px; font-weight:900; line-height:0.95; color:#03F7FD; }}
  .hero-num.warn {{ color:#FD8B03; }}
  .hero-num.solemn {{ color:#DCE6EF; }}
  .note-txt {{ font-family:var(--dd-font-title); font-size:34px; font-weight:700; color:#DDE6EC; line-height:1.24; text-align:center; max-width:1180px; }}

  .steps-h {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:18px; width:100%; }}
  .step-h {{ background:rgba(14,20,26,0.95); border:4px solid #18A87A; border-radius:24px; padding:28px 14px; text-align:center; }}
  .step-h b {{ display:block; font-family:var(--dd-font-mono); font-size:52px; color:#18A87A; margin-bottom:8px; }}
  .step-h span {{ font-family:var(--dd-font-title); font-size:30px; font-weight:800; color:#FFFFFF; }}

  .center-card {{ background:rgba(14,20,26,0.95); border:4px solid #03F7FD; border-radius:28px; padding:42px 46px; text-align:center; width:100%; }}
  .center-card h2 {{ margin:10px 0 12px; font-family:var(--dd-font-title); font-size:44px; font-weight:800; color:#FFFFFF; }}
  .center-card p {{ margin:0; font-family:var(--dd-font-title); font-size:32px; color:#D5DFE6; line-height:1.24; }}

  .cast-cam {{ position:absolute; inset:0; z-index:15; pointer-events:none; }}
  .host-wrap {{ position:absolute; width:520px; height:565px; filter:drop-shadow(0 28px 50px rgba(0,0,0,0.62)); transform-origin:260px 282px; }}

  .cap-zone {{ position:absolute; left:86px; right:86px; bottom:42px; height:114px; z-index:32; display:flex; align-items:center; justify-content:center; }}
  .karaoke-bar {{ display:flex; align-items:center; gap:24px; background:rgba(12,16,22,0.93); border:3px solid rgba(255,255,255,0.16); border-radius:24px; padding:16px 34px; box-shadow:0 22px 54px rgba(0,0,0,0.68); max-width:1700px; box-sizing:border-box; }}
  .karaoke-bar.mito {{ border-color:rgba(253,139,3,0.68); }}
  .karaoke-bar.dato {{ border-color:rgba(3,247,253,0.60); }}
  .karaoke-bar.sad {{ border-color:rgba(158,179,199,0.78); }}
  .role-chip {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.08em; padding:8px 20px; border-radius:14px; background:rgba(3,247,253,0.14); border:2px solid var(--dd-dato); color:var(--dd-dato); white-space:nowrap; flex-shrink:0; }}
  .role-chip.mito {{ background:rgba(253,139,3,0.14); border-color:var(--dd-mito); color:var(--dd-mito); }}
  .role-chip.sad {{ background:rgba(158,179,199,0.16); border-color:#9EB3C7; color:#DCE6EF; }}
  .k-words {{ display:flex; align-items:center; gap:8px 14px; flex-wrap:nowrap; white-space:nowrap; }}
  .kw {{ font-family:var(--dd-font-title); font-size:46px; font-weight:800; line-height:1.1; color:rgba(255,255,255,0.34); display:inline-block; padding:4px 10px; border-radius:12px; }}
  .kw.past {{ color:#FFFFFF; }}
  .kw.act {{ color:#0B0E12; background:#03F7FD; transform:scale(1.07); box-shadow:0 8px 24px rgba(3,247,253,0.38); }}
  .karaoke-bar.mito .kw.act {{ background:#FD8B03; box-shadow:0 8px 24px rgba(253,139,3,0.42); }}
  .karaoke-bar.sad .kw.act {{ background:#C9D7E3; box-shadow:0 8px 24px rgba(201,215,227,0.32); }}
  .cta-bar {{ position:absolute; left:50%; transform:translateX(-50%); bottom:184px; z-index:34; font-family:var(--dd-font-mono); font-size:29px; font-weight:800; color:#0b0d10; background:var(--dd-dato); padding:15px 38px; border-radius:999px; opacity:0; white-space:nowrap; }}
</style>
</head>
<body>
<div id="root" data-composition-id="triangulo-de-las-bermudas" data-no-timeline data-width="1920" data-height="1080" data-fps="30" data-duration="{total_s}">
  <audio id="master-audio" src="assets/episode-master.wav" data-start="0" data-duration="{total_s}" data-track-index="0"></audio>
  <div id="cam">
    <div class="bg-base"></div>
    <div class="bg-mood" id="bgMyth"></div>
    <div class="bg-mood" id="bgOcean"></div>
    <div class="bg-mood" id="bgSolemn"></div>
    <div class="bg-mood" id="bgDanger"></div>
    <div class="grid" id="grid"></div>
    <div class="bg-word" id="bgWord" data-layout-ignore>MITO</div>

    <div class="fx-stage" id="fxStage">
      <!-- Map: Miami - Bermuda - Puerto Rico (unofficial myth zone) -->
      <div class="fx-layer" id="fxMapTriangle">
        <div class="kicker sci">¿Existe en los mapas oficiales?</div>
        <svg width="1360" height="480" viewBox="0 0 1360 480" style="width:100%;max-width:1360px;height:auto">
          <rect x="0" y="0" width="1360" height="480" rx="30" fill="#0B1924" stroke="#03F7FD" stroke-width="5"/>
          <circle cx="760" cy="240" r="210" fill="none" stroke="rgba(3,247,253,0.08)" stroke-width="2"/>
          <circle cx="760" cy="240" r="140" fill="none" stroke="rgba(3,247,253,0.10)" stroke-width="2"/>
          <!-- Stylized coast silhouettes -->
          <path d="M120,60 L340,60 L380,150 L360,240 L410,320 L350,350 L280,260 L200,250 L120,200 Z" fill="#203848" stroke="#4D7085" stroke-width="3"/>
          <path d="M510,415 Q680,388 860,412 L940,425 L820,445 L560,442 Z" fill="#203848" stroke="#4D7085" stroke-width="3"/>
          <!-- Myth triangle (dashed) -->
          <polygon id="triPoly" points="405,310 920,120 960,400" fill="rgba(253,139,3,0.18)" stroke="#FD8B03" stroke-width="8" stroke-dasharray="18 12" stroke-linejoin="round"/>
          <circle cx="405" cy="310" r="14" fill="#FD8B03"/><text x="380" y="302" text-anchor="end" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFE0B5">MIAMI</text>
          <circle cx="920" cy="120" r="14" fill="#FD8B03"/><text x="948" y="128" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFE0B5">BERMUDAS</text>
          <circle cx="960" cy="400" r="14" fill="#FD8B03"/><text x="988" y="408" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFE0B5">PUERTO RICO</text>
          <text data-layout-ignore x="740" y="290" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="64" fill="#FD8B03">?</text>
        </svg>
        <div class="stamp-big" id="noMapStamp">✕ SIN MAPA OFICIAL (NOAA / USCG)</div>
      </div>

      <div class="fx-layer" id="fxPoll">
        <div class="kicker warn">¿Tú qué crees?</div>
        <div class="poll-grid">
          <div class="poll-card" id="pA"><b>A</b><span>Anomalía sin explicación</span></div>
          <div class="poll-card b" id="pB"><b>B</b><span>Tráfico, clima y error humano</span></div>
        </div>
        <div class="poll-timer"><i id="pollFill"></i></div>
      </div>

      <div class="fx-layer" id="fxTimeline">
        <div class="kicker warn">Cómo nació el nombre</div>
        <div class="tl-row">
          <div class="tl-card"><b>1964</b><span>Vincent Gaddis · revista Argosy</span></div>
          <div class="tl-card cyan"><b>1974</b><span>Charles Berlitz · Atlántida y ovnis</span></div>
          <div class="tl-card green"><b>1975</b><span>Larry Kusche · revisó bitácoras reales</span></div>
        </div>
      </div>

      <!-- WWF 2013 real hotspots -->
      <div class="fx-layer" id="fxWwf">
        <div class="kicker sci">Informe WWF 2013 · 15 años de datos marítimos</div>
        <div class="wwf-grid">
          <div class="panel-card">
            <div class="bar-item"><div class="bar-lbl"><span>Mar de China Meridional / Indias</span><span>#1</span></div><div class="bar-track"><div class="bar-fill" id="w1" style="width:0%;background:#FD8B03"></div></div></div>
            <div class="bar-item"><div class="bar-lbl"><span>Mediterráneo Oriental / Mar Negro</span><span>TOP</span></div><div class="bar-track"><div class="bar-fill" id="w2" style="width:0%;background:#F5A623"></div></div></div>
            <div class="bar-item"><div class="bar-lbl"><span>Mar del Norte (&gt;120,000 tránsitos/año)</span><span>TOP</span></div><div class="bar-track"><div class="bar-fill" id="w3" style="width:0%;background:#03F7FD"></div></div></div>
          </div>
          <div class="panel-card warn" style="align-items:center;text-align:center">
            <div class="hero-num warn" style="font-size:84px">NO</div>
            <div style="font-family:var(--dd-font-title);font-size:38px;font-weight:800;color:#FFFFFF">Triángulo de las Bermudas</div>
            <div class="stamp-big ok" style="font-size:30px;padding:10px 24px">FUERA DEL TOP 10</div>
          </div>
        </div>
      </div>

      <div class="fx-layer" id="fxHighway">
        <div class="kicker sci">Cantidad total vs tasa de accidentes</div>
        <svg width="1360" height="360" viewBox="0 0 1360 360" style="width:100%;max-width:1360px;height:auto">
          <rect x="0" y="0" width="1360" height="360" rx="28" fill="#101820" stroke="#03F7FD" stroke-width="5"/>
          <rect x="60" y="100" width="1240" height="160" rx="16" fill="#232B33"/>
          <line x1="90" y1="180" x2="1270" y2="180" stroke="#D7E2E8" stroke-width="6" stroke-dasharray="36 28"/>
          <g id="carsG"></g>
          <text x="680" y="64" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="30" fill="#7BF9FF">MÁS TRÁFICO = MÁS INCIDENTES ABSOLUTOS</text>
          <text x="680" y="320" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFC06E">NO SIGNIFICA QUE EL ASFALTO ESTÉ EMBRUJADO</text>
        </svg>
      </div>

      <!-- Solemn Flight 19 radar -->
      <div class="fx-layer" id="fxFlight19">
        <div class="kicker solemn">5 de diciembre de 1945 · Expediente histórico</div>
        <svg width="1360" height="440" viewBox="0 0 1360 440" style="width:100%;max-width:1360px;height:auto">
          <rect x="0" y="0" width="1360" height="440" rx="28" fill="#0F141A" stroke="#7E93A6" stroke-width="5"/>
          <circle cx="280" cy="240" r="140" fill="none" stroke="rgba(158,179,199,0.12)" stroke-width="2"/>
          <circle cx="280" cy="240" r="280" fill="none" stroke="rgba(158,179,199,0.09)" stroke-width="2"/>
          <path id="f19Path" d="M230,270 L560,220 L740,140 L1080,190" fill="none" stroke="#9EB3C7" stroke-width="7" stroke-dasharray="14 12"/>
          <circle cx="230" cy="270" r="12" fill="#DCE6EF"/>
          <text x="230" y="320" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="26" fill="#DCE6EF">FORT LAUDERDALE</text>
          <text x="680" y="80" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#DCE6EF">5 AVIONES TBM AVENGER · 14 HOMBRES</text>
          <text x="680" y="388" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="700" font-size="28" fill="#9EB3C7">+ 1 hidroavión PBM Mariner (13 tripulantes)</text>
        </svg>
        <div class="stamp-big solemn">27 VIDAS PERDIDAS</div>
      </div>

      <!-- Solemn USS Cyclops -->
      <div class="fx-layer" id="fxCyclops">
        <div class="kicker solemn">Marzo de 1918 · Armada de EE. UU. (NHHC)</div>
        <svg width="1360" height="400" viewBox="0 0 1360 400" style="width:100%;max-width:1360px;height:auto">
          <rect x="0" y="0" width="1360" height="400" rx="28" fill="#0E1319" stroke="#7E93A6" stroke-width="5"/>
          <line x1="80" y1="290" x2="1280" y2="290" stroke="#4D6275" stroke-width="6"/>
          <!-- Clean ship silhouette -->
          <g id="shipG" transform="translate(260,120)">
            <polygon points="0,120 760,120 700,170 40,170" fill="#3B4957" stroke="#9EB3C7" stroke-width="5"/>
            <rect x="110" y="55" width="110" height="65" fill="#2A343E" stroke="#9EB3C7" stroke-width="4"/>
            <rect x="290" y="35" width="46" height="85" fill="#232B33" stroke="#9EB3C7" stroke-width="4"/>
            <rect x="400" y="75" width="210" height="45" fill="#2A343E" stroke="#9EB3C7" stroke-width="4"/>
          </g>
          <text x="680" y="76" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#DCE6EF">USS CYCLOPS (AC-4) · ~550 PIES · 306 PERSONAS</text>
          <text x="680" y="350" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="700" font-size="28" fill="#9EB3C7">Bahía (Brasil) → Barbados → Baltimore · 0 SOS · 0 restos</text>
        </svg>
        <div class="stamp-big solemn">CAUSA EXACTA DESCONOCIDA</div>
      </div>

      <!-- Draupner 1995 rogue wave -->
      <div class="fx-layer" id="fxDraupner">
        <div class="kicker sci">1 de enero de 1995 · Plataforma Draupner (Mar del Norte)</div>
        <svg width="1440" height="440" viewBox="0 0 1440 440" style="width:100%;max-width:1440px;height:auto">
          <rect x="0" y="0" width="1440" height="440" rx="28" fill="#0A1620" stroke="#03F7FD" stroke-width="5"/>
          <line x1="60" y1="310" x2="1380" y2="310" stroke="rgba(255,255,255,0.18)" stroke-width="4" stroke-dasharray="12 10"/>
          <path id="drWave" d="M60,310 Q320,270 500,310 Q660,340 720,90 Q780,340 940,310 Q1140,270 1380,310" fill="none" stroke="#03F7FD" stroke-width="11" stroke-linecap="round"/>
          <line x1="720" y1="90" x2="720" y2="310" stroke="#FD8B03" stroke-width="5" stroke-dasharray="10 8"/>
          <text x="760" y="138" font-family="IBM Plex Mono, monospace" font-weight="900" font-size="52" fill="#FD8B03">25.6 m</text>
          <text x="760" y="182" font-family="IBM Plex Mono, monospace" font-weight="700" font-size="26" fill="#FFE0B5">medidos con láser real</text>
        </svg>
      </div>

      <!-- Southampton 2018 wave tank demo -->
      <div class="fx-layer" id="fxWaveTank">
        <div class="kicker warn">Southampton 2018 · Demo en tanque para documental</div>
        <svg width="1440" height="400" viewBox="0 0 1440 400" style="width:100%;max-width:1440px;height:auto">
          <rect x="0" y="0" width="1440" height="400" rx="28" fill="#181210" stroke="#FD8B03" stroke-width="5"/>
          <path id="tankPath" d="M60,250 L1380,250" fill="none" stroke="#03F7FD" stroke-width="10"/>
          <rect x="540" y="176" width="360" height="44" rx="8" fill="#4C5B66" stroke="#FFFFFF" stroke-width="4" id="tankBoat"/>
          <text x="720" y="72" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#FFC06E">TORMENTAS CONVERGENTES → ~30 m</text>
          <text x="720" y="360" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#F2F6F7">DEMO DE INGENIERÍA ≠ PRUEBA DE QUÉ HUNDIÓ AL CYCLOPS</text>
        </svg>
      </div>

      <!-- Storms + Gulf Stream + reefs -->
      <div class="fx-layer" id="fxStorms">
        <div class="kicker danger">Tres factores reales del Atlántico occidental</div>
        <div class="tl-row">
          <div class="tl-card"><b>HURACANES</b><span>Tormentas tropicales frecuentes cada temporada</span></div>
          <div class="tl-card cyan"><b>GOLFO</b><span>Corriente rápida que cambia el mar en minutos</span></div>
          <div class="tl-card green"><b>ARRECIFES</b><span>Aguas poco profundas en el Caribe</span></div>
        </div>
      </div>

      <!-- Methane cautious card -->
      <div class="fx-layer" id="fxMethane">
        <div class="stamp-big warn">! HIPÓTESIS NO CONFIRMADA</div>
        <div class="note-txt">Las erupciones de <b>hidratos de metano</b> pueden bajar la flotabilidad en teoría, pero no hay evidencia de que causen desapariciones frecuentes.</div>
      </div>

      <!-- Compass & agonic line -->
      <div class="fx-layer" id="fxAgonic">
        <div class="kicker sci">NOAA NCEI · Declinación magnética</div>
        <svg width="1360" height="440" viewBox="0 0 1360 440" style="width:100%;max-width:1360px;height:auto">
          <rect x="0" y="0" width="1360" height="440" rx="28" fill="#0B1822" stroke="#03F7FD" stroke-width="5"/>
          <circle cx="420" cy="220" r="150" fill="#102230" stroke="#03F7FD" stroke-width="7"/>
          <text x="420" y="106" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#03F7FD">N</text>
          <g id="needleG" transform="translate(420,220)">
            <polygon points="0,-105 18,0 -18,0" fill="#FD8B03"/>
            <polygon points="0,105 18,0 -18,0" fill="#DCE6EF"/>
            <circle cx="0" cy="0" r="14" fill="#0B0E12" stroke="#FFFFFF" stroke-width="4"/>
          </g>
          <line x1="760" y1="70" x2="760" y2="370" stroke="#18A87A" stroke-width="6" stroke-dasharray="14 10"/>
          <text x="800" y="170" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="34" fill="#7DF2C7">LÍNEA AGÓNICA (0°)</text>
          <text x="800" y="222" font-family="Outfit, sans-serif" font-weight="700" font-size="30" fill="#F2F6F7">Norte magnético = Norte real</text>
          <text x="800" y="274" font-family="Outfit, sans-serif" font-weight="700" font-size="28" fill="#C9D7E3">Deriva despacio hacia el oeste.</text>
          <text x="800" y="320" font-family="Outfit, sans-serif" font-weight="700" font-size="28" fill="#FFC06E">No gira como ventilador.</text>
        </svg>
      </div>

      <!-- Duo closure cards -->
      <div class="fx-layer" id="fxSummary">
        <div class="steps-h">
          <div class="step-h"><b>01</b><span>Tráfico enorme</span></div>
          <div class="step-h"><b>02</b><span>Clima y olas</span></div>
          <div class="step-h"><b>03</b><span>Error humano</span></div>
        </div>
        <div class="stamp-big ok">✓ VERIFICADO</div>
      </div>

      <div class="fx-layer" id="fxQuestion">
        <div class="center-card" style="border-color:#F5A623">
          <div style="font-family:var(--dd-font-mono);font-size:30px;font-weight:800;color:#F5A623">TU TURNO</div>
          <h2>¿Qué caso te intrigaba más de niño?</h2>
          <p>Cuéntanos abajo en los comentarios.</p>
        </div>
      </div>

      <div class="fx-layer" id="fxCta">
        <div class="center-card">
          <div style="font-family:var(--dd-font-title);font-weight:900;font-size:74px"><span style="color:#FD8B03">D</span><span style="color:#03F7FD">D</span></div>
          <h2 id="ctaHead">Siguiente mito</h2>
          <p id="ctaSub">Pirámides de Egipto y su supuesta alineación imposible.</p>
        </div>
      </div>
    </div>

    <div class="cast-cam" id="castCam">
      <div class="host-wrap" id="hMitoWrap"><div id="hMito"></div></div>
      <div class="host-wrap" id="hDatoWrap"><div id="hDato"></div></div>
    </div>
  </div>

  <div class="vignette"></div>
  <div class="flash" id="flash"></div>
  <div class="prog-edge"><i id="progFill"></i></div>
  <div class="top-bar">
    <div class="top-left">
      <span class="pill" id="badge">DATO VS DATO</span>
      <h1 class="top-title" id="titleBox">{title}</h1>
    </div>
    <img class="logo" src="assets/logo-dd.png" alt="DD">
  </div>
  <div class="cta-bar" id="ctaBar">▶ PRÓXIMO EPISODIO: PIRÁMIDES DE EGIPTO</div>
  <div class="cap-zone" id="capZone">
    <div class="karaoke-bar dato" id="kBar">
      <span class="role-chip" id="roleTag">DATO</span>
      <div class="k-words" id="kWords"></div>
    </div>
  </div>
</div>

<script src="assets/character-rig.js"></script>
<script src="assets/cinema-motion.js"></script>
<script>
const DATA = {payload};
const CM = window.DDCinema;
const FOLEY = DATA.foley || {{}};
const el = (id) => document.getElementById(id);
const rigM = window.DDCharacterRig.mount(el('hMito'), {{ role:'mito', blinkSeed:1.3 }});
const rigD = window.DDCharacterRig.mount(el('hDato'), {{ role:'dato', blinkSeed:0.0 }});

const fxMap = {{
  mapTri: el('fxMapTriangle'), poll: el('fxPoll'), timeline: el('fxTimeline'),
  wwf: el('fxWwf'), highway: el('fxHighway'), f19: el('fxFlight19'), cyclops: el('fxCyclops'),
  draupner: el('fxDraupner'), tank: el('fxWaveTank'), storms: el('fxStorms'),
  methane: el('fxMethane'), agonic: el('fxAgonic'), summary: el('fxSummary'),
  question: el('fxQuestion'), cta: el('fxCta'),
}};

function shotForLine(n) {{
  // Greeting close-ups!
  if (n === 1) return {{ layout:'cuM', fx:null, mood:'myth', word:'MITO', badge:'MITO' }};
  if (n === 2) return {{ layout:'cuD', fx:null, mood:'ocean', word:'DATO', badge:'DATO VS DATO' }};
  // s1 hook (3..10)
  if (n === 3) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n === 4) return {{ layout:'soloD', fx:null, mood:'ocean', word:'DATO', badge:'DATO VS DATO' }};
  if (n <= 6) return {{ layout:'evidence', fx:'mapTri', mood:'ocean', word:'', badge:'MAPA OFICIAL' }};
  if (n === 7) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 9) return {{ layout:'evidence', fx:'poll', mood:'ocean', word:'', badge:'¿TÚ QUÉ CREES?' }};
  if (n === 10) return {{ layout:'soloD', fx:null, mood:'ocean', word:'DATO', badge:'DATO VS DATO' }};
  // s2 origin (11..18)
  if (n <= 12) return {{ layout:'soloD', fx:null, mood:'myth', word:'ORIGEN', badge:'ORIGEN DEL MITO' }};
  if (n <= 14) return {{ layout:'evidence', fx:'timeline', mood:'myth', word:'', badge:'ORIGEN DEL MITO' }};
  if (n === 15) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 18) return {{ layout:'evidence', fx:'timeline', mood:'ocean', word:'', badge:'EXPEDIENTE REAL' }};
  // s3 WWF & traffic (19..26)
  if (n === 19) return {{ layout:'soloD', fx:null, mood:'ocean', word:'DATO', badge:'DATO VS DATO' }};
  if (n <= 21) return {{ layout:'evidence', fx:'wwf', mood:'ocean', word:'', badge:'RANKING WWF' }};
  if (n === 22) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 24) return {{ layout:'evidence', fx:'wwf', mood:'ocean', word:'', badge:'RANKING WWF' }};
  if (n === 25) return {{ layout:'evidence', fx:'highway', mood:'ocean', word:'', badge:'TRÁFICO MARÍTIMO' }};
  if (n === 26) return {{ layout:'soloD', fx:null, mood:'ocean', word:'DATO', badge:'DATO VS DATO' }};
  // s4 Flight 19 (27..34) - solemn!
  if (n === 27) return {{ layout:'soloM', fx:null, mood:'solemn', word:'', badge:'EXPEDIENTE 1945' }};
  if (n === 28) return {{ layout:'soloD', fx:null, mood:'solemn', word:'', badge:'EXPEDIENTE 1945' }};
  if (n <= 34) return {{ layout:'evidence', fx:'f19', mood:'solemn', word:'', badge:'VUELO 19 · 1945' }};
  // s5 USS Cyclops (35..41) - solemn!
  if (n === 35) return {{ layout:'soloM', fx:null, mood:'solemn', word:'', badge:'EXPEDIENTE 1918' }};
  if (n <= 40) return {{ layout:'evidence', fx:'cyclops', mood:'solemn', word:'', badge:'USS CYCLOPS' }};
  if (n === 41) return {{ layout:'soloD', fx:null, mood:'solemn', word:'', badge:'LÍMITE REAL' }};
  // s6 Ocean physics (42..50)
  if (n === 42) return {{ layout:'soloM', fx:null, mood:'myth', word:'FÍSICA', badge:'MITO POPULAR' }};
  if (n === 43) return {{ layout:'soloD', fx:null, mood:'ocean', word:'FÍSICA', badge:'FÍSICA OCEÁNICA' }};
  if (n <= 45) return {{ layout:'evidence', fx:'draupner', mood:'ocean', word:'', badge:'OLAS VAGABUNDAS' }};
  if (n <= 48) return {{ layout:'evidence', fx:'tank', mood:'danger', word:'', badge:'DEMO TANQUE 2018' }};
  if (n === 49) return {{ layout:'evidence', fx:'storms', mood:'danger', word:'', badge:'CLIMA EXTREMO' }};
  if (n === 50) return {{ layout:'evidence', fx:'methane', mood:'danger', word:'', badge:'CON MATIZ' }};
  // s7 Compass & agonic line (51..56)
  if (n === 51) return {{ layout:'soloM', fx:null, mood:'myth', word:'BRÚJULA', badge:'MITO POPULAR' }};
  if (n <= 56) return {{ layout:'evidence', fx:'agonic', mood:'ocean', word:'', badge:'LÍNEA AGÓNICA' }};
  // cta1 (57)
  if (n === 57) return {{ layout:'duo', fx:'cta', mood:'ocean', word:'', badge:'SUSCRÍBETE' }};
  // s8 closure (58..63)
  if (n <= 61) return {{ layout:'duo', fx:'summary', mood:'ocean', word:'', badge:'VERIFICADO' }};
  if (n === 62) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n === 63) return {{ layout:'duo', fx:'question', mood:'ocean', word:'', badge:'TU TURNO' }};
  return {{ layout:'duo', fx:'cta', mood:'ocean', word:'', badge:'SIGUE AL CANAL' }};
}}

const CHUNK_CACHE = DATA.rows.map(r => {{
  const ws = r.words && r.words.length ? r.words : r.text.split(/\\s+/).map((w,i,a)=>({{w,s:r.start+i*(r.end-r.start)/a.length,e:r.start+(i+1)*(r.end-r.start)/a.length}}));
  const chunks = []; let cur = [];
  for (let i=0; i<ws.length; i++) {{
    cur.push(ws[i]);
    const chars = cur.reduce((a,x)=>a+x.w.length+1,0);
    if (cur.length>=6 || chars>=40 || (cur.length>=4 && /[.,!?;:]$/.test(ws[i].w)) || i===ws.length-1) {{
      chunks.push({{words:cur, s:cur[0].s, e:cur[cur.length-1].e}}); cur=[];
    }}
  }}
  return chunks;
}});
let lastKey='', lastWi=-2;
function renderKaraoke(idx, row, t, isMito, emo) {{
  const chunks = CHUNK_CACHE[idx]||[]; if (!chunks.length) return;
  let ci = chunks.findIndex(c=>t<c.e+0.08); if (ci<0) ci=chunks.length-1;
  const ch = chunks[ci];
  let wi = ch.words.findIndex(w=>t>=w.s-0.03 && t<w.e+0.03);
  if (wi<0) wi = t>=ch.e ? ch.words.length : -1;
  const key = `${{idx}}-${{ci}}`;
  const isSad = (emo==='sad' || row.scene==='s4' || row.scene==='s5');
  el('kBar').className = 'karaoke-bar ' + (isSad?'sad':isMito?'mito':'dato');
  el('roleTag').className = 'role-chip ' + (isSad?'sad':isMito?'mito':'');
  el('roleTag').textContent = isSad ? 'EXPEDIENTE' : isMito ? 'MITO' : 'DATO';
  if (key!==lastKey || wi!==lastWi) {{
    lastKey=key; lastWi=wi;
    el('kWords').innerHTML = ch.words.map((w,i)=>`<span class="${{i<wi?'kw past':i===wi?'kw act':'kw'}}">${{w.w.replace(/</g,'&lt;')}}</span>`).join('');
  }}
  CM.applyTransform(el('kBar'), CM.enterStyle(t, Math.max(row.start, ch.s-0.04), 0.14, {{fromY:12,fromScale:0.97,back:true}}));
}}

function moodVec(m) {{ return m==='myth'?[1,0,0,0]:m==='ocean'?[0,1,0,0]:m==='solemn'?[0,0,1,0]:[0,0,0,1]; }}
function mouthAt(t) {{ const a=DATA.mouth||[]; return a.length?(a[Math.max(0,Math.min(a.length-1,Math.floor(t*(DATA.fps||30))))]||0):0; }}

function renderAt(t) {{
  const prog = CM.clamp01(t / Math.max(0.1, DATA.duration));
  el('progFill').style.width = `${{(prog*100).toFixed(1)}}%`;
  let idx = DATA.rows.findIndex(r=>t<r.end+0.36); if (idx<0) idx=DATA.rows.length-1;
  const row = DATA.rows[idx], prev = idx>0?DATA.rows[idx-1]:row;
  const lt = Math.max(0, t-row.start);
  const pl = shotForLine(row.n), plPrev = shotForLine(prev.n);
  const isMito = row.voice==='dialogue', emo = row.emotion||'happy', mVal = mouthAt(t);

  const mt=moodVec(pl.mood), mp=moodVec(plPrev.mood), mix=CM.easeOutCubic(Math.min(1,lt/0.5));
  el('bgMyth').style.opacity=CM.lerp(mp[0],mt[0],mix).toFixed(3);
  el('bgOcean').style.opacity=CM.lerp(mp[1],mt[1],mix).toFixed(3);
  el('bgSolemn').style.opacity=CM.lerp(mp[2],mt[2],mix).toFixed(3);
  el('bgDanger').style.opacity=CM.lerp(mp[3],mt[3],mix).toFixed(3);

  if (pl.word) {{ el('bgWord').textContent=pl.word; el('bgWord').style.opacity='1'; }}
  else {{ el('bgWord').style.opacity='0'; }}

  const sk1=CM.hitShake(t, FOLEY.wave1 && FOLEY.wave1.at_s, 1.4, 14);
  const sk2=CM.hitShake(t, FOLEY.wave2 && FOLEY.wave2.at_s, 1.8, 16);
  const skW=CM.hitShake(t, FOLEY.wwf_hit && FOLEY.wwf_hit.at_s, 0.45, 14);
  const sx=sk1.x+sk2.x+skW.x, sy=sk1.y+sk2.y+skW.y;
  el('cam').style.transform=`translate3d(${{sx.toFixed(1)}}px,${{sy.toFixed(1)}}px,0) scale(${{(1.008+Math.sin(t*0.55)*0.005).toFixed(4)}})`;
  el('flash').style.opacity=Math.max(sk1.env*0.35, skW.env*0.4).toFixed(2);

  const lay = pl.layout;
  el('fxStage').className = lay==='duo' ? 'fx-stage center-band' : 'fx-stage';
  if (lay==='evidence') {{ el('castCam').style.opacity='0'; }}
  else if (lay==='cuM') {{
    el('castCam').style.opacity='1'; el('hMitoWrap').style.left='700px'; el('hMitoWrap').style.top='244px';
    el('hMitoWrap').style.opacity='1'; el('hMitoWrap').style.transform=`scale(${{CM.lerp(1.20,1.38,CM.easeOutCubic(Math.min(1,lt/0.25))).toFixed(3)}})`; el('hDatoWrap').style.opacity='0';
  }} else if (lay==='cuD') {{
    el('castCam').style.opacity='1'; el('hDatoWrap').style.left='700px'; el('hDatoWrap').style.top='244px';
    el('hDatoWrap').style.opacity='1'; el('hDatoWrap').style.transform=`scale(${{CM.lerp(1.20,1.38,CM.easeOutCubic(Math.min(1,lt/0.25))).toFixed(3)}})`; el('hMitoWrap').style.opacity='0';
  }} else if (lay==='soloM') {{
    el('castCam').style.opacity='1'; el('hMitoWrap').style.left='700px'; el('hMitoWrap').style.top='188px';
    el('hMitoWrap').style.opacity='1'; el('hMitoWrap').style.transform='scale(1.22)'; el('hDatoWrap').style.opacity='0';
  }} else if (lay==='soloD') {{
    el('castCam').style.opacity='1'; el('hDatoWrap').style.left='700px'; el('hDatoWrap').style.top='188px';
    el('hDatoWrap').style.opacity='1'; el('hDatoWrap').style.transform='scale(1.22)'; el('hMitoWrap').style.opacity='0';
  }} else {{
    el('castCam').style.opacity='1';
    el('hMitoWrap').style.left='-14px'; el('hMitoWrap').style.top='222px'; el('hMitoWrap').style.opacity='1'; el('hMitoWrap').style.transform='scale(0.76)';
    el('hDatoWrap').style.left='1414px'; el('hDatoWrap').style.top='222px'; el('hDatoWrap').style.opacity='1'; el('hDatoWrap').style.transform='scale(0.76)';
  }}

  window.DDCharacterRig.setState(rigM, {{ t, emotion:isMito?emo:(lay==='duo'?'happy':'surprised'), speaking:isMito, mouth:isMito?mVal:0, gesture:lay==='duo'?'cheer':(isMito?'point':'idle') }});
  window.DDCharacterRig.setState(rigD, {{ t, emotion:!isMito?emo:'surprised', speaking:!isMito, mouth:!isMito?mVal:0, gesture:lay==='duo'?'cheer':(!isMito?((emo==='calm'||emo==='sad')?'idle':'point'):'think') }});

  Object.entries(fxMap).forEach(([k, node]) => {{
    if (k===pl.fx) {{
      node.style.opacity='1';
      if (plPrev.fx!==pl.fx) CM.applyTransform(node, CM.enterStyle(t, row.start, 0.24, {{fromY:26,fromScale:0.95,back:true}}));
      else node.style.transform='none';
    }} else node.style.opacity='0';
  }});

  if (pl.fx==='mapTri') CM.applyTransform(el('noMapStamp'), row.n>=6 ? CM.stampPop(t, DATA.rows[5].start+0.2, 0.22) : {{opacity:0,transform:'scale(1.3)'}});
  else if (pl.fx==='poll') {{
    const ps=DATA.rows[7].start, pe=DATA.rows[8].end;
    el('pollFill').style.width=`${{(CM.clamp01((t-ps)/Math.max(1,pe-ps))*100).toFixed(1)}}%`;
  }} else if (pl.fx==='wwf') {{
    const wp=CM.easeOutCubic(CM.clamp01((t-DATA.rows[19].start)/1.2));
    el('w1').style.width=`${{(96*wp).toFixed(1)}}%`; el('w2').style.width=`${{(78*wp).toFixed(1)}}%`; el('w3').style.width=`${{(68*wp).toFixed(1)}}%`;
  }} else if (pl.fx==='highway') {{
    let cs=''; for (let i=0;i<7;i++) {{
      const x=90+((i*190+t*220)%1180); const y=i%2===0?124:204; const c=i%3===0?'#03F7FD':i%3===1?'#FD8B03':'#E8F4F6';
      cs+=`<rect x="${{x.toFixed(1)}}" y="${{y}}" width="78" height="32" rx="8" fill="${{c}}"/>`;
    }}
    el('carsG').innerHTML=cs;
  }} else if (pl.fx==='tank') {{
    const pts=[]; for (let x=60;x<=1380;x+=20) {{ const u=(x-60)/1320; const y=250-Math.exp(-Math.pow((u-0.5)*5,2))*120*Math.sin(t*4)*Math.sin(t*4)-Math.sin(u*16-t*6)*20; pts.push(`${{x}},${{y.toFixed(1)}}`); }}
    el('tankPath').setAttribute('d', 'M'+pts.join(' L'));
    el('tankBoat').setAttribute('transform', `rotate(${{(Math.sin(t*3.8)*10).toFixed(1)}} 720 198)`);
  }} else if (pl.fx==='agonic') {{
    el('needleG').setAttribute('transform', `translate(420,220) rotate(${{(Math.sin(t*0.9)*12).toFixed(1)}})`);
  }} else if (pl.fx==='cta') {{
    el('ctaHead').textContent = row.n===57 ? '¿Te está gustando?' : 'Siguiente mito';
    el('ctaSub').textContent = row.n===57 ? 'Suscríbete a Dato vs Dato para el próximo.' : 'Pirámides de Egipto y su supuesta alineación imposible.';
  }}

  el('badge').className = 'pill ' + (pl.mood==='myth'?'myth':pl.mood==='solemn'?'solemn':pl.mood==='danger'?'danger':'');
  el('badge').textContent = pl.badge;
  el('ctaBar').style.opacity = row.n===64 ? '1' : '0';
  renderKaraoke(idx, row, t, isMito, emo);
}}

window.addEventListener('hf-seek', (e) => renderAt(e.detail.time));
renderAt(0);
window.__hf = window.__hf || {{}};
window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady['triangulo-de-las-bermudas'] = Promise.resolve(true);
</script>
</body>
</html>
"""
    out = comp / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"WROTE EP2 v3 16:9 {out} ({len(rows)} lines, {total_s}s)")
    return out


if __name__ == "__main__":
    build_ep2()

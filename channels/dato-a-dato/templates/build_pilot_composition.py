#!/usr/bin/env python3
"""Generate the TRUE native 1920x1080@30fps HyperFrames v3 Pilot #1 composition.

Exact visual language approved in `short-1-16x9-delivery.mp4` across all 107 lines (8:30):
  - Slim top broadcast bar (dynamic pill + single-line title + circular DD logo).
  - Faint giant watermark (`MITO`, `DATO`, `FÍSICA`, `ALERTA`, `ORIGEN`, `PRUEBA`)
    on `soloM` / `soloD` cuts (`data-layout-ignore`).
  - Per-line dynamic §5 staging (NEVER static hosts on both sides across s1..s7):
      * `soloM` / `soloD`: large centered single host with mood backdrop.
      * `splitM` / `splitD`: 2-column split (visual prop left, single host right).
      * `evidence`: full-screen panoramic card/diagram (hosts hidden).
      * `duo`: flanking MITO/DATO ONLY on `s8` closure, viewer question, and CTAs.
  - Zero debug overlays, zero recycled v1 `dd-evidence-plate` wireframes, zero floating cube figures.
  - Single-line widescreen kinetic karaoke bar (`audio/words.json`).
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


def build_episode(episode_dir: Path) -> Path:
    ep = episode_dir.resolve()
    seg = yaml.safe_load((ep / "segmented.yaml").read_text(encoding="utf-8"))
    timings = json.loads((ep / "audio" / "timings.json").read_text(encoding="utf-8"))
    items = timings["items"]
    lines = seg["lines"]
    assert len(items) == len(lines), f"mismatch: {len(items)} timings vs {len(lines)} lines"

    comp = ep / "composition"
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for fname in ("tokens.css", "components.css", "character-rig.js", "cinema-motion.js"):
        _hardlink(COMP_DIR / fname, assets / fname)
    _hardlink(LOGO_PNG, assets / "logo-dd.png")
    for org_svg in ("usgs.svg", "fema.svg"):
        sp = ORGS_DIR / org_svg
        if sp.is_file():
            _hardlink(sp, assets / "orgs" / org_svg)

    master_wav = ep / "audio" / "episode-master.wav"
    _hardlink(master_wav, assets / "episode-master.wav")
    lipsync = json.loads((ep / "audio" / "lipsync.json").read_text(encoding="utf-8"))
    foley_p = ep / "audio" / "foley-sync.json"
    foley = json.loads(foley_p.read_text(encoding="utf-8")) if foley_p.is_file() else {}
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
            "cta": ln.get("cta"),
            "start": round(float(tm["start_s"]), 3),
            "end": round(float(tm["end_s"]), 3),
            "words": words_lines[i] if i < len(words_lines) else [],
        })

    title = str(seg.get("title") or ep.name)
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
  html, body {{ margin:0; padding:0; width:1920px; height:1080px; overflow:hidden; background:#0E1217; color:var(--dd-ink); font-family:var(--dd-font-body); }}
  #root {{ position:relative; width:1920px; height:1080px; overflow:hidden; background:#0E1217; }}
  #cam {{ position:absolute; inset:0; transform-origin:960px 540px; will-change:transform; }}

  /* Scene-mood ambient backdrops (exact v3 approved palette) */
  .bg-base {{ position:absolute; inset:-160px; background:#10141A; }}
  .bg-mood {{ position:absolute; inset:-160px; opacity:0; }}
  #bgMyth {{ background:radial-gradient(circle at 24% 38%, rgba(253,139,3,0.32), transparent 52%), radial-gradient(circle at 82% 70%, rgba(214,88,18,0.18), transparent 48%), #151210; }}
  #bgScience {{ background:radial-gradient(circle at 74% 32%, rgba(3,247,253,0.26), transparent 52%), radial-gradient(circle at 18% 72%, rgba(24,168,122,0.16), transparent 48%), #0D1419; }}
  #bgDanger {{ background:radial-gradient(circle at 50% 42%, rgba(245,92,48,0.30), transparent 52%), radial-gradient(circle at 16% 80%, rgba(245,166,35,0.20), transparent 46%), #181010; }}
  .grid {{ position:absolute; inset:-160px; background-image:linear-gradient(rgba(255,255,255,0.032) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.032) 1px, transparent 1px); background-size:72px 72px; }}
  .vignette {{ position:absolute; inset:0; pointer-events:none; background:radial-gradient(ellipse at 50% 50%, transparent 56%, rgba(0,0,0,0.56) 100%); z-index:20; }}
  .flash {{ position:absolute; inset:0; pointer-events:none; z-index:40; opacity:0; background:radial-gradient(circle at 50% 48%, rgba(255,255,255,0.54), rgba(253,139,3,0.14) 45%, transparent 74%); }}

  /* Slim single-row broadcast top bar (exact v3) */
  .prog-edge {{ position:absolute; top:0; left:0; right:0; height:8px; background:rgba(255,255,255,0.12); z-index:36; }}
  .prog-edge i {{ display:block; height:100%; width:0%; background:linear-gradient(90deg, var(--dd-mito), var(--dd-dato)); }}
  .top-bar {{ position:absolute; top:32px; left:76px; right:76px; height:68px; display:flex; justify-content:space-between; align-items:center; gap:28px; z-index:30; }}
  .top-left {{ display:flex; align-items:center; gap:24px; min-width:0; }}
  .pill {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.08em; padding:9px 22px; border-radius:999px; background:rgba(14,18,24,0.92); border:2px solid var(--dd-dato); color:var(--dd-dato); white-space:nowrap; }}
  .pill.myth {{ border-color:var(--dd-mito); color:var(--dd-mito); }}
  .pill.danger {{ border-color:#F5A623; color:#F5A623; }}
  .top-title {{ margin:0; font-family:var(--dd-font-title); font-size:36px; font-weight:800; color:#FFFFFF; text-shadow:0 6px 20px rgba(0,0,0,0.65); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .logo {{ width:62px; height:62px; flex-shrink:0; }}

  /* Giant faint watermark behind solo cuts */
  .bg-word {{ position:absolute; left:50%; top:44%; transform:translate(-50%, -50%); font-family:var(--dd-font-title); font-weight:900; font-size:340px; letter-spacing:0.06em; color:rgba(255,255,255,0.035); pointer-events:none; user-select:none; white-space:nowrap; z-index:8; opacity:0; }}

  /* Native 16:9 FX stage (full-screen evidence / left split / center duo) */
  .fx-stage {{ position:absolute; top:128px; left:86px; right:86px; bottom:184px; display:flex; align-items:center; justify-content:center; z-index:16; }}
  .fx-stage.split-left {{ left:86px; right:690px; }}
  .fx-stage.center-band {{ left:488px; right:488px; top:148px; bottom:268px; }}
  .fx-layer {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:26px; opacity:0; pointer-events:none; }}

  .kicker {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.12em; color:#D7E2E8; background:rgba(16,20,26,0.92); border:2px solid rgba(255,255,255,0.22); padding:10px 26px; border-radius:999px; text-transform:uppercase; white-space:nowrap; }}
  .kicker.warn {{ border-color:#F5A623; color:#F5A623; }}
  .kicker.sci {{ border-color:#03F7FD; color:#03F7FD; }}
  .kicker.danger {{ border-color:#FF681D; color:#FF681D; }}

  .stamp-big {{ font-family:var(--dd-font-mono); font-size:52px; font-weight:800; padding:16px 44px; border-radius:18px; border:6px solid #FF681D; color:#FF681D; background:rgba(14,17,22,0.96); letter-spacing:0.06em; box-shadow:0 22px 54px rgba(0,0,0,0.62); text-align:center; white-space:nowrap; }}
  .stamp-big.ok {{ border-color:#18A87A; color:#18A87A; font-size:40px; padding:12px 34px; }}
  .stamp-big.warn {{ border-color:#F5A623; color:#F5A623; font-size:44px; padding:14px 36px; }}

  .org-row {{ display:flex; gap:36px; width:100%; justify-content:center; align-items:center; }}
  .org-plate {{ background:#F6F8F9; border-radius:26px; padding:30px 48px; display:flex; align-items:center; justify-content:center; box-shadow:0 26px 60px rgba(0,0,0,0.58); height:180px; width:420px; box-sizing:border-box; }}
  .org-plate img {{ height:98px; width:auto; max-width:340px; display:block; }}
  .org-plate.neutral {{ background:rgba(24,29,36,0.96); border:4px solid #D3DDE3; color:#F4F7F9; font-family:var(--dd-font-title); font-weight:800; font-size:52px; text-align:center; width:auto; min-width:380px; }}
  .org-plate.eca {{ border-color:#F5A623; color:#FFD079; font-size:40px; min-width:560px; }}

  .poll-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:36px; width:100%; max-width:1360px; }}
  .poll-card {{ background:rgba(16,22,28,0.95); border:4px solid #03F7FD; border-radius:28px; padding:42px 38px; text-align:center; box-shadow:0 22px 54px rgba(0,0,0,0.55); }}
  .poll-card.b {{ border-color:#FD8B03; }}
  .poll-card b {{ display:block; font-family:var(--dd-font-title); font-size:92px; color:#03F7FD; line-height:1; margin-bottom:16px; }}
  .poll-card.b b {{ color:#FD8B03; }}
  .poll-card span {{ font-family:var(--dd-font-title); font-size:40px; font-weight:800; color:#FFFFFF; }}
  .poll-timer {{ width:100%; max-width:1360px; height:14px; border-radius:99px; background:rgba(255,255,255,0.12); overflow:hidden; }}
  .poll-timer i {{ display:block; height:100%; width:0%; background:linear-gradient(90deg, #03F7FD, #FD8B03); }}

  .tl-row {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:30px; width:100%; max-width:1520px; }}
  .tl-card {{ background:rgba(16,22,28,0.95); border:4px solid #FD8B03; border-radius:26px; padding:38px 32px; text-align:center; }}
  .tl-card.cyan {{ border-color:#03F7FD; }}
  .tl-card.green {{ border-color:#18A87A; }}
  .tl-card b {{ display:block; font-family:var(--dd-font-mono); font-size:48px; color:#FD8B03; margin-bottom:14px; }}
  .tl-card.cyan b {{ color:#03F7FD; }}
  .tl-card.green b {{ color:#18A87A; }}
  .tl-card span {{ font-family:var(--dd-font-title); font-size:34px; font-weight:700; color:#F2F6F7; line-height:1.2; }}

  .wave-card {{ width:100%; max-width:1580px; background:#0E151C; border:5px solid #FD8B03; border-radius:28px; overflow:hidden; box-shadow:0 26px 64px rgba(0,0,0,0.62); }}
  .wave-card.cyan {{ border-color:#03F7FD; }}
  .wave-hdr {{ display:flex; justify-content:space-between; align-items:center; padding:20px 38px; background:rgba(253,139,3,0.14); border-bottom:3px solid rgba(253,139,3,0.45); font-family:var(--dd-font-mono); font-size:32px; font-weight:800; color:#FD8B03; letter-spacing:0.08em; }}
  .wave-hdr.cyan {{ background:rgba(3,247,253,0.12); border-bottom-color:rgba(3,247,253,0.45); color:#03F7FD; }}
  .wave-hdr span {{ color:#F3F6F8; font-size:28px; }}
  .wave-sub {{ padding:16px 38px 22px; text-align:center; font-family:var(--dd-font-title); font-size:34px; font-weight:700; color:#F3F6F8; }}

  .stats-grid {{ display:grid; grid-template-columns:1fr 1fr; gap:34px; width:100%; max-width:1560px; }}
  .fx-stage.split-left .stats-grid {{ grid-template-columns:1fr; gap:22px; }}
  .stat-card {{ background:rgba(16,22,28,0.95); border:3px solid var(--dd-border-strong); border-radius:28px; padding:38px 42px; box-shadow:0 22px 54px rgba(0,0,0,0.55); display:flex; flex-direction:column; gap:18px; }}
  .fx-stage.split-left .stat-card {{ padding:24px 30px; gap:12px; }}
  .stat-num {{ font-family:var(--dd-font-title); font-size:120px; font-weight:900; line-height:0.92; color:#03F7FD; }}
  .fx-stage.split-left .stat-num {{ font-size:74px; }}
  .stat-num.green {{ color:#18A87A; }}
  .stat-num.warn {{ color:#FD8B03; }}
  .stat-num.red {{ color:#F5A623; }}
  .stat-desc {{ font-family:var(--dd-font-title); font-size:36px; font-weight:700; color:#F2F6F7; line-height:1.18; }}
  .fx-stage.split-left .stat-desc {{ font-size:28px; }}
  .bar-track {{ height:32px; border-radius:99px; background:rgba(255,255,255,0.10); overflow:hidden; }}
  .fx-stage.split-left .bar-track {{ height:22px; }}
  .bar-fill {{ height:100%; border-radius:99px; }}
  .leves-pill {{ font-family:var(--dd-font-mono); font-size:30px; font-weight:800; color:#0b0d10; background:#18A87A; padding:13px 34px; border-radius:999px; white-space:nowrap; }}

  .adobe-split {{ display:flex; align-items:center; justify-content:center; gap:56px; width:100%; max-width:1620px; }}
  .adobe-copy {{ display:flex; flex-direction:column; align-items:flex-start; gap:26px; max-width:620px; }}
  .adobe-caption {{ font-family:var(--dd-font-title); font-size:44px; line-height:1.22; color:#F6F8F9; font-weight:700; }}
  .adobe-caption b {{ color:#F5A623; }}

  .steps-h {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:18px; width:100%; }}
  .step-h {{ background:rgba(16,22,28,0.95); border:4px solid #18A87A; border-radius:24px; padding:30px 14px; text-align:center; box-shadow:0 20px 44px rgba(0,0,0,0.52); }}
  .step-h b {{ display:block; font-family:var(--dd-font-mono); font-size:56px; color:#18A87A; margin-bottom:8px; }}
  .step-h span {{ font-family:var(--dd-font-title); font-size:32px; font-weight:800; color:#FFFFFF; }}

  .center-card {{ background:rgba(16,22,28,0.95); border:4px solid #03F7FD; border-radius:28px; padding:44px 48px; text-align:center; width:100%; box-shadow:0 22px 54px rgba(0,0,0,0.56); }}
  .center-card h2 {{ margin:10px 0 12px; font-family:var(--dd-font-title); font-size:44px; font-weight:800; color:#FFFFFF; }}
  .center-card p {{ margin:0; font-family:var(--dd-font-title); font-size:32px; color:#D5DFE6; line-height:1.24; }}

  /* Hosts layer (exact v3 proportions) */
  .cast-cam {{ position:absolute; inset:0; z-index:15; pointer-events:none; }}
  .host-wrap {{ position:absolute; width:520px; height:565px; filter:drop-shadow(0 28px 50px rgba(0,0,0,0.62)); transform-origin:260px 282px; }}

  /* Single-line widescreen kinetic karaoke bar (exact v3) */
  .cap-zone {{ position:absolute; left:86px; right:86px; bottom:42px; height:114px; z-index:32; display:flex; align-items:center; justify-content:center; }}
  .karaoke-bar {{ display:flex; align-items:center; gap:24px; background:rgba(12,16,22,0.93); border:3px solid rgba(255,255,255,0.16); border-radius:24px; padding:16px 34px; box-shadow:0 22px 54px rgba(0,0,0,0.68); max-width:1700px; box-sizing:border-box; }}
  .karaoke-bar.mito {{ border-color:rgba(253,139,3,0.68); }}
  .karaoke-bar.dato {{ border-color:rgba(3,247,253,0.60); }}
  .karaoke-bar.sad {{ border-color:rgba(245,166,35,0.78); }}
  .role-chip {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.08em; padding:8px 20px; border-radius:14px; background:rgba(3,247,253,0.14); border:2px solid var(--dd-dato); color:var(--dd-dato); white-space:nowrap; flex-shrink:0; }}
  .role-chip.mito {{ background:rgba(253,139,3,0.14); border-color:var(--dd-mito); color:var(--dd-mito); }}
  .role-chip.sad {{ background:rgba(245,166,35,0.14); border-color:#F5A623; color:#F5A623; }}
  .k-words {{ display:flex; align-items:center; gap:8px 14px; flex-wrap:nowrap; white-space:nowrap; }}
  .kw {{ font-family:var(--dd-font-title); font-size:46px; font-weight:800; line-height:1.1; color:rgba(255,255,255,0.34); display:inline-block; padding:4px 10px; border-radius:12px; }}
  .kw.past {{ color:#FFFFFF; }}
  .kw.act {{ color:#0B0E12; background:#03F7FD; transform:scale(1.07); box-shadow:0 8px 24px rgba(3,247,253,0.38); }}
  .karaoke-bar.mito .kw.act {{ background:#FD8B03; box-shadow:0 8px 24px rgba(253,139,3,0.42); }}
  .karaoke-bar.sad .kw.act {{ background:#F5A623; box-shadow:0 8px 24px rgba(245,166,35,0.42); }}

  .cta-bar {{ position:absolute; left:50%; transform:translateX(-50%); bottom:184px; z-index:34; text-align:center; font-family:var(--dd-font-mono); font-size:29px; font-weight:800; color:#0b0d10; background:var(--dd-dato); padding:15px 38px; border-radius:999px; opacity:0; white-space:nowrap; box-shadow:0 18px 44px rgba(3,247,253,0.30); }}
</style>
</head>
<body>
<div id="root" data-composition-id="{ep.name}" data-no-timeline data-width="1920" data-height="1080" data-fps="30" data-duration="{total_s}">
  <audio id="master-audio" src="assets/episode-master.wav" data-start="0" data-duration="{total_s}" data-track-index="0"></audio>
  <div id="cam">
    <div class="bg-base"></div>
    <div class="bg-mood" id="bgMyth"></div>
    <div class="bg-mood" id="bgScience"></div>
    <div class="bg-mood" id="bgDanger"></div>
    <div class="grid" id="grid"></div>
    <div class="bg-word" id="bgWord" data-layout-ignore>MITO</div>

    <div class="fx-stage" id="fxStage">
      <!-- Official agencies row -->
      <div class="fx-layer" id="fxLogos">
        <div class="kicker sci">¿Qué dicen los organismos oficiales?</div>
        <div class="org-row">
          <div class="org-plate" id="lgUsgs"><img src="assets/orgs/usgs.svg" alt="USGS"></div>
          <div class="org-plate" id="lgFema"><img src="assets/orgs/fema.svg" alt="FEMA"></div>
          <div class="org-plate neutral" id="lgRed">Cruz Roja</div>
        </div>
        <div class="stamp-big" id="logoStamp">✕ DESCARTADO</div>
      </div>

      <!-- Interactive A/B poll -->
      <div class="fx-layer" id="fxPoll">
        <div class="kicker warn">¿Tú qué crees?</div>
        <div class="poll-grid">
          <div class="poll-card" id="pOptA"><b>A</b><span>Bajo una mesa firme</span></div>
          <div class="poll-card b" id="pOptB"><b>B</b><span>En el suelo junto al sofá</span></div>
        </div>
        <div class="poll-timer"><i id="pollFill"></i></div>
      </div>

      <!-- Origin timeline -->
      <div class="fx-layer" id="fxTimeline">
        <div class="kicker sci">¿De dónde salió la idea?</div>
        <div class="tl-row">
          <div class="tl-card" id="tl1"><b>FIN 90s</b><span>Doug Copp / ARTI · cadenas de correo</span></div>
          <div class="tl-card cyan" id="tl2"><b>2000s</b><span>Rechazo de USGS, FEMA y Cruz Roja</span></div>
          <div class="tl-card green" id="tl3"><b>HOY</b><span>Sigue circulando en redes sociales</span></div>
        </div>
      </div>

      <!-- Myth straight-drop diagram -->
      <div class="fx-layer" id="fxMyth">
        <svg width="1040" height="470" viewBox="0 0 1040 470" style="width:100%;max-width:1040px;height:auto">
          <rect x="0" y="0" width="1040" height="470" rx="30" fill="rgba(22,18,15,0.92)" stroke="#FD8B03" stroke-width="6"/>
          <text x="520" y="56" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#FFC06E">LA IDEA DEL MITO</text>
          <g id="roofDropG">
            <rect x="100" y="88" width="840" height="46" rx="10" fill="#5B493D" stroke="#0B0E12" stroke-width="7"/>
            <path d="M270,150 V220 M520,150 V220 M770,150 V220" stroke="#FD8B03" stroke-width="9" stroke-linecap="round"/>
            <polygon points="252,212 288,212 270,242" fill="#FD8B03"/>
            <polygon points="502,212 538,212 520,242" fill="#FD8B03"/>
            <polygon points="752,212 788,212 770,242" fill="#FD8B03"/>
          </g>
          <line x1="90" y1="406" x2="950" y2="406" stroke="#7A8994" stroke-width="10" stroke-linecap="round"/>
          <polygon points="230,400 500,400 500,226" fill="rgba(253,139,3,0.34)" stroke="#FD8B03" stroke-width="8" stroke-linejoin="round"/>
          <text data-layout-ignore x="415" y="356" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="56" fill="#FD8B03">?</text>
          <rect x="524" y="264" width="320" height="134" rx="22" fill="#4C3B32" stroke="#0B0E12" stroke-width="8"/>
          <rect x="546" y="320" width="276" height="70" rx="16" fill="#765949" stroke="#0B0E12" stroke-width="7"/>
        </svg>
      </div>

      <!-- P-wave compression pulses -->
      <div class="fx-layer" id="fxWaveP">
        <div class="wave-card cyan">
          <div class="wave-hdr cyan">ONDA P <span>5–8 KM/S · PRIMERA</span></div>
          <svg width="1580" height="360" viewBox="0 0 1580 360" style="display:block;width:100%;height:auto">
            <line x1="56" y1="168" x2="1524" y2="168" stroke="rgba(255,255,255,0.16)" stroke-width="3" stroke-dasharray="12 12"/>
            <g id="pPulses"></g>
            <text x="790" y="320" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#7BF9FF">COMPRESIÓN RÁPIDA · POCO DAÑO</text>
          </svg>
        </div>
      </div>

      <!-- P vs S speed race -->
      <div class="fx-layer" id="fxRace">
        <div class="kicker sci">Velocidad dentro de la corteza</div>
        <div class="stats-grid">
          <div class="stat-card"><div class="stat-num">5–8</div><div class="stat-desc">km/s · Onda P llega primero</div><div class="bar-track"><div class="bar-fill" id="rP" style="width:0%;background:#03F7FD"></div></div></div>
          <div class="stat-card"><div class="stat-num warn">3–5</div><div class="stat-desc">km/s · Onda S sacude fuerte</div><div class="bar-track"><div class="bar-fill" id="rS" style="width:0%;background:#FD8B03"></div></div></div>
        </div>
      </div>

      <!-- Ultra-wide S-wave monitor -->
      <div class="fx-layer" id="fxWaveS">
        <div class="wave-card">
          <div class="wave-hdr">ONDA S <span>SACUDIDA LATERAL</span></div>
          <svg width="1580" height="380" viewBox="0 0 1580 380" style="display:block;width:100%;height:auto">
            <line x1="56" y1="168" x2="1524" y2="168" stroke="rgba(255,255,255,0.16)" stroke-width="3" stroke-dasharray="12 12"/>
            <path id="wavePath" d="M56,168 L1524,168" fill="none" stroke="#FD8B03" stroke-width="12" stroke-linecap="round"/>
            <path d="M560,330 L470,330 M470,330 L496,312 M470,330 L496,348" stroke="#FFC06E" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M1020,330 L1110,330 M1110,330 L1084,312 M1110,330 L1084,348" stroke="#FFC06E" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
            <text x="790" y="340" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#FFC06E">EMPUJE LATERAL</text>
          </svg>
          <div class="wave-sub">Mueve el suelo y los muebles de lado a lado</div>
        </div>
      </div>

      <!-- ShakeAlert official card -->
      <div class="fx-layer" id="fxShakeAlert">
        <div class="kicker sci">Alerta temprana real</div>
        <div class="org-plate"><img src="assets/orgs/usgs.svg" alt="USGS"></div>
        <div class="stamp-big ok">SHAKEALERT · CALIFORNIA</div>
        <div class="wave-sub" style="padding:0">Detecta la onda P y envía aviso antes de la onda S</div>
      </div>

      <!-- Speed of light vs rock -->
      <div class="fx-layer" id="fxSpeed">
        <div class="kicker sci">Roca vs señal electrónica</div>
        <div class="stats-grid">
          <div class="stat-card"><div class="stat-num">LUZ</div><div class="stat-desc">Alerta electrónica casi instantánea</div><div class="bar-track"><div class="bar-fill" style="width:100%;background:#03F7FD"></div></div></div>
          <div class="stat-card"><div class="stat-num warn">3–5</div><div class="stat-desc">km/s · Onda S frenada por la roca</div><div class="bar-track"><div class="bar-fill" style="width:26%;background:#FD8B03"></div></div></div>
        </div>
      </div>

      <!-- Distinguish injury vs death question -->
      <div class="fx-layer" id="fxSplitQ">
        <div class="kicker sci">Dos preguntas distintas</div>
        <div class="stats-grid">
          <div class="stat-card" style="border-color:#03F7FD"><div class="stat-num" style="font-size:66px">LESIONES</div><div class="stat-desc">¿Qué golpea y lastima más adentro?</div></div>
          <div class="stat-card" style="border-color:#F5A623"><div class="stat-num red" style="font-size:66px">MUERTES</div><div class="stat-desc">¿Qué mata en un gran terremoto?</div></div>
        </div>
      </div>

      <!-- NZ 61% / 42% hero stats -->
      <div class="fx-layer" id="fxBarsNZ">
        <div class="kicker sci">Nueva Zelanda · Edificios comerciales</div>
        <div class="stats-grid">
          <div class="stat-card" id="sc1"><div class="stat-num">61%</div><div class="stat-desc">de las lesiones por daño no estructural</div><div class="bar-track"><div class="bar-fill" id="b1" style="width:0%;background:#03F7FD"></div></div></div>
          <div class="stat-card" id="sc2"><div class="stat-num green">42%</div><div class="stat-desc">causadas por objetos y contenidos que caen</div><div class="bar-track"><div class="bar-fill" id="b2" style="width:0%;background:#18A87A"></div></div></div>
        </div>
        <div class="leves-pill" id="levesPill">~90 % fueron lesiones leves</div>
      </div>

      <!-- Global >75% vs Bam 2003 >90% -->
      <div class="fx-layer" id="fxCollapse">
        <div class="kicker danger">Muertes por colapso · USGS (Coburn &amp; Spence)</div>
        <div class="stats-grid">
          <div class="stat-card" style="border-color:#F5A623"><div class="stat-num red">&gt;75%</div><div class="stat-desc">a escala global por derrumbe estructural</div><div class="bar-track"><div class="bar-fill" style="width:76%;background:#F5A623"></div></div></div>
          <div class="stat-card" style="border-color:#FF681D"><div class="stat-num warn">&gt;90%</div><div class="stat-desc">en Bam (Irán, 2003) · adobe sin refuerzo</div><div class="bar-track"><div class="bar-fill" style="width:92%;background:#FF681D"></div></div></div>
        </div>
      </div>

      <!-- Sliding sofa panorama -->
      <div class="fx-layer" id="fxSofa">
        <div class="kicker danger">En la vida real</div>
        <svg width="1460" height="440" viewBox="0 0 1460 440" style="width:100%;max-width:1460px;height:auto">
          <rect x="0" y="0" width="1460" height="440" rx="30" fill="rgba(20,16,15,0.92)" stroke="#FF681D" stroke-width="6"/>
          <line x1="90" y1="354" x2="1370" y2="354" stroke="#7A8994" stroke-width="11" stroke-linecap="round"/>
          <path d="M980,398 L610,398 M610,398 L646,378 M610,398 L646,418" stroke="#FF681D" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
          <g id="wedgeG">
            <polygon points="310,348 635,348 635,88" fill="rgba(253,139,3,0.34)" stroke="#FD8B03" stroke-width="9" stroke-linejoin="round"/>
            <text data-layout-ignore x="540" y="294" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="56" fill="#FD8B03">?</text>
          </g>
          <g id="dustG" opacity="0">
            <circle cx="1010" cy="342" r="22" fill="rgba(220,196,170,0.46)"/>
            <circle cx="1064" cy="332" r="30" fill="rgba(220,196,170,0.34)"/>
            <circle cx="1116" cy="344" r="18" fill="rgba(220,196,170,0.28)"/>
          </g>
          <g id="sofaG">
            <rect x="665" y="176" width="380" height="172" rx="26" fill="#4C3B32" stroke="#0B0E12" stroke-width="9"/>
            <rect x="638" y="232" width="58" height="116" rx="16" fill="#634B3E" stroke="#0B0E12" stroke-width="9"/>
            <rect x="1018" y="232" width="58" height="116" rx="16" fill="#634B3E" stroke="#0B0E12" stroke-width="9"/>
            <rect x="682" y="256" width="346" height="84" rx="18" fill="#765949" stroke="#0B0E12" stroke-width="8"/>
          </g>
        </svg>
        <div class="stamp-big" id="sofaStamp">✕ NO QUEDA QUIETO</div>
      </div>

      <!-- Wide falling hazards panorama -->
      <div class="fx-layer" id="fxHazards">
        <div class="kicker warn">Peligro al cruzar la habitación</div>
        <svg width="1560" height="560" viewBox="0 0 1560 560" style="width:100%;max-width:1560px;height:auto">
          <rect x="0" y="0" width="1560" height="560" rx="30" fill="rgba(18,16,18,0.92)" stroke="#F5A623" stroke-width="6"/>
          <line x1="60" y1="490" x2="1500" y2="490" stroke="#7A8994" stroke-width="11" stroke-linecap="round"/>
          <g transform="translate(150,96)">
            <rect x="0" y="0" width="250" height="250" rx="14" fill="#183242" stroke="#B7CED9" stroke-width="9"/>
            <line x1="125" y1="0" x2="125" y2="250" stroke="#B7CED9" stroke-width="7"/>
            <line x1="0" y1="125" x2="250" y2="125" stroke="#B7CED9" stroke-width="7"/>
            <path id="glassCrack" d="M26,24 L125,125 L220,44 M125,125 L82,226 M125,125 L208,200" fill="none" stroke="#E4FAFF" stroke-width="6" opacity="0"/>
          </g>
          <g id="glassShards" opacity="0">
            <polygon points="195,372 232,352 220,396" fill="#9CEFFF" stroke="#FFFFFF" stroke-width="2"/>
            <polygon points="270,400 308,382 292,430" fill="#63E4FF" stroke="#FFFFFF" stroke-width="2"/>
            <polygon points="338,366 372,358 360,398" fill="#B6F5FF" stroke="#FFFFFF" stroke-width="2"/>
            <polygon points="230,420 264,410 254,444" fill="#9CEFFF" stroke="#FFFFFF" stroke-width="2"/>
          </g>
          <g id="hzLamp" transform="translate(780,22)">
            <line x1="0" y1="0" x2="0" y2="125" stroke="#D5DFE4" stroke-width="6"/>
            <polygon points="-68,182 68,182 28,125 -28,125" fill="#F5A623" stroke="#0B0E12" stroke-width="8" stroke-linejoin="round"/>
            <circle cx="0" cy="196" r="19" fill="#FFF3C4"/>
          </g>
          <g id="hzShelf" transform="translate(1160,486)">
            <rect x="0" y="-360" width="210" height="360" rx="12" fill="#543B2C" stroke="#0B0E12" stroke-width="9"/>
            <line x1="8" y1="-240" x2="202" y2="-240" stroke="#0B0E12" stroke-width="9"/>
            <line x1="8" y1="-120" x2="202" y2="-120" stroke="#0B0E12" stroke-width="9"/>
            <rect x="28" y="-332" width="38" height="86" rx="5" fill="#03F7FD" stroke="#0B0E12" stroke-width="5"/>
            <rect x="76" y="-320" width="34" height="74" rx="5" fill="#FD8B03" stroke="#0B0E12" stroke-width="5"/>
            <rect x="120" y="-338" width="42" height="92" rx="5" fill="#18A87A" stroke="#0B0E12" stroke-width="5"/>
            <rect x="36" y="-212" width="40" height="86" rx="5" fill="#F5A623" stroke="#0B0E12" stroke-width="5"/>
            <rect x="88" y="-200" width="52" height="74" rx="5" fill="#D9534F" stroke="#0B0E12" stroke-width="5"/>
          </g>
          <text x="275" y="534" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#9CEFFF">VIDRIOS</text>
          <text x="780" y="534" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#FFC06E">LÁMPARAS</text>
          <text x="1265" y="534" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#F2F6F7">ESTANTERÍAS</text>
        </svg>
      </div>

      <!-- Sturdy table overhead shield (clean 2D, no floating cube!) -->
      <div class="fx-layer" id="fxTable">
        <div class="kicker sci">Escudo superior real</div>
        <svg width="1180" height="440" viewBox="0 0 1180 440" style="width:100%;max-width:1180px;height:auto">
          <rect x="0" y="0" width="1180" height="440" rx="30" fill="rgba(12,24,22,0.94)" stroke="#18A87A" stroke-width="6"/>
          <line x1="90" y1="378" x2="1090" y2="378" stroke="#7A8994" stroke-width="11"/>
          <rect x="300" y="176" width="580" height="36" rx="8" fill="#5A6C78" stroke="#0B0E12" stroke-width="8"/>
          <rect x="342" y="212" width="32" height="164" fill="#46545E" stroke="#0B0E12" stroke-width="7"/>
          <rect x="806" y="212" width="32" height="164" fill="#46545E" stroke="#0B0E12" stroke-width="7"/>
          <!-- Person crouched cleanly ON the floor -->
          <circle cx="590" cy="274" r="30" fill="#E8F4F6" stroke="#0B0E12" stroke-width="6"/>
          <path d="M538,374 C538,314 642,314 642,374 Z" fill="#18A87A" stroke="#0B0E12" stroke-width="7"/>
          <path d="M440,58 L440,152 M590,46 L590,152 M740,58 L740,152" stroke="#F5A623" stroke-width="10" stroke-linecap="round"/>
          <polygon points="424,142 456,142 440,168" fill="#F5A623"/>
          <polygon points="574,142 606,142 590,168" fill="#F5A623"/>
          <polygon points="724,142 756,142 740,168" fill="#F5A623"/>
        </svg>
        <div class="stamp-big ok">✓ PROTEGE DE LO QUE CAE</div>
      </div>

      <!-- Doorway myth stages -->
      <div class="fx-layer" id="fxOldAdobe">
        <div class="kicker warn">Origen histórico del marco</div>
        <svg width="1160" height="440" viewBox="0 0 1160 440" style="width:100%;max-width:1160px;height:auto">
          <rect x="0" y="0" width="1160" height="440" rx="30" fill="rgba(26,18,16,0.94)" stroke="#F5A623" stroke-width="6"/>
          <line x1="90" y1="378" x2="1070" y2="378" stroke="#7A8994" stroke-width="10"/>
          <rect x="260" y="114" width="640" height="262" fill="#9D6B48" stroke="#0B0E12" stroke-width="9"/>
          <rect x="495" y="166" width="170" height="210" fill="#2A1D16" stroke="#F5A623" stroke-width="14"/>
          <text x="580" y="76" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#FFC06E">ADOBE ANTIGUO · MARCO SÓLIDO</text>
        </svg>
      </div>
      <div class="fx-layer" id="fxModern">
        <div class="kicker sci">Construcción moderna</div>
        <svg width="1160" height="440" viewBox="0 0 1160 440" style="width:100%;max-width:1160px;height:auto">
          <rect x="0" y="0" width="1160" height="440" rx="30" fill="rgba(14,20,26,0.94)" stroke="#03F7FD" stroke-width="6"/>
          <line x1="90" y1="378" x2="1070" y2="378" stroke="#7A8994" stroke-width="10"/>
          <rect x="230" y="112" width="700" height="264" fill="#2B3742" stroke="#03F7FD" stroke-width="9"/>
          <rect x="495" y="166" width="170" height="210" fill="#182028" stroke="#03F7FD" stroke-width="9"/>
          <text x="580" y="74" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#7BF9FF">MISMA RESISTENCIA QUE TODO EL MURO</text>
        </svg>
      </div>
      <div class="fx-layer" id="fxSideHit">
        <div class="kicker danger">Exposición lateral</div>
        <svg width="1160" height="440" viewBox="0 0 1160 440" style="width:100%;max-width:1160px;height:auto">
          <rect x="0" y="0" width="1160" height="440" rx="30" fill="rgba(22,16,14,0.94)" stroke="#FF681D" stroke-width="6"/>
          <rect x="495" y="102" width="170" height="276" fill="#1B2229" stroke="#C8D2D8" stroke-width="9"/>
          <circle cx="580" cy="212" r="28" fill="#E8F4F6"/>
          <rect x="550" y="248" width="60" height="90" rx="16" fill="#E8F4F6"/>
          <g id="hitArrows">
            <path d="M180,200 L470,200 M470,200 L432,178 M470,200 L432,222" stroke="#FF681D" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M980,260 L690,260 M690,260 L728,238 M690,260 L728,282" stroke="#FF681D" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
          <text x="580" y="68" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#FFC06E">OBJETOS ENTRAN DE COSTADO</text>
        </svg>
      </div>
      <div class="fx-layer" id="fxDoorSlam">
        <div class="kicker danger">Puerta batiente</div>
        <svg width="1160" height="440" viewBox="0 0 1160 440" style="width:100%;max-width:1160px;height:auto">
          <rect x="0" y="0" width="1160" height="440" rx="30" fill="rgba(22,16,14,0.94)" stroke="#FF681D" stroke-width="6"/>
          <rect x="490" y="84" width="180" height="294" fill="#181F26" stroke="#C8D2D8" stroke-width="10"/>
          <g id="doorLeaf" transform="translate(498,92)">
            <rect x="0" y="0" width="156" height="278" fill="#8C5633" stroke="#0B0E12" stroke-width="8"/>
            <circle cx="128" cy="146" r="12" fill="#F5C76B"/>
          </g>
        </svg>
        <div class="stamp-big" id="slamStamp">✕ GOLPEA FUERTE</div>
      </div>
      <div class="fx-layer" id="fxDoorOrgs">
        <div class="kicker sci">Recomendación oficial</div>
        <div class="org-row">
          <div class="org-plate"><img src="assets/orgs/usgs.svg" alt="USGS"></div>
          <div class="org-plate neutral eca">Earthquake Country Alliance</div>
        </div>
        <div class="stamp-big">✕ DESACONSEJADO</div>
      </div>

      <!-- Adobe nuance 2-column split (exact v3!) -->
      <div class="fx-layer" id="fxAdobe">
        <div class="adobe-split">
          <svg width="860" height="460" viewBox="0 0 860 460" style="flex-shrink:0">
            <rect x="0" y="0" width="860" height="460" rx="30" fill="rgba(26,18,16,0.92)" stroke="#F5A623" stroke-width="6"/>
            <line x1="60" y1="398" x2="800" y2="398" stroke="#7A8994" stroke-width="11" stroke-linecap="round"/>
            <polygon points="180,180 430,68 680,180" fill="#8C4832" stroke="#0B0E12" stroke-width="9" stroke-linejoin="round"/>
            <rect x="214" y="180" width="432" height="214" fill="#B57B52" stroke="#0B0E12" stroke-width="9"/>
            <rect x="385" y="276" width="90" height="118" rx="6" fill="#462B1E" stroke="#0B0E12" stroke-width="8"/>
            <rect x="260" y="228" width="82" height="78" rx="6" fill="#231D1A" stroke="#0B0E12" stroke-width="7"/>
            <rect x="520" y="228" width="82" height="78" rx="6" fill="#231D1A" stroke="#0B0E12" stroke-width="7"/>
            <path id="adobeCrack1" d="M304,182 L336,240 L298,298 L342,392" fill="none" stroke="#180E0C" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="320" stroke-dashoffset="320"/>
            <path id="adobeCrack2" d="M565,182 L534,248 L576,312 L534,392" fill="none" stroke="#180E0C" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="320" stroke-dashoffset="320"/>
            <path id="adobeCrack3" d="M430,182 L414,234 L456,276" fill="none" stroke="#180E0C" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="160" stroke-dashoffset="160"/>
            <g id="adobeDust" opacity="0">
              <circle cx="222" cy="384" r="28" fill="rgba(218,186,154,0.48)"/>
              <circle cx="640" cy="380" r="32" fill="rgba(218,186,154,0.42)"/>
              <circle cx="342" cy="388" r="22" fill="rgba(218,186,154,0.40)"/>
            </g>
          </svg>
          <div class="adobe-copy">
            <div class="stamp-big warn">! CON MATIZ · ADOBE</div>
            <div class="adobe-caption">En muros sin refuerzo, el riesgo real es el <b>colapso total</b>.</div>
          </div>
        </div>
      </div>

      <div class="fx-layer" id="fxReinforce">
        <div class="kicker sci">Solución real en adobe y mampostería</div>
        <div class="center-card" style="max-width:1180px;border-color:#18A87A">
          <div style="font-family:var(--dd-font-mono);font-size:32px;font-weight:800;color:#18A87A">ANTES DEL SISMO</div>
          <h2>Refuerzo estructural previo</h2>
          <p>En viviendas frágiles, la verdadera protección se construye antes de que empiece a temblar.</p>
        </div>
      </div>

      <!-- Duo center cards (s8 steps, Q, CTA1, CTA2) -->
      <div class="fx-layer" id="fxSteps">
        <div class="steps-h">
          <div class="step-h" id="st1"><b>01</b><span>Agáchate</span></div>
          <div class="step-h" id="st2"><b>02</b><span>Cúbrete</span></div>
          <div class="step-h" id="st3"><b>03</b><span>Sujétate</span></div>
        </div>
        <div class="stamp-big ok" id="okStamp">✓ VERIFICADO</div>
      </div>

      <div class="fx-layer" id="fxQuestion">
        <div class="center-card" style="border-color:#F5A623">
          <div style="font-family:var(--dd-font-mono);font-size:30px;font-weight:800;color:#F5A623">TU TURNO</div>
          <h2>¿Qué consejo te enseñaron de niño?</h2>
          <p>Cuéntanos abajo en los comentarios.</p>
        </div>
      </div>

      <div class="fx-layer" id="fxCtaCard">
        <div class="center-card">
          <div style="font-family:var(--dd-font-title);font-weight:900;font-size:74px;letter-spacing:-0.04em"><span style="color:#FD8B03">D</span><span style="color:#03F7FD">D</span></div>
          <h2 id="ctaHead">Siguiente mito</h2>
          <p id="ctaSub">Mitos famosos puestos a prueba con física y fuentes verificables.</p>
        </div>
      </div>
    </div>

    <!-- Hosts layer -->
    <div class="cast-cam" id="castCam">
      <div class="host-wrap" id="hMitoWrap"><div id="hMito"></div></div>
      <div class="host-wrap" id="hDatoWrap"><div id="hDato"></div></div>
    </div>
  </div>

  <!-- Safe foreground chrome -->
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
  <div class="cta-bar" id="ctaBar">▶ MÁS MITOS VERIFICADOS EN EL CANAL</div>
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
  logos: el('fxLogos'), poll: el('fxPoll'), timeline: el('fxTimeline'), myth: el('fxMyth'),
  waveP: el('fxWaveP'), race: el('fxRace'), waveS: el('fxWaveS'), shakeAlert: el('fxShakeAlert'),
  speed: el('fxSpeed'), splitQ: el('fxSplitQ'), barsNZ: el('fxBarsNZ'), collapse: el('fxCollapse'),
  sofa: el('fxSofa'), hazards: el('fxHazards'), table: el('fxTable'),
  oldAdobe: el('fxOldAdobe'), modern: el('fxModern'), sideHit: el('fxSideHit'),
  doorSlam: el('fxDoorSlam'), doorOrgs: el('fxDoorOrgs'), adobe: el('fxAdobe'),
  reinforce: el('fxReinforce'), steps: el('fxSteps'), question: el('fxQuestion'), ctaCard: el('fxCtaCard'),
}};

// Per-line v3 shot plan — visual changes EVERY line across all 8:30!
function shotForLine(n, voice) {{
  // s1 hook (1..14)
  if (n <= 2) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 4) return {{ layout:'soloD', fx:null, mood:'science', word:'DATO', badge:'DATO VS DATO' }};
  if (n <= 6) return {{ layout:'splitD', fx:'myth', mood:'myth', word:'', badge:'MITO POPULAR' }};
  if (n === 7) return {{ layout:'evidence', fx:'logos', mood:'science', word:'', badge:'DATO VS DATO' }};
  if (n <= 9) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 13) return {{ layout:'evidence', fx:'poll', mood:'science', word:'', badge:'¿TÚ QUÉ CREES?' }};
  if (n === 14) return {{ layout:'soloD', fx:null, mood:'science', word:'DATO', badge:'DATO VS DATO' }};
  // s2 origin (15..24)
  if (n === 15) return {{ layout:'soloD', fx:null, mood:'myth', word:'ORIGEN', badge:'ORIGEN DEL MITO' }};
  if (n <= 17) return {{ layout:'evidence', fx:'timeline', mood:'myth', word:'', badge:'ORIGEN DEL MITO' }};
  if (n <= 19) return {{ layout:'evidence', fx:'myth', mood:'myth', word:'', badge:'LA IDEA DEL MITO' }};
  if (n === 20) return {{ layout:'splitM', fx:'myth', mood:'myth', word:'', badge:'MITO POPULAR' }};
  if (n <= 23) return {{ layout:'soloD', fx:null, mood:'science', word:'FÍSICA', badge:'DATO VS DATO' }};
  if (n === 24) return {{ layout:'evidence', fx:'waveP', mood:'science', word:'', badge:'FÍSICA SÍSMICA' }};
  // s3 P vs S waves & ShakeAlert (25..39)
  if (n <= 26) return {{ layout:'soloD', fx:null, mood:'science', word:'FÍSICA', badge:'FÍSICA SÍSMICA' }};
  if (n <= 28) return {{ layout:'evidence', fx:'waveP', mood:'science', word:'', badge:'FÍSICA SÍSMICA' }};
  if (n === 29) return {{ layout:'soloD', fx:null, mood:'science', word:'ONDA P', badge:'DATO VS DATO' }};
  if (n <= 31) return {{ layout:'evidence', fx:'race', mood:'science', word:'', badge:'FÍSICA SÍSMICA' }};
  if (n === 32) return {{ layout:'evidence', fx:'waveS', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n === 33) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n === 34) return {{ layout:'soloD', fx:null, mood:'science', word:'DATO', badge:'DATO VS DATO' }};
  if (n === 35) return {{ layout:'evidence', fx:'shakeAlert', mood:'science', word:'', badge:'ALERTA TEMPRANA' }};
  if (n <= 37) return {{ layout:'evidence', fx:'speed', mood:'science', word:'', badge:'ALERTA TEMPRANA' }};
  if (n <= 39) return {{ layout:'soloD', fx:null, mood:'danger', word:'ALERTA', badge:'ALERTA FÍSICA' }};
  // s4 injuries vs collapse (40..56)
  if (n === 40) return {{ layout:'soloD', fx:null, mood:'science', word:'DATO', badge:'DATO VS DATO' }};
  if (n <= 43) return {{ layout:'evidence', fx:'splitQ', mood:'science', word:'', badge:'DATO VS DATO' }};
  if (n <= 46) return {{ layout:'evidence', fx:'barsNZ', mood:'science', word:'', badge:'DATO VS DATO' }};
  if (n <= 49) return {{ layout:'splitD', fx:'barsNZ', mood:'science', word:'', badge:'DATO VS DATO' }};
  if (n === 50) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 52) return {{ layout:'soloD', fx:null, mood:'danger', word:'ALERTA', badge:'ALERTA FÍSICA' }};
  if (n <= 54) return {{ layout:'evidence', fx:'collapse', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n <= 56) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  // s5 physical proof (57..69)
  if (n === 57) return {{ layout:'soloD', fx:null, mood:'science', word:'PRUEBA', badge:'PRUEBA FÍSICA' }};
  if (n === 58) return {{ layout:'evidence', fx:'myth', mood:'myth', word:'', badge:'LA IDEA DEL MITO' }};
  if (n === 59) return {{ layout:'evidence', fx:'waveS', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n === 60) return {{ layout:'evidence', fx:'hazards', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n <= 62) return {{ layout:'evidence', fx:'sofa', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n === 63) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 65) return {{ layout:'soloD', fx:null, mood:'science', word:'FÍSICA', badge:'DATO VS DATO' }};
  if (n === 66) return {{ layout:'evidence', fx:'hazards', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n === 67) return {{ layout:'evidence', fx:'logos', mood:'science', word:'', badge:'DATO VS DATO' }};
  if (n <= 69) return {{ layout:'evidence', fx:'table', mood:'science', word:'', badge:'VERIFICADO' }};
  // s6 doorway myth (70..82)
  if (n <= 71) return {{ layout:'soloD', fx:null, mood:'science', word:'MITO', badge:'MITO DEL MARCO' }};
  if (n <= 73) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 75) return {{ layout:'evidence', fx:'oldAdobe', mood:'myth', word:'', badge:'ORIGEN HISTÓRICO' }};
  if (n === 76) return {{ layout:'evidence', fx:'modern', mood:'science', word:'', badge:'DATO VS DATO' }};
  if (n === 77) return {{ layout:'evidence', fx:'sideHit', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n === 78) return {{ layout:'evidence', fx:'doorSlam', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n === 79) return {{ layout:'evidence', fx:'doorOrgs', mood:'science', word:'', badge:'DATO VS DATO' }};
  if (n <= 82) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  // s7 adobe nuance (83..95)
  if (n <= 84) return {{ layout:'evidence', fx:'adobe', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n <= 86) return {{ layout:'soloD', fx:null, mood:'danger', word:'ALERTA', badge:'CON MATIZ' }};
  if (n <= 88) return {{ layout:'evidence', fx:'adobe', mood:'danger', word:'', badge:'CON MATIZ' }};
  if (n === 89) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 91) return {{ layout:'soloD', fx:null, mood:'danger', word:'ALERTA', badge:'ALERTA FÍSICA' }};
  if (n <= 93) return {{ layout:'evidence', fx:'sofa', mood:'danger', word:'', badge:'ALERTA FÍSICA' }};
  if (n <= 95) return {{ layout:'evidence', fx:'reinforce', mood:'science', word:'', badge:'SOLUCIÓN REAL' }};
  // cta1 (96)
  if (n === 96) return {{ layout:'duo', fx:'ctaCard', mood:'science', word:'', badge:'SUSCRÍBETE' }};
  // s8 closure (97..106)
  if (n <= 100) return {{ layout:'duo', fx:'steps', mood:'science', word:'', badge:'VERIFICADO' }};
  if (n === 101) return {{ layout:'evidence', fx:'shakeAlert', mood:'science', word:'', badge:'ALERTA TEMPRANA' }};
  if (n === 102) return {{ layout:'soloM', fx:null, mood:'myth', word:'MITO', badge:'MITO POPULAR' }};
  if (n <= 104) return {{ layout:'soloD', fx:null, mood:'science', word:'DATO', badge:'DATO VS DATO' }};
  if (n <= 106) return {{ layout:'duo', fx:'question', mood:'science', word:'', badge:'TU TURNO' }};
  // cta2 (107)
  return {{ layout:'duo', fx:'ctaCard', mood:'science', word:'', badge:'SIGUE AL CANAL' }};
}}

// Widescreen karaoke chunks (4-6 words per crisp single horizontal line)
const CHUNK_CACHE = DATA.rows.map(r => {{
  const ws = r.words && r.words.length ? r.words : r.text.split(/\\s+/).map((w, i, arr) => {{
    const d = (r.end - r.start) / Math.max(1, arr.length);
    return {{ w, s: r.start + i * d, e: r.start + (i + 1) * d }};
  }});
  const chunks = []; let cur = [];
  for (let i = 0; i < ws.length; i++) {{
    cur.push(ws[i]);
    const chars = cur.reduce((a, x) => a + x.w.length + 1, 0);
    if (cur.length >= 6 || chars >= 40 || (cur.length >= 4 && /[.,!?;:]$/.test(ws[i].w)) || i === ws.length - 1) {{
      chunks.push({{ words: cur, s: cur[0].s, e: cur[cur.length - 1].e }}); cur = [];
    }}
  }}
  return chunks;
}});

let lastKey = '', lastWi = -2;
function renderKaraoke(rowIdx, row, t, isMito, emo) {{
  const chunks = CHUNK_CACHE[rowIdx] || []; if (!chunks.length) return;
  let ci = chunks.findIndex(c => t < c.e + 0.08); if (ci < 0) ci = chunks.length - 1;
  const ch = chunks[ci];
  let wi = ch.words.findIndex(w => t >= w.s - 0.03 && t < w.e + 0.03);
  if (wi < 0) wi = t >= ch.e ? ch.words.length : -1;
  const key = `${{rowIdx}}-${{ci}}`;
  el('kBar').className = 'karaoke-bar ' + (emo === 'sad' ? 'sad' : isMito ? 'mito' : 'dato');
  el('roleTag').className = 'role-chip ' + (emo === 'sad' ? 'sad' : isMito ? 'mito' : '');
  el('roleTag').textContent = emo === 'sad' ? 'MATIZ · RIESGO' : isMito ? 'MITO' : 'DATO';
  if (key !== lastKey || wi !== lastWi) {{
    lastKey = key; lastWi = wi;
    el('kWords').innerHTML = ch.words.map((w, i) => `<span class="${{i < wi ? 'kw past' : i === wi ? 'kw act' : 'kw'}}">${{w.w.replace(/</g, '&lt;')}}</span>`).join('');
  }}
  CM.applyTransform(el('kBar'), CM.enterStyle(t, Math.max(row.start, ch.s - 0.04), 0.14, {{ fromY: 12, fromScale: 0.97, back: true }}));
}}

function moodVec(m) {{ return m === 'myth' ? [1, 0, 0] : m === 'danger' ? [0, 0, 1] : [0, 1, 0]; }}
function mouthAt(t) {{ const a = DATA.mouth || []; return a.length ? (a[Math.max(0, Math.min(a.length - 1, Math.floor(t * (DATA.fps || 30))))] || 0) : 0; }}

function renderAt(t) {{
  const prog = CM.clamp01(t / Math.max(0.1, DATA.duration));
  el('progFill').style.width = `${{(prog * 100).toFixed(1)}}%`;
  let idx = DATA.rows.findIndex(r => t < r.end + 0.36); if (idx < 0) idx = DATA.rows.length - 1;
  const row = DATA.rows[idx], prev = idx > 0 ? DATA.rows[idx - 1] : row;
  const lt = Math.max(0, t - row.start);
  const pl = shotForLine(row.n, row.voice);
  const plPrev = shotForLine(prev.n, prev.voice);
  const isMito = row.voice === 'dialogue', emo = row.emotion || 'happy', mVal = mouthAt(t);

  const mt = moodVec(pl.mood), mp = moodVec(plPrev.mood), mix = CM.easeOutCubic(Math.min(1, lt / 0.5));
  el('bgMyth').style.opacity = CM.lerp(mp[0], mt[0], mix).toFixed(3);
  el('bgScience').style.opacity = CM.lerp(mp[1], mt[1], mix).toFixed(3);
  el('bgDanger').style.opacity = CM.lerp(mp[2], mt[2], mix).toFixed(3);

  if (pl.word) {{ el('bgWord').textContent = pl.word; el('bgWord').style.opacity = '1'; }}
  else {{ el('bgWord').style.opacity = '0'; }}

  const skW = CM.hitShake(t, FOLEY.s_wave_shake && FOLEY.s_wave_shake.at_s, 2.2, 14);
  const skR = CM.hitShake(t, FOLEY.room_shake && FOLEY.room_shake.at_s, 2.2, 16);
  const skS = CM.hitShake(t, FOLEY.sofa_slide_hit && FOLEY.sofa_slide_hit.at_s, 0.9, 20);
  const skG = CM.hitShake(t, FOLEY.glass_shatter && FOLEY.glass_shatter.at_s, 0.6, 18);
  const skD = CM.hitShake(t, FOLEY.door_slam && FOLEY.door_slam.at_s, 0.6, 20);
  const sx = skW.x + skR.x + skS.x + skG.x + skD.x;
  const sy = skW.y + skR.y + skS.y + skG.y + skD.y;
  const drift = Math.sin(t * 0.6) * 0.006;
  el('cam').style.transform = `translate3d(${{sx.toFixed(1)}}px,${{sy.toFixed(1)}}px,0) scale(${{(1.01 + drift).toFixed(4)}})`;
  el('grid').style.transform = `translate3d(${{(-sx * 0.2).toFixed(1)}}px,0,0)`;
  el('flash').style.opacity = Math.max(skG.env * 0.7, skS.env * 0.45, skD.env * 0.4).toFixed(2);

  // §5 layout switching (exact approved v3 16:9 coordinates)
  const lay = pl.layout;
  el('fxStage').className = lay === 'duo' ? 'fx-stage center-band' : (lay === 'splitM' || lay === 'splitD') ? 'fx-stage split-left' : 'fx-stage';
  if (lay === 'evidence') {{ el('castCam').style.opacity = '0'; }}
  else if (lay === 'soloM') {{
    el('castCam').style.opacity = '1'; el('hMitoWrap').style.left = '700px'; el('hMitoWrap').style.top = '188px';
    el('hMitoWrap').style.opacity = '1'; el('hMitoWrap').style.transform = 'scale(1.22)'; el('hDatoWrap').style.opacity = '0';
  }} else if (lay === 'soloD') {{
    el('castCam').style.opacity = '1'; el('hDatoWrap').style.left = '700px'; el('hDatoWrap').style.top = '188px';
    el('hDatoWrap').style.opacity = '1'; el('hDatoWrap').style.transform = 'scale(1.22)'; el('hMitoWrap').style.opacity = '0';
  }} else if (lay === 'splitM') {{
    el('castCam').style.opacity = '1'; el('hMitoWrap').style.left = '1268px'; el('hMitoWrap').style.top = '210px';
    el('hMitoWrap').style.opacity = '1'; el('hMitoWrap').style.transform = 'scale(1.06)'; el('hDatoWrap').style.opacity = '0';
  }} else if (lay === 'splitD') {{
    el('castCam').style.opacity = '1'; el('hDatoWrap').style.left = '1268px'; el('hDatoWrap').style.top = '210px';
    el('hDatoWrap').style.opacity = '1'; el('hDatoWrap').style.transform = 'scale(1.06)'; el('hMitoWrap').style.opacity = '0';
  }} else {{
    el('castCam').style.opacity = '1';
    el('hMitoWrap').style.left = '-14px'; el('hMitoWrap').style.top = '222px'; el('hMitoWrap').style.opacity = '1'; el('hMitoWrap').style.transform = 'scale(0.76)';
    el('hDatoWrap').style.left = '1414px'; el('hDatoWrap').style.top = '222px'; el('hDatoWrap').style.opacity = '1'; el('hDatoWrap').style.transform = 'scale(0.76)';
  }}

  const calmPose = (emo === 'calm' || emo === 'sad') ? 'idle' : 'point';
  window.DDCharacterRig.setState(rigM, {{ t, emotion: isMito ? emo : (lay === 'duo' ? 'happy' : 'surprised'), speaking: isMito, mouth: isMito ? mVal : 0, gesture: lay === 'duo' ? 'cheer' : (isMito ? 'point' : 'idle') }});
  window.DDCharacterRig.setState(rigD, {{ t, emotion: !isMito ? emo : 'surprised', speaking: !isMito, mouth: !isMito ? mVal : 0, gesture: lay === 'duo' ? 'cheer' : (!isMito ? calmPose : 'think') }});

  // Active FX layer & internal animations
  Object.entries(fxMap).forEach(([k, node]) => {{
    if (k === pl.fx) {{
      node.style.opacity = '1';
      if (plPrev.fx !== pl.fx) CM.applyTransform(node, CM.enterStyle(t, row.start, 0.24, {{ fromY: 26, fromScale: 0.95, back: true }}));
      else {{ node.style.transform = 'none'; }}
    }} else {{ node.style.opacity = '0'; }}
  }});

  if (pl.fx === 'logos') {{
    const lSt = row.start;
    CM.applyTransform(el('lgUsgs'), CM.stampPop(t, lSt + 0.1, 0.22));
    CM.applyTransform(el('lgFema'), CM.stampPop(t, lSt + 1.4, 0.22));
    CM.applyTransform(el('lgRed'), CM.stampPop(t, lSt + 2.4, 0.22));
    CM.applyTransform(el('logoStamp'), CM.stampPop(t, lSt + 3.4, 0.22));
  }} else if (pl.fx === 'poll') {{
    const ps = DATA.rows[9].start, pe = DATA.rows[12].end;
    el('pollFill').style.width = `${{(CM.clamp01((t - ps) / Math.max(1, pe - ps)) * 100).toFixed(1)}}%`;
    CM.applyTransform(el('pOptA'), CM.stampPop(t, DATA.rows[11].start, 0.22));
    CM.applyTransform(el('pOptB'), CM.stampPop(t, DATA.rows[12].start, 0.22));
  }} else if (pl.fx === 'myth') {{
    el('roofDropG').setAttribute('transform', `translate(0,${{(Math.sin(t * 2.8) * 10).toFixed(1)}})`);
  }} else if (pl.fx === 'waveP') {{
    let s = '';
    for (let i = 0; i < 20; i++) {{
      const x = 64 + ((i * 76 + t * 320) % 1440);
      const w = 12 + 22 * Math.pow(Math.sin(i * 1.4 - t * 9), 2);
      s += `<rect x="${{x.toFixed(1)}}" y="84" width="${{(w * 0.58).toFixed(1)}}" height="168" rx="6" fill="#03F7FD" opacity="${{(0.32 + 0.68 * (w / 34)).toFixed(2)}}"/>`;
    }}
    el('pPulses').innerHTML = s;
  }} else if (pl.fx === 'race') {{
    const rp = CM.easeOutCubic(CM.clamp01((t - DATA.rows[29].start) / 1.4));
    el('rP').style.width = `${{(92 * rp).toFixed(1)}}%`;
    el('rS').style.width = `${{(56 * rp).toFixed(1)}}%`;
  }} else if (pl.fx === 'waveS') {{
    const pts = [];
    for (let x = 56; x <= 1524; x += 18) {{
      const u = (x - 56) / 1468;
      const y = 168 + Math.sin(u * 28 - t * 20) * 82 * Math.sin(u * Math.PI);
      pts.push(`${{x}},${{y.toFixed(1)}}`);
    }}
    el('wavePath').setAttribute('d', 'M' + pts.join(' L'));
  }} else if (pl.fx === 'barsNZ') {{
    const bs = DATA.rows[43].start;
    const bp = CM.easeOutCubic(CM.clamp01((t - bs) / 1.2));
    el('b1').style.width = `${{(61 * bp).toFixed(1)}}%`;
    el('b2').style.width = `${{(42 * bp).toFixed(1)}}%`;
    CM.applyTransform(el('levesPill'), row.n >= 49 ? CM.stampPop(t, DATA.rows[48].start, 0.24) : {{ opacity: 0, transform: 'scale(1.2)' }});
  }} else if (pl.fx === 'sofa') {{
    const hitAt = (FOLEY.sofa_slide_hit && FOLEY.sofa_slide_hit.at_s) || (row.start + 0.4);
    const hp = row.n >= 92 ? 1 : CM.clamp01((t - hitAt) / 0.6);
    const slideX = -260 * CM.easeOutExpo(hp) + (hp > 0 && hp < 1 ? Math.sin(t * 42) * 12 : 0);
    el('sofaG').setAttribute('transform', `translate(${{slideX.toFixed(1)}},0)`);
    el('wedgeG').setAttribute('opacity', String(Math.max(0.18, 1 - hp * 0.85)));
    el('dustG').setAttribute('opacity', String(hp > 0.05 ? Math.max(0.25, 1 - Math.abs(t - hitAt) * 0.4) : 0));
    CM.applyTransform(el('sofaStamp'), CM.stampPop(t, row.n >= 92 ? row.start + 0.1 : hitAt + 0.15, 0.22));
  }} else if (pl.fx === 'hazards') {{
    const gp = CM.clamp01((row.n === 66 ? 1 : lt / 1.4));
    el('glassCrack').setAttribute('opacity', gp > 0.1 ? '1' : '0');
    el('glassShards').setAttribute('opacity', gp > 0.1 ? '1' : '0');
    el('glassShards').setAttribute('transform', `translate(0,${{(gp * gp * 38).toFixed(1)}})`);
    const lp = CM.clamp01(lt / 1.6);
    el('hzLamp').setAttribute('transform', `translate(780,${{(22 + lp * lp * 220).toFixed(1)}}) rotate(${{(Math.sin(t * 5) * 11).toFixed(1)}})`);
    el('hzShelf').setAttribute('transform', `translate(1160,486) rotate(${{(-18 * CM.easeOutBack(CM.clamp01(lt / 1.5), 1.3)).toFixed(1)}})`);
  }} else if (pl.fx === 'sideHit') {{
    el('hitArrows').setAttribute('transform', `translate(${{(Math.sin(t * 7) * 18).toFixed(1)}},0)`);
  }} else if (pl.fx === 'doorSlam') {{
    el('doorLeaf').setAttribute('transform', `translate(498,92) rotate(${{(Math.sin(t * 8.5) * 26).toFixed(1)}})`);
    CM.applyTransform(el('slamStamp'), CM.stampPop(t, row.start + 0.5, 0.22));
  }} else if (pl.fx === 'adobe') {{
    const ap = CM.easeOutCubic(CM.clamp01(lt / 1.8));
    el('adobeCrack1').setAttribute('stroke-dashoffset', (320 * (1 - ap)).toFixed(1));
    el('adobeCrack2').setAttribute('stroke-dashoffset', (320 * (1 - Math.max(0, ap - 0.2) / 0.8)).toFixed(1));
    el('adobeCrack3').setAttribute('stroke-dashoffset', (160 * (1 - Math.max(0, ap - 0.4) / 0.6)).toFixed(1));
    el('adobeDust').setAttribute('opacity', String(Math.min(1, ap * 1.4)));
  }} else if (pl.fx === 'steps') {{
    CM.applyTransform(el('st1'), CM.stampPop(t, DATA.rows[97].start, 0.22));
    CM.applyTransform(el('st2'), CM.stampPop(t, DATA.rows[98].start, 0.22));
    CM.applyTransform(el('st3'), CM.stampPop(t, DATA.rows[99].start, 0.22));
    CM.applyTransform(el('okStamp'), CM.stampPop(t, DATA.rows[99].start + 1.0, 0.22));
  }} else if (pl.fx === 'ctaCard') {{
    el('ctaHead').textContent = row.n === 96 ? '¿Te sirvió?' : 'Siguiente mito';
    el('ctaSub').textContent = row.n === 96 ? 'Suscríbete a Dato vs Dato para el próximo episodio.' : 'Mitos famosos puestos a prueba con física y fuentes verificables.';
  }}

  el('badge').className = 'pill ' + (pl.mood === 'myth' ? 'myth' : pl.mood === 'danger' ? 'danger' : '');
  el('badge').textContent = pl.badge || 'DATO VS DATO';
  el('ctaBar').style.opacity = (row.n === 96 || row.n === 107) ? '1' : '0';

  renderKaraoke(idx, row, t, isMito, emo);
}}

window.addEventListener('hf-seek', (e) => renderAt(e.detail.time));
renderAt(0);
window.__hf = window.__hf || {{}};
window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady['{ep.name}'] = Promise.resolve(true);
</script>
</body>
</html>
"""
    out = comp / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"WROTE TRUE v3 16:9 PILOT {out} ({len(rows)} lines, {total_s}s)")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 build_pilot_composition.py <episode-dir>")
    build_episode(Path(sys.argv[1]))

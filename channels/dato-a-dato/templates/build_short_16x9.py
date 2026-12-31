#!/usr/bin/env python3
"""Generate a native 1920x1080@30fps (16:9) HyperFrames v3 base composition.

Ports the operator-approved Short 1 v3 engine (staging rule §5, word-by-word
karaoke captions, dedicated per-beat SVG props, official USGS/FEMA SVG logos,
scene-specific ambient lighting, foley-synced shake/flash, and `cinema-motion.js`)
to true widescreen YouTube proportions — serving as the blueprint for long-form
Dato vs Dato episodes.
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


def build_landscape_base(short_dir: Path, short_yaml: Path) -> Path:
    sd = short_dir.resolve()
    doc = yaml.safe_load(short_yaml.read_text(encoding="utf-8"))
    timings = json.loads((sd / "audio" / "timings.json").read_text(encoding="utf-8"))
    items = timings["items"]
    lines = doc["lines"]
    assert len(items) == len(lines), f"mismatch: {len(items)} timings vs {len(lines)} lines"

    comp = sd / "composition-16x9"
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
    ep_id = f"{doc.get('episode') or sd.name}-16x9"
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
<title>{title} — Base 16:9</title>
<link rel="stylesheet" href="assets/tokens.css">
<link rel="stylesheet" href="assets/components.css">
<style>
  html, body {{ margin: 0; padding: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0E1217; color: var(--dd-ink); font-family: var(--dd-font-body); }}
  #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #0E1217; }}
  #cam {{ position: absolute; inset: 0; transform-origin: 960px 540px; will-change: transform; }}

  /* Scene-specific ambient lighting backdrops */
  .bg-base {{ position: absolute; inset: -160px; background: #10141A; }}
  .bg-mood {{ position: absolute; inset: -160px; opacity: 0; }}
  #bgMyth {{ background: radial-gradient(circle at 24% 38%, rgba(253,139,3,0.30), transparent 50%), radial-gradient(circle at 82% 70%, rgba(214,88,18,0.18), transparent 48%), #151210; }}
  #bgScience {{ background: radial-gradient(circle at 74% 32%, rgba(3,247,253,0.26), transparent 50%), radial-gradient(circle at 18% 72%, rgba(24,168,122,0.16), transparent 48%), #0D1419; }}
  #bgDanger {{ background: radial-gradient(circle at 50% 42%, rgba(245,92,48,0.30), transparent 52%), radial-gradient(circle at 16% 80%, rgba(245,166,35,0.20), transparent 46%), #181010; }}
  .grid {{ position: absolute; inset: -160px; background-image: linear-gradient(rgba(255,255,255,0.032) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.032) 1px, transparent 1px); background-size: 72px 72px; }}
  .vignette {{ position: absolute; inset: 0; pointer-events: none; background: radial-gradient(ellipse at 50% 50%, transparent 56%, rgba(0,0,0,0.56) 100%); z-index: 20; }}
  .flash {{ position: absolute; inset: 0; pointer-events: none; z-index: 40; opacity: 0; background: radial-gradient(circle at 50% 48%, rgba(255,255,255,0.54), rgba(253,139,3,0.14) 45%, transparent 74%); }}

  /* Top broadcast chrome (slim single row — leaves 74% vertical height for action!) */
  .prog-edge {{ position: absolute; top: 0; left: 0; right: 0; height: 8px; background: rgba(255,255,255,0.12); z-index: 36; }}
  .prog-edge i {{ display: block; height: 100%; width: 0%; background: linear-gradient(90deg, var(--dd-mito), var(--dd-dato)); }}
  .top-bar {{ position: absolute; top: 32px; left: 76px; right: 76px; height: 68px; display: flex; justify-content: space-between; align-items: center; gap: 28px; z-index: 30; }}
  .top-left {{ display: flex; align-items: center; gap: 24px; min-width: 0; }}
  .pill {{ font-family: var(--dd-font-mono); font-size: 28px; font-weight: 800; letter-spacing: 0.08em; padding: 9px 22px; border-radius: 999px; background: rgba(14,18,24,0.92); border: 2px solid var(--dd-dato); color: var(--dd-dato); white-space: nowrap; }}
  .pill.myth {{ border-color: var(--dd-mito); color: var(--dd-mito); }}
  .pill.danger {{ border-color: #F5A623; color: #F5A623; }}
  .top-title {{ margin: 0; font-family: var(--dd-font-title); font-size: 38px; font-weight: 800; color: #FFFFFF; text-shadow: 0 6px 20px rgba(0,0,0,0.65); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .logo {{ width: 62px; height: 62px; flex-shrink: 0; }}

  /* Widescreen FX stage (adapts cleanly between full-screen evidence, left split, and center duo!) */
  .fx-stage {{ position: absolute; top: 128px; left: 86px; right: 86px; bottom: 184px; display: flex; align-items: center; justify-content: center; z-index: 16; }}
  .fx-stage.split-left {{ left: 86px; right: 690px; }}
  .fx-stage.center-band {{ left: 488px; right: 488px; top: 148px; bottom: 268px; }}
  .fx-layer {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 26px; opacity: 0; pointer-events: none; }}

  .kicker {{ font-family: var(--dd-font-mono); font-size: 28px; font-weight: 800; letter-spacing: 0.12em; color: #D7E2E8; background: rgba(16,20,26,0.92); border: 2px solid rgba(255,255,255,0.22); padding: 10px 26px; border-radius: 999px; text-transform: uppercase; white-space: nowrap; }}
  .kicker.warn {{ border-color: #F5A623; color: #F5A623; }}
  .kicker.myth {{ border-color: #FD8B03; color: #FD8B03; }}
  .kicker.sci {{ border-color: #03F7FD; color: #03F7FD; }}
  .kicker.danger {{ border-color: #FF681D; color: #FF681D; }}

  .stamp-big {{ font-family: var(--dd-font-mono); font-size: 54px; font-weight: 800; padding: 16px 46px; border-radius: 18px; border: 6px solid #FF681D; color: #FF681D; background: rgba(14,17,22,0.96); letter-spacing: 0.06em; box-shadow: 0 22px 54px rgba(0,0,0,0.62); text-align: center; white-space: nowrap; }}
  .stamp-big.ok {{ border-color: #18A87A; color: #18A87A; font-size: 40px; padding: 12px 34px; }}
  .stamp-big.warn {{ border-color: #F5A623; color: #F5A623; font-size: 44px; padding: 14px 36px; }}

  /* Beat L03: 3-column horizontal official org row */
  .org-row {{ display: flex; gap: 36px; width: 100%; justify-content: center; align-items: center; }}
  .org-plate {{ background: #F6F8F9; border-radius: 26px; padding: 30px 48px; display: flex; align-items: center; justify-content: center; box-shadow: 0 26px 60px rgba(0,0,0,0.58); height: 180px; width: 420px; box-sizing: border-box; }}
  .org-plate img {{ height: 98px; width: auto; max-width: 340px; display: block; }}
  .org-plate.neutral {{ background: rgba(24,29,36,0.96); border: 4px solid #D3DDE3; color: #F4F7F9; font-family: var(--dd-font-title); font-weight: 800; font-size: 56px; }}

  /* Beat L06: Ultra-wide S-wave monitor */
  .wave-card {{ width: 100%; max-width: 1580px; background: #0E151C; border: 5px solid #FD8B03; border-radius: 28px; overflow: hidden; box-shadow: 0 26px 64px rgba(0,0,0,0.62); }}
  .wave-hdr {{ display: flex; justify-content: space-between; align-items: center; padding: 20px 38px; background: rgba(253,139,3,0.14); border-bottom: 3px solid rgba(253,139,3,0.45); font-family: var(--dd-font-mono); font-size: 32px; font-weight: 800; color: #FD8B03; letter-spacing: 0.08em; }}
  .wave-hdr span {{ color: #FFE1BD; font-size: 28px; }}
  .wave-sub {{ padding: 16px 38px 22px; text-align: center; font-family: var(--dd-font-title); font-size: 34px; font-weight: 700; color: #F3F6F8; }}

  /* Beat L09/L10: Side-by-side 2-column hero stat cards */
  .stats-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 34px; width: 100%; max-width: 1560px; }}
  .fx-stage.split-left .stats-grid {{ grid-template-columns: 1fr; gap: 22px; }}
  .stat-card {{ background: rgba(16,22,28,0.95); border: 3px solid var(--dd-border-strong); border-radius: 28px; padding: 38px 42px; box-shadow: 0 22px 54px rgba(0,0,0,0.55); display: flex; flex-direction: column; gap: 18px; }}
  .fx-stage.split-left .stat-card {{ padding: 26px 32px; gap: 12px; }}
  .stat-num {{ font-family: var(--dd-font-title); font-size: 124px; font-weight: 900; line-height: 0.92; color: #03F7FD; }}
  .fx-stage.split-left .stat-num {{ font-size: 76px; }}
  .stat-num.green {{ color: #18A87A; }}
  .stat-desc {{ font-family: var(--dd-font-title); font-size: 36px; font-weight: 700; color: #F2F6F7; line-height: 1.18; }}
  .fx-stage.split-left .stat-desc {{ font-size: 30px; }}
  .bar-track {{ height: 32px; border-radius: 99px; background: rgba(255,255,255,0.10); overflow: hidden; }}
  .fx-stage.split-left .bar-track {{ height: 22px; }}
  .bar-fill {{ height: 100%; border-radius: 99px; }}
  .leves-pill {{ font-family: var(--dd-font-mono); font-size: 30px; font-weight: 800; color: #0b0d10; background: #18A87A; padding: 13px 34px; border-radius: 999px; white-space: nowrap; }}

  /* Beat L12: 2-column adobe house + warning text */
  .adobe-split {{ display: flex; align-items: center; justify-content: center; gap: 56px; width: 100%; max-width: 1620px; }}
  .adobe-copy {{ display: flex; flex-direction: column; align-items: flex-start; gap: 26px; max-width: 620px; }}
  .adobe-caption {{ font-family: var(--dd-font-title); font-size: 46px; line-height: 1.22; color: #F6F8F9; font-weight: 700; }}
  .adobe-caption b {{ color: #F5A623; }}

  /* Beat L14-L15: 3-step horizontal cards framed BETWEEN duo hosts! */
  .steps-h {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 18px; width: 100%; }}
  .step-h {{ background: rgba(16,22,28,0.95); border: 4px solid #18A87A; border-radius: 24px; padding: 30px 14px; text-align: center; box-shadow: 0 20px 44px rgba(0,0,0,0.52); }}
  .step-h b {{ display: block; font-family: var(--dd-font-mono); font-size: 56px; color: #18A87A; margin-bottom: 8px; }}
  .step-h span {{ font-family: var(--dd-font-title); font-size: 32px; font-weight: 800; color: #FFFFFF; }}

  /* Hosts layer (native 16:9 positioning: center hero, right split, or left/right flanking duo!) */
  .cast-cam {{ position: absolute; inset: 0; z-index: 15; pointer-events: none; }}
  .host-wrap {{ position: absolute; width: 520px; height: 565px; filter: drop-shadow(0 28px 50px rgba(0,0,0,0.62)); transform-origin: 260px 282px; will-change: transform, opacity; }}

  /* Decorative editorial watermark behind solo no-fx beats (adds depth without clutter!) */
  .bg-word {{ position: absolute; left: 50%; top: 44%; transform: translate(-50%, -50%); font-family: var(--dd-font-title); font-weight: 900; font-size: 340px; letter-spacing: 0.06em; color: rgba(255,255,255,0.032); pointer-events: none; user-select: none; white-space: nowrap; z-index: 8; opacity: 0; }}

  /* Native 16:9 single-line widescreen karaoke bar */
  .cap-zone {{ position: absolute; left: 86px; right: 86px; bottom: 42px; height: 114px; z-index: 32; display: flex; align-items: center; justify-content: center; }}
  .karaoke-bar {{ display: flex; align-items: center; gap: 24px; background: rgba(12,16,22,0.93); border: 3px solid rgba(255,255,255,0.16); border-radius: 24px; padding: 16px 34px; box-shadow: 0 22px 54px rgba(0,0,0,0.68); max-width: 1700px; box-sizing: border-box; }}
  .karaoke-bar.mito {{ border-color: rgba(253,139,3,0.68); }}
  .karaoke-bar.dato {{ border-color: rgba(3,247,253,0.60); }}
  .karaoke-bar.sad {{ border-color: rgba(245,166,35,0.78); }}
  .role-chip {{ font-family: var(--dd-font-mono); font-size: 28px; font-weight: 800; letter-spacing: 0.08em; padding: 8px 20px; border-radius: 14px; background: rgba(3,247,253,0.14); border: 2px solid var(--dd-dato); color: var(--dd-dato); white-space: nowrap; flex-shrink: 0; }}
  .role-chip.mito {{ background: rgba(253,139,3,0.14); border-color: var(--dd-mito); color: var(--dd-mito); }}
  .role-chip.sad {{ background: rgba(245,166,35,0.14); border-color: #F5A623; color: #F5A623; }}
  .k-words {{ display: flex; align-items: center; gap: 8px 14px; flex-wrap: nowrap; white-space: nowrap; }}
  .kw {{ font-family: var(--dd-font-title); font-size: 46px; font-weight: 800; line-height: 1.1; color: rgba(255,255,255,0.34); display: inline-block; padding: 4px 10px; border-radius: 12px; transform-origin: center; }}
  .kw.past {{ color: #FFFFFF; }}
  .kw.act {{ color: #0B0E12; background: #03F7FD; transform: scale(1.07); box-shadow: 0 8px 24px rgba(3,247,253,0.38); }}
  .karaoke-bar.mito .kw.act {{ background: #FD8B03; box-shadow: 0 8px 24px rgba(253,139,3,0.42); }}
  .karaoke-bar.sad .kw.act {{ background: #F5A623; box-shadow: 0 8px 24px rgba(245,166,35,0.42); }}

  /* Widescreen CTA pill floating cleanly above karaoke bar during L15 */
  .cta-bar {{ position: absolute; left: 50%; transform: translateX(-50%); bottom: 184px; z-index: 34; text-align: center; font-family: var(--dd-font-mono); font-size: 29px; font-weight: 800; color: #0b0d10; background: var(--dd-dato); padding: 15px 38px; border-radius: 999px; opacity: 0; white-space: nowrap; box-shadow: 0 18px 44px rgba(3,247,253,0.30); }}
</style>
</head>
<body>
<div id="root" data-composition-id="{ep_id}" data-no-timeline data-width="1920" data-height="1080" data-fps="30" data-duration="{total_s}">
  <audio id="short-audio" src="assets/short-master.wav" data-start="0" data-duration="{total_s}" data-track-index="0"></audio>

  <div id="cam">
    <div class="bg-base"></div>
    <div class="bg-mood" id="bgMyth"></div>
    <div class="bg-mood" id="bgScience"></div>
    <div class="bg-mood" id="bgDanger"></div>
    <div class="grid" id="grid"></div>
    <div class="bg-word" id="bgWord" data-layout-ignore>MITO</div>

    <!-- Action / Evidence stage -->
    <div class="fx-stage" id="fxStage">
      <!-- Beat L03: Full-width horizontal official logos -->
      <div class="fx-layer" id="fxLogos">
        <div class="kicker sci">¿Qué dicen los organismos oficiales?</div>
        <div class="org-row">
          <div class="org-plate" id="lgUsgs"><img src="assets/orgs/usgs.svg" alt="USGS"></div>
          <div class="org-plate" id="lgFema"><img src="assets/orgs/fema.svg" alt="FEMA"></div>
          <div class="org-plate neutral" id="lgRedCross">Cruz Roja</div>
        </div>
        <div class="stamp-big" id="logoStamp">✕ DESCARTADO</div>
      </div>

      <!-- Beat L04: Left-column myth diagram (pairs with solo MITO on right!) -->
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

      <!-- Beat L06: Ultra-wide S-wave seismograph -->
      <div class="fx-layer" id="fxWave">
        <div class="wave-card">
          <div class="wave-hdr">ONDA S <span>SACUDIDA LATERAL</span></div>
          <svg width="1580" height="380" viewBox="0 0 1580 380" style="display:block;width:100%;height:auto">
            <line x1="56" y1="168" x2="1524" y2="168" stroke="rgba(255,255,255,0.16)" stroke-width="3" stroke-dasharray="12 12"/>
            <line x1="56" y1="78" x2="1524" y2="78" stroke="rgba(255,255,255,0.06)" stroke-width="2"/>
            <line x1="56" y1="258" x2="1524" y2="258" stroke="rgba(255,255,255,0.06)" stroke-width="2"/>
            <path id="wavePath" d="M56,168 L1524,168" fill="none" stroke="#FD8B03" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
            <g id="shakeArrows">
              <path d="M560,330 L470,330 M470,330 L496,312 M470,330 L496,348" stroke="#FFC06E" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M1020,330 L1110,330 M1110,330 L1084,312 M1110,330 L1084,348" stroke="#FFC06E" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
              <text x="790" y="340" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="32" fill="#FFC06E">EMPUJE LATERAL</text>
            </g>
          </svg>
          <div class="wave-sub">Mueve el suelo y los muebles de lado a lado</div>
        </div>
      </div>

      <!-- Beat L07: Wide cross-section sliding sofa -->
      <div class="fx-layer" id="fxSofa">
        <div class="kicker danger">En la vida real</div>
        <svg id="sofaSvg" width="1460" height="440" viewBox="0 0 1460 440" style="width:100%;max-width:1460px;height:auto">
          <rect x="0" y="0" width="1460" height="440" rx="30" fill="rgba(20,16,15,0.92)" stroke="#FF681D" stroke-width="6"/>
          <line x1="90" y1="354" x2="1370" y2="354" stroke="#7A8994" stroke-width="11" stroke-linecap="round"/>
          <g id="slideHint" opacity="0.9">
            <path d="M980,398 L610,398 M610,398 L646,378 M610,398 L646,418" stroke="#FF681D" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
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

      <!-- Beat L08: Wide panorama of falling hazards -->
      <div class="fx-layer" id="fxHazards">
        <div class="kicker warn">Peligro al cruzar la habitación</div>
        <svg width="1560" height="560" viewBox="0 0 1560 560" style="width:100%;max-width:1560px;height:auto">
          <rect x="0" y="0" width="1560" height="560" rx="30" fill="rgba(18,16,18,0.92)" stroke="#F5A623" stroke-width="6"/>
          <line x1="60" y1="490" x2="1500" y2="490" stroke="#7A8994" stroke-width="11" stroke-linecap="round"/>

          <!-- 1. Window + shattering glass shards -->
          <g id="hzWindow" transform="translate(150,96)">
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

          <!-- 2. Pendant lamp dropping -->
          <g id="hzLamp" transform="translate(780,22)">
            <line id="lampCord" x1="0" y1="0" x2="0" y2="125" stroke="#D5DFE4" stroke-width="6"/>
            <polygon points="-68,182 68,182 28,125 -28,125" fill="#F5A623" stroke="#0B0E12" stroke-width="8" stroke-linejoin="round"/>
            <circle cx="0" cy="196" r="19" fill="#FFF3C4"/>
          </g>

          <!-- 3. Bookshelf tilting -->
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

      <!-- Beat L09/L10: 2-column hero stats (full-width L09, stacked left split on L10!) -->
      <div class="fx-layer" id="fxBars">
        <div class="kicker sci">Nueva Zelanda · Edificios comerciales</div>
        <div class="stats-grid">
          <div class="stat-card" id="sc1">
            <div class="stat-num" id="num1">61%</div>
            <div class="stat-desc">de las lesiones por daño no estructural</div>
            <div class="bar-track"><div class="bar-fill" id="b1" style="width:0%;background:#03F7FD"></div></div>
          </div>
          <div class="stat-card" id="sc2">
            <div class="stat-num green" id="num2">42%</div>
            <div class="stat-desc">causadas por objetos y contenidos que caen</div>
            <div class="bar-track"><div class="bar-fill" id="b2" style="width:0%;background:#18A87A"></div></div>
          </div>
        </div>
        <div class="leves-pill" id="levesPill">~90 % fueron lesiones leves</div>
      </div>

      <!-- Beat L12: 2-column adobe house + warning text -->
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

      <!-- Beat L14-L15: 3-step cards framed BETWEEN flanking duo hosts -->
      <div class="fx-layer" id="fxSteps">
        <div class="steps-h">
          <div class="step-h" id="st1"><b>01</b><span>Agáchate</span></div>
          <div class="step-h" id="st2"><b>02</b><span>Cúbrete</span></div>
          <div class="step-h" id="st3"><b>03</b><span>Sujétate</span></div>
        </div>
        <div class="stamp-big ok" id="okStamp">✓ VERIFICADO</div>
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

  <!-- Single-line widescreen kinetic karaoke bar -->
  <div class="cap-zone">
    <div class="karaoke-bar dato" id="kBar">
      <span class="role-chip" id="roleTag">MITO</span>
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

const cam = document.getElementById('cam');
const grid = document.getElementById('grid');
const flash = document.getElementById('flash');
const bgMyth = document.getElementById('bgMyth');
const bgScience = document.getElementById('bgScience');
const bgDanger = document.getElementById('bgDanger');
const bgWord = document.getElementById('bgWord');
const titleBox = document.getElementById('titleBox');
const progFill = document.getElementById('progFill');
const badge = document.getElementById('badge');
const ctaBar = document.getElementById('ctaBar');
const fxStage = document.getElementById('fxStage');
const castCam = document.getElementById('castCam');
const hMitoWrap = document.getElementById('hMitoWrap');
const hDatoWrap = document.getElementById('hDatoWrap');
const kBar = document.getElementById('kBar');
const roleTag = document.getElementById('roleTag');
const kWords = document.getElementById('kWords');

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

// Widescreen karaoke chunks: 4-7 words per crisp single horizontal line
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
    if (cur.length >= 6 || chars >= 40 || (cur.length >= 4 && punct) || i === ws.length - 1) {{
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
  kBar.className = 'karaoke-bar ' + (emo === 'sad' ? 'sad' : isMito ? 'mito' : 'dato');
  roleTag.className = 'role-chip ' + (emo === 'sad' ? 'sad' : isMito ? 'mito' : '');
  roleTag.textContent = emo === 'sad' ? 'MATIZ · RIESGO' : isMito ? 'MITO' : 'DATO';

  if (key !== lastChunkKey || wi !== lastWordIdx) {{
    lastChunkKey = key;
    lastWordIdx = wi;
    kWords.innerHTML = ch.words.map((w, idx) => {{
      const cls = idx < wi ? 'kw past' : idx === wi ? 'kw act' : 'kw';
      return `<span class="${{cls}}">${{w.w.replace(/</g,'&lt;')}}</span>`;
    }}).join('');
  }}
  CM.applyTransform(kBar, CM.enterStyle(t, Math.max(row.start, ch.s - 0.04), 0.14, {{ fromY: 14, fromScale: 0.97, back: true }}));
}}

function mouthAt(t) {{
  const arr = DATA.mouth || [];
  if (!arr.length) return 0;
  return arr[Math.max(0, Math.min(arr.length - 1, Math.floor(t * (DATA.fps || 30))))] || 0;
}}

// Native 16:9 §5 staging plan
const PLAN = {{
  1:  {{ layout: 'soloM',    fx: null,      mood: 'myth',    word: 'MITO',   cam: {{ x: 0, y: 4, scale: 1.02, rot: -0.2 }} }},
  2:  {{ layout: 'soloD',    fx: null,      mood: 'science', word: 'DATO',   cam: {{ x: 0, y: 4, scale: 1.02, rot: 0.2 }} }},
  3:  {{ layout: 'evidence', fx: 'logos',   mood: 'science', word: '',       cam: {{ x: 0, y: 0, scale: 1.01, rot: 0 }} }},
  4:  {{ layout: 'splitM',   fx: 'myth',    mood: 'myth',    word: '',       cam: {{ x: 0, y: 4, scale: 1.01, rot: -0.15 }} }},
  5:  {{ layout: 'soloD',    fx: null,      mood: 'science', word: 'FÍSICA', cam: {{ x: 0, y: 4, scale: 1.03, rot: 0.2 }} }},
  6:  {{ layout: 'evidence', fx: 'wave',    mood: 'danger',  word: '',       cam: {{ x: 0, y: 0, scale: 1.0,  rot: 0 }} }},
  7:  {{ layout: 'evidence', fx: 'sofa',    mood: 'danger',  word: '',       cam: {{ x: 0, y: 0, scale: 1.01, rot: 0 }} }},
  8:  {{ layout: 'evidence', fx: 'hazards', mood: 'danger',  word: '',       cam: {{ x: 0, y: 0, scale: 1.0,  rot: 0 }} }},
  9:  {{ layout: 'evidence', fx: 'bars',    mood: 'science', word: '',       cam: {{ x: 0, y: 0, scale: 1.01, rot: 0 }} }},
  10: {{ layout: 'splitD',   fx: 'bars',    mood: 'science', word: '',       cam: {{ x: 0, y: 2, scale: 1.01, rot: 0.1 }} }},
  11: {{ layout: 'soloM',    fx: null,      mood: 'myth',    word: 'MITO',   cam: {{ x: 0, y: 4, scale: 1.03, rot: -0.2 }} }},
  12: {{ layout: 'evidence', fx: 'adobe',   mood: 'danger',  word: '',       cam: {{ x: 0, y: 0, scale: 1.01, rot: 0 }} }},
  13: {{ layout: 'soloD',    fx: null,      mood: 'danger',  word: 'ALERTA', cam: {{ x: 0, y: 4, scale: 1.02, rot: 0.15 }} }},
  14: {{ layout: 'duo',      fx: 'steps',   mood: 'science', word: '',       cam: {{ x: 0, y: 0, scale: 1.0,  rot: 0 }} }},
  15: {{ layout: 'duo',      fx: 'steps',   mood: 'science', word: '',       cam: {{ x: 0, y: 2, scale: 1.01, rot: 0 }} }},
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

  // Subtle decorative background word for solo no-fx depth
  if (pl.word) {{
    bgWord.textContent = pl.word;
    bgWord.style.opacity = '1';
  }} else {{
    bgWord.style.opacity = '0';
  }}

  // Camera + foley shake
  const cBase = CM.lerpCamera(plPrev.cam, pl.cam, lt / 0.38);
  const drift = Math.sin(t * 0.65) * 0.006;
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

  CM.applyTransform(titleBox, CM.enterStyle(t, 0, 0.35, {{ fromX: -24, fromY: 0, back: true }}));

  // Native 16:9 §5 layouts
  const lay = pl.layout;
  fxStage.className = lay === 'duo' ? 'fx-stage center-band' : (lay === 'splitM' || lay === 'splitD') ? 'fx-stage split-left' : 'fx-stage';

  if (lay === 'evidence') {{
    castCam.style.opacity = '0';
  }} else if (lay === 'soloM') {{
    castCam.style.opacity = '1';
    hMitoWrap.style.left = '700px';
    hMitoWrap.style.top = '188px';
    hMitoWrap.style.opacity = '1';
    hMitoWrap.style.transform = 'scale(1.22)';
    hDatoWrap.style.opacity = '0';
  }} else if (lay === 'soloD') {{
    castCam.style.opacity = '1';
    hDatoWrap.style.left = '700px';
    hDatoWrap.style.top = '188px';
    hDatoWrap.style.opacity = '1';
    hDatoWrap.style.transform = 'scale(1.22)';
    hMitoWrap.style.opacity = '0';
  }} else if (lay === 'splitM') {{
    castCam.style.opacity = '1';
    hMitoWrap.style.left = '1268px';
    hMitoWrap.style.top = '210px';
    hMitoWrap.style.opacity = '1';
    hMitoWrap.style.transform = 'scale(1.06)';
    hDatoWrap.style.opacity = '0';
  }} else if (lay === 'splitD') {{
    castCam.style.opacity = '1';
    hDatoWrap.style.left = '1268px';
    hDatoWrap.style.top = '210px';
    hDatoWrap.style.opacity = '1';
    hDatoWrap.style.transform = 'scale(1.06)';
    hMitoWrap.style.opacity = '0';
  }} else {{
    // duo flanking sides cleanly around centered 01/02/03 cards (zero arm/card overlap!)
    castCam.style.opacity = '1';
    hMitoWrap.style.left = '-14px';
    hMitoWrap.style.top = '222px';
    hMitoWrap.style.opacity = '1';
    hMitoWrap.style.transform = 'scale(0.76)';
    hDatoWrap.style.left = '1414px';
    hDatoWrap.style.top = '222px';
    hDatoWrap.style.opacity = '1';
    hDatoWrap.style.transform = 'scale(0.76)';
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

  // Active FX layer
  Object.entries(fxMap).forEach(([k, el]) => {{
    if (k === pl.fx) {{
      el.style.opacity = '1';
      CM.applyTransform(el, CM.enterStyle(t, row.start, 0.24, {{ fromY: 28, fromScale: 0.95, back: true }}));
    }} else {{
      el.style.opacity = '0';
    }}
  }});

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
    for (let x = 56; x <= 1524; x += 18) {{
      const u = (x - 56) / 1468;
      const y = 168 + Math.sin(u * 28 - t * 20) * 82 * Math.sin(u * Math.PI);
      pts.push(`${{x}},${{y.toFixed(1)}}`);
    }}
    wavePath.setAttribute('d', 'M' + pts.join(' L'));
  }} else if (pl.fx === 'sofa') {{
    const hitAt = (FOLEY.crash && FOLEY.crash.at_s) || (row.start + 0.5);
    const hp = CM.clamp01((t - hitAt) / 0.55);
    const slideX = -260 * CM.easeOutExpo(hp) + (hp > 0 && hp < 1 ? Math.sin(t * 42) * 12 : 0);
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
    const lDrop = lp * lp * 225;
    hzLamp.setAttribute('transform', `translate(780,${{(22 + lDrop).toFixed(1)}}) rotate(${{lSwing.toFixed(1)}})`);
    const sp = CM.clamp01((t - sT) / 0.7);
    const sRot = -18 * CM.easeOutBack(sp, 1.3);
    hzShelf.setAttribute('transform', `translate(1160,486) rotate(${{sRot.toFixed(1)}})`);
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
    adobeCrack1.setAttribute('stroke-dashoffset', (320 * (1 - CM.easeOutCubic(ap))).toFixed(1));
    adobeCrack2.setAttribute('stroke-dashoffset', (320 * (1 - CM.easeOutCubic(Math.max(0, ap - 0.2) / 0.8))).toFixed(1));
    adobeCrack3.setAttribute('stroke-dashoffset', (160 * (1 - CM.easeOutCubic(Math.max(0, ap - 0.4) / 0.6))).toFixed(1));
    adobeDust.setAttribute('opacity', String(Math.min(1, ap * 1.4)));
  }} else if (pl.fx === 'steps') {{
    const st = FOLEY.steps || {{}};
    const sBase = DATA.rows[13].start;
    CM.applyTransform(st1, CM.stampPop(t, st.s1 != null ? st.s1 : sBase + 2.4, 0.20));
    CM.applyTransform(st2, CM.stampPop(t, st.s2 != null ? st.s2 : sBase + 3.2, 0.20));
    CM.applyTransform(st3, CM.stampPop(t, st.s3 != null ? st.s3 : sBase + 4.0, 0.20));
    CM.applyTransform(okStamp, CM.stampPop(t, st.ok != null ? st.ok : sBase + 4.7, 0.22));
  }}

  renderKaraoke(rowIdx, row, t, isMito, emo);

  badge.className = 'pill ' + (pl.mood === 'myth' ? 'myth' : pl.mood === 'danger' ? 'danger' : '');
  badge.textContent = p > 0.88 ? 'SIGUE AL CANAL' : (pl.mood === 'danger' ? 'ALERTA FÍSICA' : pl.mood === 'myth' ? 'MITO POPULAR' : 'DATO VS DATO');
  ctaBar.style.opacity = p > 0.90 ? '1' : '0';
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
    print(f"WROTE 16:9 BASE v3 {out} ({len(rows)} lines, {total_s}s, {len(foley)} foley groups)")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 build_short_16x9.py <short-dir> <short-yaml>")
    build_landscape_base(Path(sys.argv[1]), Path(sys.argv[2]))

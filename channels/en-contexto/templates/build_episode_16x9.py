#!/usr/bin/env python3
"""Reusable native 1920x1080@30fps HyperFrames builder for En Contexto.

Uses the approved Model-C rounded "Pizarra Editorial" component kit via local
hardlinks (never external symlinks). Accepts a per-episode `visual_plan.json`
mapping line indices to rich HTML/SVG visual beats so every episode stays
distinct while sharing the exact channel brand system.
"""

from __future__ import annotations

import json
import os
import sys
import wave
from pathlib import Path

CHANNEL_DIR = Path(__file__).resolve().parents[1]
COMP_DIR = CHANNEL_DIR / "templates" / "components"
LOGO_PNG = CHANNEL_DIR / "branding" / "logos" / "avatar-800.png"


def _hardlink(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    os.link(src, dst)


def build_16x9(ep_dir: Path, name: str = "long") -> Path:
    ep = ep_dir.resolve()
    audio_dir = ep / "audio"
    timings = json.loads((audio_dir / f"{name}-timings.json").read_text(encoding="utf-8"))
    words = json.loads((audio_dir / f"{name}-words.json").read_text(encoding="utf-8"))["lines"]
    plan_path = ep / "visual_plan.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8")) if plan_path.is_file() else {}
    master_wav = audio_dir / f"{name}-master.wav"

    with wave.open(str(master_wav), "rb") as wf:
        total_s = round(wf.getnframes() / float(wf.getframerate()), 2)

    comp = ep / "composition-16x9"
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for fn in ("tokens.css", "components.css", "svg-kits.js"):
        _hardlink(COMP_DIR / fn, assets / fn)
    _hardlink(LOGO_PNG, assets / "logo.png")
    _hardlink(master_wav, assets / "master.wav")

    # Hardlink any real editorial photos from <ep>/media/ into assets/media/
    media_src = ep / "media"
    media_dst = assets / "media"
    if media_src.is_dir():
        for fn in sorted(media_src.iterdir()):
            if fn.is_file() and fn.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                _hardlink(fn, media_dst / fn.name)

    items = timings["items"]
    rows = []
    for i, it in enumerate(items):
        rows.append({
            "id": it["id"],
            "scene": it["scene"],
            "text": it["text"],
            "start": it["start_s"],
            "end": it["end_s"],
            "words": words[i] if i < len(words) else [],
        })

    ep_id = f"{ep.name}-16x9"
    payload = json.dumps({
        "title": plan.get("title", ep.name),
        "duration": total_s,
        "rows": rows,
        "beats": plan.get("beats", []),
    }, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{plan.get("title", ep.name)} — En Contexto 16:9</title>
<link rel="stylesheet" href="assets/tokens.css">
<link rel="stylesheet" href="assets/components.css">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: var(--ec-bg); }}
  #root {{
    position: relative; width: 1920px; height: 1080px; overflow: hidden;
    background-color: var(--ec-bg);
    background-image:
      linear-gradient(to right, var(--ec-bg-grid) 1.5px, transparent 1.5px),
      linear-gradient(to bottom, var(--ec-bg-grid) 1.5px, transparent 1.5px);
    background-size: 64px 64px;
    font-family: var(--ec-font-body);
    color: var(--ec-ink);
  }}
  /* Side edge accent bands echoing approved banner */
  .edge-l {{ position: absolute; left: 0; top: 0; bottom: 0; width: 14px; background: var(--ec-blue); z-index: 20; }}
  .edge-r {{ position: absolute; right: 0; top: 0; bottom: 0; width: 14px; background: var(--ec-red); z-index: 20; }}

  /* Progress rail top edge */
  .progress-rail {{ position: absolute; top: 0; left: 14px; right: 14px; height: 7px; background: rgba(20,25,31,0.1); z-index: 25; }}
  .progress-fill {{ height: 100%; width: 0%; background: var(--ec-yellow); }}

  /* Top chrome */
  .topbar {{
    position: absolute; top: 34px; left: 56px; right: 56px;
    display: flex; justify-content: space-between; align-items: center; z-index: 15;
  }}
  .brand {{
    position: relative; display: inline-flex; align-items: center; gap: 14px;
    background: var(--ec-ink); color: #FFFFFF;
    font-family: var(--ec-font-display); font-weight: 900; font-size: 24px;
    letter-spacing: 0.04em; padding: 10px 22px 10px 12px;
    border-radius: 14px; box-shadow: 6px 6px 0 var(--ec-blue);
  }}
  .brand::after {{
    content: ""; position: absolute; top: -6px; right: -6px;
    width: 15px; height: 15px; border-radius: 50%;
    background: var(--ec-red); border: 3px solid var(--ec-bg);
  }}
  .brand img {{ width: 38px; height: 38px; border-radius: 8px; display: block; }}
  .sec-pill {{
    background: var(--ec-surface); color: var(--ec-ink);
    border: 3px solid var(--ec-ink); border-radius: 14px;
    box-shadow: 5px 5px 0 var(--ec-ink);
    padding: 10px 20px; font-family: var(--ec-font-mono);
    font-weight: 800; font-size: 20px; letter-spacing: 0.04em; text-transform: uppercase;
  }}

  /* Main stage area */
  #stage {{
    position: absolute; left: 56px; right: 56px; top: 128px; bottom: 152px;
    display: grid; align-items: stretch; gap: 32px; z-index: 10;
  }}
  .split-2 {{ grid-template-columns: 1.02fr 0.98fr; }}
  .single {{ grid-template-columns: 1fr; }}

  .card {{
    position: relative; background: var(--ec-surface);
    border: 4px solid var(--ec-ink); border-radius: 22px;
    box-shadow: 9px 9px 0 var(--ec-blue);
    padding: 40px 44px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .card.ink-sh {{ box-shadow: 9px 9px 0 var(--ec-ink); }}
  .card.rec::after {{
    content: ""; position: absolute; top: -9px; right: -9px;
    width: 22px; height: 22px; border-radius: 50%;
    background: var(--ec-red); border: 4px solid var(--ec-bg);
  }}
  .card.tint-blue {{ background: var(--ec-blue-soft); }}
  .card.tint-red {{ background: var(--ec-red-bg); border-color: var(--ec-red); box-shadow: 9px 9px 0 var(--ec-red); }}
  .card.tint-yellow {{ background: #FFF7D6; }}
  .card.tint-green {{ background: var(--ec-green-bg); border-color: var(--ec-green); box-shadow: 9px 9px 0 var(--ec-green); }}

  .kicker {{
    display: inline-flex; align-items: center; gap: 10px;
    font-family: var(--ec-font-mono); font-weight: 800; font-size: 20px;
    color: var(--ec-red); text-transform: uppercase; letter-spacing: 0.06em;
  }}
  .kicker i {{ width: 14px; height: 14px; border-radius: 4px; background: var(--ec-red); display: inline-block; }}
  .kicker.blue {{ color: var(--ec-blue); }}
  .kicker.blue i {{ background: var(--ec-blue); }}

  .big-title {{
    font-family: var(--ec-font-display); font-weight: 900;
    font-size: 56px; line-height: 1.09; letter-spacing: -0.028em;
    color: var(--ec-ink); margin: 18px 0;
  }}
  .big-title.xl {{ font-size: 72px; line-height: 1.05; }}
  .hl {{
    display: inline; padding: 0 10px 3px; color: var(--ec-ink);
    background-image: linear-gradient(to bottom, transparent 10%, var(--ec-yellow) 10%, var(--ec-yellow) 93%, transparent 93%);
    background-repeat: no-repeat;
    background-size: calc(var(--p-hl, 1) * 100%) 100%;
    box-decoration-break: clone; -webkit-box-decoration-break: clone;
    border-radius: 8px;
  }}
  .body-txt {{ font-size: 28px; color: var(--ec-ink-soft); line-height: 1.38; }}
  .aside-note {{
    display: inline-block; width: fit-content;
    background: var(--ec-yellow); color: var(--ec-ink);
    border: 3.5px solid var(--ec-ink); border-radius: 14px;
    box-shadow: 5px 5px 0 var(--ec-ink);
    padding: 12px 20px; font-family: var(--ec-font-mono);
    font-weight: 800; font-size: 21px;
  }}
  .src-row {{
    display: inline-flex; align-items: center; gap: 12px;
    font-family: var(--ec-font-mono); font-size: 18px; color: var(--ec-ink-soft);
    margin-top: 12px;
  }}
  .src-pill {{
    background: var(--ec-blue); color: #FFFFFF; font-weight: 800;
    padding: 5px 12px; border-radius: 8px; font-size: 16px;
  }}
  .stat-hero {{
    font-family: var(--ec-font-display); font-weight: 900;
    font-size: 118px; line-height: 0.95; letter-spacing: -0.04em;
    color: var(--ec-blue);
  }}
  .stat-hero.red {{ color: var(--ec-red); }}
  .stat-hero.ink {{ color: var(--ec-ink); }}
  .stat-sub {{
    font-family: var(--ec-font-mono); font-weight: 800;
    font-size: 24px; color: var(--ec-ink-soft); margin-top: 14px;
  }}

  /* Impact 3-up cards */
  .impact-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; height: 100%; align-items: stretch; }}
  .imp-card {{
    background: var(--ec-surface); border: 4px solid var(--ec-ink); border-radius: 20px;
    box-shadow: 7px 7px 0 var(--ec-ink); padding: 34px 30px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .imp-card.win {{ background: var(--ec-green-bg); border-color: var(--ec-green); box-shadow: 7px 7px 0 var(--ec-green); }}
  .imp-card.lose {{ background: var(--ec-red-bg); border-color: var(--ec-red); box-shadow: 7px 7px 0 var(--ec-red); }}
  .imp-card.mid {{ background: var(--ec-blue-soft); border-color: var(--ec-blue); box-shadow: 7px 7px 0 var(--ec-blue); }}
  .imp-tag {{ font-family: var(--ec-font-mono); font-weight: 800; font-size: 20px; letter-spacing: 0.05em; }}
  .imp-card.win .imp-tag {{ color: var(--ec-green); }}
  .imp-card.lose .imp-tag {{ color: var(--ec-red); }}
  .imp-card.mid .imp-tag {{ color: var(--ec-blue); }}
  .imp-h {{ font-family: var(--ec-font-display); font-weight: 900; font-size: 38px; line-height: 1.12; color: var(--ec-ink); }}
  .imp-p {{ font-size: 24px; color: var(--ec-ink-soft); line-height: 1.35; }}

  /* Karaoke caption bar */
  .cap-wrap {{
    position: absolute; left: 86px; right: 86px; bottom: 34px;
    display: flex; justify-content: center; z-index: 18;
  }}
  .cap-box {{
    background: rgba(20, 25, 31, 0.96); color: #FFFFFF;
    border: 3px solid rgba(255,255,255,0.16); border-radius: 16px;
    box-shadow: 0 10px 28px rgba(0,0,0,0.28);
    padding: 16px 30px; font-size: 31px; font-weight: 700;
    line-height: 1.25; text-align: center; max-width: 1700px;
  }}
  .cap-box .w {{ opacity: 0.62; }}
  .cap-box .w.done {{ opacity: 0.95; }}
  .cap-box .w.active {{
    opacity: 1; color: var(--ec-ink); background: var(--ec-yellow);
    border-radius: 6px; padding: 0 6px;
  }}
  .viz-wrap {{ flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center; }}
  .viz-wrap svg {{ width: 100%; height: 100%; }}
  .prop-svg {{ width: 100%; height: 100%; display: block; }}

  /* Polaroid board layout inside 1920x1080 stage */
  .board-wrap {{
    position: relative; width: 100%; height: 100%;
    border-radius: 18px;
    background-color: #EBE8DF;
    background-image: radial-gradient(rgba(20, 25, 31, 0.14) 1.5px, transparent 1.5px);
    background-size: 28px 28px;
    border: 3.5px solid var(--ec-ink);
    box-shadow: inset 0 0 0 1px rgba(255,255,255,0.45);
    overflow: hidden;
  }}
  [data-mood="crisis"] .board-wrap {{
    background-color: #202730;
    background-image: radial-gradient(rgba(255, 255, 255, 0.08) 1.5px, transparent 1.5px);
    border-color: #3A4451;
  }}
  .pol-slot {{
    position: absolute;
    transform-origin: center top;
    z-index: 3;
  }}
  .pol-slot .ec-polaroid {{ width: 100%; height: 100%; }}
  .pol-slot .ec-credit-tag {{ top: auto; bottom: 8px; right: 8px; font-size: 11px; padding: 3px 8px; }}
  .pol-badge {{
    position: absolute; top: 20px; left: -18px;
    background: var(--ec-yellow); color: var(--ec-ink);
    border: 3.5px solid var(--ec-ink); border-radius: 12px;
    box-shadow: 5px 5px 0 var(--ec-ink);
    padding: 8px 16px; font-family: var(--ec-font-display);
    font-weight: 900; font-size: 30px; line-height: 1; z-index: 6;
  }}
  .pol-badge.red {{ background: var(--ec-red); color: #FFFFFF; }}
  .pol-badge.blue {{ background: var(--ec-blue); color: #FFFFFF; }}
  .pol-badge small {{
    display: block; font-family: var(--ec-font-mono); font-size: 11px;
    font-weight: 800; letter-spacing: 0.04em; margin-top: 3px; opacity: 0.94;
  }}
  .ec-board-labels {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    pointer-events: none; z-index: 5;
  }}
  .tl-pol-layer {{
    position: relative; width: 100%; height: 228px; flex-shrink: 0;
  }}
  .tl-pol-layer .ec-polaroid {{ padding: 7px 7px 9px 7px; border-radius: 12px; gap: 4px; }}
  .tl-pol-layer .ec-polaroid-title {{ font-size: 13px; }}
  .tl-pol-layer .ec-polaroid-sub {{ font-size: 11px; }}
  .tl-pol-layer .ec-polaroid-pin {{ width: 16px; height: 16px; top: -8px; border-width: 2.5px; }}
  .tl-pol-layer .ec-credit-tag {{ top: auto; bottom: 5px; right: 5px; font-size: 10px; padding: 2px 6px; }}
  .tl-str-svg {{
    position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; overflow: visible;
  }}
</style>
</head>
<body>
<div id="root" data-composition-id="{ep_id}" data-no-timeline data-width="1920" data-height="1080" data-fps="30" data-duration="{total_s}">
  <audio id="ep-audio" src="assets/master.wav" data-start="0" data-duration="{total_s}" data-track-index="0"></audio>
  <div class="edge-l"></div>
  <div class="edge-r"></div>
  <div class="progress-rail"><div class="progress-fill" id="pfill"></div></div>

  <div class="topbar">
    <div class="brand"><img src="assets/logo.png" alt="EC">EN CONTEXTO</div>
    <div class="sec-pill" id="sec-pill">01 · NOTICIA</div>
  </div>

  <div id="stage" class="split-2"></div>
  <div class="cap-wrap"><div class="cap-box" id="cap-box"></div></div>
</div>

<script src="assets/svg-kits.js"></script>
<script>
const DATA = {payload};
const stage = document.getElementById('stage');
const secPill = document.getElementById('sec-pill');
const capBox = document.getElementById('cap-box');
const pfill = document.getElementById('pfill');

const clamp01 = (v) => Math.max(0, Math.min(1, v));
const easeOut = (t) => 1 - Math.pow(1 - clamp01(t), 3);

function findRow(t) {{
  for (let i = 0; i < DATA.rows.length; i++) {{
    const r = DATA.rows[i];
    if (t >= r.start && t <= r.end + 0.65) return i;
    if (t < r.start) return Math.max(0, i - 1);
  }}
  return DATA.rows.length - 1;
}}

function findBeat(lineIdx) {{
  let cur = DATA.beats[0] || {{ section: 'EN CONTEXTO', kind: 'clip', title: DATA.title }};
  for (const b of DATA.beats) {{
    if (lineIdx >= b.from && lineIdx <= b.to) return b;
    if (lineIdx >= b.from) cur = b;
  }}
  return cur;
}}

let activeBeatKey = '';

function renderHairDryerProp() {{
  return `<svg class="prop-svg" viewBox="0 0 600 440" xmlns="http://www.w3.org/2000/svg">
    <!-- Server rack -->
    <rect x="330" y="60" width="210" height="310" rx="22" fill="#1E5B84" opacity="0.22"/>
    <rect x="318" y="48" width="210" height="310" rx="22" fill="#14191F" stroke="#14191F" stroke-width="6"/>
    <rect x="342" y="84" width="162" height="36" rx="8" fill="#283442"/>
    <circle cx="366" cy="102" r="7" fill="#167A5B"/>
    <rect x="342" y="138" width="162" height="36" rx="8" fill="#283442"/>
    <circle cx="366" cy="156" r="7" fill="#F2C94C"/>
    <!-- peeled serial sticker -->
    <g id="sticker" transform="translate(348,210) rotate(-6)">
      <rect x="0" y="0" width="152" height="58" rx="10" fill="#F2C94C" stroke="#14191F" stroke-width="5"/>
      <rect x="14" y="15" width="90" height="10" rx="4" fill="#14191F"/>
      <rect x="14" y="34" width="122" height="9" rx="4" fill="#14191F" opacity="0.55"/>
    </g>
    <text x="423" y="328" text-anchor="middle" fill="#9AA6B2" font-family="JetBrains Mono, monospace" font-weight="800" font-size="18">CAJA «FALSA»</text>
    <!-- Hair dryer -->
    <g id="dryer" transform="translate(38,145)">
      <rect x="36" y="70" width="44" height="130" rx="14" fill="#D63B2F" stroke="#14191F" stroke-width="6"/>
      <rect x="10" y="12" width="164" height="84" rx="42" fill="#D63B2F" stroke="#14191F" stroke-width="6"/>
      <rect x="166" y="24" width="46" height="60" rx="12" fill="#14191F"/>
      <!-- heat wave lines -->
      <path d="M226,38 Q248,28 270,38 T314,38" fill="none" stroke="#F2C94C" stroke-width="7" stroke-linecap="round"/>
      <path d="M226,56 Q248,46 270,56 T314,56" fill="none" stroke="#D63B2F" stroke-width="7" stroke-linecap="round"/>
      <path d="M226,74 Q248,64 270,74 T314,74" fill="none" stroke="#F2C94C" stroke-width="7" stroke-linecap="round"/>
    </g>
    <rect x="52" y="378" width="214" height="36" rx="10" fill="#F2C94C" stroke="#14191F" stroke-width="4"/>
    <text x="159" y="402" text-anchor="middle" fill="#14191F" font-family="JetBrains Mono, monospace" font-weight="800" font-size="15">EXPEDIENTE DOJ</text>
  </svg>`;
}}

function polaroidHTML(p, cls = '') {{
  const pinCls = p.pin ? ` ${{p.pin}}` : '';
  const posStyle = p.pos ? `object-position:${{p.pos}};` : '';
  const badge = p.badge ? `<div class="pol-badge ${{p.badge_tone || ''}}">${{p.badge}}${{p.badge_sub ? `<small>${{p.badge_sub}}</small>` : ''}}</div>` : '';
  return `<div class="ec-polaroid ${{cls}}">
    <span class="ec-polaroid-pin${{pinCls}}"></span>
    <div class="ec-polaroid-frame">
      <img src="assets/media/${{p.src}}" alt="${{p.caption || ''}}" style="${{posStyle}}">
      ${{p.credit ? `<div class="ec-credit-tag">${{p.credit}}</div>` : ''}}
    </div>
    <div class="ec-polaroid-chin">
      <div class="ec-polaroid-title">${{p.caption || ''}}</div>
      ${{p.sub ? `<div class="ec-polaroid-sub">${{p.sub}}</div>` : ''}}
    </div>
    ${{badge}}
  </div>`;
}}

function renderBoardStrings(links, photos, vw, vh, progress) {{
  const byId = Object.fromEntries(photos.map(p => [p.id, p]));
  let strings = '';
  let labels = '';
  links.forEach((lnk, i) => {{
    const a = byId[lnk.from], b = byId[lnk.to];
    if (!a || !b) return;
    const x1 = a.x + a.w / 2, y1 = a.y + 4;
    const x2 = b.x + b.w / 2, y2 = b.y + 4;
    const sag = lnk.sag != null ? lnk.sag : 42;
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 + sag;
    const col = lnk.tone === 'red' ? '#D63B2F' : (lnk.tone === 'yellow' ? '#C99610' : '#1E5B84');
    const local = easeOut((progress - i * 0.14) / 0.45);
    const dash = 1400;
    const off = ((1 - local) * dash).toFixed(1);
    strings += `<path d="M${{x1.toFixed(1)}},${{y1.toFixed(1)}} Q${{mx.toFixed(1)}},${{my.toFixed(1)}} ${{x2.toFixed(1)}},${{y2.toFixed(1)}}" fill="none" stroke="rgba(20,25,31,0.18)" stroke-width="6" stroke-linecap="round" transform="translate(0,4)" stroke-dasharray="${{dash}}" stroke-dashoffset="${{off}}"/>`;
    strings += `<path d="M${{x1.toFixed(1)}},${{y1.toFixed(1)}} Q${{mx.toFixed(1)}},${{my.toFixed(1)}} ${{x2.toFixed(1)}},${{y2.toFixed(1)}}" fill="none" stroke="${{col}}" stroke-width="5" stroke-linecap="round" stroke-dasharray="${{dash}}" stroke-dashoffset="${{off}}"/>`;
    if (lnk.label) {{
      const lx = lnk.lx != null ? lnk.lx : (0.25 * x1 + 0.5 * mx + 0.25 * x2);
      const ly = lnk.ly != null ? lnk.ly : (0.25 * y1 + 0.5 * my + 0.25 * y2);
      const lw = Math.max(96, lnk.label.length * 10.5 + 24);
      const fillBg = lnk.tone === 'red' ? '#D63B2F' : (lnk.tone === 'yellow' ? '#F2C94C' : '#1E5B84');
      const txtCol = lnk.tone === 'yellow' ? '#14191F' : '#FFFFFF';
      labels += `<g opacity="${{easeOut((local - 0.35) / 0.65).toFixed(3)}}">
        <rect x="${{(lx - lw / 2).toFixed(1)}}" y="${{(ly - 17).toFixed(1)}}" width="${{lw.toFixed(1)}}" height="34" rx="9" fill="${{fillBg}}" stroke="#14191F" stroke-width="3"/>
        <text x="${{lx.toFixed(1)}}" y="${{(ly + 6).toFixed(1)}}" text-anchor="middle" fill="${{txtCol}}" font-family="JetBrains Mono, monospace" font-weight="800" font-size="14">${{lnk.label}}</text>
      </g>`;
    }}
  }});
  return {{ strings, labels }};
}}

function renderBeatDOM(b) {{
  stage.className = b.layout === 'single' ? 'single' : 'split-2';
  secPill.textContent = b.section || 'EN CONTEXTO';

  if (b.kind === 'hook_dryer') {{
    stage.innerHTML = `
      <div class="card has-rec rec">
        <div>
          <div class="kicker"><i></i>${{b.kicker}}</div>
          <div class="big-title xl">${{b.title_html}}</div>
          <p class="body-txt">${{b.sub || ''}}</p>
        </div>
        <div style="display:flex;flex-direction:column;gap:12px;">
          ${{b.aside ? `<div class="aside-note">${{b.aside}}</div>` : ''}}
          ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
        </div>
      </div>
      <div class="card tint-blue ink-sh" style="padding:26px;">
        <div class="kicker blue"><i></i>TRÁMITE DE CONTRABANDO</div>
        <div class="viz-wrap">${{renderHairDryerProp()}}</div>
      </div>`;
  }} else if (b.kind === 'photo_split') {{
    const p = b.photo || {{}};
    stage.innerHTML = `
      <div class="card rec">
        <div>
          <div class="kicker"><i></i>${{b.kicker}}</div>
          <div class="big-title">${{b.title_html}}</div>
          <p class="body-txt">${{b.sub || ''}}</p>
        </div>
        <div style="display:flex;flex-direction:column;gap:12px;">
          ${{b.aside ? `<div class="aside-note">${{b.aside}}</div>` : ''}}
          ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
        </div>
      </div>
      <div class="board-wrap" style="padding:46px 56px;display:flex;align-items:center;justify-content:center;">
        <div class="pol-slot" id="hero-pol" data-rot="${{p.rot ?? -1.8}}" style="position:relative;width:100%;height:100%;transform:rotate(${{p.rot ?? -1.8}}deg);">
          ${{polaroidHTML(p)}}
        </div>
      </div>`;
  }} else if (b.kind === 'board') {{
    const photos = b.photos || [];
    const bw = b.layout === 'single' ? 1736 : 870;
    const bh = b.layout === 'single' ? 560 : 792;
    const pols = photos.map(p => `
      <div class="pol-slot" data-pid="${{p.id}}" data-rot="${{p.rot || 0}}" style="left:${{p.x}}px;top:${{p.y}}px;width:${{p.w}}px;height:${{p.h}}px;transform:rotate(${{p.rot || 0}}deg);">
        ${{polaroidHTML(p)}}
      </div>`).join('');
    if (b.layout === 'single') {{
      stage.innerHTML = `
        <div class="card ink-sh" style="padding:26px 32px;gap:16px;">
          <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;">
            <div>
              <div class="kicker"><i></i>${{b.kicker}}</div>
              <div class="big-title" style="font-size:44px;margin:8px 0 0;">${{b.title_html}}</div>
            </div>
            ${{b.aside ? `<div class="aside-note" style="flex-shrink:0;">${{b.aside}}</div>` : ''}}
          </div>
          <div class="board-wrap" id="board-canvas" style="flex:1;min-height:0;" data-bw="${{bw}}" data-bh="${{bh}}">
            <svg class="ec-board-strings" id="board-strings" viewBox="0 0 ${{bw}} ${{bh}}" preserveAspectRatio="none"></svg>
            ${{pols}}
            <svg class="ec-board-labels" id="board-labels" viewBox="0 0 ${{bw}} ${{bh}}" preserveAspectRatio="none"></svg>
          </div>
          ${{b.source ? `<div class="src-row" style="margin-top:0;"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
        </div>`;
    }} else {{
      stage.innerHTML = `
        <div class="card rec">
          <div>
            <div class="kicker"><i></i>${{b.kicker}}</div>
            <div class="big-title">${{b.title_html}}</div>
            <p class="body-txt">${{b.sub || ''}}</p>
          </div>
          <div style="display:flex;flex-direction:column;gap:12px;">
            ${{b.aside ? `<div class="aside-note">${{b.aside}}</div>` : ''}}
            ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
          </div>
        </div>
        <div class="board-wrap" id="board-canvas" data-bw="${{bw}}" data-bh="${{bh}}">
          <svg class="ec-board-strings" id="board-strings" viewBox="0 0 ${{bw}} ${{bh}}" preserveAspectRatio="none"></svg>
          ${{pols}}
          <svg class="ec-board-labels" id="board-labels" viewBox="0 0 ${{bw}} ${{bh}}" preserveAspectRatio="none"></svg>
        </div>`;
    }}
  }} else if (b.kind === 'stat_split') {{
    stage.innerHTML = `
      <div class="card rec">
        <div>
          <div class="kicker"><i></i>${{b.kicker}}</div>
          <div class="big-title">${{b.title_html}}</div>
          <p class="body-txt">${{b.sub || ''}}</p>
        </div>
        <div style="display:flex;flex-direction:column;gap:12px;">
          ${{b.aside ? `<div class="aside-note">${{b.aside}}</div>` : ''}}
          ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
        </div>
      </div>
      <div class="card ${{b.right_tint || 'tint-yellow'}} ink-sh" style="justify-content:center;align-items:center;text-align:center;">
        <div class="stat-hero ${{b.stat_tone || ''}}">${{b.stat}}</div>
        <div class="stat-sub">${{b.stat_label || ''}}</div>
      </div>`;
  }} else if (b.kind === 'flow') {{
    stage.innerHTML = `
      <div class="card ink-sh">
        <div>
          <div class="kicker blue"><i></i>${{b.kicker}}</div>
          <div class="big-title" style="font-size:48px;margin-bottom:8px;">${{b.title_html}}</div>
        </div>
        <div class="viz-wrap" id="viz-slot"></div>
        ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
      </div>`;
  }} else if (b.kind === 'bars') {{
    stage.innerHTML = `
      <div class="card">
        <div>
          <div class="kicker blue"><i></i>${{b.kicker}}</div>
          <div class="big-title" style="font-size:50px;">${{b.title_html}}</div>
          <p class="body-txt">${{b.sub || ''}}</p>
        </div>
        ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
      </div>
      <div class="card ink-sh">
        <div class="kicker"><i></i>${{b.chart_label || 'DATO VERIFICADO'}}</div>
        <div class="viz-wrap" id="viz-slot"></div>
      </div>`;
  }} else if (b.kind === 'timeline') {{
    const tlPols = (b.photos || []).map(p => `
      <div class="pol-slot" data-pid="${{p.id}}" data-rot="${{p.rot || 0}}" style="left:${{p.x}}px;top:${{p.y}}px;width:${{p.w}}px;height:${{p.h}}px;transform:rotate(${{p.rot || 0}}deg);">
        ${{polaroidHTML(p)}}
      </div>`).join('');
    const tlLayer = tlPols ? `<div class="tl-pol-layer"><svg class="tl-str-svg" id="tl-str-svg" viewBox="0 0 1712 228"></svg>${{tlPols}}</div>` : '';
    stage.innerHTML = `
      <div class="card" style="padding:26px 38px;gap:6px;">
        <div>
          <div class="kicker blue"><i></i>${{b.kicker}}</div>
          <div class="big-title" style="font-size:40px;margin:8px 0 4px;">${{b.title_html}}</div>
        </div>
        ${{tlLayer}}
        <div class="viz-wrap" id="viz-slot" style="max-height:300px;margin-top:-22px;align-items:flex-start;"></div>
        ${{b.source ? `<div class="src-row" style="margin-top:0;"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
      </div>`;
  }} else if (b.kind === 'nodes') {{
    stage.innerHTML = `
      <div class="card">
        <div>
          <div class="kicker"><i></i>${{b.kicker}}</div>
          <div class="big-title" style="font-size:50px;">${{b.title_html}}</div>
          <p class="body-txt">${{b.sub || ''}}</p>
        </div>
        ${{b.aside ? `<div class="aside-note">${{b.aside}}</div>` : ''}}
      </div>
      <div class="card ink-sh">
        <div class="kicker blue"><i></i>MAPA DE ACTORES</div>
        <div class="viz-wrap" id="viz-slot"></div>
      </div>`;
  }} else if (b.kind === 'impact3') {{
    const cols = (b.cards || []).map(c => `
      <div class="imp-card ${{c.tone || 'mid'}}">
        <div class="imp-tag">${{c.tag}}</div>
        <div class="imp-h">${{c.title}}</div>
        <div class="imp-p">${{c.note}}</div>
      </div>`).join('');
    stage.innerHTML = `<div class="impact-3">${{cols}}</div>`;
  }} else if (b.kind === 'map') {{
    stage.innerHTML = `
      <div class="card">
        <div>
          <div class="kicker blue"><i></i>${{b.kicker}}</div>
          <div class="big-title" style="font-size:50px;">${{b.title_html}}</div>
          <p class="body-txt">${{b.sub || ''}}</p>
        </div>
        ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
      </div>
      <div class="card ink-sh" style="padding:18px;overflow:hidden;">
        <div class="viz-wrap" id="viz-slot"></div>
      </div>`;
  }} else {{
    stage.innerHTML = `
      <div class="card rec">
        <div>
          <div class="kicker"><i></i>${{b.kicker || 'EN CONTEXTO'}}</div>
          <div class="big-title">${{b.title_html || ''}}</div>
          <p class="body-txt">${{b.sub || ''}}</p>
        </div>
        <div style="display:flex;flex-direction:column;gap:12px;">
          ${{b.aside ? `<div class="aside-note">${{b.aside}}</div>` : ''}}
          ${{b.source ? `<div class="src-row"><span class="src-pill">FUENTE</span>${{b.source}}</div>` : ''}}
        </div>
      </div>`;
  }}
}}

function renderAt(t) {{
  const total = Math.max(1, DATA.duration);
  pfill.style.width = `${{(clamp01(t / total) * 100).toFixed(2)}}%`;

  const rowIdx = findRow(t);
  const row = DATA.rows[rowIdx] || DATA.rows[0];
  const b = findBeat(rowIdx);
  const bKey = `${{b.from}}-${{b.to}}-${{b.kind}}`;
  if (bKey !== activeBeatKey) {{
    activeBeatKey = bKey;
    renderBeatDOM(b);
  }}

  const bStart = (DATA.rows[b.from] || row).start;
  const bEnd = (DATA.rows[b.to] || row).end;
  const bp = clamp01((t - bStart) / Math.max(0.8, Math.min(4.0, bEnd - bStart)));

  // Highlighter sweep
  const hlp = easeOut((t - bStart) / 0.85);
  document.querySelectorAll('.hl').forEach(el => el.style.setProperty('--p-hl', hlp.toFixed(3)));

  // Subtle deterministic enter lift on stage cards
  const lift = easeOut((t - bStart) / 0.35);
  stage.style.opacity = (0.35 + lift * 0.65).toFixed(3);
  stage.style.transform = `translateY(${{((1 - lift) * 14).toFixed(1)}}px)`;

  // Dynamic Polaroid board animations (drop-in + drawn string connections)
  if (b.kind === 'board' || b.kind === 'photo_split' || (b.kind === 'timeline' && (b.photos || []).length)) {{
    const photos = b.photos || (b.photo ? [b.photo] : []);
    document.querySelectorAll('.pol-slot').forEach((el, idx) => {{
      const rot = parseFloat(el.dataset.rot ?? (photos[idx] ? photos[idx].rot : 0) ?? 0);
      const local = easeOut((t - bStart - idx * 0.14) / 0.55);
      el.style.opacity = local.toFixed(3);
      const dropY = (1 - local) * -22;
      const sway = Math.sin(t * 1.15 + idx * 1.9) * 0.55;
      el.style.transform = `translateY(${{dropY.toFixed(1)}}px) rotate(${{(rot + sway).toFixed(2)}}deg)`;
    }});
    const bstr = document.getElementById('board-strings');
    const blbl = document.getElementById('board-labels');
    const bcvs = document.getElementById('board-canvas');
    if (bstr && bcvs) {{
      const bw = Number(bcvs.dataset.bw || 1736), bh = Number(bcvs.dataset.bh || 560);
      const res = renderBoardStrings(b.links || [], photos, bw, bh, clamp01((t - bStart - 0.18) / 1.4));
      bstr.innerHTML = res.strings;
      if (blbl) blbl.innerHTML = res.labels;
    }}
    const tlStr = document.getElementById('tl-str-svg');
    if (tlStr) {{
      const dots = b.photo_anchors || [];
      let s = '';
      dots.forEach((a, i) => {{
        const p = (b.photos || []).find(ph => ph.id === a.from);
        if (!p) return;
        const x1 = p.x + p.w / 2, y1 = p.y + p.h - 4;
        const local = easeOut((t - bStart - 0.25 - i * 0.15) / 0.4);
        const y2 = y1 + (286 - y1) * local;
        s += `<line x1="${{x1.toFixed(1)}}" y1="${{y1.toFixed(1)}}" x2="${{a.tx.toFixed(1)}}" y2="${{y2.toFixed(1)}}" stroke="${{a.tone === 'red' ? '#D63B2F' : '#1E5B84'}}" stroke-width="4" stroke-dasharray="10 8" stroke-linecap="round"/>`;
      }});
      tlStr.innerHTML = s;
    }}
  }}

  // Dynamic SVG modules
  const slot = document.getElementById('viz-slot');
  if (slot) {{
    if (b.kind === 'flow') ECKit.drawFlowDiagram(slot, b.steps || [], bp);
    else if (b.kind === 'bars') ECKit.drawBarChart(slot, b.bars || [], bp);
    else if (b.kind === 'timeline') ECKit.drawTimeline(slot, b.events || [], bp);
    else if (b.kind === 'nodes') ECKit.drawNetworkNodes(slot, b.nodes || [], b.edges || [], bp);
    else if (b.kind === 'map') ECKit.drawRouteMap(slot, {{ label: b.map_label || 'DESVÍO' }}, bp);
  }}

  // Hair dryer gentle shake animation on hook beat
  const sticker = document.getElementById('sticker');
  if (sticker) {{
    const wob = Math.sin(t * 7.0) * 4.5;
    sticker.setAttribute('transform', `translate(348,${{(210 - bp * 18).toFixed(1)}}) rotate(${{(-6 + wob).toFixed(1)}})`);
  }}

  // Karaoke word-by-word captions (show compact window of active line)
  const words = row.words || [];
  if (words.length) {{
    capBox.innerHTML = words.map(w => {{
      const cls = t >= w.s && t < w.e ? 'w active' : (t >= w.e ? 'w done' : 'w');
      return `<span class="${{cls}}">${{w.w}}</span>`;
    }}).join(' ');
  }} else {{
    capBox.textContent = row.text || '';
  }}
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
    print(f"WROTE 16:9 {out} ({len(rows)} lines, {total_s}s, {len(plan.get('beats', []))} beats)")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: build_episode_16x9.py <ep-dir> [name]")
    build_16x9(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "long")

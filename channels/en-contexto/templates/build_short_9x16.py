#!/usr/bin/env python3
"""Reusable native 1080x1920@30fps vertical Short builder for En Contexto.

Re-authored inside YouTube Shorts / Reels / TikTok safe zones (NEVER cropped).
Mirrors approved Model-C rounded "Pizarra Editorial" design.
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


def build_short(ep_dir: Path, short_id: str, meta: dict) -> Path:
    ep = ep_dir.resolve()
    audio_dir = ep / "audio"
    timings = json.loads((audio_dir / f"{short_id}-timings.json").read_text(encoding="utf-8"))
    words = json.loads((audio_dir / f"{short_id}-words.json").read_text(encoding="utf-8"))["lines"]
    master_wav = audio_dir / f"{short_id}-master.wav"

    with wave.open(str(master_wav), "rb") as wf:
        total_s = round(wf.getnframes() / float(wf.getframerate()), 2)

    comp = ep / "shorts" / short_id / "composition"
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for fn in ("tokens.css", "components.css", "svg-kits.js"):
        _hardlink(COMP_DIR / fn, assets / fn)
    _hardlink(LOGO_PNG, assets / "logo.png")
    _hardlink(master_wav, assets / "master.wav")

    rows = []
    for i, it in enumerate(timings["items"]):
        rows.append({
            "id": it["id"],
            "text": it["text"],
            "start": it["start_s"],
            "end": it["end_s"],
            "words": words[i] if i < len(words) else [],
        })

    ep_id = f"{ep.name}-{short_id}-9x16"
    payload = json.dumps({
        "duration": total_s,
        "rows": rows,
        "kicker": meta.get("kicker", "EN CONTEXTO · 85 S"),
        "title_html": meta["title_html"],
        "cards": meta["cards"],
        "stat": meta.get("stat"),
        "stat_label": meta.get("stat_label"),
        "cta": meta.get("cta", "Video completo en el canal"),
    }, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{ep.name} {short_id} — 9:16</title>
<link rel="stylesheet" href="assets/tokens.css">
<link rel="stylesheet" href="assets/components.css">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: var(--ec-bg); }}
  #root {{
    position: relative; width: 1080px; height: 1920px; overflow: hidden;
    background-color: var(--ec-bg);
    background-image:
      linear-gradient(to right, var(--ec-bg-grid) 1.5px, transparent 1.5px),
      linear-gradient(to bottom, var(--ec-bg-grid) 1.5px, transparent 1.5px);
    background-size: 54px 54px;
    font-family: var(--ec-font-body); color: var(--ec-ink);
  }}
  .edge-t {{ position: absolute; top: 0; left: 0; right: 0; height: 14px; background: var(--ec-blue); z-index: 20; }}
  .progress {{ position: absolute; top: 14px; left: 0; height: 10px; width: 0%; background: var(--ec-yellow); z-index: 25; }}
  /* Vertical safe zone: top 180..bottom 320 free of platform UI */
  .brand-top {{
    position: absolute; top: 138px; left: 64px;
    display: inline-flex; align-items: center; gap: 14px;
    background: var(--ec-ink); color: #FFFFFF;
    font-family: var(--ec-font-display); font-weight: 900; font-size: 28px;
    padding: 12px 24px 12px 14px; border-radius: 16px;
    box-shadow: 6px 6px 0 var(--ec-blue);
  }}
  .brand-top::after {{
    content: ""; position: absolute; top: -7px; right: -7px;
    width: 18px; height: 18px; border-radius: 50%;
    background: var(--ec-red); border: 4px solid var(--ec-bg);
  }}
  .brand-top img {{ width: 44px; height: 44px; border-radius: 9px; }}

  .safe-body {{
    position: absolute; left: 64px; right: 64px; top: 260px; bottom: 360px;
    display: flex; flex-direction: column; justify-content: space-between; gap: 28px;
  }}
  .hero-card {{
    position: relative; background: var(--ec-surface);
    border: 5px solid var(--ec-ink); border-radius: 24px;
    box-shadow: 9px 9px 0 var(--ec-blue); padding: 40px 38px;
  }}
  .hero-card::after {{
    content: ""; position: absolute; top: -9px; right: -9px;
    width: 24px; height: 24px; border-radius: 50%;
    background: var(--ec-red); border: 4px solid var(--ec-bg);
  }}
  .kicker {{
    font-family: var(--ec-font-mono); font-weight: 800; font-size: 24px;
    color: var(--ec-red); letter-spacing: 0.05em; text-transform: uppercase;
  }}
  .htitle {{
    font-family: var(--ec-font-display); font-weight: 900; font-size: 56px;
    line-height: 1.08; letter-spacing: -0.025em; margin-top: 14px;
  }}
  .hl {{
    display: inline; padding: 0 8px 3px; color: var(--ec-ink);
    background-image: linear-gradient(to bottom, transparent 10%, var(--ec-yellow) 10%, var(--ec-yellow) 93%, transparent 93%);
    background-repeat: no-repeat; background-size: calc(var(--p-hl, 1) * 100%) 100%;
    box-decoration-break: clone; -webkit-box-decoration-break: clone; border-radius: 8px;
  }}
  .dyn-card {{
    background: var(--ec-surface); border: 5px solid var(--ec-ink);
    border-radius: 24px; box-shadow: 8px 8px 0 var(--ec-ink);
    padding: 40px 38px; flex: 1;
    display: flex; flex-direction: column; justify-content: center; gap: 18px;
  }}
  .dyn-card.blue {{ background: var(--ec-blue-soft); border-color: var(--ec-blue); box-shadow: 8px 8px 0 var(--ec-blue); }}
  .dyn-card.yellow {{ background: #FFF6D6; }}
  .dyn-card.red {{ background: var(--ec-red-bg); border-color: var(--ec-red); box-shadow: 8px 8px 0 var(--ec-red); }}
  .dyn-card.green {{ background: var(--ec-green-bg); border-color: var(--ec-green); box-shadow: 8px 8px 0 var(--ec-green); }}
  .dyn-num {{ font-family: var(--ec-font-mono); font-weight: 800; font-size: 26px; color: var(--ec-blue); }}
  .dyn-h {{ font-family: var(--ec-font-display); font-weight: 900; font-size: 48px; line-height: 1.1; }}
  .dyn-p {{ font-size: 32px; color: var(--ec-ink-soft); line-height: 1.32; }}
  .stat-strip {{
    background: var(--ec-ink); color: #FFFFFF; border-radius: 20px;
    padding: 22px 30px; display: flex; align-items: center; justify-content: space-between;
  }}
  .stat-strip b {{ font-family: var(--ec-font-display); font-size: 48px; color: var(--ec-yellow); }}
  .stat-strip span {{ font-family: var(--ec-font-mono); font-size: 22px; color: #CBD5E1; text-align: right; }}
  .cta-bar {{
    background: var(--ec-yellow); color: var(--ec-ink);
    border: 4px solid var(--ec-ink); border-radius: 16px;
    box-shadow: 6px 6px 0 var(--ec-ink);
    padding: 18px 26px; text-align: center;
    font-family: var(--ec-font-display); font-weight: 900; font-size: 30px;
  }}
  .cap-wrap {{
    position: absolute; left: 64px; right: 64px; bottom: 185px;
    display: flex; justify-content: center;
  }}
  .cap-box {{
    background: rgba(20, 25, 31, 0.96); color: #FFFFFF;
    border-radius: 18px; padding: 20px 28px;
    font-size: 38px; font-weight: 800; line-height: 1.24;
    text-align: center; width: 100%;
    box-shadow: 0 10px 28px rgba(0,0,0,0.3);
  }}
  .cap-box .w {{ opacity: 0.6; }}
  .cap-box .w.done {{ opacity: 0.95; }}
  .cap-box .w.active {{ opacity: 1; color: var(--ec-ink); background: var(--ec-yellow); border-radius: 7px; padding: 0 7px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="{ep_id}" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{total_s}">
  <audio id="sh-audio" src="assets/master.wav" data-start="0" data-duration="{total_s}" data-track-index="0"></audio>
  <div class="edge-t"></div>
  <div class="progress" id="pbar"></div>
  <div class="brand-top"><img src="assets/logo.png" alt="EC">EN CONTEXTO</div>

  <div class="safe-body">
    <div class="hero-card">
      <div class="kicker" id="kicker"></div>
      <div class="htitle" id="htitle"></div>
    </div>
    <div class="dyn-card" id="dcard">
      <div class="dyn-num" id="dnum"></div>
      <div class="dyn-h" id="dh"></div>
      <div class="dyn-p" id="dp"></div>
    </div>
    <div class="stat-strip" id="stat-strip">
      <b id="stat-val"></b><span id="stat-lbl"></span>
    </div>
    <div class="cta-bar" id="cta-bar" style="opacity:0;"></div>
  </div>

  <div class="cap-wrap"><div class="cap-box" id="cap-box"></div></div>
</div>

<script>
const DATA = {payload};
document.getElementById('kicker').textContent = DATA.kicker;
document.getElementById('htitle').innerHTML = DATA.title_html;
document.getElementById('cta-bar').textContent = DATA.cta;
if (DATA.stat) {{
  document.getElementById('stat-val').textContent = DATA.stat;
  document.getElementById('stat-lbl').textContent = DATA.stat_label || '';
}} else {{
  document.getElementById('stat-strip').style.display = 'none';
}}

const pbar = document.getElementById('pbar');
const dcard = document.getElementById('dcard');
const dnum = document.getElementById('dnum');
const dh = document.getElementById('dh');
const dp = document.getElementById('dp');
const ctaBar = document.getElementById('cta-bar');
const capBox = document.getElementById('cap-box');

const clamp01 = (v) => Math.max(0, Math.min(1, v));
const easeOut = (t) => 1 - Math.pow(1 - clamp01(t), 3);

function findRow(t) {{
  for (let i = 0; i < DATA.rows.length; i++) {{
    const r = DATA.rows[i];
    if (t >= r.start && t <= r.end + 0.5) return i;
    if (t < r.start) return Math.max(0, i - 1);
  }}
  return DATA.rows.length - 1;
}}

let lastCard = -1;
function renderAt(t) {{
  const prog = clamp01(t / Math.max(1, DATA.duration));
  pbar.style.width = `${{(prog * 100).toFixed(2)}}%`;

  const hlp = easeOut(t / 0.85);
  document.querySelectorAll('.hl').forEach(el => el.style.setProperty('--p-hl', hlp.toFixed(3)));

  const ri = findRow(t);
  const row = DATA.rows[ri] || DATA.rows[0];

  const cards = DATA.cards || [];
  let ci = 0;
  for (let i = 0; i < cards.length; i++) {{
    if (ri >= cards[i].from) ci = i;
  }}
  const c = cards[ci] || {{ num: '01', title: '', note: '', tone: 'blue' }};
  if (ci !== lastCard) {{
    lastCard = ci;
    dcard.className = 'dyn-card ' + (c.tone || 'blue');
    dnum.textContent = c.num || '';
    dh.textContent = c.title || '';
    dp.textContent = c.note || '';
  }}
  const cStart = (DATA.rows[c.from] || row).start;
  const ce = easeOut((t - cStart) / 0.32);
  dcard.style.transform = `translateY(${{((1 - ce) * 18).toFixed(1)}}px)`;
  dcard.style.opacity = (0.3 + ce * 0.7).toFixed(3);

  ctaBar.style.opacity = prog >= 0.86 ? '1' : '0';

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
    print(f"WROTE 9:16 {out} ({len(rows)} lines, {total_s}s)")
    return out

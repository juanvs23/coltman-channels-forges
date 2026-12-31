#!/usr/bin/env python3
"""Build Episode #2 (`triangulo-de-las-bermudas`) 9:16 v3 Shorts (audio + HTML).

Generates custom Bermuda Triangle props for all 3 Shorts (`s1` WWF/map/highway,
`s2` compass/agonic line, `s3` Draupner 25.6m / tank demo ~30m) using the
approved 9:16 v3 engine and DSP helpers from `build_short_audio.py`.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_short_audio import (  # noqa: E402
    MUSIC_MIX,
    SFX_MIX,
    _align_line_words,
    _build_contextual_bed,
    _compute_lipsync,
    _read_wav_mono_f32,
    _resample_linear,
    _trim_outer_silence,
    _write_wav_i16,
)

CHANNEL_DIR = HERE.parent
COMP_DIR = CHANNEL_DIR / "templates" / "components"
LOGO_PNG = CHANNEL_DIR / "assets" / "branding" / "logo-dd-transparent.png"
SHORTS_ROOT = CHANNEL_DIR / "triangulo-de-las-bermudas" / "shorts"


def _hardlink(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    os.link(src, dst)


def _active_rms(x: np.ndarray) -> float:
    w = max(1, len(x) // 100)
    vals = [float(np.sqrt(np.mean(x[i:i+w]**2))) for i in range(0, len(x)-w+1, w)]
    act = [v for v in vals if v > 0.015]
    return float(np.median(act)) if act else max(1e-5, float(np.sqrt(np.mean(x**2))))


def build_audio(sk: str, sd: Path, sy: Path) -> float:
    ad = sd / "audio"
    fd = ad / "fragments"
    doc = yaml.safe_load(sy.read_text(encoding="utf-8"))
    man = json.loads((fd / "manifest.json").read_text(encoding="utf-8"))
    lines, frags = doc["lines"], man["fragments"]
    sr = 48000
    loaded = []
    for ln, fr in zip(lines, frags):
        raw, sri = _read_wav_mono_f32(fd / fr["file"])
        cl, _, _ = _trim_outer_silence(raw, sri)
        loaded.append((_resample_linear(cl, sri, sr), str(fr["voice"]), ln, fr))

    d_rms = float(np.median([_active_rms(a) for a, v, _, _ in loaded if v == "res-f-joven-gruesa-152"]))
    m_rms = float(np.median([_active_rms(a) for a, v, _, _ in loaded if v == "dato-mito-v3"]))
    gain = min(2.0, max(0.5, d_rms / max(1e-5, m_rms)))

    parts, items, words = [], [], []
    t = 0.0
    for i, (c48, voice, ln, fr) in enumerate(loaded):
        if voice == "dato-mito-v3":
            x = c48 * gain
            pk = float(np.max(np.abs(x))) if x.size else 0.0
            c48 = np.tanh(x / 0.89125) * 0.89125 if pk > 0.89125 else x
        dur = len(c48) / sr
        pm = int(ln.get("pause_after_ms", 300))
        items.append({"index": i, "file": fr["file"], "voice": voice, "text": str(ln["text"]), "start_s": round(t, 3), "end_s": round(t+dur, 3), "duration_s": round(dur, 3), "pause_after_ms": pm})
        words.append(_align_line_words(str(ln["text"]), c48, sr, t))
        parts.extend([c48, np.zeros(int(round(sr * pm / 1000.0)), dtype=np.float32)])
        t += dur + pm / 1000.0

    voices = np.concatenate(parts)
    total_s = len(voices) / sr
    vw = ad / "voices-master.wav"
    _write_wav_i16(vw, voices, sr, stereo=False)
    (ad / "timings.json").write_text(json.dumps({"title": doc.get("episode"), "count": len(items), "total_s": round(total_s, 3), "items": items}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ad / "lipsync.json").write_text(json.dumps(_compute_lipsync(voices, sr, 30)), encoding="utf-8")
    (ad / "words.json").write_text(json.dumps({"lines": words}, ensure_ascii=False), encoding="utf-8")

    bed = ad / "music-bed-v3.wav"
    _build_contextual_bed(total_s, [], None, bed, sr=sr)
    mix = ad / "voice-music-mix.wav"
    subprocess.run([sys.executable, str(MUSIC_MIX), "--music", str(bed), "--narration", str(vw), "--out", str(mix), "--duck-db", "14", "--target-lufs", "-18.0", "--ceiling-db", "-1.0", "--fade-in", "0.3", "--fade-out", "0.8"], check=True)

    cues = [
        {"name": "pop", "at_s": items[0]["start_s"], "volume": 0.2, "offset_s": 0.0},
        {"name": "pop", "at_s": items[1]["start_s"], "volume": 0.2, "offset_s": 0.0},
        {"name": "whoosh-short", "at_s": items[2]["start_s"], "volume": 0.17, "offset_s": -0.06},
        {"name": "impact-bass-1", "at_s": items[min(5, len(items)-1)]["start_s"], "volume": 0.2, "offset_s": 0.0},
        {"name": "quake-rumble" if sk == "s3" else "ping", "at_s": items[min(6, len(items)-1)]["start_s"], "volume": 0.22, "offset_s": 0.0},
        {"name": "riser", "at_s": max(0.0, round(items[-2]["start_s"] - 10.03, 3)), "volume": 0.10, "offset_s": 0.0},
        {"name": "chime", "at_s": items[-1]["start_s"], "volume": 0.22, "offset_s": 0.0},
    ]
    (ad / "sfx-cues.yaml").write_text(yaml.safe_dump({"cues": cues}, sort_keys=False), encoding="utf-8")
    (ad / "foley-sync.json").write_text(json.dumps({"hit": {"at_s": items[min(5, len(items)-1)]["start_s"]}}, indent=2) + "\n", encoding="utf-8")
    out_w = ad / "short-master.wav"
    subprocess.run([sys.executable, str(SFX_MIX), "--base", str(mix), "--cues", str(ad / "sfx-cues.yaml"), "--out", str(out_w), "--ceiling-db", "-1.0", "--sample-rate", str(sr)], check=True)
    print(f"[ep2/{sk}] AUDIO OK: {total_s:.2f}s | {len(cues)} SFX")
    return total_s


def _fx_markup(sk: str) -> str:
    if sk == "s1":
        return """
        <div class="fx-layer" id="fxMap"><div class="kicker sci">¿Existe oficialmente?</div>
          <svg width="880" height="420" viewBox="0 0 880 420"><rect x="0" y="0" width="880" height="420" rx="26" fill="#0B1924" stroke="#03F7FD" stroke-width="5"/>
            <polygon points="180,310 640,95 690,340" fill="rgba(253,139,3,0.20)" stroke="#FD8B03" stroke-width="8" stroke-dasharray="16 12"/>
            <text x="155" y="346" font-family="IBM Plex Mono" font-weight="800" font-size="28" fill="#FFE0B5">MIAMI</text>
            <text x="580" y="70" font-family="IBM Plex Mono" font-weight="800" font-size="28" fill="#FFE0B5">BERMUDAS</text>
            <text x="610" y="388" font-family="IBM Plex Mono" font-weight="800" font-size="28" fill="#FFE0B5">P. RICO</text>
          </svg>
          <div class="stamp-big">✕ SIN MAPA OFICIAL</div>
        </div>
        <div class="fx-layer" id="fxWwf"><div class="kicker sci">WWF 2013 · 15 años de datos</div>
          <div class="stats-stack">
            <div class="stat-card"><div class="stat-top"><div class="stat-num">#1</div><div class="stat-desc">Mar de China Meridional</div></div></div>
            <div class="stat-card"><div class="stat-top"><div class="stat-num warn">120K+</div><div class="stat-desc">tránsitos/año en Mar del Norte</div></div></div>
          </div>
          <div class="stamp-big ok">BERMUDAS: FUERA TOP 10</div>
        </div>
        <div class="fx-layer" id="fxRoad"><div class="kicker sci">Tráfico total vs tasa</div>
          <svg width="880" height="280" viewBox="0 0 880 280"><rect x="0" y="0" width="880" height="280" rx="24" fill="#101820" stroke="#03F7FD" stroke-width="5"/><rect x="40" y="80" width="800" height="120" rx="14" fill="#232B33"/><line x1="60" y1="140" x2="820" y2="140" stroke="#D7E2E8" stroke-width="5" stroke-dasharray="28 22"/><g id="cars"></g></svg>
          <div class="panel-note">Más tráfico = más accidentes totales</div>
        </div>"""
    if sk == "s2":
        return """
        <div class="fx-layer" id="fxCompass"><div class="kicker sci">NOAA NCEI · Declinación magnética</div>
          <svg width="820" height="440" viewBox="0 0 820 440"><rect x="0" y="0" width="820" height="440" rx="26" fill="#0B1822" stroke="#03F7FD" stroke-width="5"/>
            <circle cx="410" cy="220" r="150" fill="#102230" stroke="#03F7FD" stroke-width="7"/>
            <text x="410" y="106" text-anchor="middle" font-family="IBM Plex Mono" font-weight="800" font-size="30" fill="#03F7FD">N</text>
            <g id="ndl" transform="translate(410,220)"><polygon points="0,-105 18,0 -18,0" fill="#FD8B03"/><polygon points="0,105 18,0 -18,0" fill="#DCE6EF"/><circle cx="0" cy="0" r="14" fill="#0B0E12" stroke="#fff" stroke-width="4"/></g>
          </svg>
          <div class="stamp-big ok">LÍNEA AGÓNICA = 0°</div>
        </div>
        <div class="fx-layer" id="fxDrift"><div class="kicker warn">Error acumulativo de rumbo</div>
          <div class="panel-note">Sin GPS, olvidar el ajuste magnético desviaba kilómetros sin notarlo.</div>
          <div class="stamp-big">NO GIRA COMO VENTILADOR</div>
        </div>"""
    return """
    <div class="fx-layer" id="fxDraup"><div class="kicker sci">1 ene 1995 · Plataforma Draupner</div>
      <svg width="880" height="380" viewBox="0 0 880 380"><rect x="0" y="0" width="880" height="380" rx="26" fill="#0A1620" stroke="#03F7FD" stroke-width="5"/>
        <line x1="40" y1="270" x2="840" y2="270" stroke="rgba(255,255,255,0.2)" stroke-width="3" stroke-dasharray="10 8"/>
        <path d="M40,270 Q200,235 310,270 Q400,295 440,76 Q480,295 570,270 Q690,235 840,270" fill="none" stroke="#03F7FD" stroke-width="11" stroke-linecap="round"/>
        <text x="560" y="130" font-family="IBM Plex Mono" font-weight="900" font-size="52" fill="#FD8B03">25.6 m</text>
      </svg>
      <div class="panel-note">Primera ola vagabunda medida con láser</div>
    </div>
    <div class="fx-layer" id="fxTank"><div class="kicker warn">Southampton 2018 · Demo TV</div>
      <svg width="880" height="340" viewBox="0 0 880 340"><rect x="0" y="0" width="880" height="340" rx="26" fill="#181210" stroke="#FD8B03" stroke-width="5"/>
        <path id="tk" d="M40,220 L840,220" fill="none" stroke="#03F7FD" stroke-width="10"/>
        <rect x="290" y="148" width="300" height="38" rx="8" fill="#4C5B66" stroke="#fff" stroke-width="4"/>
      </svg>
      <div class="stamp-big warn">DEMO ≠ PRUEBA DEL CYCLOPS</div>
    </div>"""


def build_html(sk: str, sd: Path, sy: Path) -> None:
    doc = yaml.safe_load(sy.read_text(encoding="utf-8"))
    timings = json.loads((sd / "audio" / "timings.json").read_text(encoding="utf-8"))
    items, lines = timings["items"], doc["lines"]
    comp = sd / "composition"
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for fn in ("tokens.css", "components.css", "character-rig.js", "cinema-motion.js"):
        _hardlink(COMP_DIR / fn, assets / fn)
    _hardlink(LOGO_PNG, assets / "logo-dd.png")
    mw = sd / "audio" / "short-master.wav"
    _hardlink(mw, assets / "short-master.wav")
    ls = json.loads((sd / "audio" / "lipsync.json").read_text(encoding="utf-8"))
    fl = json.loads((sd / "audio" / "foley-sync.json").read_text(encoding="utf-8"))
    wl = json.loads((sd / "audio" / "words.json").read_text(encoding="utf-8"))["lines"]
    with wave.open(str(mw), "rb") as wf:
        total_s = round(wf.getnframes() / float(wf.getframerate()), 2)

    rows = [{"n": int(ln["n"]), "voice": str(ln["voice"]), "emotion": str((ln.get("emotion") or {}).get("emotion") or "happy"), "text": str(ln["text"]), "start": round(float(tm["start_s"]), 3), "end": round(float(tm["end_s"]), 3), "words": wl[i]} for i, (ln, tm) in enumerate(zip(lines, items))]
    title = str(doc["title"])
    ep_id = str(doc["episode"])
    payload = json.dumps({"title": title, "duration": total_s, "rows": rows, "foley": fl, "fps": ls.get("fps", 30), "mouth": ls.get("mouth", [])}, ensure_ascii=False).replace("</", "<\\/")

    if sk == "s1":
        plan = """function shot(n){ if(n===1)return{l:'cuM',f:null,m:'myth'}; if(n===2)return{l:'cuD',f:null,m:'ocean'}; if(n===3)return{l:'ev',f:'fxMap',m:'ocean'}; if(n===4)return{l:'soloM',f:null,m:'myth'}; if(n<=8)return{l:'ev',f:'fxWwf',m:'ocean'}; if(n===9)return{l:'ev',f:'fxRoad',m:'ocean'}; if(n===10)return{l:'soloM',f:null,m:'myth'}; if(n<=12)return{l:'soloD',f:null,m:'ocean'}; return{l:'duo',f:null,m:'ocean'}; }"""
        anim = """if(s.f==='fxRoad'){let c='';for(let i=0;i<5;i++){const x=50+((i*165+t*200)%760);c+=`<rect x="${x.toFixed(1)}" y="${i%2===0?100:160}" width="68" height="28" rx="6" fill="${i%2===0?'#03F7FD':'#FD8B03'}"/>`;}el('cars').innerHTML=c;}"""
    elif sk == "s2":
        plan = """function shot(n){ if(n===1)return{l:'cuM',f:null,m:'myth'}; if(n===2)return{l:'cuD',f:null,m:'ocean'}; if(n<=4)return{l:'ev',f:'fxCompass',m:'ocean'}; if(n===5)return{l:'soloM',f:null,m:'myth'}; if(n<=8)return{l:'ev',f:'fxCompass',m:'ocean'}; if(n===9)return{l:'ev',f:'fxDrift',m:'danger'}; if(n===10)return{l:'soloM',f:null,m:'myth'}; if(n===11)return{l:'soloD',f:null,m:'ocean'}; return{l:'duo',f:null,m:'ocean'}; }"""
        anim = """if(s.f==='fxCompass'){el('ndl').setAttribute('transform',`translate(410,220) rotate(${(Math.sin(t*0.9)*12).toFixed(1)})`);}"""
    else:
        plan = """function shot(n){ if(n===1)return{l:'cuM',f:null,m:'myth'}; if(n===2)return{l:'cuD',f:null,m:'ocean'}; if(n<=4)return{l:'ev',f:'fxDraup',m:'ocean'}; if(n===5)return{l:'soloM',f:null,m:'myth'}; if(n<=8)return{l:'ev',f:'fxTank',m:'danger'}; if(n===9)return{l:'soloD',f:null,m:'ocean'}; if(n===10)return{l:'soloM',f:null,m:'myth'}; return{l:'duo',f:null,m:'ocean'}; }"""
        anim = """if(s.f==='fxTank'){const p=[];for(let x=40;x<=840;x+=20){const u=(x-40)/800;const y=220-Math.exp(-Math.pow((u-0.5)*5,2))*95*Math.sin(t*4)*Math.sin(t*4)-Math.sin(u*16-t*6)*14;p.push(`${x},${y.toFixed(1)}`);}el('tk').setAttribute('d','M'+p.join(' L'));}"""

    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="assets/tokens.css"><link rel="stylesheet" href="assets/components.css">
<style>
html,body{{margin:0;padding:0;width:1080px;height:1920px;overflow:hidden;background:#0D1218;color:var(--dd-ink);font-family:var(--dd-font-body);}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0D1218;}}#cam{{position:absolute;inset:0;transform-origin:540px 960px;}}
.bg-mood{{position:absolute;inset:-180px;opacity:0;}}#bgM{{background:radial-gradient(circle at 28% 26%,rgba(253,139,3,0.34),transparent 52%),#151210;}}#bgO{{background:radial-gradient(circle at 72% 24%,rgba(3,247,253,0.28),transparent 52%),#0A141B;}}#bgD{{background:radial-gradient(circle at 50% 34%,rgba(245,92,48,0.30),transparent 52%),#181010;}}
.grid{{position:absolute;inset:-180px;background-image:linear-gradient(rgba(255,255,255,0.03) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,0.03) 1px,transparent 1px);background-size:68px 68px;}}
.top-bar{{position:absolute;top:82px;left:68px;right:68px;display:flex;justify-content:space-between;align-items:center;z-index:30;}}
.pill{{font-family:var(--dd-font-mono);font-size:28px;font-weight:800;padding:10px 22px;border-radius:999px;background:rgba(14,18,24,0.92);border:2px solid var(--dd-dato);color:var(--dd-dato);}}.pill.myth{{border-color:var(--dd-mito);color:var(--dd-mito);}}.pill.danger{{border-color:#F5A623;color:#F5A623;}}
.logo{{width:76px;height:76px;}}.prog{{position:absolute;top:184px;left:68px;right:68px;height:10px;border-radius:999px;background:rgba(255,255,255,0.14);overflow:hidden;z-index:30;}}.prog i{{display:block;height:100%;width:0%;background:linear-gradient(90deg,var(--dd-mito),var(--dd-dato));}}
.title-box{{position:absolute;top:214px;left:68px;right:68px;z-index:28;}}.title-box h1{{margin:0;font-family:var(--dd-font-title);font-size:52px;line-height:1.06;font-weight:800;color:#fff;}}
.fx-stage{{position:absolute;top:382px;left:64px;right:64px;height:960px;display:flex;align-items:center;justify-content:center;z-index:16;}}.fx-layer{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px;opacity:0;pointer-events:none;}}
.kicker{{font-family:var(--dd-font-mono);font-size:28px;font-weight:800;letter-spacing:0.1em;padding:10px 24px;border-radius:999px;background:rgba(14,18,24,0.92);border:2px solid #03F7FD;color:#03F7FD;text-transform:uppercase;}}.kicker.warn{{border-color:#F5A623;color:#F5A623;}}
.stamp-big{{font-family:var(--dd-font-mono);font-size:42px;font-weight:800;padding:16px 34px;border-radius:18px;border:6px solid #FF681D;color:#FF681D;background:rgba(14,17,22,0.96);text-align:center;}}.stamp-big.ok{{border-color:#18A87A;color:#18A87A;}}.stamp-big.warn{{border-color:#F5A623;color:#F5A623;}}
.stats-stack{{display:flex;flex-direction:column;gap:24px;width:100%;max-width:900px;}}.stat-card{{background:rgba(16,22,28,0.95);border:3px solid var(--dd-border-strong);border-radius:26px;padding:30px 36px;}}.stat-top{{display:flex;justify-content:space-between;align-items:baseline;gap:18px;}}.stat-num{{font-family:var(--dd-font-title);font-size:84px;font-weight:900;color:#03F7FD;}}.stat-num.warn{{color:#FD8B03;}}.stat-desc{{font-family:var(--dd-font-title);font-size:34px;font-weight:700;color:#F2F6F7;text-align:right;}}
.panel-note{{font-family:var(--dd-font-title);font-size:38px;font-weight:700;text-align:center;color:#F3F6F8;max-width:820px;}}
.cast-cam{{position:absolute;left:0;right:0;top:700px;height:780px;z-index:15;pointer-events:none;}}.host-wrap{{position:absolute;width:560px;height:608px;top:60px;transform-origin:280px 304px;}}
.cap-zone{{position:absolute;left:54px;right:54px;bottom:146px;z-index:32;display:flex;flex-direction:column;align-items:center;gap:12px;}}.role-chip{{font-family:var(--dd-font-mono);font-size:28px;font-weight:800;padding:7px 22px;border-radius:999px;background:rgba(14,18,24,0.94);border:2.5px solid var(--dd-dato);color:var(--dd-dato);}}.role-chip.mito{{border-color:var(--dd-mito);color:var(--dd-mito);}}
.karaoke-box{{background:rgba(12,16,22,0.92);border:3.5px solid rgba(3,247,253,0.6);border-radius:26px;padding:26px 34px;min-height:154px;width:100%;box-sizing:border-box;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:10px 16px;}}.karaoke-box.mito{{border-color:rgba(253,139,3,0.65);}}
.kw{{font-family:var(--dd-font-title);font-size:54px;font-weight:800;line-height:1.12;color:rgba(255,255,255,0.34);padding:4px 10px;border-radius:12px;}}.kw.past{{color:#fff;}}.kw.act{{color:#0B0E12;background:#03F7FD;}}.karaoke-box.mito .kw.act{{background:#FD8B03;}}
.cta-bar{{position:absolute;left:68px;right:68px;bottom:50px;z-index:34;text-align:center;font-family:var(--dd-font-mono);font-size:28px;font-weight:800;color:#0b0d10;background:var(--dd-dato);padding:18px 26px;border-radius:18px;opacity:0;}}
</style></head><body><div id="root" data-composition-id="{ep_id}" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{total_s}">
<audio id="short-audio" src="assets/short-master.wav" data-start="0" data-duration="{total_s}" data-track-index="0"></audio>
<div id="cam"><div class="bg-mood" id="bgM"></div><div class="bg-mood" id="bgO"></div><div class="bg-mood" id="bgD"></div><div class="grid"></div>
<div class="fx-stage">{_fx_markup(sk)}</div>
<div class="cast-cam" id="cast"><div class="host-wrap" id="hM"><div id="mSvg"></div></div><div class="host-wrap" id="hD"><div id="dSvg"></div></div></div></div>
<div class="top-bar"><span class="pill" id="badge">DATO VS DATO</span><img class="logo" src="assets/logo-dd.png" alt="DD"></div>
<div class="prog"><i id="pf"></i></div><div class="title-box"><h1>{title}</h1></div>
<div class="cap-zone"><div class="role-chip" id="rt">MITO</div><div class="karaoke-box" id="kb"></div></div>
<div class="cta-bar" id="cta">▶ VIDEO COMPLETO EN EL CANAL</div>
<script src="assets/character-rig.js"></script><script src="assets/cinema-motion.js"></script>
<script>
const DATA={payload},CM=window.DDCinema,el=id=>document.getElementById(id);
const rigM=window.DDCharacterRig.mount(el('mSvg'),{{role:'mito',blinkSeed:1.3}}),rigD=window.DDCharacterRig.mount(el('dSvg'),{{role:'dato',blinkSeed:0}});
{plan}
const CH=DATA.rows.map(r=>{{const ws=r.words||[];const c=[];let q=[];for(let i=0;i<ws.length;i++){{q.push(ws[i]);if(q.length>=5||(q.length>=3&&/[.,!?;:]$/.test(ws[i].w))||i===ws.length-1){{c.push({{w:q,s:q[0].s,e:q[q.length-1].e}});q=[];}}}}return c;}});
let lk='',lw=-2;
function renderAt(t){{
  const p=CM.clamp01(t/Math.max(0.1,DATA.duration));el('pf').style.width=`${{(p*100).toFixed(1)}}%`;
  let idx=DATA.rows.findIndex(r=>t<r.end+0.34);if(idx<0)idx=DATA.rows.length-1;
  const r=DATA.rows[idx],s=shot(r.n),im=r.voice==='dialogue',lt=Math.max(0,t-r.start),mv=(DATA.mouth||[])[Math.min((DATA.mouth||[0]).length-1,Math.floor(t*30))]||0;
  el('bgM').style.opacity=s.m==='myth'?'1':'0';el('bgO').style.opacity=s.m==='ocean'?'1':'0';el('bgD').style.opacity=s.m==='danger'?'1':'0';
  document.querySelectorAll('.fx-layer').forEach(n=>n.style.opacity=n.id===s.f?'1':'0');
  {anim}
  const hm=el('hM'),hd=el('hD');
  if(s.l==='ev'){{el('cast').style.opacity='0';}}
  else if(s.l==='cuM'||s.l==='soloM'){{el('cast').style.opacity='1';hm.style.left='260px';hm.style.opacity='1';hm.style.transform=`scale(${{s.l==='cuM'?1.35:1.18}})`;hd.style.opacity='0';}}
  else if(s.l==='cuD'||s.l==='soloD'){{el('cast').style.opacity='1';hd.style.left='260px';hd.style.opacity='1';hd.style.transform=`scale(${{s.l==='cuD'?1.35:1.18}})`;hm.style.opacity='0';}}
  else{{el('cast').style.opacity='1';hm.style.left='12px';hm.style.opacity='1';hm.style.transform='scale(0.92)';hd.style.left='508px';hd.style.opacity='1';hd.style.transform='scale(0.92)';}}
  window.DDCharacterRig.setState(rigM,{{t,emotion:im?r.emotion:'happy',speaking:im,mouth:im?mv:0,gesture:s.l==='duo'?'cheer':'point'}});
  window.DDCharacterRig.setState(rigD,{{t,emotion:!im?r.emotion:'happy',speaking:!im,mouth:!im?mv:0,gesture:s.l==='duo'?'cheer':'point'}});
  const cs=CH[idx]||[];let ci=cs.findIndex(c=>t<c.e+0.08);if(ci<0)ci=Math.max(0,cs.length-1);const ch=cs[ci];
  if(ch){{let wi=ch.w.findIndex(x=>t>=x.s-0.03&&t<x.e+0.03);if(wi<0)wi=t>=ch.e?ch.w.length:-1;const k=idx+'-'+ci;if(k!==lk||wi!==lw){{lk=k;lw=wi;el('kb').innerHTML=ch.w.map((x,i)=>`<span class="${{i<wi?'kw past':i===wi?'kw act':'kw'}}">${{x.w.replace(/</g,'&lt;')}}</span>`).join('');}}}}
  el('kb').className='karaoke-box '+(im?'mito':'');el('rt').className='role-chip '+(im?'mito':'');el('rt').textContent=im?'MITO':'DATO';
  el('badge').className='pill '+(s.m==='myth'?'myth':s.m==='danger'?'danger':'');el('badge').textContent=p>0.88?'SIGUE AL CANAL':'DATO VS DATO';el('cta').style.opacity=p>0.88?'1':'0';
}}
window.addEventListener('hf-seek',e=>renderAt(e.detail.time));renderAt(0);
window.__hf=window.__hf||{{}};window.__hf.buildReady=window.__hf.buildReady||{{}};window.__hf.buildReady['{ep_id}']=Promise.resolve(true);
</script></body></html>"""
    (comp / "index.html").write_text(html, encoding="utf-8")
    print(f"[ep2/{sk}] WROTE v3 HTML ({len(rows)} lines, {total_s}s)")


def main() -> None:
    for i in (1, 2, 3):
        sk = f"s{i}"
        sd = SHORTS_ROOT / sk
        sy = SHORTS_ROOT / f"short-{i}.yaml"
        build_audio(sk, sd, sy)
        build_html(sk, sd, sy)


if __name__ == "__main__":
    main()

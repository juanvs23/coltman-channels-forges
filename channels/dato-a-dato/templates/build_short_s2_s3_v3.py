#!/usr/bin/env python3
"""Build Short 2 & Short 3 v3 (audio master + karaoke words + 9:16 HTML composition).

Reuses DSP helpers from `build_short_audio.py` and the approved v3 visual language
(`cinema-motion.js`, §5 staging, karaoke captions, mood lighting, real SVG logos,
dedicated per-beat props, and zero voice EQ).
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
ORGS_DIR = CHANNEL_DIR / "assets" / "branding" / "orgs"
LOGO_PNG = CHANNEL_DIR / "assets" / "branding" / "logo-dd-transparent.png"


def _hardlink(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    os.link(src, dst)


def _find_word_t(wlist: list[dict], substr: str, fallback: float) -> float:
    for w in wlist:
        if substr in w["w"].lower():
            return float(w["s"])
    return fallback


def rebuild_audio(short_key: str, sd: Path, short_yaml: Path) -> tuple[float, list[dict], dict]:
    audio_dir = sd / "audio"
    frag_dir = audio_dir / "fragments"
    man = json.loads((frag_dir / "manifest.json").read_text(encoding="utf-8"))
    doc = yaml.safe_load(short_yaml.read_text(encoding="utf-8"))
    lines = doc["lines"]
    frags = man["fragments"]
    assert len(lines) == len(frags)

    sr_out = 48000
    parts: list[np.ndarray] = []
    items: list[dict] = []
    words_by_line: list[list[dict]] = []
    t_cur = 0.0
    trimmed_total = 0.0

    for i, (ln, fr) in enumerate(zip(lines, frags)):
        raw, sr_in = _read_wav_mono_f32(frag_dir / fr["file"])
        clean, tl, tt = _trim_outer_silence(raw, sr_in)
        trimmed_total += tl + tt
        c48 = _resample_linear(clean, sr_in, sr_out)
        dur = len(c48) / sr_out
        st = t_cur
        en = st + dur
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        if nxt is None:
            pause_ms = 1200
        elif (nxt.get("emotion") or {}).get("emotion") == "sad":
            pause_ms = 460
        elif nxt.get("voice") != ln.get("voice"):
            pause_ms = 340
        else:
            pause_ms = 300
        items.append({
            "index": i, "file": fr["file"], "voice": fr["voice"], "text": str(ln["text"]),
            "start_s": round(st, 3), "end_s": round(en, 3), "duration_s": round(dur, 3), "pause_after_ms": pause_ms,
        })
        words_by_line.append(_align_line_words(str(ln["text"]), c48, sr_out, st))
        parts.append(c48)
        parts.append(np.zeros(int(round(sr_out * pause_ms / 1000.0)), dtype=np.float32))
        t_cur = en + pause_ms / 1000.0

    voices = np.concatenate(parts)
    total_s = len(voices) / sr_out
    voices_wav = audio_dir / "voices-master.wav"
    _write_wav_i16(voices_wav, voices, sr_out, stereo=False)
    (audio_dir / "timings.json").write_text(
        json.dumps({"title": doc.get("episode") or sd.name, "count": len(items), "total_s": round(total_s, 3), "items": items}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (audio_dir / "lipsync.json").write_text(json.dumps(_compute_lipsync(voices, sr_out, fps=30)), encoding="utf-8")
    (audio_dir / "words.json").write_text(json.dumps({"lines": words_by_line}, ensure_ascii=False), encoding="utf-8")

    sober_spans = [(tm["start_s"], tm["end_s"] + 0.4) for ln, tm in zip(lines, items) if (ln.get("emotion") or {}).get("emotion") == "sad"]
    if short_key == "s2":
        drop_at = items[6]["start_s"]
        dry_drop = (max(0.0, round(drop_at - 0.32, 3)), round(drop_at, 3))
        climax_at = items[14]["start_s"]
        s1_t = round(_find_word_t(words_by_line[14], "agáchate", climax_at + 1.4), 3)
        s2_t = round(_find_word_t(words_by_line[14], "cúbrete", climax_at + 2.2), 3)
        s3_t = round(_find_word_t(words_by_line[14], "sujétate", climax_at + 2.9), 3)
        foley = {"quake": {"at_s": items[6]["start_s"]}, "alert": {"at_s": items[8]["start_s"] + 0.5}, "steps": {"s1": s1_t, "s2": s2_t, "s3": s3_t, "ok": round(s3_t + 0.6, 3)}}
        cues = [
            {"name": "whoosh-short", "at_s": items[1]["start_s"], "volume": 0.17, "offset_s": -0.08},
            {"name": "ping", "at_s": items[3]["start_s"] + 0.2, "volume": 0.20, "offset_s": 0.0},
            {"name": "quake-rumble", "at_s": items[6]["start_s"], "volume": 0.28, "offset_s": 0.0},
            {"name": "notification", "at_s": items[8]["start_s"] + 0.5, "volume": 0.22, "offset_s": 0.0},
            {"name": "sparkle", "at_s": items[9]["start_s"] + 0.6, "volume": 0.18, "offset_s": 0.0},
            {"name": "error", "at_s": items[11]["start_s"] + 1.5, "volume": 0.18, "offset_s": 0.0},
            {"name": "riser", "at_s": max(0.0, round(climax_at - 10.03, 3)), "volume": 0.10, "offset_s": 0.0},
            {"name": "click", "at_s": s1_t, "volume": 0.20, "offset_s": 0.0},
            {"name": "click", "at_s": s2_t, "volume": 0.20, "offset_s": 0.0},
            {"name": "click", "at_s": s3_t, "volume": 0.20, "offset_s": 0.0},
            {"name": "chime", "at_s": round(s3_t + 0.6, 3), "volume": 0.24, "offset_s": 0.0},
        ]
    else:
        reject_at = round(items[8]["start_s"] + items[8]["duration_s"] - 0.85, 3)
        dry_drop = (max(0.0, round(reject_at - 0.35, 3)), round(reject_at - 0.02, 3))
        climax_at = items[13]["start_s"]
        s1_t = round(_find_word_t(words_by_line[13], "agacharte", climax_at + 1.4), 3)
        s2_t = round(_find_word_t(words_by_line[13], "cubrirte", climax_at + 2.2), 3)
        s3_t = round(_find_word_t(words_by_line[13], "sujetarte", climax_at + 3.0), 3)
        foley = {
            "slam": {"at_s": round(items[7]["start_s"] + 1.8, 3)},
            "reject": {"at_s": reject_at},
            "adobe": {"at_s": items[10]["start_s"]},
            "steps": {"s1": s1_t, "s2": s2_t, "s3": s3_t, "ok": round(s3_t + 0.6, 3)},
        }
        cues = [
            {"name": "whoosh-short", "at_s": items[1]["start_s"], "volume": 0.17, "offset_s": -0.08},
            {"name": "wood-creak", "at_s": items[2]["start_s"] + 0.4, "volume": 0.19, "offset_s": 0.0},
            {"name": "whoosh-short", "at_s": items[3]["start_s"], "volume": 0.17, "offset_s": -0.08},
            {"name": "object-crash", "at_s": round(items[7]["start_s"] + 1.8, 3), "volume": 0.26, "offset_s": 0.0},
            {"name": "pop", "at_s": items[8]["start_s"] + 0.4, "volume": 0.22, "offset_s": 0.0},
            {"name": "pop", "at_s": round(_find_word_t(words_by_line[8], "earthquake", items[8]["start_s"] + 2.4), 3), "volume": 0.22, "offset_s": 0.0},
            {"name": "impact-bass-1", "at_s": reject_at, "volume": 0.22, "offset_s": 0.0},
            {"name": "error", "at_s": reject_at, "volume": 0.18, "offset_s": 0.02},
            {"name": "wood-creak", "at_s": items[10]["start_s"] + 0.35, "volume": 0.20, "offset_s": 0.0},
            {"name": "riser", "at_s": max(0.0, round(climax_at - 10.03, 3)), "volume": 0.10, "offset_s": 0.0},
            {"name": "click", "at_s": s1_t, "volume": 0.20, "offset_s": 0.0},
            {"name": "click", "at_s": s2_t, "volume": 0.20, "offset_s": 0.0},
            {"name": "click", "at_s": s3_t, "volume": 0.20, "offset_s": 0.0},
            {"name": "chime", "at_s": round(s3_t + 0.6, 3), "volume": 0.24, "offset_s": 0.0},
        ]

    (audio_dir / "foley-sync.json").write_text(json.dumps(foley, indent=2) + "\n", encoding="utf-8")
    (audio_dir / "sfx-cues.yaml").write_text(yaml.safe_dump({"cues": cues}, sort_keys=False), encoding="utf-8")

    bed_wav = audio_dir / "music-bed-v3.wav"
    _build_contextual_bed(total_s, sober_spans, dry_drop, bed_wav, sr=sr_out)
    mix_wav = audio_dir / "voice-music-mix.wav"
    subprocess.run([
        sys.executable, str(MUSIC_MIX),
        "--music", str(bed_wav), "--narration", str(voices_wav), "--out", str(mix_wav),
        "--duck-db", "14", "--target-lufs", "-18.0", "--ceiling-db", "-1.0",
        "--fade-in", "0.35", "--fade-out", "0.9",
    ], check=True)
    master_wav = audio_dir / "short-master.wav"
    subprocess.run([
        sys.executable, str(SFX_MIX),
        "--base", str(mix_wav), "--cues", str(audio_dir / "sfx-cues.yaml"), "--out", str(master_wav),
        "--ceiling-db", "-1.0", "--sample-rate", str(sr_out),
    ], check=True)
    print(f"[{short_key}] AUDIO v3 OK: {total_s:.2f}s (trimmed {trimmed_total:.2f}s) | {len(cues)} SFX")
    return total_s, items, foley


def _fx_html_s2() -> str:
    return """
      <div class="fx-layer" id="fxWaveP">
        <div class="wave-card cyan">
          <div class="wave-hdr cyan">ONDA P <span>5–8 KM/S · PRIMERA</span></div>
          <svg width="920" height="300" viewBox="0 0 920 300" style="display:block;width:100%;height:auto">
            <line x1="36" y1="150" x2="884" y2="150" stroke="rgba(255,255,255,0.16)" stroke-width="3" stroke-dasharray="10 10"/>
            <g id="pPulses"></g>
            <text x="460" y="268" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#7BF9FF">COMPRESIÓN RÁPIDA · POCO DAÑO</text>
          </svg>
        </div>
      </div>

      <div class="fx-layer" id="fxRace">
        <div class="kicker sci">Carrera dentro de la corteza</div>
        <div class="stats-stack">
          <div class="stat-card">
            <div class="stat-top"><div class="stat-num">5–8</div><div class="stat-desc">km/s · Onda P<br>llega primero</div></div>
            <div class="bar-track"><div class="bar-fill" id="rP" style="width:0%;background:#03F7FD"></div></div>
          </div>
          <div class="stat-card">
            <div class="stat-top"><div class="stat-num warn">3–5</div><div class="stat-desc">km/s · Onda S<br>sacudida fuerte</div></div>
            <div class="bar-track"><div class="bar-fill" id="rS" style="width:0%;background:#FD8B03"></div></div>
          </div>
        </div>
      </div>

      <div class="fx-layer" id="fxWaveS">
        <div class="wave-card">
          <div class="wave-hdr">ONDA S <span>SACUDIDA LATERAL</span></div>
          <svg width="920" height="310" viewBox="0 0 920 310" style="display:block;width:100%;height:auto">
            <line x1="36" y1="145" x2="884" y2="145" stroke="rgba(255,255,255,0.16)" stroke-width="3" stroke-dasharray="10 10"/>
            <path id="sPath" d="M36,145 L884,145" fill="none" stroke="#FD8B03" stroke-width="11" stroke-linecap="round"/>
            <text x="460" y="274" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFC06E">ROMPE ESTRUCTURAS</text>
          </svg>
        </div>
      </div>

      <div class="fx-layer" id="fxShakeAlert">
        <div class="kicker sci">Alerta temprana real</div>
        <div class="org-plate lg"><img src="assets/orgs/usgs.svg" alt="USGS"></div>
        <div class="stamp-big ok" id="saPill">SHAKEALERT · CALIFORNIA</div>
        <div class="panel-note">Detecta la onda P y dispara aviso antes de la onda S</div>
      </div>

      <div class="fx-layer" id="fxSpeed">
        <div class="kicker sci">Roca vs señal electrónica</div>
        <div class="stats-stack">
          <div class="stat-card">
            <div class="stat-top"><div class="stat-num">LUZ</div><div class="stat-desc">Alerta en tu teléfono<br>casi instantánea</div></div>
            <div class="bar-track"><div class="bar-fill" style="width:100%;background:#03F7FD"></div></div>
          </div>
          <div class="stat-card">
            <div class="stat-top"><div class="stat-num warn">3–5</div><div class="stat-desc">km/s · Onda S<br>frenada por la roca</div></div>
            <div class="bar-track"><div class="bar-fill" style="width:26%;background:#FD8B03"></div></div>
          </div>
        </div>
      </div>

      <div class="fx-layer" id="fxStairs">
        <div class="stamp-big warn">! NO CORRAS</div>
        <svg width="780" height="320" viewBox="0 0 780 320">
          <rect x="0" y="0" width="780" height="320" rx="26" fill="rgba(22,16,14,0.94)" stroke="#F5A623" stroke-width="5"/>
          <path d="M120,260 H250 V210 H380 V160 H510 V110 H660" fill="none" stroke="#9AA9B3" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
          <line x1="250" y1="60" x2="530" y2="260" stroke="#FF681D" stroke-width="16" stroke-linecap="round"/>
          <line x1="530" y1="60" x2="250" y2="260" stroke="#FF681D" stroke-width="16" stroke-linecap="round"/>
        </svg>
        <div class="panel-note">Escaleras = zona de caídas durante sacudida</div>
      </div>

      <div class="fx-layer" id="fxSteps">
        <div class="steps-v">
          <div class="step-v" id="st1"><b>01</b><span>Agáchate</span></div>
          <div class="step-v" id="st2"><b>02</b><span>Cúbrete</span></div>
          <div class="step-v" id="st3"><b>03</b><span>Sujétate</span></div>
        </div>
        <div class="stamp-big ok" id="okStamp">✓ VERIFICADO</div>
      </div>
"""


def _fx_html_s3() -> str:
    return """
      <div class="fx-layer" id="fxOldAdobe">
        <div class="kicker warn">Origen histórico del mito</div>
        <svg width="860" height="380" viewBox="0 0 860 380">
          <rect x="0" y="0" width="860" height="380" rx="26" fill="rgba(26,18,16,0.94)" stroke="#F5A623" stroke-width="5"/>
          <line x1="60" y1="326" x2="800" y2="326" stroke="#7A8994" stroke-width="10" stroke-linecap="round"/>
          <rect x="190" y="110" width="480" height="214" fill="#9D6B48" stroke="#0B0E12" stroke-width="8"/>
          <rect x="365" y="150" width="130" height="174" fill="#2A1D16" stroke="#F5A623" stroke-width="12"/>
          <text x="430" y="76" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="30" fill="#FFC06E">ADOBE ANTIGUO · MARCO SÓLIDO</text>
        </svg>
      </div>

      <div class="fx-layer" id="fxModern">
        <div class="kicker sci">Construcción moderna</div>
        <svg width="860" height="340" viewBox="0 0 860 340">
          <rect x="0" y="0" width="860" height="340" rx="26" fill="rgba(14,20,26,0.94)" stroke="#03F7FD" stroke-width="5"/>
          <line x1="60" y1="286" x2="800" y2="286" stroke="#7A8994" stroke-width="10"/>
          <rect x="160" y="80" width="540" height="204" fill="#2B3742" stroke="#03F7FD" stroke-width="8"/>
          <rect x="365" y="120" width="130" height="164" fill="#182028" stroke="#03F7FD" stroke-width="8"/>
          <text x="430" y="54" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#7BF9FF">MISMA RESISTENCIA QUE EL RESTO DEL MURO</text>
        </svg>
      </div>

      <div class="fx-layer" id="fxSideHit">
        <div class="kicker danger">Exposición lateral</div>
        <svg width="860" height="360" viewBox="0 0 860 360">
          <rect x="0" y="0" width="860" height="360" rx="26" fill="rgba(22,16,14,0.94)" stroke="#FF681D" stroke-width="5"/>
          <rect x="365" y="84" width="130" height="226" fill="#1B2229" stroke="#C8D2D8" stroke-width="8"/>
          <circle cx="430" cy="176" r="24" fill="#E8F4F6"/>
          <rect x="406" y="206" width="48" height="72" rx="14" fill="#E8F4F6"/>
          <g id="hitArrows">
            <path d="M120,160 L345,160 M345,160 L315,142 M345,160 L315,178" stroke="#FF681D" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M740,210 L515,210 M515,210 L545,192 M515,210 L545,228" stroke="#FF681D" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
          <text x="430" y="54" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-weight="800" font-size="28" fill="#FFC06E">OBJETOS ENTRAN DE COSTADO</text>
        </svg>
      </div>

      <div class="fx-layer" id="fxDoorSlam">
        <div class="kicker danger">Riesgo de puerta batiente</div>
        <svg width="860" height="380" viewBox="0 0 860 380">
          <rect x="0" y="0" width="860" height="380" rx="26" fill="rgba(22,16,14,0.94)" stroke="#FF681D" stroke-width="5"/>
          <rect x="355" y="70" width="150" height="256" fill="#181F26" stroke="#C8D2D8" stroke-width="9"/>
          <g id="doorLeaf" transform="translate(362,76)">
            <rect x="0" y="0" width="128" height="244" fill="#8C5633" stroke="#0B0E12" stroke-width="7"/>
            <circle cx="104" cy="128" r="10" fill="#F5C76B"/>
          </g>
        </svg>
        <div class="stamp-big" id="slamStamp">✕ GOLPEA FUERTE</div>
      </div>

      <div class="fx-layer" id="fxDoorOrgs">
        <div class="kicker sci">Recomendación oficial</div>
        <div class="org-plate lg"><img src="assets/orgs/usgs.svg" alt="USGS"></div>
        <div class="org-plate neutral" id="lgEca">Earthquake Country Alliance</div>
        <div class="stamp-big" id="rejectStamp">✕ DESACONSEJADO</div>
      </div>

      <div class="fx-layer" id="fxAdobeCrack">
        <div class="stamp-big warn">! CON MATIZ · ADOBE</div>
        <svg width="860" height="360" viewBox="0 0 860 360">
          <rect x="0" y="0" width="860" height="360" rx="26" fill="rgba(26,18,16,0.94)" stroke="#F5A623" stroke-width="5"/>
          <polygon points="190,140 430,48 670,140" fill="#8C4832" stroke="#0B0E12" stroke-width="8"/>
          <rect x="220" y="140" width="420" height="176" fill="#B57B52" stroke="#0B0E12" stroke-width="8"/>
          <path id="ac1" d="M310,142 L338,196 L300,248 L342,314" fill="none" stroke="#180E0C" stroke-width="10" stroke-linecap="round" stroke-dasharray="260" stroke-dashoffset="260"/>
          <path id="ac2" d="M560,142 L532,202 L572,256 L530,314" fill="none" stroke="#180E0C" stroke-width="10" stroke-linecap="round" stroke-dasharray="260" stroke-dashoffset="260"/>
        </svg>
        <div class="panel-note">Requiere refuerzo estructural antes del sismo</div>
      </div>

      <div class="fx-layer" id="fxTable">
        <div class="kicker sci">Escudo superior</div>
        <svg width="860" height="340" viewBox="0 0 860 340">
          <rect x="0" y="0" width="860" height="340" rx="26" fill="rgba(12,24,22,0.94)" stroke="#18A87A" stroke-width="5"/>
          <line x1="60" y1="292" x2="800" y2="292" stroke="#7A8994" stroke-width="10"/>
          <rect x="220" y="130" width="420" height="28" rx="6" fill="#5A6C78" stroke="#0B0E12" stroke-width="7"/>
          <rect x="250" y="158" width="24" height="132" fill="#46545E" stroke="#0B0E12" stroke-width="6"/>
          <rect x="586" y="158" width="24" height="132" fill="#46545E" stroke="#0B0E12" stroke-width="6"/>
          <circle cx="430" cy="212" r="24" fill="#E8F4F6"/>
          <rect x="394" y="236" width="72" height="52" rx="14" fill="#18A87A"/>
          <path d="M310,44 L310,118 M430,34 L430,118 M550,44 L550,118" stroke="#F5A623" stroke-width="8" stroke-linecap="round"/>
        </svg>
      </div>

      <div class="fx-layer" id="fxSteps">
        <div class="steps-v">
          <div class="step-v" id="st1"><b>01</b><span>Agáchate</span></div>
          <div class="step-v" id="st2"><b>02</b><span>Cúbrete</span></div>
          <div class="step-v" id="st3"><b>03</b><span>Sujétate</span></div>
        </div>
        <div class="stamp-big ok" id="okStamp">✓ VERIFICADO</div>
      </div>
"""


def build_composition(short_key: str, sd: Path, short_yaml: Path) -> Path:
    doc = yaml.safe_load(short_yaml.read_text(encoding="utf-8"))
    timings = json.loads((sd / "audio" / "timings.json").read_text(encoding="utf-8"))
    items = timings["items"]
    lines = doc["lines"]
    comp = sd / "composition"
    assets = comp / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for fname in ("tokens.css", "components.css", "character-rig.js", "cinema-motion.js"):
        _hardlink(COMP_DIR / fname, assets / fname)
    _hardlink(LOGO_PNG, assets / "logo-dd.png")
    for org_svg in ("usgs.svg", "fema.svg"):
        if (ORGS_DIR / org_svg).is_file():
            _hardlink(ORGS_DIR / org_svg, assets / "orgs" / org_svg)
    master_wav = sd / "audio" / "short-master.wav"
    _hardlink(master_wav, assets / "short-master.wav")
    lipsync = json.loads((sd / "audio" / "lipsync.json").read_text(encoding="utf-8"))
    foley = json.loads((sd / "audio" / "foley-sync.json").read_text(encoding="utf-8"))
    words_lines = json.loads((sd / "audio" / "words.json").read_text(encoding="utf-8"))["lines"]
    with wave.open(str(master_wav), "rb") as wf:
        total_s = round(wf.getnframes() / float(wf.getframerate()), 2)

    rows = []
    for i, (ln, tm) in enumerate(zip(lines, items)):
        eo = ln.get("emotion")
        rows.append({
            "n": int(ln["n"]),
            "voice": str(ln["voice"]),
            "speaker": str(ln.get("speaker") or ("DATO" if ln["voice"] == "narration" else "MITO")),
            "emotion": str(eo["emotion"]) if isinstance(eo, dict) and eo.get("emotion") else "happy",
            "text": str(ln["text"]),
            "start": round(float(tm["start_s"]), 3),
            "end": round(float(tm["end_s"]), 3),
            "words": words_lines[i] if i < len(words_lines) else [],
        })

    title = str(doc.get("title") or sd.name)
    ep_id = str(doc.get("episode") or sd.name)
    payload = json.dumps({"title": title, "duration": total_s, "rows": rows, "foley": foley, "fps": lipsync.get("fps", 30), "mouth": lipsync.get("mouth", [])}, ensure_ascii=False).replace("</", "<\\/")

    if short_key == "s2":
        fx_markup = _fx_html_s2()
        plan_js = """const PLAN = {
  1:  { layout:'soloD',    fx:null,          mood:'science', cam:{x:0,y:6,scale:1.03,rot:0.3} },
  2:  { layout:'soloM',    fx:null,          mood:'myth',    cam:{x:0,y:8,scale:1.03,rot:-0.4} },
  3:  { layout:'soloD',    fx:null,          mood:'science', cam:{x:0,y:6,scale:1.02,rot:0.2} },
  4:  { layout:'evidence', fx:'waveP',       mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  5:  { layout:'soloD',    fx:'waveP',       mood:'science', cam:{x:0,y:4,scale:1.01,rot:0.2} },
  6:  { layout:'evidence', fx:'race',        mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  7:  { layout:'evidence', fx:'waveS',       mood:'danger',  cam:{x:0,y:0,scale:1.0,rot:0} },
  8:  { layout:'soloM',    fx:null,          mood:'myth',    cam:{x:0,y:6,scale:1.03,rot:-0.3} },
  9:  { layout:'evidence', fx:'shakeAlert',  mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  10: { layout:'evidence', fx:'speed',       mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  11: { layout:'soloD',    fx:'shakeAlert',  mood:'science', cam:{x:0,y:4,scale:1.01,rot:0.2} },
  12: { layout:'evidence', fx:'stairs',      mood:'danger',  cam:{x:0,y:0,scale:1.01,rot:0} },
  13: { layout:'evidence', fx:'speed',       mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  14: { layout:'soloD',    fx:null,          mood:'science', cam:{x:0,y:6,scale:1.02,rot:0.2} },
  15: { layout:'duo',      fx:'steps',       mood:'science', cam:{x:0,y:0,scale:1.0,rot:0} },
  16: { layout:'duo',      fx:'steps',       mood:'science', cam:{x:0,y:4,scale:1.02,rot:0} },
};"""
        fx_js = """
  const fxMap = { waveP:el('fxWaveP'), race:el('fxRace'), waveS:el('fxWaveS'), shakeAlert:el('fxShakeAlert'), speed:el('fxSpeed'), stairs:el('fxStairs'), steps:el('fxSteps') };
  function updateFx(pl, row, t, lt) {
    Object.entries(fxMap).forEach(([k, node]) => {
      if (k === pl.fx) { node.style.opacity='1'; CM.applyTransform(node, CM.enterStyle(t, row.start, 0.24, {fromY:34,fromScale:0.94,back:true})); }
      else node.style.opacity='0';
    });
    if (pl.fx === 'waveP') {
      const g = el('pPulses'); let s = '';
      for (let i = 0; i < 16; i++) {
        const x = 44 + ((i * 54 + t * 280) % 830);
        const w = 10 + 18 * Math.pow(Math.sin(i * 1.4 - t * 9), 2);
        s += `<rect x="${x.toFixed(1)}" y="78" width="${(w*0.55).toFixed(1)}" height="144" rx="6" fill="#03F7FD" opacity="${(0.35 + 0.65*(w/28)).toFixed(2)}"/>`;
      }
      g.innerHTML = s;
    } else if (pl.fx === 'race') {
      const rp = CM.easeOutCubic(CM.clamp01(lt / 1.1));
      el('rP').style.width = `${(92 * rp).toFixed(1)}%`;
      el('rS').style.width = `${(56 * rp).toFixed(1)}%`;
    } else if (pl.fx === 'waveS') {
      const pts = [];
      for (let x = 36; x <= 884; x += 14) {
        const u = (x - 36) / 848;
        const y = 145 + Math.sin(u * 26 - t * 20) * 68 * Math.sin(u * Math.PI);
        pts.push(`${x},${y.toFixed(1)}`);
      }
      el('sPath').setAttribute('d', 'M' + pts.join(' L'));
    } else if (pl.fx === 'shakeAlert') {
      CM.applyTransform(el('saPill'), CM.stampPop(t, (FOLEY.alert && FOLEY.alert.at_s) || row.start + 0.3, 0.22));
    } else if (pl.fx === 'steps') {
      const st = FOLEY.steps || {}; const b = DATA.rows[14].start;
      CM.applyTransform(el('st1'), CM.stampPop(t, st.s1 != null ? st.s1 : b + 1.5, 0.2));
      CM.applyTransform(el('st2'), CM.stampPop(t, st.s2 != null ? st.s2 : b + 2.2, 0.2));
      CM.applyTransform(el('st3'), CM.stampPop(t, st.s3 != null ? st.s3 : b + 2.9, 0.2));
      CM.applyTransform(el('okStamp'), CM.stampPop(t, st.ok != null ? st.ok : b + 3.6, 0.22));
    }
  }"""
        shake_js = """const skQ = CM.hitShake(t, FOLEY.quake && FOLEY.quake.at_s, 2.2, 18); const sx = skQ.x, sy = skQ.y, fl = skQ.env * 0.45;"""
    else:
        fx_markup = _fx_html_s3()
        plan_js = """const PLAN = {
  1:  { layout:'soloM',    fx:null,         mood:'myth',    cam:{x:0,y:8,scale:1.03,rot:-0.4} },
  2:  { layout:'soloD',    fx:null,         mood:'science', cam:{x:0,y:6,scale:1.02,rot:0.2} },
  3:  { layout:'evidence', fx:'oldAdobe',   mood:'myth',    cam:{x:0,y:0,scale:1.01,rot:0} },
  4:  { layout:'soloM',    fx:null,         mood:'myth',    cam:{x:0,y:6,scale:1.03,rot:-0.3} },
  5:  { layout:'evidence', fx:'modern',     mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  6:  { layout:'soloD',    fx:'modern',     mood:'science', cam:{x:0,y:4,scale:1.01,rot:0.2} },
  7:  { layout:'evidence', fx:'sideHit',    mood:'danger',  cam:{x:0,y:0,scale:1.01,rot:0} },
  8:  { layout:'evidence', fx:'doorSlam',   mood:'danger',  cam:{x:0,y:0,scale:1.0,rot:0} },
  9:  { layout:'evidence', fx:'doorOrgs',   mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  10: { layout:'soloM',    fx:null,         mood:'myth',    cam:{x:0,y:6,scale:1.03,rot:-0.3} },
  11: { layout:'evidence', fx:'adobeCrack', mood:'danger',  cam:{x:0,y:0,scale:1.01,rot:0} },
  12: { layout:'soloD',    fx:null,         mood:'danger',  cam:{x:0,y:6,scale:1.03,rot:0.2} },
  13: { layout:'evidence', fx:'table',      mood:'science', cam:{x:0,y:0,scale:1.01,rot:0} },
  14: { layout:'duo',      fx:'steps',      mood:'science', cam:{x:0,y:0,scale:1.0,rot:0} },
  15: { layout:'duo',      fx:'steps',      mood:'science', cam:{x:0,y:4,scale:1.02,rot:0} },
};"""
        fx_js = """
  const fxMap = { oldAdobe:el('fxOldAdobe'), modern:el('fxModern'), sideHit:el('fxSideHit'), doorSlam:el('fxDoorSlam'), doorOrgs:el('fxDoorOrgs'), adobeCrack:el('fxAdobeCrack'), table:el('fxTable'), steps:el('fxSteps') };
  function updateFx(pl, row, t, lt) {
    Object.entries(fxMap).forEach(([k, node]) => {
      if (k === pl.fx) { node.style.opacity='1'; CM.applyTransform(node, CM.enterStyle(t, row.start, 0.24, {fromY:34,fromScale:0.94,back:true})); }
      else node.style.opacity='0';
    });
    if (pl.fx === 'sideHit') {
      const dx = Math.sin(t * 7) * 16;
      el('hitArrows').setAttribute('transform', `translate(${dx.toFixed(1)},0)`);
    } else if (pl.fx === 'doorSlam') {
      const sw = Math.sin(t * 8.5) * 28;
      el('doorLeaf').setAttribute('transform', `translate(362,76) rotate(${sw.toFixed(1)})`);
      CM.applyTransform(el('slamStamp'), CM.stampPop(t, (FOLEY.slam && FOLEY.slam.at_s) || row.start + 1.5, 0.22));
    } else if (pl.fx === 'doorOrgs') {
      CM.applyTransform(el('lgEca'), CM.stampPop(t, row.start + 1.2, 0.24));
      CM.applyTransform(el('rejectStamp'), CM.stampPop(t, (FOLEY.reject && FOLEY.reject.at_s) || row.start + 3.0, 0.22));
    } else if (pl.fx === 'adobeCrack') {
      const ap = CM.easeOutCubic(CM.clamp01(lt / 1.8));
      el('ac1').setAttribute('stroke-dashoffset', (260 * (1 - ap)).toFixed(1));
      el('ac2').setAttribute('stroke-dashoffset', (260 * (1 - Math.max(0, ap - 0.15) / 0.85)).toFixed(1));
    } else if (pl.fx === 'steps') {
      const st = FOLEY.steps || {}; const b = DATA.rows[13].start;
      CM.applyTransform(el('st1'), CM.stampPop(t, st.s1 != null ? st.s1 : b + 1.5, 0.2));
      CM.applyTransform(el('st2'), CM.stampPop(t, st.s2 != null ? st.s2 : b + 2.2, 0.2));
      CM.applyTransform(el('st3'), CM.stampPop(t, st.s3 != null ? st.s3 : b + 2.9, 0.2));
      CM.applyTransform(el('okStamp'), CM.stampPop(t, st.ok != null ? st.ok : b + 3.6, 0.22));
    }
  }"""
        shake_js = """const skS = CM.hitShake(t, FOLEY.slam && FOLEY.slam.at_s, 0.7, 22); const skR = CM.hitShake(t, FOLEY.reject && FOLEY.reject.at_s, 0.45, 16); const sx = skS.x + skR.x, sy = skS.y + skR.y, fl = Math.max(skS.env*0.5, skR.env*0.5);"""

    html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="stylesheet" href="assets/tokens.css">
<link rel="stylesheet" href="assets/components.css">
<style>
  html, body {{ margin:0; padding:0; width:1080px; height:1920px; overflow:hidden; background:#0E1217; color:var(--dd-ink); font-family:var(--dd-font-body); }}
  #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#0E1217; }}
  #cam {{ position:absolute; inset:0; transform-origin:540px 960px; }}
  .bg-base {{ position:absolute; inset:-180px; background:#10141A; }}
  .bg-mood {{ position:absolute; inset:-180px; opacity:0; }}
  #bgMyth {{ background:radial-gradient(circle at 28% 26%, rgba(253,139,3,0.34), transparent 52%), radial-gradient(circle at 80% 78%, rgba(214,88,18,0.20), transparent 50%), #151210; }}
  #bgScience {{ background:radial-gradient(circle at 72% 24%, rgba(3,247,253,0.28), transparent 52%), radial-gradient(circle at 20% 76%, rgba(24,168,122,0.18), transparent 50%), #0D1419; }}
  #bgDanger {{ background:radial-gradient(circle at 50% 34%, rgba(245,92,48,0.32), transparent 50%), radial-gradient(circle at 22% 80%, rgba(245,166,35,0.22), transparent 48%), #181010; }}
  .grid {{ position:absolute; inset:-180px; background-image:linear-gradient(rgba(255,255,255,0.032) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.032) 1px, transparent 1px); background-size:68px 68px; }}
  .vignette {{ position:absolute; inset:0; pointer-events:none; background:radial-gradient(ellipse at 50% 48%, transparent 54%, rgba(0,0,0,0.58) 100%); z-index:20; }}
  .flash {{ position:absolute; inset:0; pointer-events:none; z-index:40; opacity:0; background:radial-gradient(circle at 50% 42%, rgba(255,255,255,0.55), rgba(253,139,3,0.16) 45%, transparent 75%); }}
  .top-bar {{ position:absolute; top:82px; left:68px; right:68px; display:flex; justify-content:space-between; align-items:center; z-index:30; }}
  .pill {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:700; letter-spacing:0.08em; padding:10px 22px; border-radius:999px; background:rgba(14,18,24,0.92); border:2px solid var(--dd-dato); color:var(--dd-dato); }}
  .pill.myth {{ border-color:var(--dd-mito); color:var(--dd-mito); }}
  .pill.danger {{ border-color:#F5A623; color:#F5A623; }}
  .logo {{ width:76px; height:76px; }}
  .prog {{ position:absolute; top:184px; left:68px; right:68px; height:10px; border-radius:999px; background:rgba(255,255,255,0.14); overflow:hidden; z-index:30; }}
  .prog i {{ display:block; height:100%; width:0%; background:linear-gradient(90deg, var(--dd-mito), var(--dd-dato)); }}
  .title-box {{ position:absolute; top:214px; left:68px; right:68px; z-index:28; }}
  .title-box h1 {{ margin:0; font-family:var(--dd-font-title); font-size:54px; line-height:1.06; font-weight:800; color:#FFFFFF; text-shadow:0 8px 28px rgba(0,0,0,0.68); }}
  .fx-stage {{ position:absolute; top:382px; left:64px; right:64px; height:960px; display:flex; align-items:center; justify-content:center; z-index:16; }}
  .fx-stage.compact {{ height:500px; }}
  .fx-layer {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:28px; opacity:0; pointer-events:none; }}
  .kicker {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.12em; color:#D7E2E8; background:rgba(16,20,26,0.92); border:2px solid rgba(255,255,255,0.22); padding:10px 24px; border-radius:999px; text-transform:uppercase; }}
  .kicker.warn {{ border-color:#F5A623; color:#F5A623; }}
  .kicker.sci {{ border-color:#03F7FD; color:#03F7FD; }}
  .kicker.danger {{ border-color:#FF681D; color:#FF681D; }}
  .org-plate {{ background:#F6F8F9; border-radius:24px; padding:26px 40px; display:flex; align-items:center; justify-content:center; box-shadow:0 24px 56px rgba(0,0,0,0.58); }}
  .org-plate.lg img {{ height:106px; width:auto; display:block; }}
  .org-plate.neutral {{ background:rgba(24,29,36,0.96); border:3px solid #F5A623; color:#FFD079; font-family:var(--dd-font-title); font-weight:800; font-size:40px; text-align:center; }}
  .stamp-big {{ font-family:var(--dd-font-mono); font-size:46px; font-weight:800; padding:16px 38px; border-radius:18px; border:6px solid #FF681D; color:#FF681D; background:rgba(14,17,22,0.96); letter-spacing:0.06em; box-shadow:0 22px 54px rgba(0,0,0,0.62); text-align:center; }}
  .stamp-big.ok {{ border-color:#18A87A; color:#18A87A; font-size:38px; padding:14px 32px; }}
  .stamp-big.warn {{ border-color:#F5A623; color:#F5A623; font-size:44px; }}
  .panel-note {{ font-family:var(--dd-font-title); font-size:38px; font-weight:700; text-align:center; color:#F3F6F8; max-width:820px; line-height:1.22; }}
  .wave-card {{ width:100%; max-width:920px; background:#0E151C; border:5px solid #FD8B03; border-radius:28px; overflow:hidden; box-shadow:0 26px 64px rgba(0,0,0,0.62); }}
  .wave-card.cyan {{ border-color:#03F7FD; }}
  .wave-hdr {{ display:flex; justify-content:space-between; align-items:center; padding:22px 34px; background:rgba(253,139,3,0.14); border-bottom:3px solid rgba(253,139,3,0.45); font-family:var(--dd-font-mono); font-size:32px; font-weight:800; color:#FD8B03; letter-spacing:0.08em; }}
  .wave-hdr.cyan {{ background:rgba(3,247,253,0.12); border-bottom-color:rgba(3,247,253,0.45); color:#03F7FD; }}
  .wave-hdr span {{ color:#F3F6F8; font-size:26px; }}
  .stats-stack {{ display:flex; flex-direction:column; gap:28px; width:100%; max-width:900px; }}
  .stat-card {{ background:rgba(16,22,28,0.95); border:3px solid var(--dd-border-strong); border-radius:28px; padding:34px 40px; box-shadow:0 22px 54px rgba(0,0,0,0.55); }}
  .stat-top {{ display:flex; align-items:baseline; justify-content:space-between; gap:20px; margin-bottom:18px; }}
  .stat-num {{ font-family:var(--dd-font-title); font-size:90px; font-weight:900; line-height:0.95; color:#03F7FD; }}
  .stat-num.warn {{ color:#FD8B03; }}
  .stat-desc {{ font-family:var(--dd-font-title); font-size:36px; font-weight:700; color:#F2F6F7; text-align:right; max-width:500px; line-height:1.18; }}
  .bar-track {{ height:34px; border-radius:99px; background:rgba(255,255,255,0.10); overflow:hidden; }}
  .bar-fill {{ height:100%; border-radius:99px; }}
  .steps-v {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:20px; width:100%; }}
  .step-v {{ background:rgba(16,22,28,0.95); border:4px solid #18A87A; border-radius:24px; padding:30px 14px; text-align:center; box-shadow:0 18px 40px rgba(0,0,0,0.5); }}
  .step-v b {{ display:block; font-family:var(--dd-font-mono); font-size:54px; color:#18A87A; margin-bottom:6px; }}
  .step-v span {{ font-family:var(--dd-font-title); font-size:34px; font-weight:800; color:#FFFFFF; }}
  .cast-cam {{ position:absolute; left:0; right:0; top:760px; height:740px; z-index:15; pointer-events:none; }}
  .host-wrap {{ position:absolute; width:560px; height:608px; top:36px; filter:drop-shadow(0 28px 50px rgba(0,0,0,0.62)); transform-origin:280px 304px; }}
  .cap-zone {{ position:absolute; left:54px; right:54px; bottom:146px; z-index:32; display:flex; flex-direction:column; align-items:center; gap:12px; }}
  .role-chip {{ font-family:var(--dd-font-mono); font-size:28px; font-weight:800; letter-spacing:0.1em; padding:7px 22px; border-radius:999px; background:rgba(14,18,24,0.94); border:2.5px solid var(--dd-dato); color:var(--dd-dato); }}
  .role-chip.mito {{ border-color:var(--dd-mito); color:var(--dd-mito); }}
  .role-chip.sad {{ border-color:#F5A623; color:#F5A623; }}
  .karaoke-box {{ background:rgba(12,16,22,0.92); border:3.5px solid rgba(255,255,255,0.16); border-radius:26px; padding:26px 34px; min-height:154px; width:100%; box-sizing:border-box; display:flex; align-items:center; justify-content:center; flex-wrap:wrap; gap:10px 16px; box-shadow:0 24px 56px rgba(0,0,0,0.68); }}
  .karaoke-box.mito {{ border-color:rgba(253,139,3,0.65); }}
  .karaoke-box.dato {{ border-color:rgba(3,247,253,0.60); }}
  .karaoke-box.sad {{ border-color:rgba(245,166,35,0.75); }}
  .kw {{ font-family:var(--dd-font-title); font-size:54px; font-weight:800; line-height:1.12; color:rgba(255,255,255,0.34); display:inline-block; padding:4px 10px; border-radius:12px; }}
  .kw.past {{ color:#FFFFFF; }}
  .kw.act {{ color:#0B0E12; background:#03F7FD; transform:scale(1.08); box-shadow:0 8px 24px rgba(3,247,253,0.38); }}
  .karaoke-box.mito .kw.act {{ background:#FD8B03; box-shadow:0 8px 24px rgba(253,139,3,0.42); }}
  .karaoke-box.sad .kw.act {{ background:#F5A623; box-shadow:0 8px 24px rgba(245,166,35,0.42); }}
  .cta-bar {{ position:absolute; left:68px; right:68px; bottom:50px; z-index:34; text-align:center; font-family:var(--dd-font-mono); font-size:29px; font-weight:800; color:#0b0d10; background:var(--dd-dato); padding:18px 26px; border-radius:18px; opacity:0; }}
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
    <div class="fx-stage" id="fxStage">{fx_markup}</div>
    <div class="cast-cam" id="castCam">
      <div class="host-wrap" id="hMitoWrap"><div id="hMito"></div></div>
      <div class="host-wrap" id="hDatoWrap"><div id="hDato"></div></div>
    </div>
  </div>
  <div class="vignette"></div>
  <div class="flash" id="flash"></div>
  <div class="top-bar"><span class="pill" id="badge">DATO VS DATO</span><img class="logo" src="assets/logo-dd.png" alt="DD"></div>
  <div class="prog"><i id="progFill"></i></div>
  <div class="title-box" id="titleBox"><h1>{title}</h1></div>
  <div class="cap-zone"><div class="role-chip" id="roleTag">DATO</div><div class="karaoke-box" id="kBox"></div></div>
  <div class="cta-bar" id="ctaBar">▶ MÁS MITOS VERIFICADOS EN EL CANAL</div>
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
{plan_js}
{fx_js}
const CHUNK_CACHE = DATA.rows.map(r => {{
  const ws = r.words && r.words.length ? r.words : r.text.split(/\\s+/).map((w, i, arr) => {{ const d = (r.end - r.start) / Math.max(1, arr.length); return {{ w, s: r.start + i*d, e: r.start + (i+1)*d }}; }});
  const chunks = []; let cur = [];
  for (let i=0; i<ws.length; i++) {{
    cur.push(ws[i]);
    const chars = cur.reduce((a,x)=>a+x.w.length+1,0);
    if (cur.length>=5 || (cur.length>=3 && (/[.,!?;:]$/.test(ws[i].w) || chars>=24)) || i===ws.length-1) {{
      chunks.push({{words:cur, s:cur[0].s, e:cur[cur.length-1].e}}); cur=[];
    }}
  }}
  return chunks;
}});
let lastKey='', lastWi=-2;
function renderKaraoke(rowIdx, row, t, isMito, emo) {{
  const chunks = CHUNK_CACHE[rowIdx] || []; if (!chunks.length) return;
  let ci = chunks.findIndex(c => t < c.e + 0.08); if (ci<0) ci = chunks.length - 1;
  const ch = chunks[ci];
  let wi = ch.words.findIndex(w => t >= w.s - 0.03 && t < w.e + 0.03);
  if (wi<0) wi = t >= ch.e ? ch.words.length : -1;
  const key = `${{rowIdx}}-${{ci}}`;
  el('kBox').className = 'karaoke-box ' + (emo==='sad' ? 'sad' : isMito ? 'mito' : 'dato');
  el('roleTag').className = 'role-chip ' + (emo==='sad' ? 'sad' : isMito ? 'mito' : '');
  el('roleTag').textContent = emo==='sad' ? 'CON MATIZ · RIESGO REAL' : isMito ? 'MITO' : 'DATO';
  if (key!==lastKey || wi!==lastWi) {{
    lastKey=key; lastWi=wi;
    el('kBox').innerHTML = ch.words.map((w,i)=>`<span class="${{i<wi?'kw past':i===wi?'kw act':'kw'}}">${{w.w.replace(/</g,'&lt;')}}</span>`).join('');
  }}
  CM.applyTransform(el('kBox'), CM.enterStyle(t, Math.max(row.start, ch.s - 0.04), 0.14, {{fromY:16,fromScale:0.96,back:true}}));
}}
function moodVec(m) {{ return m==='myth' ? [1,0,0] : m==='danger' ? [0,0,1] : [0,1,0]; }}
function mouthAt(t) {{ const a = DATA.mouth||[]; return a.length ? (a[Math.max(0,Math.min(a.length-1,Math.floor(t*(DATA.fps||30))))]||0) : 0; }}
function renderAt(t) {{
  const p = CM.clamp01(t / Math.max(0.1, DATA.duration));
  el('progFill').style.width = `${{(p*100).toFixed(1)}}%`;
  let idx = DATA.rows.findIndex(r => t < r.end + 0.34); if (idx<0) idx = DATA.rows.length - 1;
  const row = DATA.rows[idx], prev = idx>0 ? DATA.rows[idx-1] : row;
  const lt = Math.max(0, t - row.start);
  const pl = PLAN[row.n] || PLAN[1], plPrev = PLAN[prev.n] || pl;
  const isMito = row.voice==='dialogue', emo = row.emotion||'happy', mVal = mouthAt(t);
  const mt = moodVec(pl.mood), mp = moodVec(plPrev.mood), mix = CM.easeOutCubic(Math.min(1, lt/0.55));
  el('bgMyth').style.opacity = CM.lerp(mp[0],mt[0],mix).toFixed(3);
  el('bgScience').style.opacity = CM.lerp(mp[1],mt[1],mix).toFixed(3);
  el('bgDanger').style.opacity = CM.lerp(mp[2],mt[2],mix).toFixed(3);
  const cb = CM.lerpCamera(plPrev.cam, pl.cam, lt/0.38);
  const drift = Math.sin(t*0.65)*0.008;
  {shake_js}
  el('cam').style.transform = `translate3d(${{(cb.x+sx).toFixed(1)}}px,${{(cb.y+sy).toFixed(1)}}px,0) scale(${{(cb.scale+drift).toFixed(4)}}) rotate(${{cb.rot.toFixed(2)}}deg)`;
  el('grid').style.transform = `translate3d(${{(-cb.x*0.14).toFixed(1)}}px,0,0)`;
  el('flash').style.opacity = fl.toFixed(2);
  CM.applyTransform(el('titleBox'), CM.enterStyle(t, 0, 0.35, {{fromY:-22,back:true}}));
  const lay = pl.layout;
  el('fxStage').className = lay==='evidence' ? 'fx-stage' : 'fx-stage compact';
  if (lay==='evidence') {{ el('castCam').style.opacity='0'; }}
  else if (lay==='soloM') {{
    el('castCam').style.opacity='1'; el('hMitoWrap').style.left='260px'; el('hMitoWrap').style.top=pl.fx?'170px':'-10px';
    el('hMitoWrap').style.opacity='1'; el('hMitoWrap').style.transform=`scale(${{pl.fx?0.90:1.18}})`; el('hDatoWrap').style.opacity='0';
  }} else if (lay==='soloD') {{
    el('castCam').style.opacity='1'; el('hDatoWrap').style.left='260px'; el('hDatoWrap').style.top=pl.fx?'170px':'-10px';
    el('hDatoWrap').style.opacity='1'; el('hDatoWrap').style.transform=`scale(${{pl.fx?0.90:1.18}})`; el('hMitoWrap').style.opacity='0';
  }} else {{
    el('castCam').style.opacity='1'; el('hMitoWrap').style.left='12px'; el('hMitoWrap').style.top='110px'; el('hMitoWrap').style.opacity='1'; el('hMitoWrap').style.transform='scale(0.92)';
    el('hDatoWrap').style.left='508px'; el('hDatoWrap').style.top='110px'; el('hDatoWrap').style.opacity='1'; el('hDatoWrap').style.transform='scale(0.92)';
  }}
  window.DDCharacterRig.setState(rigM, {{ t, emotion:isMito?emo:(lay==='duo'?'happy':'surprised'), speaking:isMito, mouth:isMito?mVal:0, gesture:lay==='duo'?'cheer':(isMito?'point':'idle') }});
  window.DDCharacterRig.setState(rigD, {{ t, emotion:!isMito?emo:'surprised', speaking:!isMito, mouth:!isMito?mVal:0, gesture:lay==='duo'?'cheer':(!isMito?((emo==='calm'||emo==='sad')?'idle':'point'):'think') }});
  updateFx(pl, row, t, lt);
  renderKaraoke(idx, row, t, isMito, emo);
  el('badge').className = 'pill ' + (pl.mood==='myth'?'myth':pl.mood==='danger'?'danger':'');
  el('badge').textContent = p>0.88 ? 'SIGUE AL CANAL' : (pl.mood==='danger'?'ALERTA FÍSICA':pl.mood==='myth'?'MITO POPULAR':'DATO VS DATO');
  el('ctaBar').style.opacity = p>0.88 ? '1' : '0';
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
    print(f"[{short_key}] WROTE v3 {out} ({len(rows)} lines, {total_s}s)")
    return out


def main() -> None:
    shorts_root = CHANNEL_DIR / "sismos-triangulo-de-la-vida" / "shorts"
    for sk, yname in (("s2", "short-2.yaml"), ("s3", "short-3.yaml")):
        sd = shorts_root / sk
        sy = shorts_root / yname
        rebuild_audio(sk, sd, sy)
        build_composition(sk, sd, sy)


if __name__ == "__main__":
    main()

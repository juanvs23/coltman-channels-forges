#!/usr/bin/env python3
"""Build WireGuard v3 master audio (voice + low music + animation-synced SFX) and HyperFrames composition."""
import html
import json
import os
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels/tecnologia-sin-humo/wireguard-vpn"
AUDIO_V3 = EP / "audio-v3"
FRAGS_DIR = AUDIO_V3 / "fragments"
COMP = EP / "composition-v3"
COMP_ASSETS = COMP / "assets"
SFX_DIR = ROOT / "assets/sfx"
MUSIC_A = ROOT / "channels/tecnologia-sin-humo/branding/audio/music/tsh-tech-pulse-a-60s.wav"
MUSIC_B = ROOT / "channels/tecnologia-sin-humo/branding/audio/music/tsh-synth-dry-b-60s.wav"

COMP_ASSETS.mkdir(parents=True, exist_ok=True)

GUION = yaml.safe_load((AUDIO_V3 / "wireguard-v3-guion.yaml").read_text())["lines"]
MANIFEST = json.loads((FRAGS_DIR / "manifest.json").read_text())["fragments"]
assert len(GUION) == len(MANIFEST), f"Mismatch: guion={len(GUION)} manifest={len(MANIFEST)}"

# Pillar boundaries (0-based line indices where each pillar starts)
PILLAR_STARTS = [
    (0, "01 · QUÉ ES", "#85E639", "wireguard.com · Linux 5.6 (2020-03-29)"),
    (19, "02 · CÓMO FUNCIONA", "#5EEAD4", "wireguard.com/protocol · NDSS 2017"),
    (59, "03 · COSTO REAL", "#F5A623", "Hetzner / DO / Mullvad · 2026-12-27"),
    (79, "04 · USO E IMPACTO", "#85E639", "man wg-quick(8) · wireguard.com/quickstart"),
]

def get_pillar(idx):
    cur = PILLAR_STARTS[0]
    for p in PILLAR_STARTS:
        if idx >= p[0]:
            cur = p
    return cur

def clean_display(text):
    """Restore clean numeric/technical display for subtitles (TTS text stayed spelled out)."""
    reps = [
        ("cinco punto seis", "5.6"),
        ("veintinueve de marzo de dos mil veinte", "29 mar 2020"),
        ("GPL versión dos", "GPLv2"),
        ("NDSS dos mil diecisiete", "NDSS 2017"),
        ("cuatro mil líneas", "4,000 líneas"),
        ("Noise IK psk dos", "Noise_IKpsk2"),
        ("Curve dos cinco cinco uno nueve", "Curve25519"),
        ("ChaCha veinte", "ChaCha20"),
        ("Poly trece cero cinco", "Poly1305"),
        ("RFC siete mil quinientos treinta y nueve", "RFC 7539"),
        ("BLAKE dos s", "BLAKE2s"),
        ("SipHash veinticuatro", "SipHash-2-4"),
        ("ciento veinte segundos", "120 s"),
        ("ciento cinco segundos", "105 s"),
        ("ciento ochenta segundos", "180 s"),
        ("dos elevado a sesenta", "2⁶⁰"),
        ("dos elevado a sesenta y cuatro menos ocho mil ciento noventa y tres", "2⁶⁴ − 8193"),
        ("trescientos treinta y tres milisegundos", "333 ms"),
        ("noventa segundos", "90 s"),
        ("cinco segundos", "5 s"),
        ("diez segundos", "10 s"),
        ("nueve minutos", "9 min"),
        ("dos minutos", "2 min"),
        ("mac uno", "mac1"),
        ("mac dos", "mac2"),
        ("TAI sesenta y cuatro N", "TAI64N"),
        ("diez punto cero punto cero punto cero barra veinticuatro", "10.0.0.0/24"),
        ("cero punto cero punto cero punto cero barra cero", "0.0.0.0/0"),
        ("dos puntos dos puntos barra cero", "::/0"),
        ("treinta y dos bytes", "32 B"),
        ("múltiplo de dieciséis", "múltiplo de 16"),
        ("ocho bytes", "8 B"),
        ("veinte de IP versión cuatro", "20 B (IPv4)"),
        ("sesenta bytes", "60 B"),
        ("IP versión seis", "IPv6"),
        ("ochenta bytes", "80 B"),
        ("cuatro y seis dólares", "$4–$6"),
        ("cinco euros con cuarenta y nueve o cinco noventa y nueve", "€5.49–€5.99"),
        ("cinco euros", "€5"),
        ("wg cero punto conf", "wg0.conf"),
        ("wg cero", "wg0"),
        ("cinco uno ocho dos cero", "51820"),
        ("diez punto doscientos punto cien punto ocho barra veinticuatro", "10.200.100.8/24"),
        ("diez punto doscientos punto cien punto uno", "10.200.100.1"),
        ("sesenta y cinco mil quinientos treinta y cinco", "65535"),
        ("porcentaje i", "%i"),
    ]
    out = text
    for a, b in reps:
        out = out.replace(a, b)
    return out

# 1. Compute exact timeline with +0.7s lead-in and +1.5s extra pillar breaths
LEAD_IN = 0.70
OUTRO_TAIL = 7.50
PILLAR_SET = {p[0] for p in PILLAR_STARTS if p[0] > 0}

timeline = []
sfx_cues = [
    (0.05, "ping.mp3", 0.22),          # CRT wake from center
    (0.35, "click-soft.mp3", 0.25),    # 8 chip pads grow
]

cursor = LEAD_IN
for i, (g, m) in enumerate(zip(GUION, MANIFEST)):
    if i in PILLAR_SET:
        sfx_cues.append((round(cursor - 0.10, 3), "whoosh-short.mp3", 0.28))
        cursor += 1.50
    dur = float(m["duration_s"])
    pause_s = float(m["pause_after_ms"]) / 1000.0
    emo = list(g["emotion"].keys())[0]
    inten = float(list(g["emotion"].values())[0])
    # Map animation style + synced SFX cue per line emotion/content
    low_t = g["text"].lower()
    if any(k in low_t for k in ("wg genkey", "wg0", "wg cero", "wg show", "wg-quick up")):
        anim, sfx_file, sfx_vol = "anim-type", "typing.mp3", 0.14
    elif emo == "disgusted":
        anim, sfx_file, sfx_vol = "anim-shake", "error.mp3", 0.13
    elif emo == "afraid":
        anim, sfx_file, sfx_vol = "anim-shake", "impact-bass-1.mp3", 0.18
    elif emo == "surprised":
        anim, sfx_file, sfx_vol = "anim-bounce", "pop.mp3", 0.18
    elif emo == "happy":
        anim, sfx_file, sfx_vol = "anim-bounce", "chime.mp3", 0.13
    else:
        anim, sfx_file, sfx_vol = "anim-slide", "click-soft.mp3", 0.10

    if i == 0:
        sfx_cues.append((round(cursor, 3), "error.mp3", 0.16))
    elif sfx_file:
        sfx_cues.append((round(cursor, 3), sfx_file, sfx_vol))

    p_idx, p_badge, p_color, p_src = get_pillar(i)
    timeline.append({
        "index": i,
        "start_s": round(cursor, 3),
        "end_s": round(cursor + dur, 3),
        "dur_s": round(dur, 3),
        "slot_s": round(dur + pause_s, 3),
        "text_tts": m["text"],
        "text": clean_display(m["text"]),
        "file": str(FRAGS_DIR / m["file"]),
        "emotion": emo,
        "intensity": inten,
        "anim": anim,
        "pillar_badge": p_badge,
        "pillar_color": p_color,
        "pillar_src": p_src,
        "is_pillar_start": (i in {p[0] for p in PILLAR_STARTS}),
    })
    cursor += dur + pause_s

TOTAL_DUR = round(cursor + OUTRO_TAIL, 2)
sfx_cues.append((round(TOTAL_DUR - 5.2, 3), "whoosh-short.mp3", 0.28))

timings_out = {
    "title": "WireGuard v3 — Tecnología Sin Humo",
    "count": len(timeline),
    "total_s": TOTAL_DUR,
    "items": timeline,
}
(AUDIO_V3 / "timings-v3.json").write_text(json.dumps(timings_out, ensure_ascii=False, indent=2))
print(f"Timeline: {len(timeline)} lines, TOTAL_DUR={TOTAL_DUR:.2f}s ({TOTAL_DUR/60:.2f} min), {len(sfx_cues)} SFX cues")

# 2. Mix voice track deterministically via ffmpeg concat + adelay is simpler with numpy/wave?
# Check if python has numpy/scipy or use pure ffmpeg filter_complex / Python array!
import struct, wave

SR = 48000
def load_pcm48k(path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"]
    raw = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
    return raw

import numpy as np
total_samples = int(TOTAL_DUR * SR) + SR
voice_buf = np.zeros(total_samples, dtype=np.float32)

for item in timeline:
    pcm = np.frombuffer(load_pcm48k(item["file"]), dtype=np.int16).astype(np.float32) / 32768.0
    st = int(item["start_s"] * SR)
    en = min(total_samples, st + len(pcm))
    voice_buf[st:en] += pcm[:en - st]

# Normalize voice peak slightly before mixing
v_peak = float(np.max(np.abs(voice_buf))) or 1.0
voice_buf = voice_buf * (0.85 / v_peak)

# Build music bed (alternating A/B across pillars, very low under voice ~ -18 dB relative)
bed_a = np.frombuffer(load_pcm48k(MUSIC_A), dtype=np.int16).astype(np.float32) / 32768.0
bed_b = np.frombuffer(load_pcm48k(MUSIC_B), dtype=np.int16).astype(np.float32) / 32768.0
def tile_to(arr, n):
    reps = (n + len(arr) - 1) // len(arr)
    return np.tile(arr, reps)[:n]
music_a_full = tile_to(bed_a, total_samples)
music_b_full = tile_to(bed_b, total_samples)
p2_s = int(timeline[19]["start_s"] * SR)
p3_s = int(timeline[59]["start_s"] * SR)
p4_s = int(timeline[79]["start_s"] * SR)
music_buf = np.copy(music_a_full)
music_buf[p2_s:p3_s] = music_b_full[p2_s:p3_s]
music_buf[p4_s:] = music_b_full[p4_s:]
# Gentle bed level (~0.10 = -20 dB) so voice is crisp and dominant
music_buf *= 0.10
# Fade in 0.2s and fade out 2.5s
fi = int(0.2 * SR)
fo = int(2.5 * SR)
music_buf[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
music_buf[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

# Cache SFX PCMs and mix at exact cue timestamps
sfx_cache = {}
sfx_buf = np.zeros(total_samples, dtype=np.float32)
for t_s, fname, vol in sfx_cues:
    fpath = SFX_DIR / fname
    if not fpath.exists():
        continue
    if fname not in sfx_cache:
        pcm = np.frombuffer(load_pcm48k(fpath), dtype=np.int16).astype(np.float32) / 32768.0
        # Clip long SFX (typing) to 0.75s with gentle fadeout
        max_n = int(0.75 * SR) if fname == "typing.mp3" else int(1.6 * SR)
        if len(pcm) > max_n:
            pcm = pcm[:max_n].copy()
            fd = int(0.15 * SR)
            pcm[-fd:] *= np.linspace(1.0, 0.0, fd, dtype=np.float32)
        pk = float(np.max(np.abs(pcm))) or 1.0
        sfx_cache[fname] = pcm / pk
    clip = sfx_cache[fname] * float(vol)
    st = max(0, int(t_s * SR))
    en = min(total_samples, st + len(clip))
    if en > st:
        sfx_buf[st:en] += clip[:en - st]

mix = np.clip(voice_buf + music_buf + sfx_buf, -0.98, 0.98)
mix_i16 = (mix * 32767.0).astype(np.int16)
raw_wav = AUDIO_V3 / "episode-mix-raw.wav"
with wave.open(str(raw_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    stereo = np.column_stack([mix_i16, mix_i16]).ravel()
    wf.writeframes(stereo.tobytes())

# Loudness normalize to -18 LUFS stereo
master_wav = AUDIO_V3 / "episode-master-v3.wav"
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
    "-af", "loudnorm=I=-18:TP=-1.5:LRA=11",
    "-t", f"{TOTAL_DUR:.2f}",
    "-ar", "48000", "-ac", "2", str(master_wav)
], check=True)
raw_wav.unlink(missing_ok=True)

comp_audio = COMP_ASSETS / "episode-master-v3.wav"
if comp_audio.exists():
    comp_audio.unlink()
os.link(master_wav, comp_audio)
print(f"Wrote {master_wav} and hardlinked into {comp_audio}")

# 3. Build HTML/CSS/SVG composition with bounce/shake/slide/type synced to SFX
LOGO_SVG = """<svg viewBox="0 0 280 280" width="110" height="110" xmlns="http://www.w3.org/2000/svg">
  <circle cx="140" cy="140" r="128" fill="none" stroke="#85E639" stroke-width="10"/>
  <rect x="64" y="64" width="152" height="152" rx="28" fill="#F4F6F8" stroke="#090D10" stroke-width="10"/>
  <g fill="#85E639">
    <rect x="92" y="34" width="18" height="26" rx="5"/><rect x="131" y="34" width="18" height="26" rx="5"/><rect x="170" y="34" width="18" height="26" rx="5"/>
    <rect x="92" y="220" width="18" height="26" rx="5"/><rect x="131" y="220" width="18" height="26" rx="5"/><rect x="170" y="220" width="18" height="26" rx="5"/>
    <rect x="34" y="92" width="26" height="18" rx="5"/><rect x="34" y="131" width="26" height="18" rx="5"/><rect x="34" y="170" width="26" height="18" rx="5"/>
    <rect x="220" y="92" width="26" height="18" rx="5"/><rect x="220" y="131" width="26" height="18" rx="5"/><rect x="220" y="170" width="26" height="18" rx="5"/>
  </g>
  <path d="M90 144 L126 180 L206 96" fill="none" stroke="#090D10" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M90 144 L126 180 L206 96" fill="none" stroke="#85E639" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

def headline_of(text):
    words = text.split()
    if len(words) <= 9:
        return text
    return " ".join(words[:9]) + "…"

def emo_label(emo):
    return {
        "disgusted": "SIN HUMO",
        "afraid": "ALERTA",
        "surprised": "DATO CLAVE",
        "happy": "VERIFICADO",
        "calm": "EN DETALLE",
    }.get(emo, "TECH")

sections_html = []
for item in timeline:
    i = item["index"]
    col = item["pillar_color"]
    badge = html.escape(item["pillar_badge"])
    src = html.escape(item["pillar_src"])
    tag = emo_label(item["emotion"])
    tag_col = "#F87171" if item["emotion"] == "disgusted" else ("#F5A623" if item["emotion"] == "afraid" else col)
    head = html.escape(headline_of(item["text"]))
    body = html.escape(item["text"])
    st = item["start_s"]
    sdur = round(item["slot_s"] + (OUTRO_TAIL if i == len(timeline) - 1 else 0.0), 3)
    if i == 0:
        inner = f"""
        <div class="hook-row anim-bounce">
          <div class="logo-big">{LOGO_SVG}</div>
          <div>
            <div class="kicker">// EPISODIO 01 · TECNOLOGÍA SIN HUMO</div>
            <h1 class="h1">WIREGUARD: <span style="color:#85E639">VPN PROPIA</span></h1>
            <div class="strike-wrap anim-shake"><span class="strike">«Capa de invisibilidad mágica»</span></div>
          </div>
        </div>"""
    elif i == len(timeline) - 1:
        inner = f"""
        <div class="outro-box anim-bounce">
          {LOGO_SVG}
          <div class="kicker" style="margin-top:24px">// PRÓXIMO EPISODIO: TAILSCALE (SIN ABRIR PUERTOS)</div>
          <h1 class="h1" style="margin-top:10px">TECNOLOGÍA <span style="color:#85E639">SIN HUMO</span></h1>
        </div>"""
    else:
        inner = f"""
        <div class="card {item['anim']}" style="border-color:{tag_col}">
          <div class="card-tag" style="color:{tag_col};border-color:{tag_col}">{tag}</div>
          <div class="card-title">{head}</div>
          <div class="card-body">{body}</div>
        </div>"""

    sections_html.append(f"""
  <section class="scene" id="sc-{i}" data-start="{st:.2f}" data-duration="{sdur:.2f}">
    <div class="topbar">
      <div class="badge" style="border-color:{col};color:{col}">{badge}</div>
      <div class="src-pill">{src}</div>
    </div>
    <div class="stage">{inner}</div>
    <div class="caption-box">{body}</div>
  </section>""")

doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<title>WireGuard v3 — Tecnología Sin Humo</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: #090D10; color: #F4F6F8;
    font-family: "Inter", system-ui, sans-serif;
  }}
  .bg-grid {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(133,230,57,0.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(133,230,57,0.045) 1px, transparent 1px);
    background-size: 64px 64px;
  }}
  .pbar-wrap {{ position: absolute; top: 0; left: 0; width: 1920px; height: 6px; background: #141A1F; z-index: 30; }}
  .pbar {{ height: 100%; width: 0%; background: linear-gradient(90deg, #85E639, #5EEAD4, #F5A623); }}
  .scene {{
    position: absolute; inset: 0; padding: 54px 86px 56px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; }}
  .badge {{
    font-family: "JetBrains Mono", monospace; font-size: 22px; font-weight: 700;
    letter-spacing: 0.08em; border: 2px solid; border-radius: 8px; padding: 8px 18px;
    background: rgba(14,19,24,0.88);
  }}
  .src-pill {{
    font-family: "JetBrains Mono", monospace; font-size: 18px; color: #9BA6B2;
    border: 1px solid #2A343E; border-radius: 999px; padding: 8px 18px;
    background: rgba(14,19,24,0.88);
  }}
  .stage {{ flex: 1; display: flex; align-items: center; justify-content: center; padding: 24px 0; }}
  .hook-row {{ display: flex; align-items: center; gap: 48px; }}
  .kicker {{ font-family: "JetBrains Mono", monospace; font-size: 20px; color: #85E639; letter-spacing: 0.08em; margin-bottom: 10px; }}
  .h1 {{ font-size: 68px; font-weight: 900; letter-spacing: -0.02em; }}
  .strike-wrap {{ margin-top: 16px; }}
  .strike {{ font-size: 32px; color: #9BA6B2; text-decoration: line-through; text-decoration-color: #F87171; text-decoration-thickness: 4px; }}
  .outro-box {{ text-align: center; display: flex; flex-direction: column; align-items: center; }}
  .card {{
    width: 100%; max-width: 1460px; background: #10161B;
    border: 2.5px solid #85E639; border-radius: 22px; padding: 54px 62px;
    box-shadow: 0 26px 80px rgba(0,0,0,0.45);
  }}
  .card-tag {{
    display: inline-block; font-family: "JetBrains Mono", monospace; font-size: 17px;
    font-weight: 800; letter-spacing: 0.1em; border: 1.5px solid; border-radius: 6px;
    padding: 5px 14px; margin-bottom: 22px;
  }}
  .card-title {{ font-size: 46px; font-weight: 800; line-height: 1.18; margin-bottom: 22px; color: #F4F6F8; }}
  .card-body {{ font-size: 28px; color: #B8C2CC; line-height: 1.45; }}
  .caption-box {{
    align-self: center; max-width: 1460px;
    background: rgba(9,13,16,0.92); border: 1.5px solid #25303A; border-radius: 14px;
    padding: 16px 32px; font-size: 25px; font-weight: 600; text-align: center;
  }}

  /* Deterministic seek-friendly animation classes */
  @keyframes kf-bounce {{
    0% {{ opacity: 0; transform: translateY(28px) scale(0.95); }}
    60% {{ opacity: 1; transform: translateY(-8px) scale(1.02); }}
    100% {{ opacity: 1; transform: translateY(0) scale(1); }}
  }}
  @keyframes kf-shake {{
    0% {{ opacity: 0; transform: translateX(0); }}
    20% {{ opacity: 1; transform: translateX(-10px); }}
    40% {{ transform: translateX(9px); }}
    60% {{ transform: translateX(-6px); }}
    80% {{ transform: translateX(4px); }}
    100% {{ opacity: 1; transform: translateX(0); }}
  }}
  @keyframes kf-slide {{
    0% {{ opacity: 0; transform: translateY(18px); }}
    100% {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes kf-type {{
    0% {{ opacity: 0; clip-path: inset(0 100% 0 0); }}
    100% {{ opacity: 1; clip-path: inset(0 0 0 0); }}
  }}
  .anim-bounce {{ animation: kf-bounce 0.48s cubic-bezier(0.22,1,0.36,1) both; }}
  .anim-shake {{ animation: kf-shake 0.44s ease-out both; }}
  .anim-slide {{ animation: kf-slide 0.36s ease-out both; }}
  .anim-type {{ animation: kf-type 0.52s steps(24,end) both; }}
</style>
</head>
<body>
<div data-hf-root data-composition-id="wireguard-v3" data-width="1920" data-height="1080" data-fps="30" data-duration="{TOTAL_DUR:.2f}">
  <div class="bg-grid"></div>
  <div class="pbar-wrap"><div class="pbar" id="pbar"></div></div>
  <audio id="master-audio" src="assets/episode-master-v3.wav" data-start="0" data-duration="{TOTAL_DUR:.2f}"></audio>
  {''.join(sections_html)}
</div>
<script>
const TOTAL = {TOTAL_DUR:.2f};
function applyTime(t) {{
  const bar = document.getElementById('pbar');
  if (bar) bar.style.width = Math.min(100, Math.max(0, (t / TOTAL) * 100)).toFixed(2) + '%';
}}
window.__hfSetTime = applyTime;
window.addEventListener('hf-seek', (e) => applyTime((e.detail && e.detail.time) || 0));
applyTime(0);
</script>
</body>
</html>
"""
(COMP / "index.html").write_text(doc)
print(f"Wrote {COMP / 'index.html'} ({len(doc)} B, {len(timeline)} scenes, {TOTAL_DUR:.2f}s)")

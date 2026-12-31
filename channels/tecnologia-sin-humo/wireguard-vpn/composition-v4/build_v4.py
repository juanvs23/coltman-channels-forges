#!/usr/bin/env python3
"""Build WireGuard v4:
- Prólogo que vende -> Official CRT Intro ('TECNOLOGÍA SIN HUMO') -> Bloque 00 Base (IP, Normal vs VPN, Firewall)
- Full approved v3 episode audio spliced seamlessly after intro-base (no re-synthesis!)
- ZERO duplicate sentence cards: subtitle bar holds narration; stage holds animated SVG diagrams + real vector logos + short labels!
- Official reverse CRT outro (no hardcoded YouTube end-screen cards).
"""
import html
import json
import os
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels/tecnologia-sin-humo/wireguard-vpn"
A4 = EP / "audio-v4"
A4_FRAGS = A4 / "fragments"
A3 = EP / "audio-v3"
COMP = EP / "composition-v4"
COMP_ASSETS = COMP / "assets"
SFX_DIR = ROOT / "assets/sfx"
MUSIC_A = ROOT / "channels/tecnologia-sin-humo/branding/audio/music/tsh-tech-pulse-a-60s.wav"

COMP_ASSETS.mkdir(parents=True, exist_ok=True)
SR = 48000

def load_pcm48k(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"],
        check=True, stdout=subprocess.PIPE
    ).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

# 1. Load intro-base fragments + v3 master + v3 timings
intro_manifest = json.loads((A4_FRAGS / "manifest.json").read_text())["fragments"]
v3_timings = json.loads((A3 / "timings-v3.json").read_text())["items"]
v3_master_pcm = load_pcm48k(A3 / "episode-master-v3.wav")
v3_dur = len(v3_master_pcm) / SR

# Build opening timeline
opening = []
sfx_cues = []
cursor = 0.35
for k, m in enumerate(intro_manifest):
    d = float(m["duration_s"])
    p = float(m["pause_after_ms"]) / 1000.0
    opening.append({
        "id": f"intro-{k}",
        "start_s": round(cursor, 3),
        "end_s": round(cursor + d, 3),
        "dur_s": round(d, 3),
        "slot_s": round(d + p, 3),
        "text": m["text"],
        "file": str(A4_FRAGS / m["file"]),
    })
    if k == 1:
        # Official CRT Intro choreography synced to "¡Tecnología Sin Humo!"
        sfx_cues += [
            (round(cursor - 0.15, 3), "ping.mp3", 0.25),
            (round(cursor + 0.10, 3), "click-soft.mp3", 0.26),
            (round(cursor + 0.45, 3), "chime.mp3", 0.24),
            (round(cursor + 0.90, 3), "notification.mp3", 0.22),
        ]
    elif k == 2:
        sfx_cues.append((round(cursor - 0.1, 3), "whoosh-short.mp3", 0.24))
    elif k in (3, 4):
        sfx_cues.append((round(cursor, 3), "pop.mp3", 0.16))
    elif k == 5:
        sfx_cues.append((round(cursor, 3), "chime.mp3", 0.18))
    cursor += d + p

OFFSET_V3 = round(cursor, 3)
TOTAL_DUR = round(OFFSET_V3 + v3_dur, 2)
total_samples = int(TOTAL_DUR * SR) + SR

# Mix intro-base PCM (voice + low music + SFX) with v3 master PCM seamlessly
mix = np.zeros(total_samples, dtype=np.float32)
intro_voice = np.zeros(total_samples, dtype=np.float32)
for op in opening:
    pcm = load_pcm48k(op["file"])
    st = int(op["start_s"] * SR)
    en = min(total_samples, st + len(pcm))
    intro_voice[st:en] += pcm[:en - st]
vp = float(np.max(np.abs(intro_voice))) or 1.0
intro_voice *= (0.80 / vp)

# Low music bed strictly under intro-base section
bed = load_pcm48k(MUSIC_A)
reps = (int(OFFSET_V3 * SR) + len(bed) - 1) // len(bed)
bed_seg = np.tile(bed, reps)[:int(OFFSET_V3 * SR)] * 0.10
fi = min(len(bed_seg), int(0.2 * SR))
fo = min(len(bed_seg), int(1.0 * SR))
bed_seg[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
bed_seg[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)

mix[:len(bed_seg)] += bed_seg
mix += intro_voice

# SFX under intro
for t_s, fname, vol in sfx_cues:
    fp = SFX_DIR / fname
    if not fp.exists():
        continue
    pcm = load_pcm48k(fp)
    pk = float(np.max(np.abs(pcm))) or 1.0
    pcm = (pcm / pk) * float(vol)
    st = max(0, int(t_s * SR))
    en = min(total_samples, st + len(pcm))
    if en > st:
        mix[st:en] += pcm[:en - st]

# Splice v3 master right at OFFSET_V3 (already normalized with its own music + 119 SFX!)
v3_st = int(OFFSET_V3 * SR)
v3_en = min(total_samples, v3_st + len(v3_master_pcm))
mix[v3_st:v3_en] += v3_master_pcm[:v3_en - v3_st]

mix = np.clip(mix, -0.98, 0.98)
raw_wav = A4 / "episode-mix-v4-raw.wav"
i16 = (mix * 32767.0).astype(np.int16)
with wave.open(str(raw_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(np.column_stack([i16, i16]).ravel().tobytes())

master_wav = A4 / "episode-master-v4.wav"
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
    "-af", "loudnorm=I=-18:TP=-1.5:LRA=11",
    "-t", f"{TOTAL_DUR:.2f}",
    "-ar", "48000", "-ac", "2", str(master_wav)
], check=True)
raw_wav.unlink(missing_ok=True)

comp_audio = COMP_ASSETS / "episode-master-v4.wav"
if comp_audio.exists():
    comp_audio.unlink()
os.link(master_wav, comp_audio)
print(f"Audio v4 ready: {TOTAL_DUR:.2f}s ({TOTAL_DUR/60:.2f} min), offset_v3={OFFSET_V3:.2f}s")

# ── Reusable SVG Logos & Animated Diagrams (zero prose walls!) ─────────────
LOGO_TSH = """<svg viewBox="0 0 280 280" width="170" height="170" xmlns="http://www.w3.org/2000/svg">
  <circle class="crt-ring" cx="140" cy="140" r="128" fill="none" stroke="#85E639" stroke-width="10" stroke-dasharray="804" stroke-dashoffset="0"/>
  <g class="crt-pads" fill="#85E639">
    <rect x="92" y="34" width="18" height="26" rx="5"/><rect x="131" y="34" width="18" height="26" rx="5"/><rect x="170" y="34" width="18" height="26" rx="5"/>
    <rect x="92" y="220" width="18" height="26" rx="5"/><rect x="131" y="220" width="18" height="26" rx="5"/><rect x="170" y="220" width="18" height="26" rx="5"/>
    <rect x="34" y="92" width="26" height="18" rx="5"/><rect x="34" y="131" width="26" height="18" rx="5"/><rect x="34" y="170" width="26" height="18" rx="5"/>
    <rect x="220" y="92" width="26" height="18" rx="5"/><rect x="220" y="131" width="26" height="18" rx="5"/><rect x="220" y="170" width="26" height="18" rx="5"/>
  </g>
  <rect x="64" y="64" width="152" height="152" rx="28" fill="#F4F6F8" stroke="#090D10" stroke-width="10"/>
  <path class="crt-check" d="M90 144 L126 180 L206 96" fill="none" stroke="#090D10" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="crt-check" d="M90 144 L126 180 L206 96" fill="none" stroke="#85E639" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

DIAG_HOOK = f"""
<div class="hook-stage anim-bounce">
  <div class="kicker">// ANTES DE PAGAR UNA VPN</div>
  <h1 class="h1-big">¿Una VPN te vuelve <span style="color:#F87171">invisible</span>?</h1>
  <div class="hook-sub-pill">WireGuard · sin humo</div>
</div>"""

DIAG_INTRO_CRT = f"""
<div class="crt-intro-box crt-wake">
  {LOGO_TSH}
  <div class="crt-title">TECNOLOGÍA <span style="color:#85E639">SIN HUMO</span></div>
</div>"""

DIAG_OUTRO_CRT = f"""
<div class="crt-intro-box crt-collapse">
  {LOGO_TSH}
  <div class="kicker" style="margin-top:26px">// PRÓXIMO: TAILSCALE (SIN ABRIR PUERTOS)</div>
  <div class="crt-title" style="font-size:48px">TECNOLOGÍA <span style="color:#85E639">SIN HUMO</span></div>
</div>"""

DIAG_IP_POSTAL = """
<div class="diag-wrap anim-slide">
  <h2 class="dh">¿Qué es una <span>IP</span>?</h2>
  <svg viewBox="0 0 1100 320" width="100%" style="max-width:1180px;">
    <rect x="60" y="90" width="240" height="140" rx="18" fill="#10161B" stroke="#5EEAD4" stroke-width="3"/>
    <text x="180" y="150" text-anchor="middle" font-size="48">💻</text>
    <text x="180" y="196" text-anchor="middle" fill="#5EEAD4" font-family="JetBrains Mono" font-size="22" font-weight="800">IP: 190.x.x.x</text>
    <line x1="310" y1="140" x2="780" y2="140" stroke="#85E639" stroke-width="5" stroke-dasharray="14 8"/>
    <text x="545" y="120" text-anchor="middle" fill="#85E639" font-family="JetBrains Mono" font-size="18" font-weight="700">SOLICITUD →</text>
    <line x1="780" y1="185" x2="310" y2="185" stroke="#F5A623" stroke-width="5" stroke-dasharray="14 8"/>
    <text x="545" y="218" text-anchor="middle" fill="#F5A623" font-family="JetBrains Mono" font-size="18" font-weight="700">← RESPUESTA A 190.x.x.x</text>
    <rect x="795" y="90" width="240" height="140" rx="18" fill="#10161B" stroke="#2D3C49" stroke-width="3"/>
    <text x="915" y="150" text-anchor="middle" font-size="48">🌐</text>
    <text x="915" y="196" text-anchor="middle" fill="#F4F6F8" font-family="JetBrains Mono" font-size="20" font-weight="700">SERVIDOR WEB</text>
    <text x="550" y="286" text-anchor="middle" fill="#9BA6B2" font-family="JetBrains Mono" font-size="20">IP = tu dirección postal en internet</text>
  </svg>
</div>"""

DIAG_NORMAL_VS_VPN = """
<div class="diag-wrap anim-slide">
  <h2 class="dh">Conexión <span>Normal</span> vs <span>VPN</span></h2>
  <div class="two-col">
    <div class="dbox" style="border-color:#F87171">
      <div class="dbox-h" style="color:#F87171">SIN VPN</div>
      <svg viewBox="0 0 540 200" width="100%">
        <rect x="10" y="55" width="120" height="90" rx="12" fill="#0E1419" stroke="#9BA6B2" stroke-width="2.5"/>
        <text x="70" y="96" text-anchor="middle" font-size="28">💻</text>
        <text x="70" y="128" text-anchor="middle" fill="#F87171" font-family="JetBrains Mono" font-size="13" font-weight="700">190.x.x.x</text>
        <line x1="132" y1="100" x2="208" y2="100" stroke="#F87171" stroke-width="4" stroke-dasharray="6 5"/>
        <rect x="210" y="55" width="120" height="90" rx="12" fill="#1E1416" stroke="#F87171" stroke-width="2.5"/>
        <text x="270" y="96" text-anchor="middle" font-size="28">👀</text>
        <text x="270" y="128" text-anchor="middle" fill="#FCA5A5" font-family="JetBrains Mono" font-size="12" font-weight="700">ISP ve todo</text>
        <line x1="332" y1="100" x2="408" y2="100" stroke="#F87171" stroke-width="4" stroke-dasharray="6 5"/>
        <rect x="410" y="55" width="120" height="90" rx="12" fill="#0E1419" stroke="#9BA6B2" stroke-width="2.5"/>
        <text x="470" y="96" text-anchor="middle" font-size="28">🌐</text>
        <text x="470" y="128" text-anchor="middle" fill="#F87171" font-family="JetBrains Mono" font-size="12" font-weight="700">Ve tu IP real</text>
      </svg>
    </div>
    <div class="dbox" style="border-color:#85E639">
      <div class="dbox-h" style="color:#85E639">CON VPN</div>
      <svg viewBox="0 0 540 200" width="100%">
        <rect x="10" y="55" width="110" height="90" rx="12" fill="#0E1419" stroke="#5EEAD4" stroke-width="2.5"/>
        <text x="65" y="96" text-anchor="middle" font-size="28">💻</text>
        <text x="65" y="128" text-anchor="middle" fill="#5EEAD4" font-family="JetBrains Mono" font-size="12" font-weight="700">190.x.x.x</text>
        <rect x="128" y="68" width="166" height="64" rx="32" fill="rgba(133,230,57,0.12)" stroke="#85E639" stroke-width="3"/>
        <text x="211" y="106" text-anchor="middle" fill="#85E639" font-family="JetBrains Mono" font-size="13" font-weight="800">🔒 CIFRADO</text>
        <rect x="302" y="55" width="110" height="90" rx="12" fill="#0E1419" stroke="#85E639" stroke-width="2.5"/>
        <text x="357" y="96" text-anchor="middle" font-size="28">🖥️</text>
        <text x="357" y="128" text-anchor="middle" fill="#85E639" font-family="JetBrains Mono" font-size="12" font-weight="700">45.y.y.y</text>
        <line x1="414" y1="100" x2="436" y2="100" stroke="#F5A623" stroke-width="4"/>
        <rect x="438" y="55" width="92" height="90" rx="12" fill="#0E1419" stroke="#2D3C49" stroke-width="2.5"/>
        <text x="484" y="96" text-anchor="middle" font-size="26">🌐</text>
        <text x="484" y="128" text-anchor="middle" fill="#F5A623" font-family="JetBrains Mono" font-size="11" font-weight="700">Ve 45.y</text>
      </svg>
    </div>
  </div>
</div>"""

DIAG_FIREWALL = """
<div class="diag-wrap anim-shake">
  <h2 class="dh">¿Qué es un <span>Firewall</span>?</h2>
  <svg viewBox="0 0 1120 320" width="100%" style="max-width:1200px;">
    <rect x="520" y="38" width="54" height="246" rx="10" fill="#17222B" stroke="#5EEAD4" stroke-width="4"/>
    <text x="547" y="24" text-anchor="middle" fill="#5EEAD4" font-family="JetBrains Mono" font-size="18" font-weight="800">FIREWALL · UDP 51820</text>
    <rect x="60" y="64" width="210" height="86" rx="14" fill="#1E1416" stroke="#F87171" stroke-width="3"/>
    <text x="165" y="102" text-anchor="middle" font-size="30">🤖</text>
    <text x="165" y="134" text-anchor="middle" fill="#F87171" font-family="JetBrains Mono" font-size="15" font-weight="700">SIN LLAVE / ESCÁNER</text>
    <line x1="275" y1="107" x2="505" y2="107" stroke="#F87171" stroke-width="5" stroke-dasharray="10 8"/>
    <text x="395" y="92" text-anchor="middle" fill="#F87171" font-family="JetBrains Mono" font-size="16" font-weight="800">DROP ✖</text>
    <rect x="60" y="182" width="210" height="86" rx="14" fill="#101815" stroke="#85E639" stroke-width="3"/>
    <text x="165" y="220" text-anchor="middle" font-size="30">🔑</text>
    <text x="165" y="252" text-anchor="middle" fill="#85E639" font-family="JetBrains Mono" font-size="15" font-weight="700">PEER AUTORIZADO</text>
    <line x1="275" y1="225" x2="825" y2="225" stroke="#85E639" stroke-width="5"/>
    <text x="395" y="210" text-anchor="middle" fill="#85E639" font-family="JetBrains Mono" font-size="16" font-weight="800">ALLOW ✓</text>
    <rect x="835" y="158" width="225" height="114" rx="16" fill="#10161B" stroke="#85E639" stroke-width="3.5"/>
    <text x="947" y="208" text-anchor="middle" font-size="40">🛡️</text>
    <text x="947" y="246" text-anchor="middle" fill="#85E639" font-family="JetBrains Mono" font-size="17" font-weight="800">TU SERVIDOR</text>
  </svg>
</div>"""

DIAG_LOGOS = """
<div class="diag-wrap anim-bounce">
  <h2 class="dh">Ecosistema <span>WireGuard</span></h2>
  <div class="logo-strip">
    <div class="logo-card" style="border-color:#F5A623">
      <svg width="64" height="64" viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#1C242B"/><path d="M24 8c-5 0-8 5-8 11 0 3-3 7-3 12 0 4 4 7 11 7s11-3 11-7c0-5-3-9-3-12 0-6-3-11-8-11z" fill="#F4F6F8"/><circle cx="21" cy="18" r="2" fill="#090D10"/><circle cx="27" cy="18" r="2" fill="#090D10"/><polygon points="24,20 20,24 28,24" fill="#F5A623"/></svg>
      <span>Linux</span><small>kernel ≥ 5.6</small>
    </div>
    <div class="logo-card" style="border-color:#85E639">
      <svg width="64" height="64" viewBox="0 0 48 48"><rect x="10" y="20" width="28" height="20" rx="5" fill="#85E639"/><path d="M12 18a12 12 0 0 1 24 0z" fill="#85E639"/><line x1="17" y1="9" x2="14" y2="5" stroke="#85E639" stroke-width="2.5" stroke-linecap="round"/><line x1="31" y1="9" x2="34" y2="5" stroke="#85E639" stroke-width="2.5" stroke-linecap="round"/><circle cx="19" cy="14" r="1.8" fill="#090D10"/><circle cx="29" cy="14" r="1.8" fill="#090D10"/></svg>
      <span>Android</span><small>app oficial</small>
    </div>
    <div class="logo-card" style="border-color:#5EEAD4">
      <svg width="64" height="64" viewBox="0 0 48 48"><rect x="8" y="8" width="15" height="15" rx="2" fill="#5EEAD4"/><rect x="25" y="8" width="15" height="15" rx="2" fill="#5EEAD4"/><rect x="8" y="25" width="15" height="15" rx="2" fill="#5EEAD4"/><rect x="25" y="25" width="15" height="15" rx="2" fill="#5EEAD4"/></svg>
      <span>Windows</span><small>cliente nativo</small>
    </div>
    <div class="logo-card">
      <svg width="64" height="64" viewBox="0 0 48 48"><path d="M31 25c0-4 3-6 3-6s-2-3-5-3c-2 0-4 1-5 1s-3-1-5-1c-4 0-7 3-7 9 0 6 4 15 8 15 1.5 0 2.5-1 4-1s2.5 1 4 1c4 0 7-8 7-9s-4-2-4-6z" fill="#F4F6F8"/><path d="M25 14c1.5-2 3-4 5-4 0 2-1.5 4-5 4z" fill="#F4F6F8"/></svg>
      <span>macOS / iOS</span><small>App Store</small>
    </div>
    <div class="logo-card" style="border-color:#F87171">
      <svg width="64" height="64" viewBox="0 0 48 48"><circle cx="24" cy="24" r="19" fill="#991B1B"/><path d="M29 14c-6 0-11 5-11 11 0 5 3 9 7 10l2-6c-2-1-3-3-3-4 0-3 2-5 5-5 3 0 5 2 5 5 0 4-3 7-7 7" fill="none" stroke="#F4F6F8" stroke-width="3.5" stroke-linecap="round"/></svg>
      <span>WireGuard</span><small>GPLv2</small>
    </div>
  </div>
</div>"""

DIAG_LOC_BARS = """
<div class="diag-wrap anim-bounce">
  <h2 class="dh">Superficie de código: <span>&lt; 4,000 líneas</span></h2>
  <div class="bars">
    <div class="bar-row"><div class="bar-label" style="color:#85E639">WireGuard</div><div class="bar-track"><div class="bar-fill" style="width:7%;background:#85E639"></div></div><div class="bar-val">&lt; 4,000 LOC</div></div>
    <div class="bar-row"><div class="bar-label" style="color:#F5A623">OpenVPN</div><div class="bar-track"><div class="bar-fill" style="width:65%;background:#F5A623"></div></div><div class="bar-val">TLS / user-space</div></div>
    <div class="bar-row"><div class="bar-label" style="color:#F87171">IPsec</div><div class="bar-track"><div class="bar-fill" style="width:100%;background:#F87171"></div></div><div class="bar-val">stack legacy</div></div>
  </div>
</div>"""

DIAG_TOR_VS_WG = """
<div class="diag-wrap anim-shake">
  <h2 class="dh">VPN ≠ <span>Anonimato</span></h2>
  <div class="two-col">
    <div class="dbox" style="border-color:#85E639"><div class="dbox-h" style="color:#85E639">WIREGUARD · 1 SALTO</div><div class="chip-line">💻 → 🔒 → 🖥️ → 🌐</div></div>
    <div class="dbox" style="border-color:#A78BFA"><div class="dbox-h" style="color:#A78BFA">TOR · MÚLTIPLES SALTOS</div><div class="chip-line">💻 → 🟣 → 🟣 → 🟣 → 🌐</div></div>
  </div>
  <div class="warn-strip">No borra cookies · No frena fingerprinting · No frena phishing</div>
</div>"""

DIAG_CRYPTO = """
<div class="diag-wrap anim-slide">
  <h2 class="dh">Suite fija: <span>Noise_IKpsk2</span></h2>
  <div class="pill-grid">
    <div class="mpill" style="border-color:#85E639"><b>Curve25519</b><small>Llaves</small></div>
    <div class="mpill" style="border-color:#5EEAD4"><b>ChaCha20-Poly1305</b><small>RFC 7539</small></div>
    <div class="mpill" style="border-color:#F5A623"><b>BLAKE2s</b><small>Hash</small></div>
    <div class="mpill" style="border-color:#9BA6B2"><b>SipHash-2-4 · HKDF</b><small>Tablas / Derivación</small></div>
  </div>
</div>"""

DIAG_TIMERS = """
<div class="diag-wrap anim-slide">
  <h2 class="dh">Temporizadores del <span>Handshake</span></h2>
  <div class="pill-grid">
    <div class="mpill" style="border-color:#5EEAD4"><b>120 s</b><small>Rekey-After-Time</small></div>
    <div class="mpill" style="border-color:#F5A623"><b>180 s</b><small>Reject-After-Time</small></div>
    <div class="mpill" style="border-color:#F87171"><b>5 s · 90 s</b><small>Retry / Give up</small></div>
    <div class="mpill" style="border-color:#85E639"><b>540 s (9 min)</b><small>Borrado RAM</small></div>
  </div>
</div>"""

DIAG_MTU = """
<div class="diag-wrap anim-slide">
  <h2 class="dh">Overhead real: <span>IPv4 vs IPv6</span></h2>
  <div style="width:100%;max-width:1100px;display:flex;flex-direction:column;gap:20px;">
    <div class="mtu-lbl">IPv4 = <b>60 B</b> extra</div>
    <div class="mtu-bar">
      <div class="mtu-seg" style="width:53%;background:#85E639">WG 32 B</div>
      <div class="mtu-seg" style="width:14%;background:#5EEAD4">UDP 8</div>
      <div class="mtu-seg" style="width:33%;background:#F5A623">IPv4 20 B</div>
    </div>
    <div class="mtu-lbl">IPv6 = <b>80 B</b> extra</div>
    <div class="mtu-bar">
      <div class="mtu-seg" style="width:40%;background:#85E639">WG 32 B</div>
      <div class="mtu-seg" style="width:10%;background:#5EEAD4">UDP 8</div>
      <div class="mtu-seg" style="width:50%;background:#F87171">IPv6 40 B</div>
    </div>
  </div>
</div>"""

DIAG_SPLIT_FULL = """
<div class="diag-wrap anim-slide">
  <h2 class="dh"><span>AllowedIPs</span>: Split vs Full Tunnel</h2>
  <div class="two-col">
    <div class="dbox" style="border-color:#5EEAD4"><div class="dbox-h" style="color:#5EEAD4">SPLIT · 10.0.0.0/24</div><div class="chip-line">Solo red interna → Túnel</div></div>
    <div class="dbox" style="border-color:#85E639"><div class="dbox-h" style="color:#85E639">FULL · 0.0.0.0/0, ::/0</div><div class="chip-line">Todo el tráfico → Túnel</div></div>
  </div>
  <div class="warn-strip">⚠ Revisa DNS para evitar fugas fuera del túnel</div>
</div>"""

DIAG_COST = """
<div class="diag-wrap anim-bounce">
  <h2 class="dh">Costo real <span>(licencia = $0)</span></h2>
  <div class="bars">
    <div class="bar-row"><div class="bar-label" style="color:#85E639">Casa (Pi / PC)</div><div class="bar-track"><div class="bar-fill" style="width:8%;background:#85E639"></div></div><div class="bar-val">$0 / mes*</div></div>
    <div class="bar-row"><div class="bar-label" style="color:#5EEAD4">DigitalOcean</div><div class="bar-track"><div class="bar-fill" style="width:68%;background:#5EEAD4"></div></div><div class="bar-val">$4–$6 / mes</div></div>
    <div class="bar-row"><div class="bar-label" style="color:#F5A623">Mullvad VPN</div><div class="bar-track"><div class="bar-fill" style="width:76%;background:#F5A623"></div></div><div class="bar-val">€5 / mes</div></div>
    <div class="bar-row"><div class="bar-label" style="color:#F87171">Hetzner Cloud</div><div class="bar-track"><div class="bar-fill" style="width:92%;background:#F87171"></div></div><div class="bar-val">€5.49–5.99</div></div>
  </div>
  <div class="warn-strip">* Sin panel gráfico de fábrica · CGNAT bloquea puertos entrantes</div>
</div>"""

DIAG_CGNAT = """
<div class="diag-wrap anim-shake">
  <h2 class="dh">Tropiezo #1: <span>CGNAT</span></h2>
  <svg viewBox="0 0 1100 280" width="100%" style="max-width:1180px;">
    <rect x="60" y="90" width="210" height="100" rx="14" fill="#10161B" stroke="#85E639" stroke-width="3"/>
    <text x="165" y="135" text-anchor="middle" font-size="30">🏠</text>
    <text x="165" y="170" text-anchor="middle" fill="#85E639" font-family="JetBrains Mono" font-size="14" font-weight="700">TU CASA / Pi</text>
    <rect x="470" y="42" width="150" height="196" rx="14" fill="#2A1617" stroke="#F87171" stroke-width="4"/>
    <text x="545" y="128" text-anchor="middle" fill="#F87171" font-family="JetBrains Mono" font-size="22" font-weight="900">CGNAT</text>
    <text x="545" y="160" text-anchor="middle" fill="#FCA5A5" font-family="JetBrains Mono" font-size="13">IP compartida</text>
    <line x1="820" y1="140" x2="628" y2="140" stroke="#F87171" stroke-width="5" stroke-dasharray="10 6"/>
    <text x="724" y="120" text-anchor="middle" fill="#F87171" font-family="JetBrains Mono" font-size="16" font-weight="800">BLOQUEADO ✖</text>
    <rect x="830" y="90" width="210" height="100" rx="14" fill="#10161B" stroke="#5EEAD4" stroke-width="3"/>
    <text x="935" y="135" text-anchor="middle" font-size="30">📱</text>
    <text x="935" y="170" text-anchor="middle" fill="#5EEAD4" font-family="JetBrains Mono" font-size="14" font-weight="700">TÚ FUERA</text>
  </svg>
</div>"""

DIAG_TERMINAL = """
<div class="diag-wrap anim-type">
  <h2 class="dh">Configuración real: <span>wg0.conf</span></h2>
  <div class="term">
<span class="tk">[Interface]</span>
PrivateKey = <span class="tv">&lt;llave-privada&gt;</span>  <span class="tc"># chmod 600</span>
Address    = <span class="tv">10.200.100.8/24</span>
DNS        = <span class="tv">10.200.100.1</span>
ListenPort = <span class="tv">51820</span>

<span class="tk">[Peer]</span>
PublicKey           = <span class="tv">&lt;llave-publica-peer&gt;</span>
AllowedIPs          = <span class="tv">0.0.0.0/0, ::/0</span>
Endpoint            = <span class="tv">demo.wireguard.com:51820</span>
PersistentKeepalive = <span class="tv">25</span>
  </div>
</div>"""

DIAG_USE_CASES = """
<div class="diag-wrap anim-bounce">
  <h2 class="dh">¿Cuándo <span>SÍ</span> y cuándo <span>NO</span>?</h2>
  <div class="pill-grid">
    <div class="mpill" style="border-color:#85E639"><b>☕ Wi-Fi pública</b><small>Cifra tu salida</small></div>
    <div class="mpill" style="border-color:#5EEAD4"><b>🏠 Acceso remoto</b><small>1 puerto silencioso</small></div>
    <div class="mpill" style="border-color:#F5A623"><b>📱 Roaming nativo</b><small>Wi-Fi → datos sin corte</small></div>
    <div class="mpill" style="border-color:#F87171"><b>✖ Solo streaming</b><small>Mejor comercial o HTTPS</small></div>
  </div>
</div>"""

def pick_visual(text, idx):
    t = text.lower()
    if any(k in t for k in ("linux", "android", "windows", "macos", "ios")):
        return DIAG_LOGOS
    if any(k in t for k in ("cuatro mil", "4,000", "catedrales", "ipsec", "openvpn", "rivales")):
        return DIAG_LOC_BARS
    if any(k in t for k in ("tor", "invisibilidad", "cookies", "phishing", "anonimato")):
        return DIAG_TOR_VS_WG
    if any(k in t for k in ("noise", "chacha", "curve", "blake", "siphash", "cifrado")):
        return DIAG_CRYPTO
    if any(k in t for k in ("120 s", "180 s", "105 s", "540 s", "9 min", "temporizador", "rekey", "2⁶⁰")):
        return DIAG_TIMERS
    if any(k in t for k in ("silencioso", "portero", "mac1", "mac2", "cookie", "tai64", "denegación", "escaneo")):
        return DIAG_FIREWALL
    if any(k in t for k in ("mtu", "bytes", "60 b", "80 b", "ipv6", "ipv4")):
        return DIAG_MTU
    if any(k in t for k in ("allowedips", "split", "dividido", "completo", "0.0.0.0", "fugas dns")):
        return DIAG_SPLIT_FULL
    if any(k in t for k in ("cgnat", "compartida", "puerto", "nat")):
        return DIAG_CGNAT
    if any(k in t for k in ("digitalocean", "hetzner", "mullvad", "cero dólares", "$4", "€5", "licencia")):
        return DIAG_COST
    if any(k in t for k in ("wg0", "wg genkey", "wg-quick", "wg show", "privatekey", "listenport", "saveconfig", "preup", "chmod", "persistentkeepalive", "publickey", "presharedkey")):
        return DIAG_TERMINAL
    if any(k in t for k in ("wi-fi", "acceso remoto", "movilidad", "roaming", "streaming", "teletrabajo", "necesitas una vpn")):
        return DIAG_USE_CASES
    if idx in (0, 1, 2):
        return DIAG_NORMAL_VS_VPN
    return DIAG_IP_POSTAL if idx < 10 else DIAG_LOGOS

# Build all sections (opening 6 + v3 113)
sections_html = []

opening_visuals = [
    ("00 · PRÓLOGO", "#85E639", "Tecnología Sin Humo", DIAG_HOOK),
    ("INTRO OFICIAL", "#85E639", "TECNOLOGÍA SIN HUMO", DIAG_INTRO_CRT),
    ("00 · BASE: IP", "#5EEAD4", "Fundamentos de red", DIAG_IP_POSTAL),
    ("00 · NORMAL VS VPN", "#85E639", "Fundamentos de red", DIAG_NORMAL_VS_VPN),
    ("00 · FIREWALL", "#5EEAD4", "Fundamentos de red", DIAG_FIREWALL),
    ("01 · WIREGUARD", "#85E639", "wireguard.com · Linux 5.6", DIAG_LOGOS),
]

for k, op in enumerate(opening):
    badge, col, src, vis = opening_visuals[k]
    sub_html = f'<div class="caption-box">{html.escape(op["text"])}</div>' if k != 1 else ''
    sections_html.append(f"""
  <section class="scene" id="op-{k}" data-start="{op['start_s']:.2f}" data-duration="{op['slot_s']:.2f}">
    <div class="topbar">
      <div class="badge" style="border-color:{col};color:{col}">{badge}</div>
      <div class="src-pill">{src}</div>
    </div>
    <div class="stage">{vis}</div>
    {sub_html}
  </section>""")

# Group consecutive v3 lines that share the SAME diagram? Better: keep 1 section per line so captions sync exact,
# and only animate cleanly when the diagram changes!
prev_vis = None
for item in v3_timings:
    i = item["index"]
    st = round(OFFSET_V3 + item["start_s"], 3)
    sdur = round(item["slot_s"] + (7.5 if i == len(v3_timings) - 1 else 0.0), 3)
    col = item["pillar_color"]
    badge = html.escape(item["pillar_badge"])
    src = html.escape(item["pillar_src"])
    if i == len(v3_timings) - 1:
        vis = DIAG_OUTRO_CRT
    else:
        vis = pick_visual(item["text"], i)
    prev_vis = vis
    body = html.escape(item["text"])
    sections_html.append(f"""
  <section class="scene" id="v3-{i}" data-start="{st:.2f}" data-duration="{sdur:.2f}">
    <div class="topbar">
      <div class="badge" style="border-color:{col};color:{col}">{badge}</div>
      <div class="src-pill">{src}</div>
    </div>
    <div class="stage">{vis}</div>
    <div class="caption-box">{body}</div>
  </section>""")

doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<title>WireGuard v4 — Tecnología Sin Humo</title>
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
    position: absolute; inset: 0; padding: 52px 86px 52px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; }}
  .badge {{
    font-family: "JetBrains Mono", monospace; font-size: 22px; font-weight: 800;
    letter-spacing: 0.08em; border: 2px solid; border-radius: 8px; padding: 8px 18px;
    background: rgba(14,19,24,0.9);
  }}
  .src-pill {{
    font-family: "JetBrains Mono", monospace; font-size: 18px; color: #9BA6B2;
    border: 1px solid #2A343E; border-radius: 999px; padding: 8px 18px;
    background: rgba(14,19,24,0.9);
  }}
  .stage {{ flex: 1; display: flex; align-items: center; justify-content: center; }}
  .caption-box {{
    align-self: center; max-width: 1520px;
    background: rgba(9,13,16,0.94); border: 1.5px solid #26333F; border-radius: 14px;
    padding: 16px 32px; font-size: 25px; font-weight: 600; text-align: center;
  }}
  .hook-stage {{ text-align: center; }}
  .kicker {{ font-family: "JetBrains Mono", monospace; font-size: 22px; color: #85E639; letter-spacing: 0.08em; margin-bottom: 14px; }}
  .h1-big {{ font-size: 82px; font-weight: 900; letter-spacing: -0.03em; }}
  .hook-sub-pill {{
    display: inline-block; margin-top: 26px; font-family: "JetBrains Mono", monospace; font-size: 24px;
    border: 2px solid #85E639; color: #85E639; padding: 10px 26px; border-radius: 999px;
  }}
  .crt-intro-box {{ text-align: center; display: flex; flex-direction: column; align-items: center; gap: 22px; }}
  .crt-title {{ font-size: 64px; font-weight: 900; letter-spacing: 0.03em; }}
  .diag-wrap {{ width: 100%; max-width: 1480px; display: flex; flex-direction: column; align-items: center; gap: 28px; }}
  .dh {{ font-size: 46px; font-weight: 900; letter-spacing: -0.02em; text-align: center; }}
  .dh span {{ color: #85E639; }}
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 28px; width: 100%; max-width: 1380px; }}
  .dbox {{ background: #10161B; border: 2.5px solid; border-radius: 18px; padding: 28px 30px; text-align: center; }}
  .dbox-h {{ font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 800; letter-spacing: 0.06em; margin-bottom: 16px; }}
  .chip-line {{ font-family: "JetBrains Mono", monospace; font-size: 28px; font-weight: 700; color: #F4F6F8; padding: 28px 0; }}
  .warn-strip {{
    background: rgba(248,113,113,0.1); border: 2px solid #F87171; border-radius: 12px;
    padding: 12px 26px; font-family: "JetBrains Mono", monospace; font-size: 20px; color: #FCA5A5;
  }}
  .logo-strip {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 22px; width: 100%; max-width: 1320px; }}
  .logo-card {{
    background: #10161B; border: 2.5px solid #2A343E; border-radius: 18px; padding: 30px 18px;
    display: flex; flex-direction: column; align-items: center; gap: 12px;
  }}
  .logo-card span {{ font-size: 24px; font-weight: 800; }}
  .logo-card small {{ font-family: "JetBrains Mono", monospace; font-size: 16px; color: #9BA6B2; }}
  .bars {{ width: 100%; max-width: 1240px; display: flex; flex-direction: column; gap: 18px; }}
  .bar-row {{ display: grid; grid-template-columns: 240px 1fr 220px; gap: 20px; align-items: center; }}
  .bar-label {{ font-family: "JetBrains Mono", monospace; font-size: 22px; font-weight: 800; text-align: right; }}
  .bar-track {{ height: 34px; background: #141D24; border-radius: 9px; overflow: hidden; border: 1.5px solid #1E2A35; }}
  .bar-fill {{ height: 100%; border-radius: 8px; animation: growX 0.7s ease-out both; transform-origin: left; }}
  .bar-val {{ font-family: "JetBrains Mono", monospace; font-size: 22px; color: #CBD5E1; }}
  .pill-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 22px; width: 100%; max-width: 1180px; }}
  .mpill {{
    background: #10161B; border: 2.5px solid; border-radius: 16px; padding: 28px 34px;
    display: flex; flex-direction: column; gap: 8px; text-align: center;
  }}
  .mpill b {{ font-size: 32px; font-weight: 900; }}
  .mpill small {{ font-family: "JetBrains Mono", monospace; font-size: 18px; color: #9BA6B2; }}
  .mtu-lbl {{ font-family: "JetBrains Mono", monospace; font-size: 22px; color: #CBD5E1; }}
  .mtu-bar {{ display: flex; height: 54px; border-radius: 12px; overflow: hidden; font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 900; color: #090D10; }}
  .mtu-seg {{ display: flex; align-items: center; justify-content: center; }}
  .term {{
    background: #0C1217; border: 2px solid #2A3845; border-radius: 16px;
    padding: 36px 46px; font-family: "JetBrains Mono", monospace; font-size: 24px;
    line-height: 1.6; white-space: pre; width: 100%; max-width: 1140px;
  }}
  .tk {{ color: #85E639; font-weight: 800; }}
  .tv {{ color: #5EEAD4; }}
  .tc {{ color: #64748B; }}

  /* Seek-friendly deterministic animations */
  @keyframes growX {{ 0% {{ transform: scaleX(0); }} 100% {{ transform: scaleX(1); }} }}
  @keyframes kf-bounce {{ 0% {{ opacity: 0; transform: translateY(20px) scale(0.95); }} 65% {{ opacity: 1; transform: translateY(-6px) scale(1.015); }} 100% {{ opacity: 1; transform: translateY(0) scale(1); }} }}
  @keyframes kf-shake {{ 0% {{ opacity: 0; transform: translateX(0); }} 25% {{ opacity: 1; transform: translateX(-8px); }} 55% {{ transform: translateX(7px); }} 100% {{ opacity: 1; transform: translateX(0); }} }}
  @keyframes kf-slide {{ 0% {{ opacity: 0; transform: translateY(14px); }} 100% {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes kf-crt-wake {{ 0% {{ opacity: 0; transform: scale(0.15, 0.02); }} 45% {{ opacity: 1; transform: scale(1, 0.04); }} 100% {{ opacity: 1; transform: scale(1, 1); }} }}
  @keyframes kf-crt-off {{ 0% {{ opacity: 1; transform: scale(1, 1); }} 70% {{ opacity: 1; transform: scale(1, 0.96); }} 100% {{ opacity: 0; transform: scale(0.2, 0.02); }} }}
  .anim-bounce {{ animation: kf-bounce 0.45s cubic-bezier(0.22,1,0.36,1) both; }}
  .anim-shake {{ animation: kf-shake 0.40s ease-out both; }}
  .anim-slide, .anim-type {{ animation: kf-slide 0.34s ease-out both; }}
  .crt-wake {{ animation: kf-crt-wake 0.55s ease-out both; }}
  .crt-collapse {{ animation: kf-crt-off 4.5s ease-in both; }}
</style>
</head>
<body>
<div data-hf-root data-composition-id="wireguard-v4" data-width="1920" data-height="1080" data-fps="30" data-duration="{TOTAL_DUR:.2f}">
  <div class="bg-grid"></div>
  <div class="pbar-wrap"><div class="pbar" id="pbar"></div></div>
  <audio id="master-audio" src="assets/episode-master-v4.wav" data-start="0" data-duration="{TOTAL_DUR:.2f}"></audio>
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
print(f"Wrote {COMP / 'index.html'} ({len(doc)} B, {len(sections_html)} scenes, {TOTAL_DUR:.2f}s)")

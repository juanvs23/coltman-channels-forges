#!/usr/bin/env python3
"""Build WireGuard v5 — Persistent Infographic Canvas (Tecnología Sin Humo).

Implements AGENTS.md §9 + craft/scenes.md (visual_model: persistent-canvas)
+ craft/montage.md M9:
- 5 continuous spatial infographic boards (one per pillar: 00..04).
- Declarative per-line storyboard (ZERO pick_visual() keyword fallback!).
- Smooth deterministic camera pan/zoom + node state machine (upcoming -> active -> visited).
- Subtitle bar holds narration; stage holds nodes + concise technical evidence chips (<= 8 words).
- Official CRT intro (00-1) and reverse CRT outro (v3-112).
- Hardlinks audio-v4/episode-master-v4.wav (zero disk duplication).
"""

from __future__ import annotations

import errno
import html
import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels/tecnologia-sin-humo/wireguard-vpn"
A4_FRAGS = EP / "audio-v4/fragments"
A4_MASTER = EP / "audio-v4/episode-master-v4.wav"
A3_TIMINGS = EP / "audio-v3/timings-v3.json"
COMP = EP / "composition-v5"
ASSETS = COMP / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def hardlink_or_copy(src: Path, dst: Path) -> None:
    if dst.exists() or dst.is_symlink():
        if dst.is_file() and os.path.samefile(src, dst):
            return
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError as exc:
        if exc.errno != errno.EXDEV:
            raise
        shutil.copy2(src, dst)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


# Hardlink continuous master audio (reused for visual review pass; ear-check opening in FableCut)
audio_dst = ASSETS / "episode-master-v4.wav"
hardlink_or_copy(A4_MASTER, audio_dst)
TOTAL_DUR = round(probe_duration(audio_dst), 2)

# Exact opening timeline matching build_v4.py
intro_manifest = json.loads((A4_FRAGS / "manifest.json").read_text(encoding="utf-8"))["fragments"]
cursor = 0.35
opening_lines = []
for k, m in enumerate(intro_manifest):
    d = float(m["duration_s"])
    p = float(m["pause_after_ms"]) / 1000.0
    opening_lines.append({
        "id": f"op-{k}",
        "start": round(cursor, 3),
        "end": round(cursor + d + p, 3),
        "text": m["text"],
    })
    cursor += d + p

OFFSET_V3 = round(cursor, 3)
v3_items = json.loads(A3_TIMINGS.read_text(encoding="utf-8"))["items"]

# ---------------------------------------------------------------------------
# 5 Persistent Spatial Boards
# Each node: id, x, y, w, h, title, sub, icon, accent, cam(scale, cx, cy)
# Coordinates inside a 1920x1080 logical canvas (safe zone y: 120..880).
# ---------------------------------------------------------------------------
BOARDS = [
    {
        "id": "b0",
        "label": "00 · BASE",
        "title": "Base de red antes de WireGuard",
        "color": "#85E639",
        "edges": [
            (310, 480, 620, 480),
            (880, 480, 1080, 480),
            (1340, 480, 1580, 480),
            (460, 260, 460, 395),
            (750, 260, 750, 395),
            (1210, 260, 1210, 395),
        ],
        "nodes": [
            {"id": "hook", "x": 160, "y": 175, "w": 300, "h": 140, "icon": "⚡", "title": "Mito VPN", "sub": "No te hace invisible", "color": "#85E639"},
            {"id": "crt", "x": 600, "y": 155, "w": 300, "h": 180, "icon": "▣", "title": "TECNOLOGÍA SIN HUMO", "sub": "Intro oficial CRT", "color": "#85E639"},
            {"id": "bridge", "x": 1060, "y": 175, "w": 300, "h": 140, "icon": "→", "title": "Desmontar", "sub": "WireGuard pieza a pieza", "color": "#5EEAD4"},
            {"id": "ip", "x": 140, "y": 410, "w": 300, "h": 165, "icon": "⌂", "title": "Dirección IP", "sub": "Tu dirección postal", "color": "#5EEAD4"},
            {"id": "vpn", "x": 580, "y": 410, "w": 320, "h": 165, "icon": "🔒", "title": "Normal vs VPN", "sub": "ISP ve ruido · túnel cifrado", "color": "#85E639"},
            {"id": "fw", "x": 1040, "y": 410, "w": 300, "h": 165, "icon": "⛨", "title": "Firewall", "sub": "Filtro de paquetes", "color": "#F5A623"},
            {"id": "ready", "x": 1470, "y": 410, "w": 290, "h": 165, "icon": "✓", "title": "Base lista", "sub": "Entramos al protocolo", "color": "#85E639"},
        ],
    },
    {
        "id": "b1",
        "label": "01 · QUÉ ES",
        "title": "WireGuard: identidad, kernel y límites",
        "color": "#85E639",
        "edges": [
            (310, 290, 560, 290),
            (840, 290, 1080, 290),
            (1360, 290, 1520, 290),
            (460, 540, 740, 540),
            (1020, 540, 1280, 540),
            (700, 360, 700, 460),
            (1220, 360, 1220, 460),
        ],
        "nodes": [
            {"id": "myth", "x": 140, "y": 210, "w": 300, "h": 150, "icon": "✕", "title": "Sin invisibilidad", "sub": "Solo cambia el dueño", "color": "#F87171"},
            {"id": "def", "x": 540, "y": 210, "w": 320, "h": 150, "icon": "◈", "title": "Túnel Capa 3", "sub": "Simple · rápido · moderno", "color": "#85E639"},
            {"id": "kernel", "x": 960, "y": 210, "w": 340, "h": 150, "icon": "🐧", "title": "Linux 5.6 · GPLv2", "sub": "29 mar 2020 · en kernel", "color": "#85E639"},
            {"id": "os", "x": 1400, "y": 210, "w": 360, "h": 150, "icon": "⊞", "title": "Clientes oficiales", "sub": "Win · macOS · Android · iOS · Linux", "color": "#5EEAD4"},
            {"id": "loc", "x": 220, "y": 465, "w": 350, "h": 165, "icon": "▤", "title": "< 4,000 líneas", "sub": "NDSS 2017 vs OpenVPN/IPsec", "color": "#F5A623"},
            {"id": "tor", "x": 700, "y": 465, "w": 350, "h": 165, "icon": "◎", "title": "WireGuard ≠ Tor", "sub": "2 puntos vs multi-salto", "color": "#5EEAD4"},
            {"id": "limits", "x": 1190, "y": 465, "w": 390, "h": 165, "icon": "⚠", "title": "No frena todo", "sub": "Cookies · tracking · phishing", "color": "#F87171"},
        ],
    },
    {
        "id": "b2",
        "label": "02 · MOTOR",
        "title": "El motor por dentro: paquetes, cripto y defensa",
        "color": "#5EEAD4",
        "edges": [
            (300, 290, 560, 290),
            (840, 290, 1100, 290),
            (1380, 290, 1520, 290),
            (300, 560, 620, 560),
            (920, 560, 1220, 560),
            (700, 365, 700, 480),
        ],
        "nodes": [
            {"id": "udp", "x": 130, "y": 210, "w": 310, "h": 155, "icon": "⇄", "title": "Solo UDP", "sub": "Sin túnel sobre TCP", "color": "#5EEAD4"},
            {"id": "suite", "x": 540, "y": 210, "w": 340, "h": 155, "icon": "⚿", "title": "Noise_IKpsk2", "sub": "Curve25519 · ChaCha20 · Poly1305", "color": "#85E639"},
            {"id": "hash", "x": 980, "y": 210, "w": 320, "h": 155, "icon": "#", "title": "BLAKE2s · HKDF", "sub": "SipHash-2-4 interno", "color": "#85E639"},
            {"id": "timers", "x": 1400, "y": 210, "w": 370, "h": 155, "icon": "⏱", "title": "Temporizadores", "sub": "120s rekey · 180s reject · 90s", "color": "#F5A623"},
            {"id": "stealth", "x": 170, "y": 480, "w": 340, "h": 165, "icon": "◌", "title": "Silencio total", "sub": "Sin llave = sin respuesta", "color": "#5EEAD4"},
            {"id": "dos", "x": 620, "y": 480, "w": 360, "h": 165, "icon": "🛡", "title": "Anti-DoS / Replay", "sub": "mac1 · mac2 · cookies · TAI64N", "color": "#85E639"},
            {"id": "mtu", "x": 1090, "y": 480, "w": 320, "h": 165, "icon": "▣", "title": "MTU / Overhead", "sub": "60 B IPv4 · 80 B IPv6", "color": "#F5A623"},
            {"id": "routes", "x": 1490, "y": 480, "w": 300, "h": 165, "icon": "⑂", "title": "AllowedIPs", "sub": "Split vs Full · DNS", "color": "#F87171"},
        ],
    },
    {
        "id": "b3",
        "label": "03 · COSTO",
        "title": "Costo real, opciones y cuello de botella CGNAT",
        "color": "#F5A623",
        "edges": [
            (310, 290, 580, 290),
            (880, 290, 1180, 290),
            (460, 540, 820, 540),
            (1140, 540, 1440, 540),
            (720, 365, 720, 465),
        ],
        "nodes": [
            {"id": "lic", "x": 140, "y": 210, "w": 320, "h": 155, "icon": "$0", "title": "Licencia GPLv2", "sub": "Protocolo gratis · extremo no", "color": "#85E639"},
            {"id": "vps", "x": 570, "y": 210, "w": 340, "h": 155, "icon": "☁", "title": "VPS propio", "sub": "~$4/mes · control total", "color": "#5EEAD4"},
            {"id": "mullvad", "x": 1020, "y": 210, "w": 340, "h": 155, "icon": "●", "title": "Mullvad / Comercial", "sub": "€5/mes · cero mantenimiento", "color": "#F5A623"},
            {"id": "home", "x": 1450, "y": 210, "w": 320, "h": 155, "icon": "⌘", "title": "Casa / Raspberry Pi", "sub": "Luz + equipo + updates", "color": "#5EEAD4"},
            {"id": "cgnat", "x": 220, "y": 465, "w": 380, "h": 165, "icon": "🧱", "title": "Muro CGNAT", "sub": "IP compartida · sin puertos", "color": "#F87171"},
            {"id": "keys", "x": 740, "y": 465, "w": 380, "h": 165, "icon": "📄", "title": "Sin panel gráfico", "sub": "Gestión manual en texto", "color": "#F5A623"},
            {"id": "fwdsec", "x": 1260, "y": 465, "w": 430, "h": 165, "icon": "↻", "title": "Forward secrecy + PSK", "sub": "Rotar llave si se filtra", "color": "#85E639"},
        ],
    },
    {
        "id": "b4",
        "label": "04 · USO",
        "title": "Configuración oficial wg-quick y veredicto",
        "color": "#85E639",
        "edges": [
            (310, 290, 560, 290),
            (840, 290, 1080, 290),
            (1360, 290, 1500, 290),
            (310, 545, 620, 545),
            (920, 545, 1220, 545),
        ],
        "nodes": [
            {"id": "genkey", "x": 140, "y": 210, "w": 310, "h": 155, "icon": "$", "title": "1 · wg genkey", "sub": "Privada local · pública compartida", "color": "#85E639"},
            {"id": "iface", "x": 540, "y": 210, "w": 330, "h": 155, "icon": "{}", "title": "2 · [Interface]", "sub": "PrivateKey · Address · ListenPort", "color": "#5EEAD4"},
            {"id": "peer", "x": 960, "y": 210, "w": 330, "h": 155, "icon": "⇄", "title": "2 · [Peer]", "sub": "PublicKey · AllowedIPs · Endpoint", "color": "#5EEAD4"},
            {"id": "up", "x": 1380, "y": 210, "w": 380, "h": 155, "icon": "▶", "title": "3 · wg-quick up wg0", "sub": "Interfaz + rutas + DNS", "color": "#85E639"},
            {"id": "audit", "x": 170, "y": 465, "w": 340, "h": 165, "icon": "✓", "title": "Checklist servidor", "sub": "chmod 600 · UDP 51820 · wg show", "color": "#F5A623"},
            {"id": "useyes", "x": 620, "y": 465, "w": 360, "h": 165, "icon": "📶", "title": "Sí vale la pena", "sub": "Wi-Fi pública · remoto · roaming", "color": "#85E639"},
            {"id": "useno", "x": 1090, "y": 465, "w": 330, "h": 165, "icon": "✕", "title": "Cuándo NO", "sub": "Solo streaming / geo-salto", "color": "#F87171"},
            {"id": "outro", "x": 1500, "y": 465, "w": 270, "h": 165, "icon": "▣", "title": "Cierre CRT", "sub": "Sin humo · Siguiente ep.", "color": "#85E639"},
        ],
    },
]


# ---------------------------------------------------------------------------
# Declarative per-line storyboard (ZERO pick_visual keyword guesser!)
# Maps line id -> (board_id, node_id, evidence_chip_short)
# ---------------------------------------------------------------------------
def map_v3_line(idx: int) -> tuple[str, str, str]:
    # Board 01 (0..18)
    if idx in (0, 1):
        return ("b1", "myth", "VPN ≠ invisibilidad · solo cambia el extremo")
    if idx in (2, 3, 4):
        return ("b1", "def", "Protocolo y túnel VPN · Capa 3")
    if idx in (5, 6, 7):
        return ("b1", "kernel", "Linux 5.6 (2020-03-29) · GPLv2 · espacio kernel")
    if idx == 8:
        return ("b1", "os", "Clientes oficiales: 5 plataformas")
    if idx in (9, 10, 11, 12, 13):
        return ("b1", "loc", "< 4,000 líneas · NDSS 2017 vs stacks legados")
    if idx in (14, 15, 16):
        return ("b1", "tor", "Túnel punto a punto ≠ red multi-salto Tor")
    if idx in (17, 18):
        return ("b1", "limits", "No borra cookies · no frena phishing")

    # Board 02 (19..58)
    if idx in (19, 20, 21, 22, 23):
        return ("b2", "udp", "Solo UDP · evita TCP-sobre-TCP")
    if idx in (24, 25, 26):
        return ("b2", "suite", "Noise_IKpsk2 · Curve25519 · ChaCha20-Poly1305")
    if idx == 27:
        return ("b2", "hash", "BLAKE2s · SipHash-2-4 · HKDF")
    if 28 <= idx <= 38:
        chips = {
            28: "Temporizadores oficiales del paper",
            29: "Sin sesiones eternas con una llave",
            30: "Rekey-After-Time: 120 s",
            31: "Iniciador: ventana 105 s",
            32: "Límite volumen: 2⁶⁰ mensajes",
            33: "Reject-After-Time: 180 s",
            34: "Techo duro contador: 2⁶⁴ - 8192",
            35: "Reintento: 5 s (+333 ms) · tope 90 s",
            36: "Rate-limit estricto de handshake",
            37: "9 min sin rotación -> borra claves en RAM",
            38: "Keepalive reactivo: 10 s sin respuesta",
        }
        return ("b2", "timers", chips[idx])
    if idx in (39, 40, 41):
        return ("b2", "stealth", "Silencio ante escaneos sin llave válida")
    if 42 <= idx <= 46:
        return ("b2", "dos", "mac1 · mac2 cookie por IP · TAI64N")
    if 47 <= idx <= 52:
        return ("b2", "mtu", "Overhead: 60 B (IPv4) · 80 B (IPv6)")
    if 53 <= idx <= 58:
        return ("b2", "routes", "AllowedIPs: split vs full · fugas DNS")

    # Board 03 (59..78)
    if idx in (59, 60, 61):
        return ("b3", "lic", "Licencia $0 · el extremo sí cuesta")
    if idx in (62, 63, 64):
        return ("b3", "mullvad", "Mullvad / comercial · €5/mes aprox.")
    if idx in (65, 66, 67):
        return ("b3", "vps", "VPS propio · ~$4/mes · control total")
    if idx in (68, 69):
        return ("b3", "home", "Casa / Raspberry Pi · luz + updates")
    if idx in (70, 71, 72):
        return ("b3", "cgnat", "CGNAT: IP compartida bloquea puertos")
    if idx in (73, 74, 75):
        return ("b3", "keys", "Sin GUI de fábrica · gestión en texto")
    if idx in (76, 77, 78):
        return ("b3", "fwdsec", "Forward secrecy + rotación de llave estática")

    # Board 04 (79..112)
    if idx == 79:
        return ("b3", "fwdsec", "PresharedKey opcional (capa extra)")
    if idx in (80, 81, 82, 83):
        return ("b4", "genkey", "wg genkey | tee private | wg pubkey")
    if idx in (84, 85, 86, 87, 88, 89):
        return ("b4", "iface", "wg0.conf · [Interface] · SaveConfig / PreUp")
    if idx in (90, 91, 92, 93):
        return ("b4", "peer", "[Peer] · AllowedIPs · PersistentKeepalive")
    if idx in (94, 95, 96):
        return ("b4", "up", "wg-quick up wg0 / down / save / strip")
    if idx in (97, 98, 99, 100, 101):
        return ("b4", "audit", "chmod 600 · UDP 51820 · wg show")
    if idx in (102, 103, 104, 105, 106, 107):
        return ("b4", "useyes", "Wi-Fi pública · remoto · roaming nativo")
    if idx == 108:
        return ("b4", "useno", "Solo streaming / geo-salto -> NO")
    return ("b4", "outro", "Veredicto sin humo · Cierre CRT")


OP_MAP = [
    ("b0", "hook", "Prólogo · ¿Una VPN te hace invisible?"),
    ("b0", "crt", "TECNOLOGÍA SIN HUMO · Intro oficial"),
    ("b0", "ip", "Base 1/3 · IP = dirección postal"),
    ("b0", "vpn", "Base 2/3 · Normal vs túnel VPN"),
    ("b0", "fw", "Base 3/3 · Firewall filtra paquetes"),
    ("b0", "ready", "Base completa · Entramos a WireGuard"),
]

# Build unified timeline events
events = []
for k, op in enumerate(opening_lines):
    bid, nid, chip = OP_MAP[k]
    events.append({
        "id": op["id"],
        "start": op["start"],
        "end": op["end"],
        "board": bid,
        "node": nid,
        "chip": chip,
        "text": op["text"],
        "is_intro_crt": (k == 1),
        "is_outro_crt": False,
    })

for item in v3_items:
    i = item["index"]
    bid, nid, chip = map_v3_line(i)
    st = round(OFFSET_V3 + item["start_s"], 3)
    en = round(OFFSET_V3 + item["start_s"] + item["slot_s"], 3)
    if i == len(v3_items) - 1:
        en = TOTAL_DUR
    events.append({
        "id": f"v3-{i}",
        "start": st,
        "end": en,
        "board": bid,
        "node": nid,
        "chip": chip,
        "text": item["text"],
        "is_intro_crt": False,
        "is_outro_crt": (i == len(v3_items) - 1),
    })

# Render board HTML once (persistent DOM — never torn down!)
boards_html = []
for b in BOARDS:
    edges_svg = "".join(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#24323D" stroke-width="4" stroke-dasharray="10 8"/>'
        for x1, y1, x2, y2 in b["edges"]
    )
    nodes_html = "".join(
        f'''
        <div class="node" id="node-{b['id']}-{n['id']}"
             data-board="{b['id']}" data-cx="{n['x'] + n['w'] // 2}" data-cy="{n['y'] + n['h'] // 2}"
             style="left:{n['x']}px;top:{n['y']}px;width:{n['w']}px;height:{n['h']}px;--accent:{n['color']}">
          <div class="node-head">
            <span class="node-ico">{n['icon']}</span>
            <span class="node-tick">✓</span>
          </div>
          <div class="node-title">{html.escape(n['title'])}</div>
          <div class="node-sub">{html.escape(n['sub'])}</div>
        </div>'''
        for n in b["nodes"]
    )
    boards_html.append(f'''
    <div class="board" id="board-{b['id']}" data-color="{b['color']}">
      <div class="camera" id="cam-{b['id']}">
        <div class="board-header">
          <span class="board-kicker" style="color:{b['color']};border-color:{b['color']}">{html.escape(b['label'])}</span>
          <span class="board-title">{html.escape(b['title'])}</span>
        </div>
        <svg class="edges" viewBox="0 0 1920 1080" width="1920" height="1080">{edges_svg}</svg>
        {nodes_html}
      </div>
    </div>''')

crumbs_html = "".join(
    f'<span class="crumb" id="crumb-{b["id"]}">{html.escape(b["label"])}</span>'
    for b in BOARDS
)

doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<title>WireGuard v5 — Persistent Canvas (Tecnología Sin Humo)</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1920px; height: 1080px; overflow: hidden;
    background: #090D10; color: #F4F6F8;
    font-family: "Inter", system-ui, -apple-system, sans-serif;
  }}
  .root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }}
  .bg-grid {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(133,230,57,0.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(133,230,57,0.045) 1px, transparent 1px);
    background-size: 64px 64px;
    pointer-events: none;
  }}
  .pbar-wrap {{ position: absolute; top: 0; left: 0; width: 1920px; height: 6px; background: #141A1F; z-index: 40; }}
  .pbar {{ height: 100%; width: 0%; background: linear-gradient(90deg, #85E639, #5EEAD4, #F5A623); }}

  /* Top breadcrumb across the whole persistent infographic */
  .hud-top {{
    position: absolute; top: 26px; left: 56px; right: 56px; z-index: 30;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .brand-pill {{
    font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800;
    letter-spacing: 0.08em; color: #85E639;
    background: rgba(14,19,24,0.92); border: 1.5px solid #2A3A28;
    border-radius: 999px; padding: 8px 20px;
  }}
  .crumbs {{ display: flex; gap: 10px; }}
  .crumb {{
    font-family: "JetBrains Mono", monospace; font-size: 15px; font-weight: 700;
    color: #6B7785; padding: 7px 14px; border-radius: 8px;
    border: 1px solid #1E2A33; background: rgba(12,17,22,0.88);
  }}
  .crumb.active {{ color: #090D10; background: #85E639; border-color: #85E639; }}
  .crumb.done {{ color: #A6B4C0; border-color: #365038; }}

  /* Persistent boards */
  .board {{
    position: absolute; inset: 0; opacity: 0; pointer-events: none;
    z-index: 5;
  }}
  .board.active {{ opacity: 1; z-index: 10; }}
  .camera {{
    position: absolute; inset: 0; width: 1920px; height: 1080px;
    transform-origin: center center;
  }}
  .board-header {{
    position: absolute; top: 96px; left: 86px; display: flex; align-items: center; gap: 18px;
  }}
  .board-kicker {{
    font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 800;
    border: 2px solid; border-radius: 8px; padding: 6px 14px;
    background: rgba(9,13,16,0.92);
  }}
  .board-title {{ font-size: 32px; font-weight: 800; color: #E2E8F0; letter-spacing: -0.02em; }}
  .edges {{ position: absolute; inset: 0; pointer-events: none; }}

  .node {{
    position: absolute; background: #10161B; border: 2.5px solid #26333F;
    border-radius: 18px; padding: 18px 22px;
    display: flex; flex-direction: column; justify-content: space-between;
    opacity: 0.30;
  }}
  .node.visited {{
    opacity: 0.72; border-color: #334654;
  }}
  .node.active {{
    opacity: 1; border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(133,230,57,0.16), 0 18px 46px rgba(0,0,0,0.55);
    transform: scale(1.06);
    z-index: 15;
  }}
  .node-head {{ display: flex; justify-content: space-between; align-items: center; }}
  .node-ico {{ font-size: 28px; line-height: 1; }}
  .node-tick {{
    font-family: "JetBrains Mono", monospace; font-size: 18px; font-weight: 900;
    color: var(--accent); opacity: 0;
  }}
  .node.visited .node-tick {{ opacity: 1; }}
  .node-title {{ font-size: 26px; font-weight: 900; color: #F8FAFC; letter-spacing: -0.02em; line-height: 1.1; }}
  .node-sub {{ font-family: "JetBrains Mono", monospace; font-size: 15px; color: #9BA6B2; line-height: 1.25; }}

  /* Evidence chip + subtitle HUD (bottom safe area) */
  .hud-bottom {{
    position: absolute; left: 86px; right: 86px; bottom: 44px; z-index: 30;
    display: flex; flex-direction: column; align-items: center; gap: 14px;
  }}
  .chip {{
    font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 800;
    color: #090D10; background: #85E639; border-radius: 999px;
    padding: 8px 24px; letter-spacing: 0.02em;
    box-shadow: 0 8px 24px rgba(0,0,0,0.45);
  }}
  .caption-box {{
    max-width: 1560px; background: rgba(9,13,16,0.94);
    border: 1.5px solid #26333F; border-radius: 14px;
    padding: 15px 30px; font-size: 25px; font-weight: 600;
    text-align: center; line-height: 1.32; color: #F4F6F8;
  }}

  /* Floating interactive preview bar (hidden during HyperFrames capture) */
  .preview-bar {{
    position: fixed; right: 20px; bottom: 16px; z-index: 100;
    display: flex; align-items: center; gap: 10px;
    background: rgba(12,17,22,0.92); border: 1px solid #2E3D4B;
    border-radius: 999px; padding: 8px 16px; font-family: "JetBrains Mono", monospace;
    font-size: 13px; color: #CBD5E1;
  }}
  .preview-bar button {{
    background: #85E639; color: #090D10; border: 0; border-radius: 999px;
    padding: 5px 12px; font-weight: 800; cursor: pointer;
  }}
  .preview-bar input[type="range"] {{ width: 220px; accent-color: #85E639; }}
</style>
</head>
<body>
<div class="root" data-hf-root data-composition-id="wireguard-v5" data-width="1920" data-height="1080" data-fps="30" data-duration="{TOTAL_DUR:.2f}">
  <div class="bg-grid"></div>
  <div class="pbar-wrap"><div class="pbar" id="pbar"></div></div>
  <audio id="master-audio" src="assets/episode-master-v4.wav" data-start="0" data-duration="{TOTAL_DUR:.2f}"></audio>

  <div class="hud-top">
    <div class="brand-pill">TECNOLOGÍA SIN HUMO · WIREGUARD v5</div>
    <div class="crumbs">{crumbs_html}</div>
  </div>

  {''.join(boards_html)}

  <div class="hud-bottom">
    <div class="chip" id="chip">Prólogo · ¿Una VPN te hace invisible?</div>
    <div class="caption-box" id="caption"></div>
  </div>
</div>

<div class="preview-bar" id="preview-bar">
  <button id="play-btn">▶ Play</button>
  <input id="scrub" type="range" min="0" max="{TOTAL_DUR:.2f}" step="0.1" value="0"/>
  <span id="time-lbl">0.0 / {TOTAL_DUR:.1f}s</span>
</div>

<script>
const TOTAL = {TOTAL_DUR:.2f};
const BOARD_ORDER = ["b0", "b1", "b2", "b3", "b4"];
const EVENTS = {json.dumps(events, ensure_ascii=False)};

const nodeEls = Array.from(document.querySelectorAll('.node'));
const boardEls = Object.fromEntries(BOARD_ORDER.map(id => [id, document.getElementById('board-' + id)]));
const camEls = Object.fromEntries(BOARD_ORDER.map(id => [id, document.getElementById('cam-' + id)]));
const crumbEls = Object.fromEntries(BOARD_ORDER.map(id => [id, document.getElementById('crumb-' + id)]));
const pbar = document.getElementById('pbar');
const chipEl = document.getElementById('chip');
const capEl = document.getElementById('caption');

function findEventIndex(t) {{
  let lo = 0, hi = EVENTS.length - 1, ans = 0;
  while (lo <= hi) {{
    const mid = (lo + hi) >> 1;
    if (EVENTS[mid].start <= t) {{
      ans = mid;
      lo = mid + 1;
    }} else {{
      hi = mid - 1;
    }}
  }}
  return ans;
}}

function applyTime(t) {{
  const ct = Math.min(TOTAL, Math.max(0, Number(t) || 0));
  pbar.style.width = ((ct / TOTAL) * 100).toFixed(2) + '%';

  const idx = findEventIndex(ct);
  const ev = EVENTS[idx];
  const boardIdx = BOARD_ORDER.indexOf(ev.board);

  // Boards & top breadcrumb
  BOARD_ORDER.forEach((bid, bi) => {{
    boardEls[bid].classList.toggle('active', bid === ev.board);
    crumbEls[bid].classList.toggle('active', bi === boardIdx);
    crumbEls[bid].classList.toggle('done', bi < boardIdx);
  }});

  // Mark visited nodes in current board up to idx
  const visited = new Set();
  for (let j = 0; j < idx; j++) {{
    if (EVENTS[j].board === ev.board) visited.add(EVENTS[j].node);
  }}
  visited.delete(ev.node);

  const activeNodeId = 'node-' + ev.board + '-' + ev.node;
  let activeNodeEl = null;
  for (const el of nodeEls) {{
    if (el.dataset.board !== ev.board) continue;
    const isAct = (el.id === activeNodeId);
    const shortId = el.id.replace('node-' + ev.board + '-', '');
    el.classList.toggle('active', isAct);
    el.classList.toggle('visited', !isAct && visited.has(shortId));
    if (isAct) activeNodeEl = el;
  }}

  // Deterministic subtle camera focus on active node (no jarring jumps!)
  if (activeNodeEl) {{
    const cx = Number(activeNodeEl.dataset.cx) || 960;
    const cy = Number(activeNodeEl.dataset.cy) || 480;
    const tx = Math.max(-130, Math.min(130, (960 - cx) * 0.16));
    const ty = Math.max(-65, Math.min(65, (440 - cy) * 0.16));
    const scale = ev.is_intro_crt ? 1.18 : 1.04;
    camEls[ev.board].style.transform = `translate(${{tx.toFixed(1)}}px, ${{ty.toFixed(1)}}px) scale(${{scale}})`;
  }}

  chipEl.textContent = ev.chip;
  capEl.textContent = ev.is_intro_crt ? '' : ev.text;
  capEl.style.display = ev.is_intro_crt ? 'none' : 'block';
}}

window.__hfSetTime = applyTime;
window.addEventListener('hf-seek', (e) => {{
  const bar = document.getElementById('preview-bar');
  if (bar) bar.style.display = 'none';
  applyTime((e.detail && e.detail.time) || 0);
}});

// Interactive browser preview controls (auto-hidden when HyperFrames seeks)
let playing = false;
let raf = null;
let cur = 0;
let lastTs = 0;
const btn = document.getElementById('play-btn');
const scrub = document.getElementById('scrub');
const lbl = document.getElementById('time-lbl');
const audio = document.getElementById('master-audio');

function syncUI() {{
  scrub.value = cur.toFixed(1);
  lbl.textContent = cur.toFixed(1) + ' / ' + TOTAL.toFixed(1) + 's';
}}
function tick(ts) {{
  if (!playing) return;
  if (!lastTs) lastTs = ts;
  cur = audio && !audio.paused ? audio.currentTime : Math.min(TOTAL, cur + (ts - lastTs) / 1000);
  lastTs = ts;
  applyTime(cur);
  syncUI();
  if (cur < TOTAL) raf = requestAnimationFrame(tick);
}}
btn.addEventListener('click', () => {{
  playing = !playing;
  btn.textContent = playing ? '⏸ Pause' : '▶ Play';
  lastTs = 0;
  if (playing) {{
    if (audio) {{ audio.currentTime = cur; audio.play().catch(() => {{}}); }}
    raf = requestAnimationFrame(tick);
  }} else {{
    if (audio) audio.pause();
    if (raf) cancelAnimationFrame(raf);
  }}
}});
scrub.addEventListener('input', () => {{
  cur = Number(scrub.value);
  if (audio) audio.currentTime = cur;
  applyTime(cur);
  syncUI();
}});

applyTime(0);
syncUI();
</script>
</body>
</html>
"""

out_html = COMP / "index.html"
out_html.write_text(doc, encoding="utf-8")
print(f"OK wrote {out_html} ({len(doc)} bytes, {len(BOARDS)} boards, {len(events)} events, {TOTAL_DUR:.2f}s)")

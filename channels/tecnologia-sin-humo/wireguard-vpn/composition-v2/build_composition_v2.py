#!/usr/bin/env python3
"""Build deterministic 1920x1080 HyperFrames composition for WireGuard Ep #1 v2 (17m 47s).

Fixes vs v1:
- Uses data-duration on every <section> (zero StaticGuard warnings in hyperframes check)
- Cleans spoken-out numbers/terms back to crisp display notation in captions
- Covers all 46 scenes with tailored HTML/CSS/SVG infographics (zero images)
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
EP = HERE.parent
TIMINGS = json.loads((EP / "audio-v2" / "timings-v2.json").read_text(encoding="utf-8"))
ITEMS = TIMINGS["items"]
TOTAL_S = round(float(TIMINGS["total_s"]), 2)

DISPLAY_REPLS = [
    ("dos mil veintiséis", "2026"),
    ("dos mil diecisiete", "2017"),
    ("dos mil veinte", "2020"),
    ("cinco punto seis", "5.6"),
    ("veintinueve de marzo", "29 de marzo"),
    ("cuatro mil líneas", "4,000 líneas"),
    ("Curve dos cinco cinco uno nueve", "Curve25519"),
    ("ChaCha veinte", "ChaCha20"),
    ("Poly trece cero cinco", "Poly1305"),
    ("RFC siete mil quinientos treinta y nueve", "RFC 7539"),
    ("BLAKE dos s", "BLAKE2s"),
    ("SipHash veinticuatro", "SipHash24"),
    ("psk dos", "psk2"),
    ("mac uno", "mac1"),
    ("mac dos", "mac2"),
    ("TAI sesenta y cuatro N", "TAI64N"),
    ("IP versión cuatro", "IPv4"),
    ("IP versión seis", "IPv6"),
    ("wg cero", "wg0"),
    ("diez punto cero punto cero punto cero barra veinticuatro", "10.0.0.0/24"),
    ("cero punto cero punto cero punto cero barra cero", "0.0.0.0/0"),
    ("dos puntos dos puntos barra cero", "::/0"),
    ("ciento veinte segundos", "120 s"),
    ("ciento ochenta segundos", "180 s"),
    ("trescientos treinta y tres milisegundos", "333 ms"),
    ("noventa segundos", "90 s"),
    ("treinta y dos bytes", "32 B"),
    ("sesenta bytes", "60 B"),
    ("ochenta bytes", "80 B"),
    ("cuarenta bytes", "40 B"),
    ("ocho bytes", "8 B"),
    ("cinco euros con cuarenta y nueve", "€5.49"),
    ("cinco noventa y nueve", "€5.99"),
    ("GPL versión dos", "GPLv2"),
]

def clean_caption(text: str) -> str:
    out = text
    for a, b in DISPLAY_REPLS:
        out = out.replace(a, b)
    return out

def pillar_for(idx: int) -> tuple[str, str, str]:
    if idx < 7:
        return ("01 · QUÉ ES", "lime", "wireguard.com · Linux 5.6 (2020-03-29)")
    if idx < 24:
        return ("02 · CÓMO FUNCIONA", "lime", "wireguard.com/protocol · NDSS 2017")
    if idx < 33:
        return ("03 · COSTO REAL", "amber", "Hetzner / DO / Mullvad · 2026-12-27")
    return ("04 · USO E IMPACTO", "neutral", "man wg-quick(8) · wireguard.com/quickstart")

def card3(title: str, cards: list[tuple[str, str, str, str]]) -> str:
    # cards: (k, v, d, cls)
    inner = "".join(
        f'<div class="info-card {cls}"><div class="k">{k}</div><div class="v">{v}</div><div class="d">{d}</div></div>'
        for k, v, d, cls in cards
    )
    return f'<h1 class="h1">{title}</h1><div class="card-grid-3">{inner}</div>'

def cmp2(title: str, left_tag: str, left_cls: str, left_items: list[str], right_tag: str, right_cls: str, right_items: list[str]) -> str:
    li = "".join(f"<li>{x}</li>" for x in left_items)
    ri = "".join(f"<li>{x}</li>" for x in right_items)
    return (
        f'<h1 class="h1">{title}</h1><div class="cmp-2">'
        f'<div class="panel {left_cls}"><div class="p-tag {left_cls}">{left_tag}</div><ul class="lst">{li}</ul></div>'
        f'<div class="panel {right_cls}"><div class="p-tag {right_cls}">{right_tag}</div><ul class="lst">{ri}</ul></div>'
        f'</div>'
    )

def code_box(title: str, head: str, lines_html: str) -> str:
    return (
        f'<h1 class="h1">{title}</h1>'
        f'<div class="code-big"><div class="cb-head"><i></i><i></i><i></i><span>{head}</span></div>'
        f'<div class="cb-body">{lines_html}</div></div>'
    )

def big_stat(title: str, big: str, small: str, sub: str, color: str = "lime") -> str:
    return (
        f'<h1 class="h1">{title}</h1>'
        f'<div class="big-stat"><span class="{color}">{big}</span><small>{small}</small></div>'
        f'<p class="lead">{sub}</p>'
    )

# Tailored HTML for every single one of the 46 scenes
SCENES: list[str] = [
    # 0 Hook
    """<div class="hook-wrap">
      <svg class="hero-logo" viewBox="-20 -20 296 296" width="210" height="210">
        <circle cx="128" cy="128" r="128" fill="none" stroke="rgba(139,224,44,0.16)" stroke-width="6"/>
        <circle cx="128" cy="128" r="128" fill="none" stroke="#8BE02C" stroke-width="6" stroke-linecap="round" stroke-dasharray="804.25" stroke-dashoffset="0" transform="rotate(-90 128 128)"/>
        <g fill="#8BE02C"><rect x="92" y="34" width="22" height="22" rx="5"/><rect x="142" y="34" width="22" height="22" rx="5"/><rect x="92" y="200" width="22" height="22" rx="5"/><rect x="142" y="200" width="22" height="22" rx="5"/><rect x="34" y="92" width="22" height="22" rx="5"/><rect x="34" y="142" width="22" height="22" rx="5"/><rect x="200" y="92" width="22" height="22" rx="5"/><rect x="200" y="142" width="22" height="22" rx="5"/></g>
        <rect x="58" y="58" width="140" height="140" rx="28" fill="#F2F5F3" stroke="#000" stroke-width="2.5"/>
        <circle cx="90" cy="86" r="6.5" fill="#0D1114"/><circle cx="111" cy="86" r="6.5" fill="#5A6660"/>
        <rect x="132" y="164" width="42" height="13" rx="5" fill="#0D1114"/>
        <path d="M88 128 L118 158 L206 66" fill="none" stroke="#0D1114" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M88 128 L118 158 L206 66" fill="none" stroke="#8BE02C" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <div><div class="eyebrow">// EPISODIO 01 · TECNOLOGÍA SIN HUMO</div><h1 class="h1">WIREGUARD: <span class="lime">VPN PROPIA</span></h1><div class="myth-line"><span>«Capa de invisibilidad mágica»</span><i class="strike"></i></div></div>
    </div>""",
    # 1 Def
    card3('Qué es <span class="lime">WireGuard</span>', [("CAPA", "Layer 3", "Túnel VPN simple, rápido y moderno", ""), ("KERNEL LINUX", "v5.6", "Incluido el 29 mar 2020", "accent"), ("LICENCIA", "GPLv2", "Software libre en el núcleo", "")]),
    # 2 Kernel vs userspace
    card3('Vive dentro del <span class="lime">kernel de Linux</span>', [("MENOS COPIAS", "Kernel", "Sin saltos constantes usuario ↔ núcleo", "accent"), ("MULTIPLATAFORMA", "5+ OS", "Windows, macOS, Android, iOS, Linux", ""), ("INTEGRADO", "Nativo", "Sin demonios pesados obligatorios", "")]),
    # 3 <4000 LOC
    big_stat('Tamaño en Linux', '&lt; 4,000', 'líneas de código', 'Sin contar las primitivas criptográficas · Paper NDSS 2017 (Jason A. Donenfeld)'),
    # 4 Menos lineas
    cmp2('Menos código = menos superficie de error', 'WIREGUARD', 'win', ['~4,000 líneas en Linux', 'Fácil de auditar y verificar'], 'IPSEC / OPENVPN', 'muted', ['Stacks enormes con décadas de capas', 'Más sitios donde esconder un fallo']),
    # 5 No reemplaza Tor
    cmp2('No reemplaza a <span class="red">Tor</span>', 'WIREGUARD (TÚNEL)', 'win', ['Conecta 2 puntos o malla de equipos', 'Cifra el camino hasta tu endpoint'], 'TOR (ANONIMATO)', 'warn', ['Enrutado multi-salto independiente', 'Objetivos y modelo de amenaza distintos']),
    # 6 Que NO hace
    cmp2('Corta el humo: <span class="red">límites reales</span>', '✓ SÍ HACE', 'win', ['Cifra el tráfico en tránsito', 'Cambia quién ve tu IP local/ISP'], '× NO HACE', 'danger', ['No borra cookies ni sesiones activas', 'No frena fingerprinting ni phishing']),
    # 7 UDP only
    """<h1 class="h1">Todo viaja sobre <span class="lime">UDP</span> (sin TCP)</h1>
    <svg viewBox="0 0 1400 280" class="diag-svg">
      <line x1="360" y1="140" x2="540" y2="140" stroke="#8BE02C" stroke-width="6"/><line x1="860" y1="140" x2="1040" y2="140" stroke="#8BE02C" stroke-width="6"/>
      <circle class="pulse-dot" cx="360" cy="140" r="13" fill="#8BE02C"/>
      <rect x="80" y="75" width="280" height="130" rx="18" fill="#141A1F" stroke="#F2F5F3" stroke-width="3"/>
      <text x="220" y="132" text-anchor="middle" fill="#8BE02C" font-family="monospace" font-size="22" font-weight="700">CLIENTE</text><text x="220" y="168" text-anchor="middle" fill="#F2F5F3" font-size="26" font-weight="700">Tu equipo</text>
      <rect x="540" y="75" width="320" height="130" rx="18" fill="#141A1F" stroke="#8BE02C" stroke-width="4"/>
      <text x="700" y="132" text-anchor="middle" fill="#8BE02C" font-family="monospace" font-size="22" font-weight="700">TÚNEL UDP</text><text x="700" y="168" text-anchor="middle" fill="#F2F5F3" font-size="26" font-weight="700">Evita TCP-over-TCP</text>
      <rect x="1040" y="75" width="280" height="130" rx="18" fill="#141A1F" stroke="#F5B841" stroke-width="3"/>
      <text x="1180" y="132" text-anchor="middle" fill="#F5B841" font-family="monospace" font-size="22" font-weight="700">PEER</text><text x="1180" y="168" text-anchor="middle" fill="#F2F5F3" font-size="26" font-weight="700">Servidor / Casa</text>
    </svg>""",
    # 8 UDP blocked
    card3('Si la red bloquea <span class="amber">UDP</span>', [("REGLA OFICIAL", "No TCP", "WireGuard no soporta túnel TCP nativo", "warn"), ("IMPLICACIÓN", "Bloqueado", "Redes muy restrictivas cortan el túnel", ""), ("ALTERNATIVA", "Externa", "Capa de ofuscación fuera del protocolo", "")]),
    # 9 Fixed suite
    cmp2('Una sola <span class="lime">suite fija</span>', 'WIREGUARD', 'win', ['Criptografía moderna predefinida', 'Sin negociación de algoritmos débiles'], 'PROTOCOLOS ANTIGUOS', 'muted', ['Decenas de opciones heredadas', 'Mayor riesgo de mala configuración']),
    # 10 Primitivas
    """<h1 class="h1">Suite fija <span class="lime">Noise_IKpsk2</span></h1>
    <div class="crypto-grid">
      <div class="c-item"><small>ECDH</small><b>Curve25519</b></div>
      <div class="c-item"><small>AEAD · RFC 7539</small><b>ChaCha20-Poly1305</b></div>
      <div class="c-item"><small>HASH · RFC 7693</small><b>BLAKE2s</b></div>
      <div class="c-item"><small>HASHTABLE</small><b>SipHash24</b></div>
      <div class="c-item"><small>KDF · RFC 5869</small><b>HKDF</b></div>
      <div class="c-item accent"><small>HANDSHAKE</small><b>Noise_IKpsk2</b></div>
    </div>""",
    # 11 Timers 1
    big_stat('Rotación automática de claves', '120 s', 'Rekey-After-Time', 'El iniciador dispara un nuevo saludo cada 2 minutos · Paper §6.1'),
    # 12 Timers 2
    card3('Temporizadores <span class="lime">Noise_IK</span> (Paper §6.1)', [("RECHAZO", "180 s", "Reject-After-Time: descarta paquetes viejos", "warn"), ("REINTENTO", "5 s", "Rekey-Timeout + jitter 0–333 ms", ""), ("LÍMITE", "90 s", "Rekey-Attempt-Time: detiene reintentos", "")]),
    # 13 Timers 3
    cmp2('Higiene de memoria y keepalive', 'BORRADO EN MEMORIA', 'win', ['Claves efímeras eliminadas a los <b>540 s</b> (3×180 s)', 'Sin sesión eterna colgada en RAM'], 'DETECCIÓN DE CAÍDA', 'amber', ['Keepalive-Timeout: <b>10 s</b> + <b>5 s</b>', 'Sin respuesta → dispara nuevo saludo']),
    # 14 Silencioso DoS
    card3('Silencioso ante <span class="lime">escaneos</span>', [("SIN AUTENTICAR", "0 respuesta", "No contesta a paquetes inválidos", "accent"), ("ESTADO", "0 memoria", "No reserva recursos por adelantado", "accent"), ("EXPOSICIÓN", "Invisible", "No delata que el puerto escucha", "")]),
    # 15 mac1/mac2 cookie
    code_box('Defensa anti-DoS: <span class="lime">mac1</span> y <span class="amber">mac2</span>', 'wireguard.com/protocol',
             '<div><span class="k">msg.mac1[16]</span> <span class="cmt">→ obligatorio en todo mensaje</span></div>'
             '<div><span class="v">msg.mac2[16]</span> <span class="cmt">→ exigido solo bajo carga alta</span></div>'
             '<div class="cmt"># Cookie ligada a la IP; secreto rota cada 2 minutos</div>'),
    # 16 TAI64N
    big_stat('Protección anti-replay', 'TAI64N', 'marca de tiempo', 'El servidor guarda el timestamp más alto por cliente y descarta saludos viejos.'),
    # 17 Cryptokey routing
    code_box('Cryptokey Routing Table', 'wireguard.com — asociación directa',
             '<div><span class="k">PublicKey</span>     <span class="m">→</span>  <span class="v">AllowedIPs</span></div>'
             '<div><span class="g">xTIBA5rbo...</span>  <span class="m">→</span>  <span class="v">10.0.0.2/32</span></div>'
             '<div><span class="g">Hi29xQp1L...</span>  <span class="m">→</span>  <span class="v">10.0.0.3/32</span></div>'),
    # 18 Split tunnel
    code_box('Split Tunnel: solo la red interna', 'AllowedIPs específico',
             '<div><span class="k">AllowedIPs</span> = <span class="g">10.0.0.0/24</span></div>'
             '<div class="cmt"># Tu navegación normal sale directo por tu ISP</div>'
             '<div class="cmt"># Solo el tráfico hacia 10.0.0.x entra al túnel</div>'),
    # 19 Full tunnel
    code_box('Full Tunnel: todo por la VPN', 'IPv4 + IPv6',
             '<div><span class="k">AllowedIPs</span> = <span class="v">0.0.0.0/0, ::/0</span></div>'
             '<div class="cmt"># Todo tu tráfico saliente viaja cifrado por el túnel</div>'),
    # 20 DNS leak
    card3('Ojo con las <span class="amber">fugas DNS</span>', [("SPLIT TUNNEL", "Riesgo", "Consultas pueden salir al ISP", "warn"), ("CONFIG", "DNS =", "Apunta al resolver interno de la VPN", "accent"), ("FULL TUNNEL", "Más seguro", "Combina 0.0.0.0/0, ::/0 + DNS", "")]),
    # 21 MTU packet overhead
    """<h1 class="h1">Overhead exacto de paquete <span class="lime">WireGuard</span></h1>
    <div class="mem-bar" style="height:120px;width:100%;max-width:1400px;display:flex;border-radius:16px;overflow:hidden;border:2px solid rgba(255,255,255,0.2);">
      <div style="width:20%;background:#8BE02C;color:#0B0F0A;display:flex;flex-direction:column;justify-content:center;padding:0 24px;font-family:monospace;font-size:28px;font-weight:800;">32 B<small style="font-size:18px;">WG + tag</small></div>
      <div style="width:14%;background:#F5B841;color:#0B0F0A;display:flex;flex-direction:column;justify-content:center;padding:0 20px;font-family:monospace;font-size:26px;font-weight:800;">8 B<small style="font-size:18px;">UDP</small></div>
      <div style="width:26%;background:#E85D4A;color:#F2F5F3;display:flex;flex-direction:column;justify-content:center;padding:0 24px;font-family:monospace;font-size:28px;font-weight:800;">20 / 40 B<small style="font-size:18px;">IPv4 / IPv6</small></div>
      <div style="width:40%;background:#1B2329;color:#C7D1CC;display:flex;flex-direction:column;justify-content:center;padding:0 28px;font-family:monospace;font-size:26px;font-weight:700;">Payload (pad 16 B)<small style="font-size:18px;color:#9AA6A0;">Datos reales del usuario</small></div>
    </div>""",
    # 22 MTU totals
    cmp2('Overhead total calculado', 'SOBRE IPv4', 'win', ['32 B (WG) + 8 B (UDP) + 20 B (IPv4) = <b>60 B</b>', 'wg-quick autodetermina MTU'], 'SOBRE IPv6', 'amber', ['32 B (WG) + 8 B (UDP) + 40 B (IPv6) = <b>80 B</b>', 'Ajusta MTU si hay fragmentación']),
    # 23 vs IPsec / OpenVPN
    """<h1 class="h1">WireGuard vs IPsec vs OpenVPN</h1>
    <div class="stack-rows">
      <div class="s-row win"><b>WireGuard</b><span>Kernel Linux · suite fija · ~4,000 LOC</span></div>
      <div class="s-row"><b>IPsec</b><span>Estándar histórico · muchas capas separadas</span></div>
      <div class="s-row"><b>OpenVPN</b><span>TLS en espacio de usuario · enorme complejidad</span></div>
    </div>""",
    # 24 Costo licencia
    big_stat('Licencia del protocolo', '$0', 'GPLv2 / OSS', 'Lo que sí pagas es el punto de salida y el mantenimiento.'),
    # 25 VPS precios
    """<h1 class="h1">Precios verificados <span class="amber">(dic 2026)</span></h1>
    <div class="bars-box">
      <div class="b-row"><span>DigitalOcean Basic</span><div class="b-tr"><i style="width:45%" class="fill-lime"></i></div><b>$4–6/mes</b></div>
      <div class="b-row"><span>Hetzner Cloud (excl. IVA)</span><div class="b-tr"><i style="width:62%" class="fill-amber"></i></div><b>€5.49–5.99</b></div>
      <div class="b-row"><span>Mullvad VPN (comercial)</span><div class="b-tr"><i style="width:56%" class="fill-neutral"></i></div><b>€5.00/mes</b></div>
    </div>
    <p class="foot-note">digitalocean.com · hetzner.com · mullvad.net — verificado 2026-12-27.</p>""",
    # 26 Self-host vs comercial
    cmp2('¿Qué compras por ~€5/mes?', 'SELF-HOST (VPS)', 'win', ['Control total de llaves y logs', 'Tú actualizas y reparas si se cae', '1 ubicación por servidor'], 'COMERCIAL (EJ. MULLVAD)', 'amber', ['Salidas en múltiples países', 'Mantenimiento resuelto', 'Tarifa plana €5/mes']),
    # 27 Casa
    card3('Opción 3: <span class="lime">en casa</span>', [("CUOTA VPS", "$0 / mes", "Usando una mini PC o placa Linux", "accent"), ("COMPRA ÚNICA", "Hardware", "El equipo + consumo eléctrico", ""), ("MANTENIMIENTO", "Tuyo", "Actualizaciones y energía continua", "")]),
    # 28 CGNAT
    card3('Tropiezo #1: <span class="amber">CGNAT</span>', [("CGNAT", "IP compartida", "No puedes abrir puertos directo", "warn"), ("IP DINÁMICA", "Cambia", "Requiere DDNS o endpoint fijo", ""), ("SOLUCIÓN", "Keepalive", "PersistentKeepalive o VPS puente", "accent")]),
    # 29 No web UI
    cmp2('Costo invisible: <span class="amber">sin panel gráfico</span>', 'DE FÁBRICA', 'win', ['Archivos de texto simples y auditables', 'Excelente para control manual'], 'PANEL WEB', 'warn', ['No viene incluido de serie', 'Requiere herramienta de 3ros encima']),
    # 30 Forward secrecy nuance
    cmp2('Matiz real de <span class="lime">forward secrecy</span>', 'PAQUETES DE DATOS', 'win', ['Forward secrecy gracias a rotación cada pocos min', 'Riesgo acotado por sesión'], 'LLAVE ESTÁTICA', 'warn', ['El saludo cifra la clave pública del emisor con la estática', 'Protege siempre la clave privada']),
    # 31 Compromise rotation
    card3('Si se compromete una <span class="red">llave privada</span>', [("ACCIÓN 1", "Rotar", "Genera un par nuevo de llaves", "warn"), ("ACCIÓN 2", "Actualizar", "Reemplaza la pública en los peers", ""), ("PREVENCIÓN", "Permisos", "Protege el archivo desde el día 1", "accent")]),
    # 32 PresharedKey PQ
    code_box('Capa extra opcional: <span class="lime">PresharedKey</span>', 'wg genpsk — resistencia post-cuántica simétrica',
             '<div><span class="k">$</span> wg genpsk &gt; preshared.key</div>'
             '<div><span class="v">PresharedKey</span> = ... <span class="cmt"># activa Noise_IKpsk2</span></div>'),
    # 33 Paso 0 intro
    big_stat('Puesta en marcha oficial', '3 pasos', 'wg-quick(8)', 'Usando únicamente las utilidades y campos de la documentación oficial.'),
    # 34 Genkey
    code_box('Paso 1: par de llaves', 'wireguard.com/quickstart',
             '<div><span class="k">$</span> wg genkey | tee <span class="r">privatekey</span> | wg pubkey &gt; <span class="g">publickey</span></div>'
             '<div class="cmt"># privatekey → NUNCA sale de tu equipo</div>'
             '<div class="cmt"># publickey  → se comparte con el peer</div>'),
    # 35 Interface
    code_box('Paso 2A: bloque <span class="lime">[Interface]</span>', 'man wg-quick(8) — wg0.conf',
             '<div><span class="k">[Interface]</span></div>'
             '<div>PrivateKey = &lt;tu_clave_privada&gt;</div>'
             '<div>Address    = <span class="g">10.200.100.8/24</span></div>'
             '<div>ListenPort = <span class="v">51820</span>   <span class="cmt"># opcional: DNS, MTU, PostUp/PostDown</span></div>'),
    # 36 SaveConfig / FwMark
    card3('Campos avanzados <span class="lime">[Interface]</span>', [("SAVECONFIG", "true", "Guarda cambios en caliente al bajar", ""), ("FWMARK", "32-bit", "Marca paquetes salientes para routing", ""), ("TABLE", "Control", "Elige la tabla de rutas del sistema", "")]),
    # 37 Peer
    code_box('Paso 2B: bloque <span class="lime">[Peer]</span>', 'man wg(8) — wg0.conf',
             '<div><span class="k">[Peer]</span></div>'
             '<div>PublicKey           = &lt;clave_publica_peer&gt;</div>'
             '<div>AllowedIPs          = <span class="v">0.0.0.0/0, ::/0</span></div>'
             '<div>Endpoint            = <span class="g">servidor:51820</span></div>'
             '<div>PersistentKeepalive = <span class="v">25</span> <span class="cmt"># opcional tras NAT</span></div>'),
    # 38 wg-quick up/down
    code_box('Paso 3: encender y apagar', 'man wg-quick(8)',
             '<div><span class="k">$</span> wg-quick up wg0     <span class="cmt"># crea interfaz, IP, rutas y DNS</span></div>'
             '<div><span class="k">$</span> wg-quick down wg0   <span class="cmt"># apaga limpio el túnel</span></div>'),
    # 39 Caso 1 Wi-Fi
    big_stat('Caso real 01', 'Wi-Fi', 'público cifrado', 'Cafeterías, aeropuertos y hoteles: protege tu tráfico frente a la red local.'),
    # 40 Caso 2 Acceso remoto
    big_stat('Caso real 02', 'Acceso', 'remoto seguro', 'Entra a tu casa/oficina exponiendo solo un puerto WireGuard silencioso.'),
    # 41 Caso 3 Teletrabajo
    big_stat('Caso real 03', 'Remoto', 'baja sobrecarga', 'Conecta servidores y equipos con IPs privadas estables directo en el kernel.'),
    # 42 Cuando NO usar
    cmp2('Cuándo <span class="amber">NO</span> necesitas VPN propia', 'VÁLIDO SIN SELF-HOST', 'amber', ['Solo buscas cambiar de país para streaming', 'No quieres mantener un servidor Linux'], 'HTTPS NORMAL', 'win', ['Ya cifra contenido web extremo a extremo', 'Una VPN no reemplaza seguridad básica']),
    # 43 Balance
    cmp2('Balance con evidencia', 'LO QUE EXIGE', 'amber', ['Entender llaves y AllowedIPs', 'Resolver CGNAT si hospedas en casa', 'Actualizar tu servidor'], 'LO QUE ENTREGA', 'win', ['&lt; 4,000 LOC auditables', 'Silencioso y anti-DoS', 'Rendimiento nativo Linux']),
    # 44 Veredicto final
    card3('Veredicto <span class="lime">sin humo</span>', [("CÓDIGO", "&lt;4k LOC", "Minimalista y fácil de auditar", "accent"), ("CRIPTO", "Moderna", "Noise_IKpsk2 + ChaCha20", "accent"), ("VEREDICTO", "Sólida", "Referente actual en túneles Linux", "accent")]),
    # 45 Outro reverse CRT
    """<div class="hook-wrap" style="flex-direction:column;text-align:center;gap:24px;">
      <svg class="out-logo" viewBox="-20 -20 296 296" width="210" height="210">
        <circle id="outTrack" cx="128" cy="128" r="128" fill="none" stroke="rgba(139,224,44,0.16)" stroke-width="6"/>
        <circle id="outFill" cx="128" cy="128" r="128" fill="none" stroke="#8BE02C" stroke-width="6" stroke-linecap="round" stroke-dasharray="804.25" stroke-dashoffset="0" transform="rotate(-90 128 128)"/>
        <g id="outPads" fill="#8BE02C"><rect x="92" y="34" width="22" height="22" rx="5"/><rect x="142" y="34" width="22" height="22" rx="5"/><rect x="92" y="200" width="22" height="22" rx="5"/><rect x="142" y="200" width="22" height="22" rx="5"/><rect x="34" y="92" width="22" height="22" rx="5"/><rect x="34" y="142" width="22" height="22" rx="5"/><rect x="200" y="92" width="22" height="22" rx="5"/><rect x="200" y="142" width="22" height="22" rx="5"/></g>
        <g id="outCore"><rect x="58" y="58" width="140" height="140" rx="28" fill="#F2F5F3" stroke="#000" stroke-width="2.5"/><circle cx="90" cy="86" r="6.5" fill="#0D1114"/><circle cx="111" cy="86" r="6.5" fill="#5A6660"/><rect x="132" y="164" width="42" height="13" rx="5" fill="#0D1114"/></g>
        <g id="outCheck"><path d="M88 128 L118 158 L206 66" fill="none" stroke="#0D1114" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/><path d="M88 128 L118 158 L206 66" fill="none" stroke="#8BE02C" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/></g>
      </svg>
      <div id="outWm"><div class="eyebrow">// PRÓXIMO EPISODIO: TAILSCALE (SIN ABRIR PUERTOS)</div><h1 class="h1">TECNOLOGÍA <span class="lime">SIN HUMO</span></h1></div>
    </div>""",
]

assert len(SCENES) == len(ITEMS), f"mismatch: {len(SCENES)} vs {len(ITEMS)}"

display_items = [
    {**it, "display_text": clean_caption(it["text"])}
    for it in ITEMS
]

scene_blocks = []
for item in ITEMS:
    idx = item["index"]
    label, cls, src = pillar_for(idx)
    dur = item["duration_s"] + item["pause_after_ms"] / 1000.0
    scene_blocks.append(
        f'<section class="scene" id="sc-{idx}" data-start="{item["start_s"]:.3f}" '
        f'data-duration="{dur:.3f}" data-pillar="{label}" data-cls="{cls}" data-src="{src}">'
        f'{SCENES[idx]}</section>'
    )

html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>WireGuard a fondo (17m): la VPN que sí entiendes — Tecnología Sin Humo</title>
<link rel="stylesheet" href="assets/tokens.css">
<link rel="stylesheet" href="assets/components.css">
<style>
  html, body {{ margin:0; padding:0; width:1920px; height:1080px; overflow:hidden; background:#0D1114; color:#F2F5F3; font-family:Inter,Liberation Sans,sans-serif; }}
  #root {{ position:relative; width:1920px; height:1080px; overflow:hidden; background:#0D1114; }}
  .grid-bg {{ position:absolute; inset:0; background-image:linear-gradient(rgba(255,255,255,0.036) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.036) 1px, transparent 1px); background-size:64px 64px; }}
  .glow {{ position:absolute; inset:0; background:radial-gradient(circle at 50% 42%, rgba(139,224,44,0.09), transparent 56%); }}
  .vig {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 50%, transparent 56%, rgba(0,0,0,0.62) 100%); pointer-events:none; }}
  .prog {{ position:absolute; top:0; left:0; right:0; height:8px; background:rgba(255,255,255,0.08); z-index:40; }}
  .prog i {{ display:block; height:100%; width:0%; background:linear-gradient(90deg, #8BE02C, #F5B841); }}
  .topbar {{ position:absolute; top:38px; left:80px; right:80px; display:flex; justify-content:space-between; align-items:center; z-index:30; }}
  .pill {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:24px; font-weight:800; letter-spacing:0.1em; padding:10px 22px; border-radius:6px; background:rgba(139,224,44,0.14); color:#8BE02C; border:2px solid rgba(139,224,44,0.45); }}
  .pill.amber {{ background:rgba(245,184,65,0.14); color:#F5B841; border-color:rgba(245,184,65,0.45); }}
  .pill.neutral {{ background:rgba(255,255,255,0.08); color:#F2F5F3; border-color:rgba(255,255,255,0.22); }}
  .src-pill {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:20px; color:#9AA6A0; background:#141A1F; border:1px solid rgba(255,255,255,0.16); padding:8px 18px; border-radius:999px; }}
  .scene {{ position:absolute; inset:130px 96px 190px; display:none; flex-direction:column; justify-content:center; align-items:flex-start; z-index:20; }}
  .scene.active {{ display:flex; }}
  .hook-wrap {{ display:flex; align-items:center; gap:52px; width:100%; justify-content:center; }}
  .eyebrow {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:22px; color:#8BE02C; letter-spacing:0.14em; margin-bottom:12px; }}
  .h1 {{ font-size:62px; font-weight:800; letter-spacing:-0.025em; line-height:1.08; margin:0 0 28px; }}
  .lime {{ color:#8BE02C; }} .amber {{ color:#F5B841; }} .red {{ color:#E85D4A; }}
  .lead {{ font-size:28px; color:#B7C2BC; margin-top:14px; }}
  .myth-line {{ position:relative; display:inline-block; font-size:34px; color:#C7D1CC; margin-top:12px; }}
  .myth-line .strike {{ position:absolute; left:-6px; right:-6px; top:52%; height:6px; background:#E85D4A; border-radius:3px; transform-origin:left; }}
  .card-grid-3 {{ display:grid; grid-template-columns:repeat(3,1fr); gap:28px; width:100%; }}
  .info-card {{ background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-radius:16px; padding:34px 32px; }}
  .info-card.accent {{ border-color:rgba(139,224,44,0.55); }}
  .info-card.warn {{ border-color:rgba(245,184,65,0.55); }}
  .info-card .k {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:18px; color:#8BE02C; letter-spacing:0.1em; }}
  .info-card.warn .k {{ color:#F5B841; }}
  .info-card .v {{ font-size:48px; font-weight:800; margin:12px 0 8px; }}
  .info-card .d {{ font-size:24px; color:#A8B3AD; line-height:1.35; }}
  .big-stat {{ display:flex; align-items:baseline; gap:26px; font-size:108px; font-weight:800; font-family:JetBrains Mono,Liberation Mono,monospace; }}
  .big-stat small {{ font-size:40px; color:#F2F5F3; font-family:Inter,Liberation Sans,sans-serif; font-weight:600; }}
  .cmp-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:32px; width:100%; }}
  .panel {{ background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-radius:16px; padding:36px 38px; font-size:28px; line-height:1.45; }}
  .panel.win {{ border-color:rgba(139,224,44,0.55); }} .panel.amber {{ border-color:rgba(245,184,65,0.55); }} .panel.warn {{ border-color:rgba(245,184,65,0.55); }} .panel.danger {{ border-color:rgba(232,93,74,0.55); }}
  .p-tag {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:20px; font-weight:800; letter-spacing:0.1em; margin-bottom:14px; }}
  .p-tag.win {{ color:#8BE02C; }} .p-tag.amber, .p-tag.warn {{ color:#F5B841; }} .p-tag.danger {{ color:#E85D4A; }} .p-tag.muted {{ color:#9AA6A0; }}
  .lst {{ padding-left:28px; display:flex; flex-direction:column; gap:14px; color:#DCE3DF; }}
  .diag-svg {{ width:100%; max-width:1520px; height:auto; margin:14px auto 0; }}
  .crypto-grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:24px; width:100%; }}
  .c-item {{ background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-radius:14px; padding:26px 28px; }}
  .c-item.accent {{ border-color:rgba(139,224,44,0.55); }}
  .c-item small {{ display:block; font-family:JetBrains Mono,Liberation Mono,monospace; font-size:17px; color:#9AA6A0; margin-bottom:8px; }}
  .c-item b {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:30px; color:#8BE02C; }}
  .code-big {{ width:100%; background:#141A1F; border:2px solid rgba(255,255,255,0.18); border-radius:16px; overflow:hidden; }}
  .cb-head {{ display:flex; align-items:center; gap:10px; padding:14px 22px; background:#1B2329; border-bottom:1px solid rgba(255,255,255,0.1); font-family:JetBrains Mono,Liberation Mono,monospace; font-size:18px; color:#9AA6A0; }}
  .cb-head i {{ width:12px; height:12px; border-radius:50%; background:#47554E; }} .cb-head i:first-child {{ background:#8BE02C; }}
  .cb-body {{ padding:30px 36px; font-family:JetBrains Mono,Liberation Mono,monospace; font-size:28px; line-height:1.72; }}
  .cb-body .k {{ color:#8BE02C; }} .cb-body .v {{ color:#F5B841; }} .cb-body .r {{ color:#E85D4A; }} .cb-body .g {{ color:#8BE02C; }} .cb-body .m {{ color:#9AA6A0; }} .cb-body .cmt {{ color:#8E9A94; font-size:23px; }}
  .stack-rows {{ display:flex; flex-direction:column; gap:20px; width:100%; }}
  .s-row {{ display:flex; justify-content:space-between; align-items:center; background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-left:8px solid #4B5B53; border-radius:12px; padding:26px 34px; font-size:28px; }}
  .s-row.win {{ border-left-color:#8BE02C; border-color:rgba(139,224,44,0.45); }}
  .s-row span {{ color:#B7C2BC; font-size:24px; }}
  .bars-box {{ width:100%; background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-radius:16px; padding:30px 36px; display:flex; flex-direction:column; gap:26px; }}
  .b-row {{ display:grid; grid-template-columns:380px 1fr 180px; align-items:center; gap:24px; font-size:26px; }}
  .b-tr {{ height:30px; background:rgba(255,255,255,0.07); border-radius:8px; overflow:hidden; }}
  .b-tr i {{ display:block; height:100%; border-radius:8px; }}
  .fill-lime {{ background:#8BE02C; }} .fill-amber {{ background:#F5B841; }} .fill-neutral {{ background:#64756D; }}
  .foot-note {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:18px; color:#8E9A94; margin-top:16px; }}
  .caption-bar {{ position:absolute; left:110px; right:110px; bottom:46px; display:flex; justify-content:center; z-index:35; }}
  .caption-txt {{ background:rgba(10,14,17,0.92); border:1px solid rgba(255,255,255,0.14); border-radius:10px; padding:14px 28px; font-size:28px; font-weight:600; text-align:center; line-height:1.3; max-width:1620px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="wireguard-vpn-v2" data-no-timeline data-width="1920" data-height="1080" data-fps="30" data-duration="{TOTAL_S:.2f}">
  <audio id="master-audio" src="assets/episode-master.wav" data-start="0" data-duration="{TOTAL_S:.2f}" data-track-index="0"></audio>
  <div class="grid-bg"></div><div class="glow"></div><div class="vig"></div>
  <div class="prog"><i id="progFill"></i></div>
  <div class="topbar"><span class="pill" id="pillarPill">01 · QUÉ ES</span><span class="src-pill" id="srcPill">wireguard.com</span></div>
  {"".join(scene_blocks)}
  <div class="caption-bar"><div class="caption-txt" id="capTxt"></div></div>
</div>
<script>
const ITEMS = {json.dumps(display_items, ensure_ascii=False)};
const TOTAL = {TOTAL_S:.3f};
const sections = ITEMS.map((_, i) => document.getElementById('sc-' + i));
const pill = document.getElementById('pillarPill');
const srcPill = document.getElementById('srcPill');
const progFill = document.getElementById('progFill');
const capTxt = document.getElementById('capTxt');
const clamp = (v, a=0, b=1) => Math.max(a, Math.min(b, v));
const seg = (p, a, b) => clamp((p - a) / (b - a));
const ease = t => 1 - Math.pow(1 - t, 3);

function chunkCaption(text, localP) {{
  const words = text.split(/\\s+/);
  const per = 14;
  const chunks = Math.ceil(words.length / per);
  const idx = Math.min(chunks - 1, Math.floor(Math.max(0, localP) * chunks));
  return words.slice(idx * per, (idx + 1) * per).join(' ');
}}

function renderAt(t) {{
  t = clamp(t, 0, TOTAL);
  progFill.style.width = ((t / TOTAL) * 100).toFixed(3) + '%';
  let active = ITEMS.length - 1;
  for (let i = 0; i < ITEMS.length; i++) {{
    const end = ITEMS[i].end_s + ITEMS[i].pause_after_ms / 1000;
    if (t < end) {{ active = i; break; }}
  }}
  sections.forEach((el, i) => {{
    const on = i === active;
    el.classList.toggle('active', on);
    if (!on) return;
    pill.textContent = el.dataset.pillar;
    pill.className = 'pill ' + el.dataset.cls;
    srcPill.textContent = el.dataset.src;
    const it = ITEMS[i];
    const lp = clamp((t - it.start_s) / Math.max(0.1, it.duration_s));
    const e = ease(Math.min(1, lp * 4.5));
    el.style.opacity = e.toFixed(3);
    el.style.transform = `translateY(${{((1 - e) * 16).toFixed(1)}}px)`;
    const dot = el.querySelector('.pulse-dot');
    if (dot) dot.setAttribute('cx', (360 + lp * 680).toFixed(1));
    const st = el.querySelector('.strike');
    if (st) st.style.transform = `scaleX(${{clamp((lp - 0.12) / 0.35).toFixed(3)}})`;
    // Reverse piece-by-piece outro on final scene
    if (i === ITEMS.length - 1 && lp > 0.55) {{
      const op = seg(lp, 0.55, 0.98);
      const outFill = document.getElementById('outFill');
      if (outFill) outFill.setAttribute('stroke-dashoffset', (804.25 * ease(seg(op, 0, 0.32))).toFixed(1));
      const outWm = document.getElementById('outWm');
      if (outWm) outWm.style.opacity = (1 - seg(op, 0, 0.28)).toFixed(3);
      const outCheck = document.getElementById('outCheck');
      if (outCheck) outCheck.setAttribute('transform', `translate(132,126) scale(${{Math.max(0, 1 - seg(op, 0.25, 0.52)).toFixed(3)}}) translate(-132,-126)`);
      const outPads = document.getElementById('outPads');
      if (outPads) outPads.style.opacity = (1 - seg(op, 0.45, 0.72)).toFixed(3);
      const outCore = document.getElementById('outCore');
      if (outCore) outCore.setAttribute('transform', `translate(128,128) scale(${{Math.max(0.02, 1 - seg(op, 0.75, 0.98)).toFixed(3)}},${{Math.max(0.03, 1 - seg(op, 0.65, 0.90)).toFixed(3)}}) translate(-128,-128)`);
    }}
    capTxt.textContent = chunkCaption(it.display_text, lp);
  }});
}}
window.addEventListener('hf-seek', (e) => renderAt(e.detail.time));
renderAt(0);
</script>
</body>
</html>
"""
(HERE / "index.html").write_text(html, encoding="utf-8")
print(f"Wrote {HERE / 'index.html'} ({len(html)} B, {len(ITEMS)} scenes, {TOTAL_S:.2f}s)")

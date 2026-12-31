#!/usr/bin/env python3
"""Build deterministic 1920x1080 HyperFrames composition for WireGuard Ep #1."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EP = HERE.parent
TIMINGS = json.loads((EP / "audio" / "timings.json").read_text(encoding="utf-8"))
ITEMS = TIMINGS["items"]
TOTAL_S = 366.48

PILLARS = {
    range(0, 5): ("01 · QUÉ ES", "lime", "wireguard.com · Linux 5.6 (2020-03-29)"),
    range(5, 10): ("02 · CÓMO FUNCIONA", "lime", "wireguard.com/protocol · NDSS 2017"),
    range(10, 15): ("03 · COSTO REAL", "amber", "Hetzner / DO / Mullvad · 2026-12-27"),
    range(15, 20): ("04 · USO E IMPACTO", "neutral", "wireguard.com/quickstart · wg-quick(8)"),
}

def pillar_for(idx: int) -> tuple[str, str, str]:
    for r, val in PILLARS.items():
        if idx in r:
            return val
    return ("04 · USO E IMPACTO", "neutral", "wireguard.com")

SCENES_HTML = [
    # 0 — Hook + Logo CRT
    """
    <div class="hook-wrap">
      <svg class="hero-logo" viewBox="-20 -20 296 296" width="210" height="210">
        <circle class="h-track" cx="128" cy="128" r="128" fill="none" stroke="rgba(139,224,44,0.16)" stroke-width="6"/>
        <circle class="h-fill" cx="128" cy="128" r="128" fill="none" stroke="#8BE02C" stroke-width="6" stroke-linecap="round" stroke-dasharray="804.25" stroke-dashoffset="0" transform="rotate(-90 128 128)"/>
        <g fill="#8BE02C">
          <rect x="92" y="34" width="22" height="22" rx="5"/><rect x="142" y="34" width="22" height="22" rx="5"/>
          <rect x="92" y="200" width="22" height="22" rx="5"/><rect x="142" y="200" width="22" height="22" rx="5"/>
          <rect x="34" y="92" width="22" height="22" rx="5"/><rect x="34" y="142" width="22" height="22" rx="5"/>
          <rect x="200" y="92" width="22" height="22" rx="5"/><rect x="200" y="142" width="22" height="22" rx="5"/>
        </g>
        <rect x="58" y="58" width="140" height="140" rx="28" fill="#F2F5F3" stroke="#000" stroke-width="2.5"/>
        <circle cx="90" cy="86" r="6.5" fill="#0D1114"/><circle cx="111" cy="86" r="6.5" fill="#5A6660"/>
        <rect x="132" y="164" width="42" height="13" rx="5" fill="#0D1114"/>
        <path d="M88 128 L118 158 L206 66" fill="none" stroke="#0D1114" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M88 128 L118 158 L206 66" fill="none" stroke="#8BE02C" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <div>
        <div class="eyebrow">// EPISODIO 01 · TECNOLOGÍA SIN HUMO</div>
        <h1 class="h1">WIREGUARD: <span class="lime">VPN PROPIA</span></h1>
        <div class="myth-line"><span>«Capa de invisibilidad mágica»</span><i class="strike"></i></div>
      </div>
    </div>""",
    # 1 — Definición oficial + Linux 5.6
    """
    <h1 class="h1">Qué es <span class="lime">WireGuard</span></h1>
    <div class="card-grid-3">
      <div class="info-card"><div class="k">CAPA</div><div class="v">Layer 3</div><div class="d">Túnel VPN de red simple, rápido y moderno</div></div>
      <div class="info-card accent"><div class="k">KERNEL LINUX</div><div class="v">v5.6</div><div class="d">Incluido el 29 mar 2020</div></div>
      <div class="info-card"><div class="k">LICENCIA</div><div class="v">GPLv2</div><div class="d">Software libre en el núcleo</div></div>
    </div>""",
    # 2 — < 4,000 LOC
    """
    <h1 class="h1">Implementación mínima en Linux</h1>
    <div class="big-stat"><span class="lime">&lt; 4,000</span><small>líneas de código</small></div>
    <p class="lead">Sin contar las primitivas criptográficas · Paper NDSS 2017 (Jason A. Donenfeld)</p>
    <div class="tsh-stamp verificado" style="margin-top:28px;font-size:24px;padding:12px 26px;">✓ VERIFICADO EN PAPER OFICIAL</div>""",
    # 3 — Menos líneas = más auditable
    """
    <h1 class="h1">Menos código = menos superficie de error</h1>
    <div class="cmp-2">
      <div class="panel win"><div class="p-tag lime">WIREGUARD</div><div class="p-big">~4,000 LOC</div><p>Fácil de auditar y verificar</p></div>
      <div class="panel"><div class="p-tag muted">IPSEC / OPENVPN</div><div class="p-big">Stacks enormes</div><p>Más capas TLS/configuración donde aparecen fallos</p></div>
    </div>""",
    # 4 — VPN != anonimato mágico
    """
    <h1 class="h1">Corta el humo: <span class="red">NO es anonimato mágico</span></h1>
    <div class="cmp-2">
      <div class="panel win"><div class="p-tag lime">✓ SÍ HACE</div><ul class="lst"><li>Cifra el túnel hasta tu endpoint</li><li>Cambia quién ve tu IP en la red local/ISP</li></ul></div>
      <div class="panel danger"><div class="p-tag red">× NO HACE</div><ul class="lst"><li>No borra cookies ni sesiones activas</li><li>No evita fingerprinting del navegador</li></ul></div>
    </div>""",
    # 5 — Todo viaja sobre UDP
    """
    <h1 class="h1">Todo el tráfico viaja sobre <span class="lime">UDP</span></h1>
    <svg viewBox="0 0 1400 280" class="diag-svg">
      <line x1="360" y1="140" x2="540" y2="140" stroke="#8BE02C" stroke-width="6"/>
      <line x1="860" y1="140" x2="1040" y2="140" stroke="#8BE02C" stroke-width="6"/>
      <circle class="pulse-dot" cx="360" cy="140" r="13" fill="#8BE02C"/>
      <rect x="80" y="75" width="280" height="130" rx="18" fill="#141A1F" stroke="#F2F5F3" stroke-width="3"/>
      <text x="220" y="132" text-anchor="middle" fill="#8BE02C" font-family="monospace" font-size="22" font-weight="700">CLIENTE</text>
      <text x="220" y="168" text-anchor="middle" fill="#F2F5F3" font-size="26" font-weight="700">Tu equipo</text>
      <rect x="540" y="75" width="320" height="130" rx="18" fill="#141A1F" stroke="#8BE02C" stroke-width="4"/>
      <text x="700" y="132" text-anchor="middle" fill="#8BE02C" font-family="monospace" font-size="22" font-weight="700">TÚNEL UDP</text>
      <text x="700" y="168" text-anchor="middle" fill="#F2F5F3" font-size="26" font-weight="700">Cifrado fijo</text>
      <rect x="1040" y="75" width="280" height="130" rx="18" fill="#141A1F" stroke="#F5B841" stroke-width="3"/>
      <text x="1180" y="132" text-anchor="middle" fill="#F5B841" font-family="monospace" font-size="22" font-weight="700">PEER</text>
      <text x="1180" y="168" text-anchor="middle" fill="#F2F5F3" font-size="26" font-weight="700">Servidor / Casa</text>
    </svg>""",
    # 6 — Primitivas criptográficas
    """
    <h1 class="h1">Suite criptográfica fija <span class="lime">(Noise_IK)</span></h1>
    <div class="crypto-grid">
      <div class="c-item"><small>ECDH</small><b>Curve25519</b></div>
      <div class="c-item"><small>AEAD · RFC7539</small><b>ChaCha20-Poly1305</b></div>
      <div class="c-item"><small>HASH · RFC7693</small><b>BLAKE2s</b></div>
      <div class="c-item"><small>HASHTABLE</small><b>SipHash24</b></div>
      <div class="c-item"><small>KDF · RFC5869</small><b>HKDF</b></div>
      <div class="c-item accent"><small>HANDSHAKE</small><b>Noise_IKpsk2</b></div>
    </div>""",
    # 7 — Cryptokey Routing Table
    """
    <h1 class="h1">Cryptokey Routing Table</h1>
    <div class="code-big">
      <div class="cb-head"><i></i><i></i><i></i><span>asociación directa: clave pública → IPs permitidas</span></div>
      <div class="cb-body">
        <div><span class="k">PublicKey</span>  <span class="m">→</span>  <span class="v">AllowedIPs</span></div>
        <div><span class="g">xTIBA5rbo...</span>  <span class="m">→</span>  <span class="v">10.0.0.2/32</span></div>
        <div><span class="g">Hi29xQp1L...</span>  <span class="m">→</span>  <span class="v">10.0.0.3/32</span></div>
      </div>
    </div>""",
    # 8 — Silencioso por defecto
    """
    <h1 class="h1">Silencioso por defecto</h1>
    <div class="card-grid-3">
      <div class="info-card accent"><div class="k">IDLE</div><div class="v">0 ruido</div><div class="d">No responde paquetes no autenticados</div></div>
      <div class="info-card"><div class="k">HANDSHAKE</div><div class="v">Por tiempo</div><div class="d">Renovación periódica automática</div></div>
      <div class="info-card"><div class="k">REDES MÓVILES</div><div class="v">Resiliente</div><div class="d">Tolera pérdida de paquetes sobre UDP</div></div>
    </div>""",
    # 9 — Comparativa whitepaper
    """
    <h1 class="h1">Diseñado para simplificar IPsec y OpenVPN</h1>
    <div class="stack-rows">
      <div class="s-row win"><b>WireGuard</b><span>Kernel Linux · conjunto criptográfico fijo · menos capas</span></div>
      <div class="s-row"><b>IPsec</b><span>Estándar histórico · más complejo de configurar sin errores</span></div>
      <div class="s-row"><b>OpenVPN</b><span>Espacio de usuario / TLS · enorme superficie de opciones</span></div>
    </div>""",
    # 10 — Licencia $0
    """
    <h1 class="h1">Costo de licencia: <span class="lime">$0</span></h1>
    <div class="big-stat"><span class="lime">GPLv2</span><small>software libre · sin suscripción de protocolo</small></div>
    <p class="lead">Lo que sí pagas es el punto de salida y el mantenimiento.</p>""",
    # 11 — VPS precios verificados
    """
    <h1 class="h1">Costo real de un VPS básico <span class="amber">(dic 2026)</span></h1>
    <div class="bars-box">
      <div class="b-row"><span>DigitalOcean Basic</span><div class="b-tr"><i style="width:45%" class="fill-lime"></i></div><b>$4–6/mes</b></div>
      <div class="b-row"><span>Hetzner Cloud (excl. IVA)</span><div class="b-tr"><i style="width:62%" class="fill-amber"></i></div><b>€5.49–5.99</b></div>
      <div class="b-row"><span>VPN comercial (Mullvad)</span><div class="b-tr"><i style="width:56%" class="fill-neutral"></i></div><b>€5.00/mes</b></div>
    </div>
    <p class="foot-note">Precios verificados en digitalocean.com, hetzner.com y mullvad.net el 2026-12-27.</p>""",
    # 12 — Self-host vs Comercial
    """
    <h1 class="h1">¿Qué compras por ~€5 al mes?</h1>
    <div class="cmp-2">
      <div class="panel win"><div class="p-tag lime">SELF-HOST (VPS)</div><ul class="lst"><li>Control total de tus claves y logs</li><li>Tú actualizas y reparas si se cae</li><li>Una sola ubicación por servidor</li></ul></div>
      <div class="panel"><div class="p-tag amber">COMERCIAL (EJ. MULLVAD)</div><ul class="lst"><li>Servidores en múltiples países</li><li>Mantenimiento ya resuelto</li><li>Tarifa plana €5/mes</li></ul></div>
    </div>""",
    # 13 — Casa + CGNAT
    """
    <h1 class="h1">En casa: cuota $0, pero ojo con <span class="amber">CGNAT</span></h1>
    <div class="card-grid-3">
      <div class="info-card"><div class="k">HARDWARE</div><div class="v">Pago único</div><div class="d">Mini PC / placa Linux + luz</div></div>
      <div class="info-card warn"><div class="k">TROPIEZO</div><div class="v">CGNAT / IP</div><div class="d">Complica abrir el puerto desde fuera</div></div>
      <div class="info-card"><div class="k">OPCIÓN</div><div class="v">Keepalive</div><div class="d">PersistentKeepalive o volver a VPS</div></div>
    </div>""",
    # 14 — Costo invisible: gestión de claves
    """
    <h1 class="h1">Costo invisible: gestión manual</h1>
    <div class="tsh-cost-card" style="width:100%;max-width:1280px;font-size:22px;">
      <div class="tsh-cost-row" style="grid-template-columns:280px 1fr 190px;padding:18px 0;">
        <span class="tsh-cost-label" style="font-size:24px;">Licencia WireGuard</span>
        <div class="tsh-meter-track" style="height:18px;"><div class="tsh-meter-fill" style="width:6%;"></div></div>
        <span class="tsh-cost-val" style="font-size:22px;">$0 / OSS</span>
      </div>
      <div class="tsh-cost-row" style="grid-template-columns:280px 1fr 190px;padding:18px 0;">
        <span class="tsh-cost-label" style="font-size:24px;">Archivos de texto</span>
        <div class="tsh-meter-track" style="height:18px;"><div class="tsh-meter-fill amber" style="width:52%;"></div></div>
        <span class="tsh-cost-val" style="font-size:22px;">Manual</span>
      </div>
      <div class="tsh-cost-row" style="grid-template-columns:280px 1fr 190px;padding:18px 0;">
        <span class="tsh-cost-label" style="font-size:24px;">Interfaz web extra</span>
        <div class="tsh-meter-track" style="height:18px;"><div class="tsh-meter-fill amber" style="width:66%;"></div></div>
        <span class="tsh-cost-val" style="font-size:22px;">Capa 3ros</span>
      </div>
    </div>""",
    # 15 — Flujo mínimo: llaves
    """
    <h1 class="h1">Paso 1: par de llaves</h1>
    <div class="code-big">
      <div class="cb-head"><i></i><i></i><i></i><span>quickstart oficial — wireguard.com/quickstart</span></div>
      <div class="cb-body">
        <div><span class="k">$</span> wg genkey | tee <span class="r">privatekey</span> | wg pubkey &gt; <span class="g">publickey</span></div>
        <div class="cmt"># privatekey → NUNCA sale de tu equipo</div>
        <div class="cmt"># publickey  → se comparte con el otro extremo</div>
      </div>
    </div>""",
    # 16 — wg-quick
    """
    <h1 class="h1">Paso 2: levantar el túnel con <span class="lime">wg-quick</span></h1>
    <div class="code-big">
      <div class="cb-head"><i></i><i></i><i></i><span>man wg-quick(8)</span></div>
      <div class="cb-body">
        <div><span class="k">$</span> wg-quick up wg0    <span class="cmt"># automatiza interfaz y rutas</span></div>
        <div><span class="k">$</span> wg-quick down wg0  <span class="cmt"># apaga limpio el túnel</span></div>
      </div>
    </div>""",
    # 17 — 3 casos reales
    """
    <h1 class="h1">Cuándo te sirve de verdad</h1>
    <div class="card-grid-3">
      <div class="info-card accent"><div class="k">CASO 01</div><div class="v">Wi-Fi público</div><div class="d">Cifra tu tráfico en redes no confiables</div></div>
      <div class="info-card accent"><div class="k">CASO 02</div><div class="v">Acceso remoto</div><div class="d">Entra a tu casa/oficina sin exponer puertos</div></div>
      <div class="info-card accent"><div class="k">CASO 03</div><div class="v">Teletrabajo</div><div class="d">Conecta sedes con baja sobrecarga</div></div>
    </div>""",
    # 18 — Veredicto sin humo
    """
    <h1 class="h1">Veredicto <span class="lime">sin humo</span></h1>
    <div class="cmp-2">
      <div class="panel danger"><div class="p-tag red">× NO ES PARA TI SI...</div><p>Buscas anonimato total tipo película sin cambiar cookies ni hábitos.</p></div>
      <div class="panel win"><div class="p-tag lime">✓ SÍ ES PARA TI SI...</div><p>Quieres un túnel rápido, auditable y bajo tu control en Linux y móvil.</p></div>
    </div>""",
    # 19 — CTA + reverse outro
    """
    <div class="hook-wrap" style="flex-direction:column;text-align:center;gap:26px;">
      <svg class="out-logo" viewBox="-20 -20 296 296" width="210" height="210">
        <circle cx="128" cy="128" r="128" fill="none" stroke="#8BE02C" stroke-width="6"/>
        <g fill="#8BE02C">
          <rect x="92" y="34" width="22" height="22" rx="5"/><rect x="142" y="34" width="22" height="22" rx="5"/>
          <rect x="92" y="200" width="22" height="22" rx="5"/><rect x="142" y="200" width="22" height="22" rx="5"/>
          <rect x="34" y="92" width="22" height="22" rx="5"/><rect x="34" y="142" width="22" height="22" rx="5"/>
          <rect x="200" y="92" width="22" height="22" rx="5"/><rect x="200" y="142" width="22" height="22" rx="5"/>
        </g>
        <rect x="58" y="58" width="140" height="140" rx="28" fill="#F2F5F3" stroke="#000" stroke-width="2.5"/>
        <circle cx="90" cy="86" r="6.5" fill="#0D1114"/><circle cx="111" cy="86" r="6.5" fill="#5A6660"/>
        <rect x="132" y="164" width="42" height="13" rx="5" fill="#0D1114"/>
        <path d="M88 128 L118 158 L206 66" fill="none" stroke="#0D1114" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M88 128 L118 158 L206 66" fill="none" stroke="#8BE02C" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <div>
        <div class="eyebrow">// SIGUIENTE HERRAMIENTA · CON LA DOCUMENTACIÓN ENCIMA</div>
        <h1 class="h1">TECNOLOGÍA <span class="lime">SIN HUMO</span></h1>
      </div>
    </div>""",
]

scene_blocks = []
for item in ITEMS:
    idx = item["index"]
    label, cls, src = pillar_for(idx)
    scene_blocks.append(
        f'<section class="scene" id="sc-{idx}" data-start="{item["start_s"]:.3f}" '
        f'data-end="{item["end_s"] + item["pause_after_ms"]/1000:.3f}" '
        f'data-pillar="{label}" data-cls="{cls}" data-src="{src}">'
        f'{SCENES_HTML[idx]}</section>'
    )

html = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>WireGuard: la VPN que sí entiendes — Tecnología Sin Humo</title>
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
  .h1 {{ font-size:64px; font-weight:800; letter-spacing:-0.025em; line-height:1.08; margin:0 0 28px; }}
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
  .big-stat {{ display:flex; align-items:baseline; gap:26px; font-size:112px; font-weight:800; font-family:JetBrains Mono,Liberation Mono,monospace; }}
  .big-stat small {{ font-size:42px; color:#F2F5F3; font-family:Inter,Liberation Sans,sans-serif; font-weight:600; }}
  .cmp-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:32px; width:100%; }}
  .panel {{ background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-radius:16px; padding:36px 38px; font-size:28px; line-height:1.45; }}
  .panel.win {{ border-color:rgba(139,224,44,0.55); }}
  .panel.danger {{ border-color:rgba(232,93,74,0.55); }}
  .p-tag {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:20px; font-weight:800; letter-spacing:0.1em; margin-bottom:14px; }}
  .p-tag.muted {{ color:#9AA6A0; }}
  .p-big {{ font-size:48px; font-weight:800; margin-bottom:10px; }}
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
  .cb-body {{ padding:32px 36px; font-family:JetBrains Mono,Liberation Mono,monospace; font-size:30px; line-height:1.75; }}
  .cb-body .k {{ color:#8BE02C; }} .cb-body .v {{ color:#F5B841; }} .cb-body .r {{ color:#E85D4A; }} .cb-body .g {{ color:#8BE02C; }} .cb-body .m {{ color:#9AA6A0; }} .cb-body .cmt {{ color:#8E9A94; font-size:24px; }}
  .stack-rows {{ display:flex; flex-direction:column; gap:20px; width:100%; }}
  .s-row {{ display:flex; justify-content:space-between; align-items:center; background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-left:8px solid #4B5B53; border-radius:12px; padding:26px 34px; font-size:28px; }}
  .s-row.win {{ border-left-color:#8BE02C; border-color:rgba(139,224,44,0.45); }}
  .s-row span {{ color:#B7C2BC; font-size:24px; }}
  .bars-box {{ width:100%; background:#141A1F; border:2px solid rgba(255,255,255,0.14); border-radius:16px; padding:30px 36px; display:flex; flex-direction:column; gap:26px; }}
  .b-row {{ display:grid; grid-template-columns:360px 1fr 180px; align-items:center; gap:24px; font-size:26px; }}
  .b-tr {{ height:30px; background:rgba(255,255,255,0.07); border-radius:8px; overflow:hidden; }}
  .b-tr i {{ display:block; height:100%; border-radius:8px; }}
  .fill-lime {{ background:#8BE02C; }} .fill-amber {{ background:#F5B841; }} .fill-neutral {{ background:#64756D; }}
  .foot-note {{ font-family:JetBrains Mono,Liberation Mono,monospace; font-size:18px; color:#8E9A94; margin-top:16px; }}
  .caption-bar {{ position:absolute; left:110px; right:110px; bottom:46px; display:flex; justify-content:center; z-index:35; }}
  .caption-txt {{ background:rgba(10,14,17,0.92); border:1px solid rgba(255,255,255,0.14); border-radius:10px; padding:14px 28px; font-size:28px; font-weight:600; text-align:center; line-height:1.3; max-width:1620px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="wireguard-vpn" data-no-timeline data-width="1920" data-height="1080" data-fps="30" data-duration="{TOTAL_S:.2f}">
  <audio id="master-audio" src="assets/episode-master.wav" data-start="0" data-duration="{TOTAL_S:.2f}" data-track-index="0"></audio>
  <div class="grid-bg"></div><div class="glow"></div><div class="vig"></div>
  <div class="prog"><i id="progFill"></i></div>
  <div class="topbar"><span class="pill" id="pillarPill">01 · QUÉ ES</span><span class="src-pill" id="srcPill">wireguard.com</span></div>
  {"".join(scene_blocks)}
  <div class="caption-bar"><div class="caption-txt" id="capTxt"></div></div>
</div>
<script>
const ITEMS = {json.dumps(ITEMS, ensure_ascii=False)};
const TOTAL = {TOTAL_S:.3f};
const sections = ITEMS.map((_, i) => document.getElementById('sc-' + i));
const pill = document.getElementById('pillarPill');
const srcPill = document.getElementById('srcPill');
const progFill = document.getElementById('progFill');
const capTxt = document.getElementById('capTxt');

function chunkCaption(text, localP) {{
  const words = text.split(/\\s+/);
  const per = 14;
  const chunks = Math.ceil(words.length / per);
  const idx = Math.min(chunks - 1, Math.floor(Math.max(0, localP) * chunks));
  return words.slice(idx * per, (idx + 1) * per).join(' ');
}}

function renderAt(t) {{
  t = Math.max(0, Math.min(TOTAL, t));
  progFill.style.width = ((t / TOTAL) * 100).toFixed(3) + '%';
  let active = ITEMS.length - 1;
  for (let i = 0; i < ITEMS.length; i++) {{
    const end = ITEMS[i].end_s + ITEMS[i].pause_after_ms / 1000;
    if (t < end) {{ active = i; break; }}
  }}
  sections.forEach((el, i) => {{
    const on = i === active;
    el.classList.toggle('active', on);
    if (on) {{
      pill.textContent = el.dataset.pillar;
      pill.className = 'pill ' + el.dataset.cls;
      srcPill.textContent = el.dataset.src;
      const it = ITEMS[i];
      const dur = Math.max(0.1, it.duration_s);
      const lp = Math.max(0, Math.min(1, (t - it.start_s) / dur));
      const e = 1 - Math.pow(1 - Math.min(1, lp * 4.5), 3);
      el.style.opacity = e.toFixed(3);
      el.style.transform = `translateY(${{((1 - e) * 16).toFixed(1)}}px)`;
      // Pulse dot on UDP diagram (scene 5)
      const dot = el.querySelector('.pulse-dot');
      if (dot) dot.setAttribute('cx', (360 + lp * 680).toFixed(1));
      // Strikethrough on hook (scene 0)
      const st = el.querySelector('.strike');
      if (st) st.style.transform = `scaleX(${{Math.min(1, Math.max(0, (lp - 0.15) / 0.35)).toFixed(3)}})`;
      capTxt.textContent = chunkCaption(it.text, lp);
    }}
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

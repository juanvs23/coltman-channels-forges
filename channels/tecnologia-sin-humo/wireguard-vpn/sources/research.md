# Research — WireGuard (VPN propia) — Episodio #1 tecnologia-sin-humo

- Fecha de investigación: 2026-12-27
- `retrieved_at`: 2026-12-27 (todas las fuentes salvo nota explícita)
- Regla: sin cifras/URLs inventadas. Cada claim incluye locator (URL) y cita literal/soporte.
- Nota: este documento es base técnica verificada para guion; no es asesoría legal ni de seguridad.

## Formato del episodio (recordatorio)
Qué es → Cómo funciona y para qué sirve → Cuánto te cuesta implementarlo → Cómo puedes utilizarlo y cómo te afecta.

---

## Pilar 1 — QUÉ ES

### Claim 1.1 — Definición oficial
- **Claim:** WireGuard es un túnel VPN rápido, moderno y seguro, orientado a simplicidad y criptografía de estado del arte.
- **URL:** https://www.wireguard.com/
- **retrieved_at:** 2026-12-27
- **Cita literal (meta/portada):** `"WireGuard: fast, modern, secure VPN tunnel"` (title/meta description).
- **Cita literal (portada):** `"WireGuard® is an extremely simple yet fast and modern VPN that utilizes state-of-the-art cryptography."`

### Claim 1.2 — Inclusión en kernel Linux (versión exacta + fecha)
- **Claim:** WireGuard fue añadido en Linux 5.6, lanzado el 2020-03-29.
- **URL:** https://kernelnewbies.org/Linux_5.6
- **retrieved_at:** 2026-12-27
- **Cita literal:** `"Linux 5.6 has been released on Sun, 29 Mar 2020."`
- **Cita literal:** `"Summary: This release adds Wireguard..."` / sección `"1.1. WireGuard, a faster, simpler, secure VPN"`.

### Claim 1.3 — Tamaño de código (~4,000 líneas) según whitepaper
- **Claim:** La implementación de WireGuard en Linux se describe como menos de 4,000 líneas de código (excluyendo primitivas criptográficas).
- **URL:** https://www.wireguard.com/papers/wireguard.pdf (Jason A. Donenfeld, “WireGuard: Next Generation Kernel Network Tunnel”, NDSS 2017)
- **retrieved_at:** 2026-12-27
- **Cita literal (p.1, abstract):** `"Finally, WireGuard is simply implemented for Linux in less than 4,000 lines of code, making it easily audited and verified."`
- **Cita literal (p.19, §7):** `"implemented in less than 4,000 lines of code (excluding cryptographic primitives)."`

### Claim 1.4 — Licencia
- **Claim:** Los componentes kernel se publican bajo GPLv2; otros proyectos bajo MIT/BSD/Apache 2.0/GPL según contexto.
- **URL:** https://www.wireguard.com/
- **retrieved_at:** 2026-12-27
- **Cita literal:** `"The kernel components are released under the GPLv2, as is the Linux kernel itself. Other projects are licensed under MIT, BSD, Apache 2.0, or GPL, depending on context."`

### Claim 1.5 — Qué NO es (VPN != anonimato mágico)
- **Claim:** WireGuard es un túnel VPN seguro (capa de red) para conectar redes/hosts; no es por sí mismo un servicio de anonimato ni “magia” anti-rastreo. La privacidad/anonymity depende del despliegue, salida a Internet, logs, DNS, fingerprinting/cookies, etc. (límite operativo a declarar en guion).
- **URL soporte (definición de túnel):** https://www.wireguard.com/ / https://www.wireguard.com/papers/wireguard.pdf
- **retrieved_at:** 2026-12-27
- **Cita literal (paper, p.2):** `"WireGuard is a secure network tunnel, operating at layer 3..."` / `"wireguard interface for Linux, which aims to replace both IPsec for most use cases, as well as popular user space and/or TLS-based solutions like OpenVPN..."`
- **Nota de guion (no inventar):** afirmar explícitamente “VPN ≠ anonimato mágico”: una VPN propia cambia quién ve tu IP/tráfico en la red local/ISP camino al servidor, pero no elimina cookies, fingerprinting del navegador, cuentas logueadas o rastreo por aplicaciones.

---

## Pilar 2 — CÓMO FUNCIONA

### Claim 2.1 — Primitivas criptográficas exactas
- **Claim:** WireGuard usa Noise_IK, Curve25519, ChaCha20-Poly1305 (AEAD RFC7539), BLAKE2s, SipHash24, HKDF (RFC5869).
- **URL:** https://www.wireguard.com/protocol/
- **retrieved_at:** 2026-12-27
- **Citas literales:** 
  - `"ChaCha20 for symmetric encryption, authenticated with Poly1305, using RFC7539's AEAD construction"`
  - `"Curve25519 for ECDH"`
  - `"BLAKE2s for hashing and keyed hashing, described in RFC7693"`
  - `"SipHash24 for hashtable keys"`
  - `"HKDF for key derivation, as described in RFC5869"`
  - `"WireGuard uses the Noise_IK handshake from Noise..."` (Handshake)
  - `"CONSTRUCTION: the UTF-8 value Noise_IKpsk2_25519_ChaChaPoly_BLAKE2s, 37 bytes"`

### Claim 2.2 — UDP, stateless y silencioso por defecto
- **Claim:** WireGuard usa UDP; el handshake es simple y basado en tiempo; por defecto intenta ser silencioso cuando no se usa.
- **URL:** https://www.wireguard.com/protocol/ ; https://www.wireguard.com/quickstart/
- **retrieved_at:** 2026-12-27
- **Citas literales:**
  - Protocol: `"All packets are sent over UDP."`
  - Protocol: `"Any secure protocol requires some state to be kept, so there is an initial very simple handshake..."` / `"This handshake occurs every few minutes..."` / `"It is done based on time, and not based on the contents of prior packets, because it is designed to deal gracefully with packet loss."`
  - Quickstart: `"By default, WireGuard tries to be as silent as possible when not being used; it is not a chatty protocol..."`

### Claim 2.3 — Cryptokey routing
- **Claim:** WireGuard asocia claves públicas con IPs permitidas (tabla de “cryptokey routing”).
- **URL:** https://www.wireguard.com/ ; https://www.wireguard.com/papers/wireguard.pdf
- **retrieved_at:** 2026-12-27
- **Cita literal (portada):** `"A VPN connection is made simply by exchanging very simple public keys..."` / `"This is what we call a Cryptokey Routing Table : the simple association of public keys and allowed IPs."`
- **Cita literal (paper p.3):** `"WireGuard associates tunnel IP addresses with public keys and remote endpoints."`

### Claim 2.4 — Comparativa técnica verificada vs OpenVPN / IPsec (whitepaper)
- **Claim:** El paper posiciona WireGuard como reemplazo de IPsec en la mayoría de casos y de soluciones tipo OpenVPN, con menos complejidad/código.
- **URL:** https://www.wireguard.com/papers/wireguard.pdf
- **retrieved_at:** 2026-12-27
- **Citas literales:**
  - p.1: `"interface for Linux, which aims to replace both IPsec for most use cases, as well as popular user space and/or TLS-based solutions like OpenVPN, while being more secure, more performant, and easier to use."`
  - p.1: `"in less than 4,000 lines of code, making it easily audited and verified."`
  - p.2: `"In Linux, the standard solution for encrypted tunnels is IPsec..."` / `"WireGuard does away with these layering separations..."` / `"much less prone to catastrophic failure and misconfiguration than IPsec."`
  - p.2: `"On the other end of the spectrum is OpenVPN..."` / `"OpenVPN is also enormously complex, supporting the entire plethora of TLS functionality..."`

---

## Pilar 3 — CUÁNTO CUESTA IMPLEMENTARLO

> Nota: precios cambian; se citan como verificados en `retrieved_at`. Mostrar en video como “verificado en fecha X”.

### Claim 3.1 — VPS económico (ejemplos reales)
- **Hetzner Cloud (ejemplo):**
  - **URL:** https://www.hetzner.com/cloud
  - **retrieved_at:** 2026-12-27
  - **Cita literal visible en página:** `"€ 5.49 per month, excl. VAT"` / `"€ 5.99 per month, excl. VAT"` (planes shared mostrados en página; impuestos/variantes según plan/región).
  - **Uso en guion:** “desde ~5,5 € / mes (excl. IVA, según plan)” con locator y fecha.
- **DigitalOcean Droplets (ejemplo):**
  - **URL:** https://www.digitalocean.com/pricing/droplets
  - **retrieved_at:** 2026-12-27
  - **Cita literal visible en página (tabla Basic):** `$4.00`/mo (512 MiB, 1 vCPU), `$6.00`/mo (1 GiB), `$12.00`/mo (2 GiB) (ejemplos visibles en pricing page).
  - **Uso en guion:** “desde $4–6/mes en VPS básico” con locator y fecha.

### Claim 3.2 — VPN comercial típica (ejemplo real)
- **Mullvad VPN (ejemplo de precio transparente):**
  - **URL:** https://mullvad.net/en/pricing
  - **retrieved_at:** 2026-12-27
  - **Cita literal:** `"one flat monthly rate..."` / `"1 month €5 per month"` / `"€5 is equivalent to $5.35..."` / `"No €1/month rate..."`.
  - **Uso en guion:** VPN comercial ~€5/mes (ej. Mullvad) — pagas servicio/operación/salida multi-país; no es lo mismo que autohospedar.

### Claim 3.3 — Casa/Raspberry Pi (coste único)
- **Claim:** Autohospedar en casa puede evitar cuota mensual de VPN/VPS, pero implica coste hardware único (ej. Raspberry Pi/mini PC), electricidad, y mantenimiento; precio varía por modelo/proveedor.
- **URL soporte (WireGuard corre en Linux/embebidos):** https://www.wireguard.com/install/ ; https://www.wireguard.com/
- **retrieved_at:** 2026-12-27
- **Cita literal (install):** presencia de paquetes/herramientas Linux y clientes multiplataforma (`Windows`, `macOS`, `Android`, `iOS`, Linux distros).
- **Nota:** no fijar precio de Raspberry Pi sin fuente de tienda verificada en el momento de producción.

### Claim 3.4 — Límites reales (a declarar)
- **CGNAT / IP dinámica / detrás de NAT:** puede requerir keepalive, puerto abierto, o un VPS con IP pública.
  - **URL:** https://www.wireguard.com/quickstart/
  - **retrieved_at:** 2026-12-27
  - **Cita literal:** `"When this option is enabled, a keepalive packet is sent..."` / `"PersistentKeepalive ="` / `"Because NAT and stateful firewalls keep track of \"connections\"..."` 
- **No evita fingerprinting/cookies/rastreo de apps:** límite de modelo (ver Pilar 1.5).
- **Configuración manual vs wg-easy:** wg-quick/wg es manual por defecto; wg-easy es capa de UI (tercero) — si se menciona, verificar repo/versión en producción.
  - **URL:** https://www.wireguard.com/quickstart/ ; https://man7.org/linux/man-pages/man8/wg-quick.8.html
  - **Cita literal (wg-quick man):** `"This is an extremely simple script for easily bringing up a WireGuard interface..."` / `"a set of configuration values..."`

---

## Pilar 4 — CÓMO USARLO Y CÓMO TE AFECTA

### Claim 4.1 — Flujo mínimo real (claves + wg-quick)
- **Claim:** flujo base: generar clave privada, derivar pública, configurar interfaz/peer, levantar con wg-quick.
- **URL:** https://www.wireguard.com/quickstart/ ; https://man7.org/linux/man-pages/man8/wg-quick.8.html
- **retrieved_at:** 2026-12-27
- **Citas literales (quickstart):** `"$ wg genkey | tee privatekey | wg pubkey > publickey"`; `"ip link add dev wg0 type wireguard"`; `"wg setconf wg0 myconfig.conf"` / `"wg set wg0 listen-port 51820 ... peer ... allowed-ips ... endpoint ..."`; `"Much of the routine bring-up and tear-down dance... can be automated by the included wg-quick(8) tool"`.
- **Cita literal (man):** `"wg-quick - set up a WireGuard interface simply"`.

### Claim 4.2 — Casos reales
- **Wi-Fi público:** túnel cifra tráfico entre dispositivo y endpoint WireGuard (útil en red no confiable). Soporte: definición de “secure network tunnel” (Pilar 1.1/2.4).
- **Acceso remoto a red de casa/oficina:** uso de AllowedIPs/peer para enrutar subredes. Soporte: cryptokey routing (Pilar 2.3) y quickstart.
- **Teletrabajo:** acceso a recursos internos sin exponer servicios directamente; requiere administración de claves/endpoints.
- **URL:** https://www.wireguard.com/quickstart/ ; https://www.wireguard.com/papers/wireguard.pdf
- **retrieved_at:** 2026-12-27

### Claim 4.3 — Cómo te afecta (honesto)
- **Positivo:** simplicidad/configuración pequeña, rendimiento, control propio (self-host), menos superficie que stacks complejos (claim del paper).
- **Coste/realidad:** hay que mantener servidor/claves/actualizaciones; no resuelve phishing, malware, rastreo web, ni anonimato.
- **Riesgo de marketing:** “VPN” comercial se vende como anonimato total; WireGuard es protocolo/túnel, no promesa mágica.

---

## Tabla de locators (resumen)

| # | Fuente | URL | retrieved_at | Uso |
|---:|---|---|---:|---|
| S1 | WireGuard home | https://www.wireguard.com/ | 2026-12-27 | definición, licencia, cryptokey routing |
| S2 | WireGuard Protocol & Cryptography | https://www.wireguard.com/protocol/ | 2026-12-27 | primitivas, Noise, UDP, handshake, timers |
| S3 | WireGuard Quick Start | https://www.wireguard.com/quickstart/ | 2026-12-27 | comandos, wg-quick, keepalive/NAT |
| S4 | WireGuard Installation | https://www.wireguard.com/install/ | 2026-12-27 | plataformas |
| S5 | Whitepaper NDSS 2017 (PDF) | https://www.wireguard.com/papers/wireguard.pdf | 2026-12-27 | 4,000 LOC, comparativa IPsec/OpenVPN, tunnel L3 |
| S6 | KernelNewbies Linux 5.6 | https://kernelnewbies.org/Linux_5.6 | 2026-12-27 | fecha release 2020-03-29 + WireGuard incluido |
| S7 | wg-quick(8) man page | https://man7.org/linux/man-pages/man8/wg-quick.8.html | 2026-12-27 | descripción wg-quick |
| S8 | Hetzner Cloud | https://www.hetzner.com/cloud | 2026-12-27 | precio VPS ejemplo (€5.49/€5.99 mes, excl. VAT) |
| S9 | DigitalOcean Droplets Pricing | https://www.digitalocean.com/pricing/droplets | 2026-12-27 | precio VPS ejemplo ($4/$6/$12 mes) |
| S10 | Mullvad Pricing | https://mullvad.net/en/pricing | 2026-12-27 | VPN comercial ejemplo (€5/mes) |

## Gaps / verificación pendiente antes de producir

- Fijar **versión nombrada** exacta de WireGuard/wg-tools al momento de grabar (snapshot cambiante).
- Confirmar precios VPS en la página de pricing específica del plan elegido (Hetzner/DigitalOcean) y capturar screenshot/fecha.
- Si se menciona Raspberry Pi: capturar precio real de proveedor en fecha de producción.
- Si se menciona wg-easy: verificar repo/version/licencia en producción.
- No afirmar “anónimo” ni “invisible”.

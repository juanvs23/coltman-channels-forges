# Siguientes episodios — opciones con demanda real (2026-12-27)

Fuente: `creator-research.search_youtube_videos` (YouTube Data API, order=viewCount). Snapshot: 2026-12-27. Cifras/URLs tomadas del resultado de búsqueda; no inventadas.

---

## 1) tecnologia-sin-humo — Episodio #2 (formato 4 pilares, distinto a WireGuard)

Candidatos evaluados (3): **Tailscale**, **Ollama/IA local**, **SQLite**. (Nginx/Caddy se descartó por menor encaje “sin humo/coste personal” y señal ES más difusa).

| Opción | Qué es (ángulo) | Evidencia demanda (views / fecha / URL) | Competencia/hueco ES | Encaje 4 pilares (coste/impacto) | Recomendación |
|---|---|---|---|---|---|
| **A. Tailscale (VPN de malla sobre WireGuard, zero-config)** | “VPN fácil” sin abrir puertos: identidad/dispositivo, acceso a tu red desde fuera. | Domótica Fácil “Tengo la mejor VPN 0€ en casa…” **387,366** (2024-06-01, 18 min) https://www.youtube.com/watch?v=OUrD3yBIQLw; Redes Plus “Cómo instalar y usar la VPN de Tailscale…” **102,701** (2024-07-31, 12 min) https://www.youtube.com/watch?v=U5rhdQ8uWRE; Nate Gentile “Desmontando mitos de las VPN - Así funciona TailScale por dentro” **86,117** (2024-05-22, 23 min) https://www.youtube.com/watch?v=3z2iNte6gpE. EN: “Tailscale VPN - WireGuard was never so easy!” **250,708** (2021-06-22) https://www.youtube.com/watch?v=Kzyolu9yn0E; “How to Use Tailscale…” **243,357** (2025-02-04) https://www.youtube.com/watch?v=tW50igaFZTQ. | Media-baja en ES profundo; existe interés pero falta comparativa sin humo: qué delegas al control plane, límites plan gratis, self-host (Headscale), cuándo NO usarlo. | **Muy alto.** Coste: plan personal gratis / pago por equipo; self-host Headscale. Impacto: acceso remoto seguro sin abrir puertos, CGNAT resuelto. Diferencia clara vs WireGuard (ep.1). | **#1 recomendado para Ep.2** (continuidad natural tras WireGuard, mismo problema con trade-off distinto). |
| **B. Ollama (IA local, modelos en tu máquina)** | Correr LLMs localmente: privacidad, coste hardware, límites reales. | NetworkChuck “host ALL your AI locally” **2,806,803** (2024-05-03, 24 min, EN) https://www.youtube.com/watch?v=Wjrdr0NU4Sk; Pelado Nerd “Domina la IA Local: Ollama, LM Studio, VS Code…” **526,157** (2026-05-14, 72 min, ES) https://www.youtube.com/watch?v=LQqv4M_NtNc; “Unlimited Claude Code For Free…” **1,652,548** (2026-10-18, EN) https://www.youtube.com/watch?v=K8lVHiFnN2A; “Claude Code + Ollama = Free Unlimited Coding AI” **476,514** (2026-02-16) https://www.youtube.com/watch?v=N7CQdYaeUEE. | Alta y ruidosa (hype “gratis/ilimitado”). Hueco sin humo: RAM/VRAM real, tokens/s, electricidad, modelos que sí caben, cuándo conviene cloud. | Alto, pero requiere anclar en costes reales para no ser otro video hype. | #2 (buena demanda; riesgo ruido). |
| **C. SQLite (base de datos en un archivo)** | Base de datos embebida/sin servidor: qué resuelve y qué no. | SQL general domina: MoureDev “Curso de SQL…” **2,406,124** (2023-04-01) https://www.youtube.com/watch?v=DFg1V-rO6Pg; HolaMundo “Aprende SQL ahora!” **2,261,266** (2022-04-29) https://www.youtube.com/watch?v=uUdKAYl-F7g; Dalto “Curso COMPLETO de SQL…” **2,257,294** (2024-01-12) https://www.youtube.com/watch?v=OuJerKzV5T0. (Señal SQL enorme; SQLite específico ES con menos top hits directos). | Hueco real: “cuándo SQLite basta” vs Postgres/MySQL, coste operativo cero, límites concurrencia. Pero demanda “SQLite” puro ES menos visible que “SQL”. | Alto (coste casi cero; impacto enorme). Necesita empaquetado de título/gancho. | #3 (sólido evergreen, menor tracción inmediata que A/B). |

**Ganador sugerido Ep.2:** **Tailscale** (continuidad con WireGuard, demanda ES probada, hueco “sin humo” claro: control plane, privacidad, Headscale, CGNAT, coste real).

---

## 2) el-umbral — Episodio #1 (antología 3 categorías)

Formato: antología 3 categorías (1 mito popular NO griego + 1 sci-fi “qué pasaría si” + 1 terror/suspense). Abajo 1 opción concreta por categoría con evidencia.

### Categoría A — Mito popular NO griego (opción recomendada: **El Silbón**, llanos Venezuela/Colombia)

| Opción | Evidencia demanda (views / fecha / URL) | Ángulo “el-umbral” (sin humo) | Nota |
|---|---|---|---|
| **El Silbón (recomendada)** | Draw My Life “EL SILBÓN” **31,576,919** (2018-09-12, 4 min) https://www.youtube.com/watch?v=yG_ndlVeE8A; Top 5 Leyendas (incluye Silbón) **20,776,654** (2018-10-17) https://www.youtube.com/watch?v=EfkA-DjlzTg. | Leyenda llanera (Venezuela/Colombia): origen narrativo, variantes, función social (castigo/advertencia), qué es folclore vs “caso real”; atmósfera sonora (silbido). | Muy reconocible en LATAM, NO griego, menos saturado en longform dramatizado riguroso que La Llorona. |
| La Llorona (alternativa) | “CUENTA LA LEYENDA - La Llorona” **81,824,982** (2017-10-28) https://www.youtube.com/watch?v=o8ss4am5T3k; “Mitos y Leyendas… La Llorona” **23,084,861** (2017-08-01) https://www.youtube.com/watch?v=kDEF8iNdjEE. | Origen colonial/prehispánico disputado; enorme demanda pero muy saturada y contaminada por pop (Coco/Disney). | Usar solo si se encuentra ángulo documental fuerte. |
| El Chupacabras (alternativa) | “La ATERRADORA HISTORIA REAL de EL CHUPACABRA…” **12,754,114** (2025-08-21, short) https://www.youtube.com/watch?v=eR-sj0yiOK0. | Pánico de los 90, explicación zoológica/mediática; buen ángulo “mito moderno”. | Demanda alta en short; longform ES menos dominante en top. |

### Categoría B — SCI-FI “qué pasaría si” (opción recomendada: **¿Qué pasaría si la Tierra dejara de girar?**)

| Opción | Evidencia demanda (views / fecha / URL) | Ángulo “el-umbral” (sin humo) | Nota |
|---|---|---|---|
| **Si la Tierra dejara de girar (recomendada)** | “What If Earth Stopped Spinning 😱” **89,247,288** (2025-07-29, short) https://www.youtube.com/watch?v=kCgN9x11UGA; “What If The Earth Stopped Rotating? 🤔” **46,457,153** (2025-07-03) https://www.youtube.com/watch?v=hbQDFxiuFtU; “What If The Earth Stopped Spinning?” (Vsauce) **21,535,038** (2014-06-16, 10 min) https://www.youtube.com/watch?v=K0-GxoJ_Pcg; ES “¿Qué pasaría si la Tierra deja de girar?” **7,251,254** (2025-07-17) https://www.youtube.com/watch?v=u0BTysL6V0Y; “¿Qué pasaría si la Tierra dejara de girar por CINCO segundos?” **3,658,908** (2021-12-21) https://www.youtube.com/watch?v=veRS5xO1Bv4. | Física real: inercia, vientos, océanos, día/noche, núcleo/magnetismo; separar fantasía de consecuencias físicas. | Demanda masiva; el hueco ES es longform riguroso dramatizado (no solo short). |

### Categoría C — TERROR/SUSPENSE (opción recomendada: **“La niñera y el hombre arriba” / intruso en casa, leyenda urbana + caso-tipo documentable**)

| Opción | Evidencia demanda (views / fecha / URL) | Ángulo “el-umbral” (sin humo) | Nota |
|---|---|---|---|
| **Intruso en casa / “el hombre arriba” (recomendada)** | “LA NIÑERA LEYENDA URBANA | Draw My Life Miércoles de Terror” **14,863,164** (2018-11-21, 4 min) https://www.youtube.com/watch?v=9sZk-wD0FCY; “The Wild Project #300 - Historias de Terror Reales…” **4,336,111** (2024-10-29, 219 min) https://www.youtube.com/watch?v=pOOFGDT4kUY; “Mi familia vivió una ATERRADORA experiencia nocturna…” **5,291,640** (2021-02-16) https://www.youtube.com/watch?v=0q9LXLGUxao. | Suspense psicológico realista (amenaza humana, no paranormal obligado): separar leyenda urbana de casos reales verificables; tensión, no gore. | Debe producirse con verificación de casos/locators (sin inventar “basado en hechos” genérico). |

---

## Resumen de salida

- **Ep.2 tecnologia-sin-humo:** Tailscale (#1), Ollama (#2), SQLite (#3).
- **Ep.1 el-umbral (3 categorías):** El Silbón (mito no griego) + “Si la Tierra dejara de girar” (sci-fi qué pasaría si) + “Intruso en casa / el hombre arriba” (terror/suspense realista). 
- Siguiente paso obligatorio antes de guion: `researcher` -> `verifier` (AGENTS.md §9) con locators primarios por claim.

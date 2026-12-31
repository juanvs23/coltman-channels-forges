/* Dato vs Dato — Procedural SVG diagram kits (deterministic from progress 0..1).
 * Pure DOM/SVG helpers; zero external deps, zero timers, HyperFrames hf-seek safe.
 */

const SVG_NS = "http://www.w3.org/2000/svg";
const C = {
  dato: "#03F7FD",
  mito: "#FD8B03",
  ok: "#18A87A",
  nuance: "#F5A623",
  ink: "#F2F6F7",
  soft: "#9BB0B7",
  grid: "#2A2F36",
  wall: "#3A424D",
  bg: "#15171A",
};

function el(tag, attrs = {}, text = null) {
  const n = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
  if (text !== null) n.textContent = text;
  return n;
}

export function drawTimeline(svg, events, progress = 1) {
  const W = 820, H = 190, x0 = 70, x1 = 750, y = 92;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.innerHTML = "";
  const len = x1 - x0;
  svg.append(el("line", { x1: x0, y1: y, x2: x1, y2: y, stroke: C.grid, "stroke-width": 4, "stroke-linecap": "round" }));
  svg.append(el("line", { x1: x0, y1: y, x2: x0 + len * Math.max(0, Math.min(1, progress)), y2: y, stroke: C.dato, "stroke-width": 4, "stroke-linecap": "round" }));

  events.forEach((ev, i) => {
    const frac = events.length === 1 ? 0.5 : i / (events.length - 1);
    const x = x0 + len * frac;
    const on = progress >= frac - 0.02;
    const col = ev.tone === "mito" ? C.mito : ev.tone === "ok" ? C.ok : C.dato;
    svg.append(el("circle", { cx: x, cy: y, r: on ? 10 : 7, fill: on ? col : C.bg, stroke: on ? col : C.grid, "stroke-width": 3 }));
    const lblTop = el("text", { x, y: y - 26, fill: on ? col : C.soft, "font-family": "IBM Plex Mono, monospace", "font-size": 19, "font-weight": 700, "text-anchor": "middle" }, ev.year);
    const lblBot = el("text", { x, y: y + 36, fill: on ? C.ink : C.soft, "font-family": "Inter, sans-serif", "font-size": 19, "text-anchor": "middle" }, ev.label);
    svg.append(lblTop, lblBot);
  });
}

export function drawSeismicWaves(svg, progress = 0.72) {
  const W = 820, H = 250, x0 = 56, x1 = 764;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.innerHTML = "";
  const p = Math.max(0.05, Math.min(1, progress));
  const span = x1 - x0;

  // Baseline grid
  [70, 166].forEach((yy) => svg.append(el("line", { x1: x0, y1: yy, x2: x1, y2: yy, stroke: C.grid, "stroke-width": 2, "stroke-dasharray": "6 6" })));

  // P-wave (5-8 km/s, faster compression trace, cyan)
  const pLen = span * p;
  let dP = `M ${x0} 70`;
  for (let dx = 0; dx <= pLen; dx += 4) {
    const env = Math.sin((dx / Math.max(1, pLen)) * Math.PI);
    const y = 70 + Math.sin(dx * 0.14) * 14 * env;
    dP += ` L ${x0 + dx} ${y.toFixed(1)}`;
  }
  svg.append(el("path", { d: dP, fill: "none", stroke: C.dato, "stroke-width": 3.5, "stroke-linecap": "round" }));
  svg.append(el("circle", { cx: x0 + pLen, cy: 70, r: 7, fill: C.dato }));
  svg.append(el("text", { x: x0, y: 34, fill: C.dato, "font-family": "IBM Plex Mono, monospace", "font-size": 19, "font-weight": 700 }, "ONDA P · 5–8 km/s (aviso temprano)"));

  // S-wave (3-5 km/s, slower larger lateral trace, orange)
  const sLen = span * p * 0.6;
  let dS = `M ${x0} 166`;
  for (let dx = 0; dx <= sLen; dx += 4) {
    const env = Math.sin((dx / Math.max(1, sLen)) * Math.PI);
    const y = 166 + Math.sin(dx * 0.085) * 28 * env;
    dS += ` L ${x0 + dx} ${y.toFixed(1)}`;
  }
  svg.append(el("path", { d: dS, fill: "none", stroke: C.mito, "stroke-width": 4.2, "stroke-linecap": "round" }));
  svg.append(el("circle", { cx: x0 + sLen, cy: 166, r: 8, fill: C.mito }));
  svg.append(el("text", { x: x0, y: 120, fill: C.mito, "font-family": "IBM Plex Mono, monospace", "font-size": 19, "font-weight": 700 }, "ONDA S · 3–5 km/s (sacudida lateral)"));

  // Warning window bracket between S front and P front
  if (pLen - sLen > 24) {
    const yB = 216;
    svg.append(el("rect", { x: x0 + sLen, y: yB - 12, width: pLen - sLen, height: 10, rx: 5, fill: C.ok }));
    svg.append(el("text", { x: (x0 + sLen + x0 + pLen) / 2, y: yB + 22, fill: C.ok, "font-family": "IBM Plex Mono, monospace", "font-size": 19, "font-weight": 700, "text-anchor": "middle" }, "VENTANA DE ALERTA"));
  }
}

export function drawComparisonBars(svg, items, progress = 1) {
  const W = 820, rowH = 56, padT = 20, labelX = 20, barX = 355, maxW = 365;
  const H = padT + items.length * rowH + 14;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.innerHTML = "";
  const p = Math.max(0, Math.min(1, progress));

  items.forEach((it, i) => {
    const y = padT + i * rowH;
    const col = it.tone === "mito" ? C.mito : it.tone === "nuance" ? C.nuance : C.dato;
    svg.append(el("text", { x: labelX, y: y + 25, fill: C.ink, "font-family": "Inter, sans-serif", "font-size": 19 }, it.label));
    svg.append(el("rect", { x: barX, y: y + 7, width: maxW, height: 24, rx: 5, fill: "#23272D" }));
    svg.append(el("rect", { x: barX, y: y + 7, width: Math.max(2, (it.pct / 100) * maxW * p), height: 24, rx: 5, fill: col }));
    svg.append(el("text", { x: barX + maxW + 14, y: y + 26, fill: col, "font-family": "IBM Plex Mono, monospace", "font-size": 20, "font-weight": 700 }, it.display));
  });
}

export function drawDoorwaySection(svg, progress = 0.65) {
  const W = 820, H = 260;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.innerHTML = "";
  const swing = Math.sin(progress * Math.PI * 2) * 18;

  // Left: modern doorway frame (same thickness as wall, swinging door)
  svg.append(el("text", { x: 210, y: 30, fill: C.mito, "font-family": "IBM Plex Mono, monospace", "font-size": 19, "font-weight": 700, "text-anchor": "middle" }, "MARCO MODERNO (NO ES MÁS FUERTE)"));
  svg.append(el("rect", { x: 80, y: 60, width: 260, height: 14, fill: C.wall }));
  svg.append(el("rect", { x: 80, y: 74, width: 18, height: 148, fill: C.wall }));
  svg.append(el("rect", { x: 322, y: 74, width: 18, height: 148, fill: C.wall }));
  svg.append(el("rect", { x: 158, y: 74, width: 104, height: 148, fill: "none", stroke: C.mito, "stroke-width": 4, "stroke-dasharray": "8 6" }));
  svg.append(el("line", { x1: 158, y1: 148, x2: 245, y2: 148 + swing, stroke: C.mito, "stroke-width": 6, "stroke-linecap": "round" }));
  svg.append(el("text", { x: 210, y: 246, fill: C.soft, "font-family": "Inter, sans-serif", "font-size": 19, "text-anchor": "middle" }, "Puerta batiente + caída lateral"));

  // Right: solid desk cover (Agacharse, cubrirse y sujetarse)
  svg.append(el("text", { x: 610, y: 30, fill: C.ok, "font-family": "IBM Plex Mono, monospace", "font-size": 19, "font-weight": 700, "text-anchor": "middle" }, "MESA FIRME (PROTECCIÓN DIRECTA)"));
  svg.append(el("line", { x1: 470, y1: 222, x2: 750, y2: 222, stroke: C.grid, "stroke-width": 4 }));
  svg.append(el("rect", { x: 525, y: 128, width: 170, height: 14, rx: 3, fill: "#56606E" }));
  svg.append(el("rect", { x: 536, y: 142, width: 12, height: 80, fill: "#444C57" }));
  svg.append(el("rect", { x: 672, y: 142, width: 12, height: 80, fill: "#444C57" }));
  svg.append(el("circle", { cx: 610, cy: 172, r: 16, fill: "#E2EAEE" }));
  svg.append(el("rect", { x: 590, y: 188, width: 40, height: 28, rx: 8, fill: "#E2EAEE" }));
  svg.append(el("ellipse", { cx: 610, cy: 218, rx: 68, ry: 8, fill: "none", stroke: C.ok, "stroke-width": 3 }));
  svg.append(el("text", { x: 610, y: 246, fill: C.soft, "font-family": "Inter, sans-serif", "font-size": 19, "text-anchor": "middle" }, "Bloquea objetos que caen arriba"));
}

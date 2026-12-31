/* ============================================================================
 * en-contexto / svg-kits.js — Deterministic SVG Modules (progress 0..1)
 * Universal news-explainer kit: works for economy, tech/AI, policy, society,
 * science, and geography (route maps are ONLY one optional module).
 * All corners rounded to mirror approved Model C logo.
 * ============================================================================ */

(function (global) {
  "use strict";

  const clamp01 = (v) => Math.max(0, Math.min(1, Number(v) || 0));
  const easeOut = (t) => 1 - Math.pow(1 - clamp01(t), 3);

  const isCrisis = () =>
    typeof document !== "undefined" &&
    document.documentElement.getAttribute("data-mood") === "crisis";

  function pal() {
    if (isCrisis()) {
      return {
        ink: "#ECEEF0",
        soft: "#98A3AE",
        surface: "#1E252D",
        blue: "#5A88A8",
        blueSoft: "#1B2A36",
        red: "#C7493E",
        green: "#3C8E75",
        yellow: "#6E7B8A",
        track: "rgba(255,255,255,0.14)",
        landA: "#2A323C",
        landB: "#252C35",
        border: "#3A4451",
      };
    }
    return {
      ink: "#14191F",
      soft: "#4A5563",
      surface: "#FFFFFF",
      blue: "#1E5B84",
      blueSoft: "#D6E7F2",
      red: "#D63B2F",
      green: "#167A5B",
      yellow: "#F2C94C",
      track: "rgba(20,25,31,0.16)",
      landA: "#EAE6DC",
      landB: "#F6DCC4",
      border: "#14191F",
    };
  }

  /** Compact inline Model C logo mark (rounded dark square + lens + REC dot) */
  function brandMarkSvg(size = 22) {
    return `<svg class="ec-brand-mark" width="${size}" height="${size}" viewBox="0 0 460 460" xmlns="http://www.w3.org/2000/svg">
      <rect x="26" y="26" width="408" height="408" rx="64" fill="#14191F"/>
      <rect x="78" y="274" width="268" height="58" rx="14" fill="#F2C94C"/>
      <circle cx="204" cy="212" r="96" fill="#14191F" stroke="#FFFFFF" stroke-width="30"/>
      <circle cx="204" cy="212" r="32" fill="#F2C94C"/>
      <line x1="274" y1="282" x2="342" y2="350" stroke="#FFFFFF" stroke-width="34" stroke-linecap="round"/>
      <circle cx="386" cy="74" r="44" fill="#D63B2F" stroke="#F4F5F2" stroke-width="14"/>
    </svg>`;
  }

  /**
   * 1. Universal Cause -> Mechanism -> Impact Flow Diagram (rounded nodes)
   * steps: [{ num, title, sub, tone: 'blue'|'yellow'|'red' }]
   */
  function drawFlowDiagram(el, steps, progress = 1) {
    const P = pal();
    const crisis = isCrisis();
    const p = clamp01(progress);
    const n = steps.length;
    const vw = 680, vh = 190;
    const padX = 16, gap = 36;
    const boxW = (vw - padX * 2 - gap * (n - 1)) / n;
    const boxH = 128, topY = 30;
    const tones = crisis
      ? {
          blue: { bg: P.surface, bar: P.blue, shadow: "none" },
          yellow: { bg: P.surface, bar: P.yellow, shadow: "none" },
          red: { bg: P.surface, bar: P.red, shadow: "none" },
        }
      : {
          blue: { bg: P.surface, bar: P.blue, shadow: P.blue },
          yellow: { bg: "#FFF6D6", bar: P.yellow, shadow: P.ink },
          red: { bg: "#FDEAE8", bar: P.red, shadow: P.ink },
        };

    let body = "";
    steps.forEach((s, i) => {
      const local = easeOut((p - i * 0.2) / 0.38);
      const dy = (1 - local) * 14;
      const x = padX + i * (boxW + gap);
      const t = tones[s.tone] || tones.blue;
      const shadowRect = crisis ? "" : `<rect x="6" y="6" width="${boxW}" height="${boxH}" rx="16" fill="${t.shadow}"/>`;
      body += `
        <g opacity="${local.toFixed(3)}" transform="translate(${x.toFixed(1)}, ${(topY + dy).toFixed(1)})">
          ${shadowRect}
          <rect x="0" y="0" width="${boxW}" height="${boxH}" rx="16" fill="${t.bg}" stroke="${P.border}" stroke-width="3"/>
          <rect x="16" y="16" width="${Math.max(46, boxW * 0.32)}" height="8" rx="4" fill="${t.bar}"/>
          <text x="16" y="48" fill="${P.soft}" font-family="JetBrains Mono, monospace" font-weight="800" font-size="13">${s.num}</text>
          <text x="16" y="76" fill="${P.ink}" font-family="Montserrat, sans-serif" font-weight="900" font-size="19">${s.title}</text>
          <text x="16" y="102" fill="${P.soft}" font-family="Inter, sans-serif" font-weight="600" font-size="13">${s.sub || ""}</text>
        </g>`;
      if (i < n - 1) {
        const ap = easeOut((p - i * 0.2 - 0.16) / 0.25);
        const ax1 = x + boxW + 6;
        const ax2 = ax1 + gap - 14;
        const ay = topY + boxH / 2;
        body += `
          <g opacity="${ap.toFixed(3)}">
            <line x1="${ax1}" y1="${ay}" x2="${ax2}" y2="${ay}" stroke="${P.red}" stroke-width="4" stroke-linecap="round"/>
            <polygon points="${ax2 + 6},${ay} ${ax2 - 4},${ay - 7} ${ax2 - 4},${ay + 7}" fill="${P.red}"/>
          </g>`;
      }
    });
    el.innerHTML = `<svg viewBox="0 0 ${vw} ${vh}" xmlns="http://www.w3.org/2000/svg">${body}</svg>`;
  }

  /**
   * 2. Universal Bar Chart (economy, AI benchmarks, prices, poll swings)
   * items: [{ label, value, display, highlight: 'blue'|'yellow'|'red'|'muted' }]
   */
  function drawBarChart(el, items, progress = 1) {
    const P = pal();
    const p = easeOut(progress);
    const vw = 520, vh = 250;
    const maxVal = Math.max(...items.map((d) => d.value), 1);
    const padL = 24, padR = 24, base = 200, maxH = 142;
    const gap = 22;
    const barW = (vw - padL - padR - gap * (items.length - 1)) / items.length;
    const colors = { blue: P.blue, yellow: P.yellow, red: P.red, muted: isCrisis() ? "#4A5563" : "#94A3B8" };

    let body = `<line x1="${padL - 6}" y1="${base}" x2="${vw - padR + 6}" y2="${base}" stroke="${P.border}" stroke-width="3" stroke-linecap="round"/>`;
    items.forEach((d, i) => {
      const local = easeOut((p - i * 0.1) / 0.65);
      const h = (d.value / maxVal) * maxH * local;
      const x = padL + i * (barW + gap);
      const y = base - h;
      const fill = colors[d.highlight] || P.blue;
      const stroke = d.highlight === "yellow" && !isCrisis() ? `stroke="${P.ink}" stroke-width="3"` : "";
      body += `
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${Math.max(4, h).toFixed(1)}" rx="10" fill="${fill}" ${stroke}/>
        <text x="${(x + barW / 2).toFixed(1)}" y="${(y - 10).toFixed(1)}" text-anchor="middle" opacity="${local.toFixed(2)}" fill="${P.ink}" font-family="Montserrat, sans-serif" font-weight="900" font-size="17">${d.display ?? d.value}</text>
        <text x="${(x + barW / 2).toFixed(1)}" y="${base + 24}" text-anchor="middle" fill="${P.soft}" font-family="JetBrains Mono, monospace" font-weight="700" font-size="13">${d.label}</text>`;
    });
    el.innerHTML = `<svg viewBox="0 0 ${vw} ${vh}" xmlns="http://www.w3.org/2000/svg">${body}</svg>`;
  }

  /**
   * 3. Universal Horizontal Timeline (how we got here)
   * events: [{ date, label, accent: boolean }]
   */
  function drawTimeline(el, events, progress = 1) {
    const P = pal();
    const p = clamp01(progress);
    const vw = 680, vh = 152;
    const x0 = 62, x1 = vw - 62, y = 76;
    const span = x1 - x0;
    const lineEnd = x0 + span * easeOut(p / 0.7);
    let body = `
      <line x1="${x0}" y1="${y}" x2="${x1}" y2="${y}" stroke="${P.track}" stroke-width="5" stroke-linecap="round"/>
      <line x1="${x0}" y1="${y}" x2="${lineEnd.toFixed(1)}" y2="${y}" stroke="${P.blue}" stroke-width="5" stroke-linecap="round"/>`;
    events.forEach((ev, i) => {
      const frac = events.length === 1 ? 0.5 : i / (events.length - 1);
      const local = easeOut((p - frac * 0.55) / 0.3);
      const cx = x0 + span * frac;
      const r = ev.accent ? 15 : 11;
      const fill = ev.accent ? P.red : P.yellow;
      body += `
        <g opacity="${local.toFixed(3)}">
          <circle cx="${cx.toFixed(1)}" cy="${y}" r="${r}" fill="${fill}" stroke="${P.border}" stroke-width="3"/>
          <text x="${cx.toFixed(1)}" y="${y - 26}" text-anchor="middle" fill="${ev.accent ? P.red : P.blue}" font-family="JetBrains Mono, monospace" font-weight="800" font-size="16">${ev.date}</text>
          <text x="${cx.toFixed(1)}" y="${y + 38}" text-anchor="middle" fill="${P.ink}" font-family="Inter, sans-serif" font-weight="800" font-size="18">${ev.label}</text>
        </g>`;
    });
    el.innerHTML = `<svg viewBox="0 0 ${vw} ${vh}" xmlns="http://www.w3.org/2000/svg">${body}</svg>`;
  }

  /**
   * 4. Universal Relationship / Actor Nodes (companies, regulators, voters, AI stack)
   */
  function drawNetworkNodes(el, nodes, edges, progress = 1) {
    const P = pal();
    const crisis = isCrisis();
    const p = clamp01(progress);
    const vw = 520, vh = 240;
    const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
    let body = "";
    edges.forEach((e, i) => {
      const a = byId[e.from], b = byId[e.to];
      if (!a || !b) return;
      const local = easeOut((p - i * 0.12) / 0.45);
      const x2 = a.x + (b.x - a.x) * local;
      const y2 = a.y + (b.y - a.y) * local;
      const col = e.tone === "red" ? P.red : P.blue;
      body += `<line x1="${a.x}" y1="${a.y}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${col}" stroke-width="4" stroke-dasharray="10 8" stroke-linecap="round"/>`;
    });
    nodes.forEach((n, i) => {
      const local = easeOut((p - i * 0.1) / 0.35);
      const colors = { blue: P.blue, yellow: P.yellow, red: P.red, ink: crisis ? "#2C3540" : P.ink };
      const fill = colors[n.tone] || P.blue;
      const txtCol = n.tone === "yellow" && !crisis ? P.ink : "#FFFFFF";
      body += `
        <g opacity="${local.toFixed(3)}">
          <rect x="${n.x - 58}" y="${n.y - 23}" width="116" height="46" rx="12" fill="${fill}" stroke="${P.border}" stroke-width="3"/>
          <text x="${n.x}" y="${n.y + 5}" text-anchor="middle" fill="${txtCol}" font-family="JetBrains Mono, monospace" font-weight="800" font-size="13">${n.label}</text>
        </g>`;
    });
    el.innerHTML = `<svg viewBox="0 0 ${vw} ${vh}" xmlns="http://www.w3.org/2000/svg">${body}</svg>`;
  }

  /**
   * 5. Optional Route Map (ONLY when the news item has a geographic angle)
   */
  function drawRouteMap(el, opts = {}, progress = 1) {
    const P = pal();
    const p = clamp01(progress);
    const dashOffset = (-(p * 88)).toFixed(1);
    const dotX = (90 + easeOut(p) * 330).toFixed(1);
    const dotY = (176 - Math.sin(clamp01(p) * Math.PI) * 28).toFixed(1);
    el.innerHTML = `
      <svg viewBox="0 0 520 260" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
        <rect width="520" height="260" fill="${P.blueSoft}"/>
        <path d="M0,0 L520,0 L520,104 C440,120 380,88 300,108 C230,126 165,92 85,108 L0,96 Z" fill="${P.landA}" stroke="${P.border}" stroke-width="3"/>
        <path d="M0,192 C90,174 175,204 260,180 C345,156 425,186 520,168 L520,260 L0,260 Z" fill="${P.landB}" stroke="${P.border}" stroke-width="3"/>
        <path d="M48,162 C160,148 310,136 472,146" fill="none" stroke="${P.blue}" stroke-width="5" stroke-dasharray="12 9" stroke-dashoffset="${dashOffset}" stroke-linecap="round"/>
        <circle cx="260" cy="144" r="24" fill="${P.red}" fill-opacity="0.18" stroke="${P.red}" stroke-width="2.5" stroke-dasharray="5 4"/>
        <circle cx="${dotX}" cy="${dotY}" r="9" fill="${P.yellow}" stroke="${P.border}" stroke-width="3"/>
        <rect x="288" y="106" width="128" height="28" rx="8" fill="${P.red}" stroke="${P.border}" stroke-width="2"/>
        <text x="352" y="124" text-anchor="middle" fill="#FFFFFF" font-family="JetBrains Mono, monospace" font-weight="800" font-size="11">${opts.label || "PUNTO CLAVE"}</text>
      </svg>`;
  }

  global.ECKit = {
    brandMarkSvg,
    drawFlowDiagram,
    drawBarChart,
    drawTimeline,
    drawNetworkNodes,
    drawRouteMap,
  };
})(window);

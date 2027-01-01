/**
 * channel-studio · tools/stage/registry.js
 * Closed-by-registry mother template catalog for ALL channels (canvas + scene overlays).
 * Extensible: new templates admitted from any repo must be deterministic render(t),
 * theme-driven (zero channel hardcodes), and pass readcheck.mjs on 16:9 and 9:16.
 */

import { clamp, spring, stagger, Easing, withAlpha } from "./motion.js";
import {
  drawTechGrid,
  drawRadialGlow,
  drawVignette,
  drawCard,
  drawBarChart,
  drawLineChart,
  drawDonutChart,
  drawWorldMap,
  drawRouteArc,
  drawMapPin,
  drawIsoPrism,
  drawFlowEdge,
  drawStamp,
  drawHighlighter,
  lonLatToXY,
} from "./primitives.js";
import { renderIntroBumper, renderOutroBumper } from "./bumpers.js";

function _pal(theme = {}) {
  const p = theme.palette || theme;
  return {
    bg: p.bg || "#0D1114",
    surface: p.surface || "#141A1F",
    surfaceAlt: p.surface_alt || p.surfaceAlt || "#1B2329",
    ink: p.ink || "#F2F5F3",
    soft: p.ink_soft || p.soft || "#9AA6A0",
    accent: p.accent || p.lime || p.atlas_blue || "#8BE02C",
    accent2: p.accent2 || p.amber || p.marker_yellow || "#F5B841",
    danger: p.danger || p.signal_red || p.red_hype || "#E85D4A",
    good: p.good || p.good_green || "#167A5B",
    isLight: Boolean(p.isLight),
  };
}

function _drawBackdrop(stage, localT, pal, theme = {}) {
  const { ctx, W, H, isPortrait } = stage;
  const preset = String(theme?.bumper_preset || "editorial").toLowerCase();
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, W, H);
  if (preset === "dossier") {
    // Vintage ruled notebook / expediente paper (ZERO tech grid)
    const grad = ctx.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, pal.bg);
    grad.addColorStop(1, pal.surface_alt || "#DED0B3");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);
    // Horizontal ruled ledger lines
    ctx.save();
    ctx.strokeStyle = withAlpha(pal.ink, 0.085);
    ctx.lineWidth = 1;
    const step = isPortrait ? 46 : 44;
    ctx.beginPath();
    for (let y = 78; y < H - 48; y += step) {
      ctx.moveTo(42, y);
      ctx.lineTo(W - 42, y);
    }
    ctx.stroke();
    // Vertical notebook margin line (ember_ink)
    ctx.strokeStyle = withAlpha(pal.accent2, 0.32);
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(isPortrait ? 86 : 124, 34);
    ctx.lineTo(isPortrait ? 86 : 124, H - 34);
    ctx.stroke();
    // Thin archival .po-frame border
    ctx.strokeStyle = withAlpha(pal.accent, 0.52);
    ctx.lineWidth = 1.5;
    ctx.strokeRect(34, 34, W - 68, H - 68);
    ctx.restore();
    drawVignette(ctx, W, H, 0.28, "#14110C");
    return;
  }
  if (preset === "atmospheric") {
    // Deep moody vignette — ZERO tech grid
    drawRadialGlow(ctx, W * 0.5, H * 0.45, Math.min(W, H) * 0.65, pal.accent, 0.18);
    drawVignette(ctx, W, H, 0.52, "#000000");
    return;
  }
  drawTechGrid(ctx, W, H, {
    spacing: isPortrait ? 56 : 64,
    minor: withAlpha(preset === "terminal" ? pal.accent : pal.ink, pal.isLight ? 0.045 : 0.045),
    major: withAlpha(preset === "terminal" ? pal.accent : pal.ink, pal.isLight ? 0.08 : 0.09),
    majorEvery: 4,
    offsetX: localT * 10,
    offsetY: localT * 5,
  });
  drawRadialGlow(ctx, W * 0.78, H * 0.24, Math.min(W, H) * 0.52, pal.accent, pal.isLight ? 0.06 : 0.14);
}

function _drawHeader(stage, beat, localT, pal) {
  const { safe, isPortrait } = stage;
  const enter = Easing.easeOutCubic(clamp(localT / 0.45));
  let y = safe.y + (isPortrait ? 30 : 28);
  if (beat.eyebrow) {
    stage.drawChip(String(beat.eyebrow).toUpperCase(), safe.x, y, {
      bg: pal.accent2,
      color: "#0B0F17",
      size: isPortrait ? 22 : 22,
      padX: 18,
      padY: 8,
      radius: 8,
      align: "left",
      alpha: enter,
    });
    y += isPortrait ? 58 : 54;
  }
  if (beat.title) {
    const titleSize = isPortrait ? 48 : 54;
    stage.drawText(String(beat.title), safe.x, y + 8, {
      size: titleSize,
      weight: 800,
      color: pal.ink,
      align: "left",
      baseline: "top",
      maxWidth: safe.w,
      alpha: enter,
      role: "headline",
    });
    y += titleSize * 1.45;
  }
  return y;
}

function _contentBox(stage, topY) {
  const { safe, isPortrait } = stage;
  const bottomLimit = safe.y + safe.h - (isPortrait ? 140 : 80);
  return {
    x: safe.x,
    y: topY + 18,
    w: safe.w,
    h: Math.max(260, bottomLimit - (topY + 18)),
  };
}

function _resolveColor(name, pal) {
  if (!name) return pal.accent;
  if (name.startsWith("#") || name.startsWith("rgb")) return name;
  return pal[name] || pal.accent;
}

export const TEMPLATE_REGISTRY = {
  intro_bumper: {
    required: ["brand"],
    description: "Post-prologue branded intro with fixed anchor + dynamic episode hook",
    render: renderIntroBumper,
  },
  outro_bumper: {
    required: ["brand"],
    description: "Branded outro with takeaway headline, next-video frame, and CTA pill",
    render: renderOutroBumper,
  },
  headline: {
    required: ["title"],
    description: "Animated editorial headline card with spring entry and accent highlight strip",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, { eyebrow: beat.eyebrow }, localT, pal);
      const box = _contentBox(stage, topY);
      const enter = spring(localT, { stiffness: 190, damping: 20, mass: 1 });
      const slideY = (1 - enter) * 42;
      drawCard(ctx, box.x, box.y + slideY, box.w, box.h, {
        fill: pal.surface,
        stroke: pal.ink,
        strokeWidth: 3,
        radius: 22,
        shadowColor: pal.isLight ? withAlpha(pal.ink, 0.92) : "rgba(0,0,0,0.45)",
      });
      const stripP = Easing.easeOutExpo(clamp((localT - 0.15) / 0.55));
      drawHighlighter(
        ctx,
        box.x + (isPortrait ? 44 : 72),
        box.y + slideY + box.h * 0.34,
        Math.min(box.w - 140, 620),
        isPortrait ? 20 : 24,
        stripP,
        pal.accent2,
        pal.isLight ? 0.85 : 0.72,
      );
      stage.drawText(String(beat.title), box.x + (isPortrait ? 44 : 72), box.y + slideY + box.h * 0.48, {
        size: isPortrait ? 58 : 74,
        weight: 800,
        color: pal.ink,
        align: "left",
        baseline: "middle",
        maxWidth: box.w - (isPortrait ? 88 : 144),
        alpha: clamp(enter),
        role: "headline",
      });
      if (beat.subtitle) {
        const sp = Easing.easeOutCubic(clamp((localT - 0.32) / 0.45));
        stage.drawText(String(beat.subtitle), box.x + (isPortrait ? 44 : 72), box.y + slideY + box.h * 0.73, {
          size: isPortrait ? 30 : 34,
          weight: 500,
          color: pal.soft,
          align: "left",
          baseline: "middle",
          maxWidth: box.w - (isPortrait ? 88 : 144),
          alpha: sp,
        });
      }
      if (!pal.isLight) drawVignette(ctx, stage.W, stage.H, 0.32);
    },
  },
  bar_chart: {
    required: ["title", "data"],
    description: "Animated spring bar chart driven by beat.data = [{label, value, color?}]",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const enter = spring(localT, { stiffness: 180, damping: 20, mass: 1 });
      drawCard(ctx, box.x, box.y + (1 - enter) * 28, box.w, box.h, {
        fill: pal.surface,
        stroke: withAlpha(pal.ink, pal.isLight ? 0.9 : 0.22),
        strokeWidth: pal.isLight ? 3 : 2,
        radius: 20,
      });
      const items = (beat.data || []).map((d) => ({
        label: String(d.label),
        value: Number(d.value),
        color: _resolveColor(d.color, pal),
      }));
      const inner = { x: box.x + 56, y: box.y + 44, w: box.w - 112, h: box.h - 92 };
      drawBarChart(ctx, stage, inner, items, Easing.easeOutCubic(clamp(localT / 1.15)), {
        labelColor: pal.ink,
        valueColor: pal.ink,
      });
    },
  },
  line_chart: {
    required: ["title", "values"],
    description: "Animated multi-point trend line chart",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      drawCard(ctx, box.x, box.y, box.w, box.h, {
        fill: pal.surface,
        stroke: withAlpha(pal.ink, pal.isLight ? 0.9 : 0.22),
        strokeWidth: pal.isLight ? 3 : 2,
        radius: 20,
      });
      drawLineChart(ctx, stage, { x: box.x + 56, y: box.y + 48, w: box.w - 112, h: box.h - 96 }, beat.values || [], Easing.easeOutCubic(clamp(localT / 1.2)), {
        lineColor: pal.accent,
        fillColor: withAlpha(pal.accent, 0.18),
        textColor: pal.ink,
        gridColor: withAlpha(pal.ink, 0.12),
      });
    },
  },
  donut: {
    required: ["title", "segments"],
    description: "Animated radial percentage donut chart with legend",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      drawCard(ctx, box.x, box.y, box.w, box.h, {
        fill: pal.surface,
        stroke: withAlpha(pal.ink, pal.isLight ? 0.9 : 0.22),
        strokeWidth: pal.isLight ? 3 : 2,
        radius: 20,
      });
      const r = Math.min(box.w, box.h) * (isPortrait ? 0.26 : 0.32);
      const cx = isPortrait ? box.x + box.w / 2 : box.x + box.w * 0.36;
      const cy = isPortrait ? box.y + box.h * 0.36 : box.y + box.h * 0.5;
      const segs = (beat.segments || []).map((s) => ({
        value: Number(s.value),
        color: _resolveColor(s.color, pal),
        label: String(s.label || ""),
      }));
      drawDonutChart(ctx, cx, cy, r, r * 0.34, segs, Easing.easeOutQuart(clamp(localT / 1.0)));
      // Clean legend
      segs.forEach((s, i) => {
        const sp = stagger(localT, i, 0.25, 0.12, 0.45);
        const lx = isPortrait ? box.x + 80 : box.x + box.w * 0.62;
        const ly = isPortrait ? box.y + box.h * 0.68 + i * 54 : box.y + box.h * 0.30 + i * 64;
        ctx.save();
        ctx.globalAlpha = sp;
        ctx.fillStyle = s.color;
        ctx.beginPath();
        ctx.roundRect(lx, ly - 11, 22, 22, 5);
        ctx.fill();
        stage.drawText(`${s.label} (${s.value}%)`, lx + 36, ly, {
          size: 28,
          weight: 700,
          color: pal.ink,
          align: "left",
          baseline: "middle",
          alpha: sp,
        });
        ctx.restore();
      });
    },
  },
  split_compare: {
    required: ["left", "right"],
    description: "Animated two-column comparison board (A vs B)",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const gap = 28;
      const sides = [
        { item: beat.left, color: _resolveColor(beat.left?.color || "accent", pal), idx: 0 },
        { item: beat.right, color: _resolveColor(beat.right?.color || "danger", pal), idx: 1 },
      ];
      sides.forEach(({ item, color, idx }) => {
        const p = spring(localT - idx * 0.14, { stiffness: 185, damping: 20, mass: 1 });
        const x = isPortrait ? box.x : box.x + idx * ((box.w - gap) / 2 + gap);
        const y = isPortrait ? box.y + idx * ((box.h - gap) / 2 + gap) : box.y;
        const w = isPortrait ? box.w : (box.w - gap) / 2;
        const h = isPortrait ? (box.h - gap) / 2 : box.h;
        ctx.save();
        ctx.globalAlpha = clamp(p);
        drawCard(ctx, x, y + (1 - p) * 32, w, h, {
          fill: pal.surface,
          stroke: color,
          strokeWidth: 4,
          radius: 20,
        });
        stage.drawChip(String(item.label || "").toUpperCase(), x + 36, y + (1 - p) * 32 + 44, {
          bg: color,
          color: pal.isLight ? "#FFFFFF" : "#0B0F17",
          size: 22,
          padX: 16,
          padY: 8,
          radius: 8,
          align: "left",
          alpha: clamp(p),
        });
        stage.drawText(String(item.headline || ""), x + 36, y + (1 - p) * 32 + h * 0.48, {
          size: isPortrait ? 38 : 44,
          weight: 800,
          color: pal.ink,
          align: "left",
          baseline: "middle",
          maxWidth: w - 72,
          alpha: clamp(p),
        });
        if (item.note) {
          stage.drawText(String(item.note), x + 36, y + (1 - p) * 32 + h * 0.72, {
            size: 26,
            weight: 500,
            color: pal.soft,
            align: "left",
            baseline: "middle",
            maxWidth: w - 72,
            alpha: clamp(p),
          });
        }
        ctx.restore();
      });
    },
  },
  flow_graph: {
    required: ["nodes"],
    description: "Animated node-and-edge pipeline / multi-agent flow diagram",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const nodes = beat.nodes || [];
      const count = Math.max(1, nodes.length);
      const coords = nodes.map((n, i) => {
        if (isPortrait) {
          return { x: box.x + box.w * 0.5, y: box.y + (box.h / (count + 1)) * (i + 1), ...n };
        }
        return { x: box.x + (box.w / (count + 1)) * (i + 1), y: box.y + box.h * 0.5, ...n };
      });
      for (let i = 0; i < coords.length - 1; i++) {
        drawFlowEdge(ctx, coords[i], coords[i + 1], Easing.easeOutCubic(clamp((localT - 0.15 * i) / 0.65)), {
          color: pal.accent,
          width: 6,
          animatedDotT: (localT * 0.8 + i * 0.25) % 1,
        });
      }
      coords.forEach((n, i) => {
        const sp = spring(localT - i * 0.12, { stiffness: 195, damping: 18, mass: 1 });
        const nw = isPortrait ? Math.min(box.w - 120, 440) : Math.min(280, (box.w - 100) / count - 20);
        const nh = isPortrait ? 110 : 128;
        const col = _resolveColor(n.color || (i === 0 ? "accent" : i === count - 1 ? "accent2" : "surfaceAlt"), pal);
        ctx.save();
        ctx.globalAlpha = clamp(sp);
        drawCard(ctx, n.x - nw / 2, n.y - nh / 2 + (1 - sp) * 24, nw, nh, {
          fill: pal.surface,
          stroke: col,
          strokeWidth: 4,
          radius: 16,
        });
        stage.drawText(String(n.label || ""), n.x, n.y + (1 - sp) * 24, {
          size: isPortrait ? 28 : 26,
          weight: 800,
          color: pal.ink,
          align: "center",
          baseline: "middle",
          maxWidth: nw - 32,
          alpha: clamp(sp),
        });
        ctx.restore();
      });
    },
  },
  iso_stack: {
    required: ["layers"],
    description: "Animated isometric 2.5D architecture stack",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const layers = beat.layers || [];
      const cx = box.x + box.w * 0.5;
      layers.forEach((ly, i) => {
        const sp = spring(localT - i * 0.14, { stiffness: 170, damping: 18, mass: 1 });
        const yBase = box.y + box.h * 0.72 - i * 90 + (1 - sp) * 48;
        drawIsoPrism(ctx, cx, yBase, 190, 62, 54, {
          top: _resolveColor(ly.color || "accent", pal),
          left: withAlpha(_resolveColor(ly.color || "accent", pal), 0.78),
          right: withAlpha(_resolveColor(ly.color || "accent", pal), 0.55),
          stroke: pal.ink,
        });
        stage.drawText(String(ly.label || ""), cx + 225, yBase - 26, {
          size: 26,
          weight: 700,
          color: pal.ink,
          align: "left",
          baseline: "middle",
          alpha: clamp(sp),
        });
      });
    },
  },
  world_map: {
    required: ["pins"],
    description: "Animated vector world map with pins and route arcs",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      drawWorldMap(ctx, box, {
        oceanColor: pal.isLight ? "#DCE6EE" : "#101B26",
        landColor: pal.isLight ? "#BFCAC2" : "#223445",
        strokeColor: withAlpha(pal.ink, 0.25),
      });
      const pins = (beat.pins || []).map((p) => ({ ...p, ...lonLatToXY(p.lon, p.lat, box) }));
      for (let i = 0; i < pins.length - 1; i++) {
        drawRouteArc(ctx, pins[i], pins[i + 1], Easing.easeOutCubic(clamp((localT - 0.25 * i) / 0.85)), {
          color: pal.accent2,
          width: 4,
        });
      }
      pins.forEach((p, i) => {
        drawMapPin(ctx, stage, p.x, p.y, String(p.label || ""), clamp((localT - 0.18 * i) / 0.45), {
          color: _resolveColor(p.color || "danger", pal),
          textColor: pal.ink,
        });
      });
    },
  },
  quote_highlight: {
    required: ["quote"],
    description: "Editorial pull-quote card with animated highlight bar",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, { eyebrow: beat.eyebrow }, localT, pal);
      const box = _contentBox(stage, topY);
      const enter = spring(localT, { stiffness: 175, damping: 20, mass: 1 });
      drawCard(ctx, box.x, box.y + (1 - enter) * 28, box.w, box.h, {
        fill: pal.surface,
        stroke: pal.accent,
        strokeWidth: 4,
        radius: 22,
      });
      stage.drawText("“", box.x + 56, box.y + 84 + (1 - enter) * 28, {
        size: 132,
        weight: 800,
        color: pal.accent,
        align: "left",
        baseline: "middle",
        alpha: clamp(enter),
        role: "stamp",
      });
      stage.drawText(String(beat.quote), box.x + 88, box.y + box.h * 0.48 + (1 - enter) * 28, {
        size: isPortrait ? 38 : 44,
        weight: 700,
        color: pal.ink,
        align: "left",
        baseline: "middle",
        maxWidth: box.w - 176,
        alpha: clamp(enter),
      });
      if (beat.source) {
        stage.drawText(String(beat.source), box.x + 88, box.y + box.h - 68 + (1 - enter) * 28, {
          size: 26,
          weight: 600,
          color: pal.soft,
          align: "left",
          baseline: "middle",
          alpha: Easing.easeOutCubic(clamp((localT - 0.3) / 0.45)),
        });
      }
    },
  },
  timeline: {
    required: ["events"],
    description: "Animated horizontal/vertical chronology of dated events",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const events = beat.events || [];
      const lineP = Easing.easeOutCubic(clamp(localT / 0.8));
      ctx.save();
      ctx.strokeStyle = pal.ink;
      ctx.lineWidth = 6;
      ctx.beginPath();
      if (isPortrait) {
        const lx = box.x + 90;
        ctx.moveTo(lx, box.y + 40);
        ctx.lineTo(lx, box.y + 40 + (box.h - 80) * lineP);
      } else {
        const ly = box.y + box.h * 0.5;
        ctx.moveTo(box.x + 60, ly);
        ctx.lineTo(box.x + 60 + (box.w - 120) * lineP, ly);
      }
      ctx.stroke();
      ctx.restore();
      events.forEach((ev, i) => {
        const sp = spring(localT - 0.14 * i, { stiffness: 195, damping: 18, mass: 1 });
        const frac = events.length > 1 ? i / (events.length - 1) : 0.5;
        const ex = isPortrait ? box.x + 90 : box.x + 110 + (box.w - 220) * frac;
        const ey = isPortrait ? box.y + 90 + (box.h - 180) * frac : box.y + box.h * 0.5;
        ctx.save();
        ctx.fillStyle = _resolveColor(ev.color || "accent", pal);
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(ex, ey, 22 * clamp(sp), 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.restore();
        stage.drawText(String(ev.date || ""), isPortrait ? ex + 48 : ex, isPortrait ? ey - 18 : ey - 58, {
          size: 26,
          weight: 800,
          color: pal.accent2,
          align: isPortrait ? "left" : "center",
          baseline: "middle",
          alpha: clamp(sp),
        });
        stage.drawText(String(ev.label || ""), isPortrait ? ex + 48 : ex, isPortrait ? ey + 20 : ey + 58, {
          size: 24,
          weight: 600,
          color: pal.ink,
          align: isPortrait ? "left" : "center",
          baseline: "middle",
          maxWidth: isPortrait ? box.w - 180 : 220,
          alpha: clamp(sp),
        });
      });
    },
  },
  dossier_stamp: {
    required: ["title", "stamp"],
    description: "Investigative dossier card with animated rubber stamp slam",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, { eyebrow: beat.eyebrow }, localT, pal);
      const box = _contentBox(stage, topY);
      drawCard(ctx, box.x, box.y, box.w, box.h, {
        fill: pal.surface,
        stroke: pal.ink,
        strokeWidth: 4,
        radius: 14,
      });
      stage.drawText(String(beat.title), box.x + 56, box.y + box.h * 0.42, {
        size: isPortrait ? 44 : 54,
        weight: 800,
        color: pal.ink,
        align: "left",
        baseline: "middle",
        maxWidth: box.w - 112,
      });
      drawStamp(ctx, stage, box.x + box.w * (isPortrait ? 0.5 : 0.72), box.y + box.h * 0.7, String(beat.stamp).toUpperCase(), clamp((localT - 0.35) / 0.35), {
        color: _resolveColor(beat.stamp_color || "danger", pal),
      });
    },
  },
  venn: {
    required: ["left", "right"],
    description: "Animated two-circle Venn diagram with intersection highlight (from YouTube-AI-Motion-Graphics pattern)",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const cx = box.x + box.w / 2;
      const cy = box.y + box.h / 2;
      const r = Math.min(box.w, box.h) * (isPortrait ? 0.25 : 0.34);
      const sep = r * 0.62 * Easing.easeOutCubic(clamp(localT / 0.7));
      const p = spring(localT, { stiffness: 175, damping: 20, mass: 1 });
      const lCol = _resolveColor(beat.left?.color || "accent", pal);
      const rCol = _resolveColor(beat.right?.color || "accent2", pal);
      ctx.save();
      ctx.globalAlpha = 0.72 * clamp(p);
      ctx.fillStyle = withAlpha(lCol, 0.35);
      ctx.strokeStyle = lCol;
      ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(cx - sep, cy, r * clamp(p), 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = withAlpha(rCol, 0.35);
      ctx.strokeStyle = rCol;
      ctx.beginPath(); ctx.arc(cx + sep, cy, r * clamp(p), 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
      stage.drawText(String(beat.left?.label || ""), cx - sep - r * 0.42, cy, { size: 28, weight: 800, color: pal.ink, align: "center", baseline: "middle", maxWidth: r * 0.9, alpha: clamp(p) });
      stage.drawText(String(beat.right?.label || ""), cx + sep + r * 0.42, cy, { size: 28, weight: 800, color: pal.ink, align: "center", baseline: "middle", maxWidth: r * 0.9, alpha: clamp(p) });
      if (beat.overlap) {
        stage.drawChip(String(beat.overlap), cx, cy, { bg: pal.surface, color: pal.ink, size: 24, padX: 18, padY: 10, radius: 10, align: "center", alpha: Easing.easeOutCubic(clamp((localT - 0.3) / 0.4)) });
      }
    },
  },
  matrix_2x2: {
    required: ["quadrants"],
    description: "Animated 2x2 decision / tradeoff matrix",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const gap = 18;
      const qw = (box.w - gap) / 2;
      const qh = (box.h - gap) / 2;
      (beat.quadrants || []).slice(0, 4).forEach((q, i) => {
        const col = i % 2;
        const row = Math.floor(i / 2);
        const sp = spring(localT - i * 0.08, { stiffness: 185, damping: 20, mass: 1 });
        const x = box.x + col * (qw + gap);
        const y = box.y + row * (qh + gap) + (1 - sp) * 20;
        const accent = _resolveColor(q.color || (i === 1 ? "good" : i === 2 ? "danger" : "accent"), pal);
        ctx.save();
        ctx.globalAlpha = clamp(sp);
        drawCard(ctx, x, y, qw, qh, { fill: pal.surface, stroke: q.active ? accent : withAlpha(pal.ink, 0.2), strokeWidth: q.active ? 5 : 2, radius: 16 });
        stage.drawText(String(q.label || ""), x + qw / 2, y + qh * 0.42, { size: 30, weight: 800, color: q.active ? accent : pal.ink, align: "center", baseline: "middle", maxWidth: qw - 48, alpha: clamp(sp) });
        if (q.note) {
          stage.drawText(String(q.note), x + qw / 2, y + qh * 0.68, { size: 22, weight: 500, color: pal.soft, align: "center", baseline: "middle", maxWidth: qw - 48, alpha: clamp(sp) });
        }
        ctx.restore();
      });
    },
  },
  gauge: {
    required: ["value"],
    description: "Animated semicircular radial gauge / meter with counter",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const p = Easing.easeOutQuart(clamp(localT / 1.1));
      const val = Number(beat.value || 0);
      const maxVal = Math.max(1, Number(beat.max || 100));
      const frac = clamp(val / maxVal) * p;
      const cx = box.x + box.w / 2;
      const cy = box.y + box.h * 0.66;
      const r = Math.min(box.w, box.h) * (isPortrait ? 0.36 : 0.46);
      ctx.save();
      ctx.lineWidth = isPortrait ? 38 : 48;
      ctx.lineCap = "round";
      ctx.strokeStyle = withAlpha(pal.ink, pal.isLight ? 0.14 : 0.18);
      ctx.beginPath(); ctx.arc(cx, cy, r, Math.PI, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = _resolveColor(beat.color || "accent", pal);
      ctx.beginPath(); ctx.arc(cx, cy, r, Math.PI, Math.PI + Math.PI * frac); ctx.stroke();
      ctx.restore();
      const shown = `${Math.round(val * p)}${beat.unit || ""}`;
      stage.drawText(shown, cx, cy - r * 0.22, { size: isPortrait ? 78 : 96, weight: 800, color: pal.ink, align: "center", baseline: "middle" });
      if (beat.label) {
        stage.drawText(String(beat.label), cx, cy + 56, { size: 28, weight: 600, color: pal.soft, align: "center", baseline: "middle", maxWidth: box.w - 80 });
      }
    },
  },
  odometer: {
    required: ["value"],
    description: "Animated big rolling metric / KPI counter",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, { eyebrow: beat.eyebrow }, localT, pal);
      const box = _contentBox(stage, topY);
      const p = Easing.easeOutExpo(clamp(localT / 1.15));
      const num = Number(beat.value || 0);
      const display = `${beat.prefix || ""}${Math.round(num * p).toLocaleString("es-ES")}${beat.suffix || ""}`;
      drawCard(ctx, box.x, box.y, box.w, box.h, { fill: pal.surface, stroke: pal.accent, strokeWidth: 4, radius: 22 });
      stage.drawText(display, box.x + box.w / 2, box.y + box.h * 0.44, { size: isPortrait ? 96 : 128, weight: 800, color: pal.accent, align: "center", baseline: "middle" });
      if (beat.label) {
        stage.drawText(String(beat.label), box.x + box.w / 2, box.y + box.h * 0.72, { size: isPortrait ? 32 : 38, weight: 700, color: pal.ink, align: "center", baseline: "middle", maxWidth: box.w - 100 });
      }
    },
  },
  cycle_loop: {
    required: ["steps"],
    description: "Animated circular feedback loop diagram",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const steps = beat.steps || [];
      const cx = box.x + box.w / 2;
      const cy = box.y + box.h / 2;
      const r = Math.min(box.w, box.h) * (isPortrait ? 0.30 : 0.33);
      ctx.save();
      ctx.strokeStyle = withAlpha(pal.accent, 0.55);
      ctx.lineWidth = 6;
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2 * Easing.easeOutCubic(clamp(localT / 0.9))); ctx.stroke();
      // Orbiting pulse dot
      const dotA = -Math.PI / 2 + localT * 1.15;
      ctx.fillStyle = pal.accent2;
      ctx.beginPath(); ctx.arc(cx + Math.cos(dotA) * r, cy + Math.sin(dotA) * r, 11, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      steps.forEach((st, i) => {
        const a = -Math.PI / 2 + (i / Math.max(1, steps.length)) * Math.PI * 2;
        const sx = cx + Math.cos(a) * r;
        const sy = cy + Math.sin(a) * r;
        const sp = spring(localT - i * 0.12, { stiffness: 190, damping: 18, mass: 1 });
        drawCard(ctx, sx - 108, sy - 40, 216, 80, { fill: pal.surface, stroke: _resolveColor(st.color || "accent", pal), strokeWidth: 4, radius: 14 });
        stage.drawText(String(st.label || st), sx, sy, { size: 22, weight: 800, color: pal.ink, align: "center", baseline: "middle", maxWidth: 190, alpha: clamp(sp) });
      });
    },
  },
  slope_chart: {
    required: ["series"],
    description: "Animated before-vs-after slope comparison chart",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const p = Easing.easeOutCubic(clamp(localT / 0.95));
      const xL = box.x + box.w * 0.22;
      const xR = box.x + box.w * 0.78;
      const series = beat.series || [];
      const vals = series.flatMap((s) => [Number(s.from), Number(s.to)]);
      const lo = Math.min(...vals, 0);
      const hi = Math.max(...vals, 1);
      const mapY = (v) => box.y + box.h - 70 - ((v - lo) / Math.max(1e-6, hi - lo)) * (box.h - 140);
      ctx.save();
      ctx.strokeStyle = withAlpha(pal.ink, 0.18);
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(xL, box.y + 40); ctx.lineTo(xL, box.y + box.h - 50); ctx.moveTo(xR, box.y + 40); ctx.lineTo(xR, box.y + box.h - 50); ctx.stroke();
      ctx.restore();
      series.forEach((s, i) => {
        const y1 = mapY(s.from);
        const y2 = mapY(s.to);
        const col = _resolveColor(s.color || (i === 0 ? "accent" : "danger"), pal);
        ctx.save();
        ctx.strokeStyle = col;
        ctx.lineWidth = 6;
        ctx.beginPath(); ctx.moveTo(xL, y1); ctx.lineTo(xL + (xR - xL) * p, y1 + (y2 - y1) * p); ctx.stroke();
        ctx.fillStyle = col;
        ctx.beginPath(); ctx.arc(xL, y1, 9, 0, Math.PI * 2); ctx.fill();
        if (p > 0.85) { ctx.beginPath(); ctx.arc(xR, y2, 9, 0, Math.PI * 2); ctx.fill(); }
        ctx.restore();
        stage.drawText(`${s.label}: ${s.from}`, xL - 18, y1, { size: 22, weight: 700, color: pal.ink, align: "right", baseline: "middle" });
        if (p > 0.65) stage.drawText(`${s.to}`, xR + 18, y2, { size: 24, weight: 800, color: col, align: "left", baseline: "middle" });
      });
    },
  },
  heatmap: {
    required: ["rows"],
    description: "Animated grid heatmap for intensity/risk comparisons",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const rows = beat.rows || [];
      const rCount = Math.max(1, rows.length);
      const cCount = Math.max(1, ...(rows.map((r) => (r.cells || []).length)));
      const gap = 10;
      const cellW = (box.w - 200 - gap * (cCount - 1)) / cCount;
      const cellH = (box.h - 40 - gap * (rCount - 1)) / rCount;
      rows.forEach((row, ri) => {
        const y = box.y + 20 + ri * (cellH + gap);
        stage.drawText(String(row.label || ""), box.x + 170, y + cellH / 2, { size: 22, weight: 700, color: pal.ink, align: "right", baseline: "middle" });
        (row.cells || []).forEach((v, ci) => {
          const x = box.x + 190 + ci * (cellW + gap);
          const p = clamp((localT - (ri * 0.08 + ci * 0.05)) / 0.35);
          const norm = clamp(Number(v) / 100);
          ctx.save();
          ctx.globalAlpha = p;
          ctx.fillStyle = withAlpha(norm > 0.65 ? pal.danger : norm > 0.35 ? pal.accent2 : pal.accent, 0.25 + norm * 0.72);
          ctx.beginPath(); ctx.roundRect(x, y, cellW, cellH, 10); ctx.fill();
          ctx.restore();
        });
      });
    },
  },
  waterfall: {
    required: ["steps"],
    description: "Animated waterfall step breakdown chart",
    render(stage, beat, localT, _dur, theme) {
      const { ctx } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      const steps = beat.steps || [];
      let running = 0;
      const segs = steps.map((s) => {
        const start = s.total ? 0 : running;
        const end = s.total ? Number(s.value) : running + Number(s.value);
        running = end;
        return { label: String(s.label), start, end, total: Boolean(s.total), delta: Number(s.value) };
      });
      const maxV = Math.max(1, ...segs.flatMap((s) => [Math.abs(s.start), Math.abs(s.end)]));
      const bw = (box.w - 80) / Math.max(1, segs.length);
      segs.forEach((s, i) => {
        const p = Easing.easeOutCubic(clamp((localT - i * 0.1) / 0.55));
        const x = box.x + 40 + i * bw + bw * 0.15;
        const w = bw * 0.7;
        const y0 = box.y + box.h - 70 - (Math.min(s.start, s.end) / maxV) * (box.h - 140);
        const y1 = box.y + box.h - 70 - (Math.max(s.start, s.end) / maxV) * (box.h - 140);
        const col = s.total ? pal.accent : s.delta >= 0 ? pal.good : pal.danger;
        ctx.save();
        ctx.fillStyle = col;
        ctx.beginPath(); ctx.roundRect(x, y1 + (y0 - y1) * (1 - p), w, Math.max(6, (y0 - y1) * p), 8); ctx.fill();
        ctx.restore();
        stage.drawText(s.label, x + w / 2, box.y + box.h - 36, { size: 20, weight: 700, color: pal.ink, align: "center", baseline: "middle", maxWidth: bw - 8 });
      });
    },
  },
  code_diff: {
    required: ["lines"],
    description: "Animated code / config diff board (ideal for tech explainers)",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, beat, localT, pal);
      const box = _contentBox(stage, topY);
      drawCard(ctx, box.x, box.y, box.w, box.h, { fill: "#0F141A", stroke: withAlpha(pal.accent, 0.6), strokeWidth: 3, radius: 16 });
      (beat.lines || []).forEach((ln, i) => {
        const sp = stagger(localT, i, 0.1, 0.08, 0.35);
        const y = box.y + 54 + i * (isPortrait ? 58 : 54);
        const kind = ln.kind || "ctx";
        if (kind === "add" || kind === "del") {
          ctx.save();
          ctx.globalAlpha = sp * 0.22;
          ctx.fillStyle = kind === "add" ? "#22C55E" : "#EF4444";
          ctx.fillRect(box.x + 18, y - 22, box.w - 36, 44);
          ctx.restore();
        }
        const prefix = kind === "add" ? "+ " : kind === "del" ? "- " : "  ";
        stage.drawText(`${prefix}${ln.text}`, box.x + 40, y, {
          size: isPortrait ? 24 : 26,
          weight: 600,
          color: kind === "add" ? "#86EFAC" : kind === "del" ? "#FCA5A5" : "#E5E7EB",
          align: "left",
          baseline: "middle",
          maxWidth: box.w - 80,
          alpha: sp,
        });
      });
    },
  },
  magnifier_lens: {
    required: ["headline", "detail"],
    description: "Editorial zoom-in lens callout highlighting one detail over a muted plate",
    render(stage, beat, localT, _dur, theme) {
      const { ctx, isPortrait } = stage;
      const pal = _pal(theme);
      _drawBackdrop(stage, localT, pal, theme);
      const topY = _drawHeader(stage, { eyebrow: beat.eyebrow }, localT, pal);
      const box = _contentBox(stage, topY);
      const p = spring(localT, { stiffness: 170, damping: 19, mass: 1 });
      const cx = box.x + box.w * (isPortrait ? 0.5 : 0.68);
      const cy = box.y + box.h * (isPortrait ? 0.62 : 0.5);
      const r = Math.min(box.w, box.h) * (isPortrait ? 0.26 : 0.34) * clamp(p);
      stage.drawText(String(beat.headline), box.x + 36, box.y + box.h * (isPortrait ? 0.22 : 0.5), {
        size: isPortrait ? 44 : 54,
        weight: 800,
        color: pal.ink,
        align: "left",
        baseline: "middle",
        maxWidth: isPortrait ? box.w - 72 : box.w * 0.44,
        alpha: clamp(p),
      });
      ctx.save();
      ctx.fillStyle = pal.surface;
      ctx.strokeStyle = pal.accent2;
      ctx.lineWidth = 8;
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();
      stage.drawText(String(beat.detail), cx, cy, {
        size: isPortrait ? 30 : 34,
        weight: 800,
        color: pal.accent,
        align: "center",
        baseline: "middle",
        maxWidth: r * 1.5,
        alpha: Easing.easeOutCubic(clamp((localT - 0.2) / 0.4)),
      });
    },
  },
  scene_plate: {
    required: ["src"],
    description: "Hybrid narrative plate (illustrated/archival image) with smooth Ken Burns 2.5D pan-zoom, scrim, optional stamp & lower third",
    render(stage, beat, localT, dur, theme) {
      const { ctx, W, H, safe, isPortrait } = stage;
      const pal = _pal(theme);
      const displayFont = theme?.fonts?.display ? `"${theme.fonts.display}", Georgia, serif` : undefined;
      const monoFont = theme?.fonts?.mono ? `"${theme.fonts.mono}", monospace` : undefined;
      const p = clamp(localT / Math.max(0.1, dur));
      const img = (typeof window !== "undefined" && window.__PLATE_CACHE__) ? window.__PLATE_CACHE__[beat.src] : null;

      ctx.fillStyle = "#0B0A08";
      ctx.fillRect(0, 0, W, H);

      if (img && img.naturalWidth > 0) {
        // Aspect-cover with smooth deterministic Ken Burns zoom & pan
        const zoomStart = Number(beat.zoom_from ?? 1.04);
        const zoomEnd = Number(beat.zoom_to ?? 1.14);
        const scaleBase = Math.max(W / img.naturalWidth, H / img.naturalHeight);
        const zoom = zoomStart + (zoomEnd - zoomStart) * Easing.easeInOutCubic(p);
        const dw = img.naturalWidth * scaleBase * zoom;
        const dh = img.naturalHeight * scaleBase * zoom;
        const panX = Number(beat.pan_x ?? 0) * (p - 0.5) * 60;
        const panY = Number(beat.pan_y ?? 0) * (p - 0.5) * 32;
        ctx.save();
        ctx.drawImage(img, (W - dw) / 2 + panX, (H - dh) / 2 + panY, dw, dh);
        ctx.restore();
      }

      // Soft bottom editorial scrim so channel-font text stays ultra-legible
      const grad = ctx.createLinearGradient(0, H * 0.45, 0, H);
      grad.addColorStop(0, "rgba(12, 10, 8, 0.0)");
      grad.addColorStop(1, "rgba(12, 10, 8, 0.82)");
      ctx.fillStyle = grad;
      ctx.fillRect(0, H * 0.45, W, H * 0.55);

      const enter = Easing.easeOutCubic(clamp(localT / 0.5));
      // Subtle top-left corner watermark logo if available
      const logoImg = typeof window !== "undefined" ? window.__CHANNEL_LOGO_IMG__ : null;
      if (logoImg && logoImg.naturalWidth > 0) {
        ctx.save();
        ctx.globalAlpha = 0.82;
        ctx.beginPath();
        ctx.arc(safe.x + 28, safe.y + 28, 28, 0, Math.PI * 2);
        ctx.clip();
        ctx.drawImage(logoImg, safe.x, safe.y, 56, 56);
        ctx.restore();
      }

      // Original archival .po-marquee strip for dossier preset (paper + ember left rule + slate eyebrow + serif title)
      if (String(theme?.bumper_preset || "").toLowerCase() === "dossier" && (beat.eyebrow || beat.title)) {
        const mx = safe.x;
        const my = H - safe.y - (isPortrait ? 255 : 196);
        const mw = Math.min(isPortrait ? W - safe.x * 2 : W * 0.56, 980);
        const mh = isPortrait ? 196 : 158;
        ctx.save();
        ctx.globalAlpha = enter;
        ctx.fillStyle = "rgba(240, 230, 210, 0.91)";
        ctx.fillRect(mx, my, mw, mh);
        // Subtle tape strip on top-left corner of marquee
        ctx.save();
        ctx.translate(mx + 44, my - 2);
        ctx.rotate(-0.08);
        ctx.fillStyle = "rgba(217, 198, 154, 0.78)";
        ctx.fillRect(-38, -10, 76, 20);
        ctx.restore();
        // Left ember_ink accent rule & thin bottom ink rule
        ctx.fillStyle = pal.accent2;
        ctx.fillRect(mx, my, 5, mh);
        ctx.fillStyle = "rgba(20, 17, 12, 0.25)";
        ctx.fillRect(mx, my + mh - 2, mw, 2);
        ctx.restore();
        if (beat.eyebrow) {
          stage.drawText(String(beat.eyebrow).toUpperCase(), mx + 28, my + 32, {
            size: 18,
            weight: 400,
            family: monoFont,
            letterSpacing: 2.2,
            color: pal.accent,
            align: "left",
            baseline: "middle",
            alpha: enter,
          });
        }
        if (beat.title) {
          stage.drawText(String(beat.title), mx + 28, my + 78, {
            size: isPortrait ? 40 : 48,
            weight: 700,
            family: displayFont,
            color: pal.ink,
            align: "left",
            baseline: "middle",
            maxWidth: mw - 56,
            alpha: enter,
          });
        }
        if (beat.caption) {
          stage.drawText(String(beat.caption), mx + 28, my + 126, {
            size: isPortrait ? 20 : 21,
            weight: 400,
            family: monoFont,
            color: "rgba(20, 17, 12, 0.78)",
            align: "left",
            baseline: "middle",
            maxWidth: mw - 56,
            alpha: enter,
          });
        }
      } else {
        if (beat.eyebrow) {
          stage.drawChip(String(beat.eyebrow).toUpperCase(), safe.x, H - safe.y - (isPortrait ? 240 : 178), {
            bg: pal.danger,
            color: "#F5F0E6",
            size: 20,
            family: monoFont,
            padX: 16,
            padY: 8,
            radius: 6,
            align: "left",
            alpha: enter,
          });
        }
        if (beat.title) {
          stage.drawText(String(beat.title), safe.x, H - safe.y - (isPortrait ? 158 : 112), {
            size: isPortrait ? 48 : 58,
            weight: 700,
            family: displayFont,
            color: "#F5F0E6",
            align: "left",
            baseline: "middle",
            maxWidth: isPortrait ? W - safe.x * 2 : W * 0.68,
            alpha: enter,
          });
        }
        if (beat.caption) {
          stage.drawText(String(beat.caption), safe.x, H - safe.y - (isPortrait ? 90 : 48), {
            size: isPortrait ? 26 : 26,
            weight: 400,
            family: monoFont,
            color: "rgba(240, 230, 210, 0.88)",
            align: "left",
            baseline: "middle",
            maxWidth: isPortrait ? W - safe.x * 2 : W * 0.72,
            alpha: enter,
          });
        }
      }
      if (beat.stamp) {
        drawStamp(ctx, stage, W - safe.x - 190, safe.y + 130, String(beat.stamp).toUpperCase(), clamp((localT - 0.5) / 0.35), {
          color: pal.danger,
        });
      }
    },
  },
};

export function validateBeat(beat) {
  if (!beat || typeof beat !== "object") return ["beat must be an object"];
  const kind = beat.kind;
  if (!kind || !(kind in TEMPLATE_REGISTRY)) {
    return [`unknown kind '${kind}' (registered: ${Object.keys(TEMPLATE_REGISTRY).join(", ")})`];
  }
  const spec = TEMPLATE_REGISTRY[kind];
  const errs = [];
  for (const field of spec.required || []) {
    if (beat[field] === undefined || beat[field] === null || beat[field] === "") {
      errs.push(`kind '${kind}' missing required field '${field}'`);
    }
  }
  return errs;
}

export function renderBeat(stage, beat, localT, dur, theme = {}) {
  const spec = TEMPLATE_REGISTRY[beat.kind] || TEMPLATE_REGISTRY.headline;
  spec.render(stage, beat, localT, dur, theme);
}

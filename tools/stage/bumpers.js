/**
 * channel-studio · tools/stage/bumpers.js
 * Channel-agnostic mother templates for post-prologue INTRO and OUTRO bumpers.
 * Zero brand names, colors, or copy hardcoded here — everything comes from `theme` & `beat`.
 */

import { clamp, lerp, spring, Easing, withAlpha } from "./motion.js";
import { drawTechGrid, drawRadialGlow, drawVignette } from "./primitives.js";

function _safePalette(theme = {}) {
  const p = theme.palette || theme;
  return {
    bg: p.bg || "#0D1114",
    surface: p.surface || "#141A1F",
    ink: p.ink || "#F2F5F3",
    soft: p.ink_soft || p.soft || "#9AA6A0",
    accent: p.accent || p.lime || p.atlas_blue || "#8BE02C",
    accent2: p.accent2 || p.amber || p.marker_yellow || "#F5B841",
    danger: p.danger || p.signal_red || "#E85D4A",
    isLight: Boolean(p.isLight),
  };
}

/**
 * Post-prologue brand intro bumper (Rod Serling pattern: fixed anchor + dynamic episode hook).
 * Evaluates purely from `localT` (0..dur).
 */
export function renderIntroBumper(stage, beat, localT, dur, theme = {}) {
  const { ctx, W, H, isPortrait } = stage;
  const pal = _safePalette(theme);
  const t = clamp(localT, 0, Math.max(0.1, dur));
  const enter = spring(t, { stiffness: 185, damping: 20, mass: 1 });
  const exit = t > dur - 0.55 ? 1 - Easing.easeInCubic((t - (dur - 0.55)) / 0.55) : 1;
  const alpha = clamp(enter, 0, 1) * exit;

  // Dynamic background + radial glow + subtle grid drift
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, W, H);
  drawTechGrid(ctx, W, H, {
    spacing: isPortrait ? 56 : 64,
    minor: withAlpha(pal.ink, pal.isLight ? 0.05 : 0.045),
    major: withAlpha(pal.accent, pal.isLight ? 0.14 : 0.12),
    majorEvery: 4,
    offsetX: t * 18,
    offsetY: t * 9,
  });
  drawRadialGlow(ctx, W * 0.5, H * 0.45, Math.min(W, H) * 0.65, pal.accent, pal.isLight ? 0.12 : 0.22 * exit);

  // Continuous-world subtle corner registration ticks (anti-PPT studio framing)
  ctx.save();
  ctx.strokeStyle = withAlpha(pal.accent, 0.45);
  ctx.lineWidth = 3;
  const m = isPortrait ? 40 : 56;
  const tk = 24;
  ctx.beginPath();
  ctx.moveTo(m, m + tk); ctx.lineTo(m, m); ctx.lineTo(m + tk, m);
  ctx.moveTo(W - m - tk, m); ctx.lineTo(W - m, m); ctx.lineTo(W - m, m + tk);
  ctx.moveTo(m, H - m - tk); ctx.lineTo(m, H - m); ctx.lineTo(m + tk, H - m);
  ctx.moveTo(W - m - tk, H - m); ctx.lineTo(W - m, H - m); ctx.lineTo(W - m, H - m - tk);
  ctx.stroke();
  ctx.restore();

  // Diagonal spring-driven reveal accent band
  const wipe = Easing.easeOutExpo(clamp(t / 0.65));
  ctx.save();
  ctx.fillStyle = withAlpha(pal.accent, pal.isLight ? 0.92 : 0.88);
  const bandH = isPortrait ? 14 : 16;
  ctx.fillRect(W * (0.5 - 0.42 * wipe), H * (isPortrait ? 0.34 : 0.31), W * 0.84 * wipe, bandH);
  ctx.restore();

  // Brand emblem + eyebrow badge
  const brandLabel = String(beat.brand || theme.name || "CHANNEL").toUpperCase();
  const eyebrow = String(beat.eyebrow || "").toUpperCase();
  const hook = String(beat.hook || beat.title || "");
  const cx = W / 2;

  ctx.save();
  ctx.globalAlpha = alpha;
  const riseY = (1 - enter) * 34;

  // Emblem diamond/badge spinning subtly into lock
  const emblemR = isPortrait ? 44 : 48;
  const emblemY = H * (isPortrait ? 0.25 : 0.22) + riseY * 0.6;
  ctx.save();
  ctx.translate(cx, emblemY);
  ctx.rotate((1 - Easing.easeOutQuart(clamp(t / 0.75))) * -0.55);
  ctx.fillStyle = pal.surface;
  ctx.strokeStyle = pal.accent;
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.roundRect(-emblemR, -emblemR, emblemR * 2, emblemR * 2, 16);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = pal.accent2;
  ctx.beginPath();
  ctx.arc(0, 0, emblemR * 0.32, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Fixed anchor title
  const titleSize = isPortrait ? 68 : 88;
  stage.drawText(brandLabel, cx, H * (isPortrait ? 0.43 : 0.43) + riseY, {
    size: titleSize,
    weight: 800,
    color: pal.ink,
    align: "center",
    baseline: "middle",
    alpha,
    role: "headline",
  });

  // Optional crisp eyebrow pill
  if (eyebrow) {
    const ebProgress = Easing.easeOutCubic(clamp((t - 0.18) / 0.4));
    if (ebProgress > 0.05) {
      stage.drawChip(eyebrow, cx, H * (isPortrait ? 0.50 : 0.53) + (1 - ebProgress) * 18, {
        bg: pal.accent,
        color: pal.isLight ? "#FFFFFF" : "#0B0F17",
        size: isPortrait ? 24 : 26,
        padX: 22,
        padY: 10,
        radius: 10,
        align: "center",
        alpha: ebProgress * exit,
      });
    }
  }

  // Dynamic episode-specific hook line
  if (hook) {
    const hkProgress = Easing.easeOutCubic(clamp((t - 0.35) / 0.5));
    if (hkProgress > 0.05) {
      stage.drawText(hook, cx, H * (isPortrait ? 0.60 : 0.65) + (1 - hkProgress) * 20, {
        size: isPortrait ? 34 : 38,
        weight: 500,
        color: pal.soft,
        align: "center",
        baseline: "middle",
        maxWidth: isPortrait ? W - 160 : W - 360,
        alpha: hkProgress * exit,
        role: "sub",
      });
    }
  }

  ctx.restore();
  if (!pal.isLight) drawVignette(ctx, W, H, 0.38, "#000000");
}

/**
 * Branded outro bumper: takeaway line + CTA pill + clean next-video frame.
 * Evaluates purely from `localT` (0..dur).
 */
export function renderOutroBumper(stage, beat, localT, dur, theme = {}) {
  const { ctx, W, H, isPortrait } = stage;
  const pal = _safePalette(theme);
  const t = clamp(localT, 0, Math.max(0.1, dur));
  const enter = spring(t, { stiffness: 170, damping: 21, mass: 1 });
  const alpha = clamp(enter, 0, 1);

  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, W, H);
  drawTechGrid(ctx, W, H, {
    spacing: isPortrait ? 56 : 64,
    minor: withAlpha(pal.ink, pal.isLight ? 0.04 : 0.04),
    major: withAlpha(pal.accent, pal.isLight ? 0.1 : 0.1),
    majorEvery: 4,
    offsetX: -t * 14,
    offsetY: t * 6,
  });
  drawRadialGlow(ctx, W * 0.5, H * 0.35, Math.min(W, H) * 0.6, pal.accent2, pal.isLight ? 0.08 : 0.14);

  const brandLabel = String(beat.brand || theme.name || "CHANNEL").toUpperCase();
  const headline = String(beat.headline || beat.title || "");
  const cta = String(beat.cta || "");
  const nextLabel = String(beat.next_label || "");
  const cx = W / 2;

  ctx.save();
  ctx.globalAlpha = alpha;
  const riseY = (1 - enter) * 28;

  stage.drawText(brandLabel, cx, H * (isPortrait ? 0.19 : 0.20) + riseY, {
    size: isPortrait ? 44 : 50,
    weight: 800,
    color: pal.accent,
    align: "center",
    baseline: "middle",
    alpha,
    role: "brand",
  });

  if (headline) {
    stage.drawText(headline, cx, H * (isPortrait ? 0.30 : 0.33) + riseY, {
      size: isPortrait ? 48 : 58,
      weight: 800,
      color: pal.ink,
      align: "center",
      baseline: "middle",
      maxWidth: isPortrait ? W - 160 : W - 320,
      alpha,
      role: "headline",
    });
  }

  // Next-video end-screen placeholder card (leaves clean YouTube End Screen zone)
  const cardW = isPortrait ? W - 180 : 620;
  const cardH = isPortrait ? 320 : 348;
  const cardX = cx - cardW / 2;
  const cardY = H * (isPortrait ? 0.42 : 0.44) + riseY;
  const cardP = Easing.easeOutCubic(clamp((t - 0.18) / 0.45));
  if (cardP > 0.05) {
    ctx.save();
    ctx.globalAlpha = cardP;
    ctx.fillStyle = pal.surface;
    ctx.strokeStyle = pal.accent;
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.roundRect(cardX, cardY, cardW, cardH, 20);
    ctx.fill();
    ctx.stroke();

    // Subtle play chevron icon inside placeholder
    const py = cardY + cardH * 0.46;
    ctx.fillStyle = withAlpha(pal.accent, 0.22);
    ctx.beginPath();
    ctx.arc(cx, py, 44, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = pal.accent;
    ctx.beginPath();
    ctx.moveTo(cx - 12, py - 18);
    ctx.lineTo(cx + 22, py);
    ctx.lineTo(cx - 12, py + 18);
    ctx.closePath();
    ctx.fill();

    if (nextLabel) {
      stage.drawText(nextLabel, cx, cardY + cardH - 54, {
        size: isPortrait ? 26 : 26,
        weight: 600,
        color: pal.soft,
        align: "center",
        baseline: "middle",
        maxWidth: cardW - 64,
        alpha: cardP,
      });
    }
    ctx.restore();
  }

  // CTA pill
  if (cta) {
    const ctaP = Easing.easeOutBack(clamp((t - 0.36) / 0.45));
    stage.drawChip(cta, cx, H * (isPortrait ? 0.72 : 0.84) + (1 - clamp(ctaP)) * 16, {
      bg: pal.accent2,
      color: "#0B0F17",
      size: isPortrait ? 28 : 28,
      padX: 30,
      padY: 14,
      radius: 12,
      align: "center",
      alpha: clamp(ctaP),
    });
  }

  ctx.restore();
  if (!pal.isLight) drawVignette(ctx, W, H, 0.36, "#000000");
}

/**
 * channel-studio · tools/stage/bumpers.js
 * Channel-agnostic mother templates for post-prologue INTRO and OUTRO bumpers
 * with 4 genuinely distinct layout/motion presets:
 *   - `dossier`     : archival folder tab, left-aligned serif/typewriter, wax-seal stamp slam
 *   - `editorial`   : asymmetric color block, marker highlight wipe, crisp bottom ticker hairline
 *   - `terminal`    : dark scanline grid, electric prompt `>` typing hook letter-by-letter
 *   - `atmospheric` : deep vignette, slow drifting dust motes, ceremonial crest + slow fade-rise
 *
 * Zero channel names, logos, or hardcoded brand colors live here — everything flows from `theme`.
 */

import { clamp, spring, Easing, withAlpha, noise2D } from "./motion.js";
import { drawTechGrid, drawRadialGlow, drawVignette, drawScanlines, drawStamp, drawHighlighter } from "./primitives.js";

function _safePalette(theme = {}) {
  const p = theme.palette || theme;
  return {
    bg: p.bg || "#0D1114",
    surface: p.surface || "#141A1F",
    ink: p.ink || "#F2F5F3",
    soft: p.ink_soft || p.soft || "#9AA6A0",
    accent: p.accent || p.lime || p.atlas_blue || "#8BE02C",
    accent2: p.accent2 || p.amber || p.marker_yellow || "#F5B841",
    danger: p.danger || p.signal_red || p.verdict_stamp_only || "#E85D4A",
    isLight: Boolean(p.isLight),
  };
}

function _fonts(theme = {}) {
  const d = theme?.fonts?.display;
  const m = theme?.fonts?.mono;
  return {
    display: d ? `"${d}", Georgia, serif` : 'Georgia, "Times New Roman", serif',
    mono: m ? `"${m}", "Courier New", monospace` : '"DejaVu Sans Mono", "Courier New", monospace',
    sans: 'Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
  };
}

function _drawLogoCircle(ctx, cx, cy, r, strokeColor, scale = 1) {
  const logoImg = typeof window !== "undefined" ? window.__CHANNEL_LOGO_IMG__ : null;
  if (!logoImg || logoImg.naturalWidth <= 0) return false;
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(scale, scale);
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.closePath();
  ctx.save();
  ctx.clip();
  ctx.drawImage(logoImg, -r, -r, r * 2, r * 2);
  ctx.restore();
  ctx.strokeStyle = strokeColor;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
  return true;
}

function _resolvePreset(beat, theme) {
  return String(beat?.bumper_preset || theme?.bumper_preset || "editorial").toLowerCase();
}

/**
 * Post-prologue brand intro bumper — 4 distinct architectural presets.
 */
export function renderIntroBumper(stage, beat, localT, dur, theme = {}) {
  const { ctx, W, H, isPortrait, safe } = stage;
  const pal = _safePalette(theme);
  const f = _fonts(theme);
  const preset = _resolvePreset(beat, theme);
  const t = clamp(localT, 0, Math.max(0.1, dur));
  const enter = spring(t, { stiffness: 185, damping: 20, mass: 1 });
  const exit = t > dur - 0.45 ? 1 - Easing.easeInCubic((t - (dur - 0.45)) / 0.45) : 1;
  const alpha = clamp(enter, 0, 1) * exit;

  const brand = String(beat.brand || theme.name || "CHANNEL").toUpperCase();
  const eyebrow = String(beat.eyebrow || "").toUpperCase();
  const hook = String(beat.hook || beat.title || "");

  if (preset === "dossier") {
    // Vintage ruled notebook / expediente v3 (ZERO tech grid, ember margin, thin .po-frame, blood strictly for stamp)
    const grad = ctx.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, pal.bg);
    grad.addColorStop(1, "#DED0B3");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);
    // Ruled ledger horizontal lines
    ctx.save();
    ctx.strokeStyle = withAlpha(pal.ink, 0.09);
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let y = 78; y < H - 48; y += isPortrait ? 46 : 44) {
      ctx.moveTo(42, y);
      ctx.lineTo(W - 42, y);
    }
    ctx.stroke();
    // Vertical notebook margin rule (ember_ink)
    ctx.strokeStyle = withAlpha(pal.accent2, 0.34);
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(isPortrait ? 86 : 124, 34);
    ctx.lineTo(isPortrait ? 86 : 124, H - 34);
    ctx.stroke();
    // Outer .po-frame border (slate)
    ctx.strokeStyle = withAlpha(pal.accent, 0.56);
    ctx.lineWidth = 1.6;
    ctx.strokeRect(34, 34, W - 68, H - 68);
    ctx.restore();
    drawVignette(ctx, W, H, 0.28, "#14110C");

    // Thick folder spine strip on far left edge
    ctx.fillStyle = pal.accent2;
    ctx.fillRect(0, 0, isPortrait ? 18 : 22, H);

    // Real logo top-left above title (pinned with subtle masking tape)
    const lx = (isPortrait ? safe.x : 162) + 58;
    const ly = H * (isPortrait ? 0.25 : 0.27);
    _drawLogoCircle(ctx, lx, ly, isPortrait ? 52 : 58, pal.accent, clamp(enter, 0.6, 1));

    // Folder tab eyebrow (paper strip + ember left rule — authentic .po-marquee style)
    if (eyebrow) {
      stage.drawChip(eyebrow, isPortrait ? safe.x : 162, H * (isPortrait ? 0.36 : 0.40), {
        bg: "rgba(240, 230, 210, 0.92)",
        color: pal.accent,
        size: isPortrait ? 20 : 22,
        family: f.mono,
        padX: 18,
        padY: 8,
        radius: 2,
        align: "left",
        alpha,
      });
      ctx.fillStyle = pal.accent2;
      ctx.fillRect(isPortrait ? safe.x : 162, H * (isPortrait ? 0.36 : 0.40) - 20, 4, 40);
    }

    // Large serif brand title in real Cormorant Garamond
    stage.drawText(brand, isPortrait ? safe.x : 162, H * (isPortrait ? 0.46 : 0.52) + (1 - enter) * 26, {
      size: isPortrait ? 76 : 104,
      weight: 700,
      family: f.display,
      color: pal.ink,
      align: "left",
      baseline: "middle",
      maxWidth: isPortrait ? W - safe.x * 2 : W * 0.64,
      alpha,
      role: "headline",
    });

    // Typewriter episode hook in real Special Elite
    if (hook) {
      const revealChars = Math.floor(hook.length * clamp((t - 0.35) / 1.4));
      const typed = hook.slice(0, revealChars);
      stage.drawText(typed || " ", isPortrait ? safe.x : 162, H * (isPortrait ? 0.59 : 0.66), {
        size: isPortrait ? 30 : 34,
        weight: 400,
        family: f.mono,
        color: pal.soft,
        align: "left",
        baseline: "middle",
        maxWidth: isPortrait ? W - safe.x * 2 : W * 0.62,
        alpha: exit,
        role: "sub",
      });
    }

    // Right-side crimson archival stamp slam (#7A332C strictly for verdict stamps!)
    drawStamp(ctx, stage, isPortrait ? W * 0.5 : W - safe.x - 210, isPortrait ? H * 0.78 : H * 0.52, "EXPEDIENTE", clamp((t - 0.6) / 0.35), {
      color: pal.danger,
    });
    return;
  }

  if (preset === "terminal") {
    // Charcoal workbench, subtle scanlines, electric lime `>` prompt typing the hook
    ctx.fillStyle = pal.bg;
    ctx.fillRect(0, 0, W, H);
    drawTechGrid(ctx, W, H, {
      spacing: 56,
      minor: withAlpha(pal.accent, 0.05),
      major: withAlpha(pal.accent, 0.12),
      majorEvery: 4,
      offsetX: t * 14,
      offsetY: 0,
    });
    drawScanlines(ctx, W, H, 0.07, 4);
    drawRadialGlow(ctx, W * 0.25, H * 0.5, Math.min(W, H) * 0.68, pal.accent, 0.16);

    // Bracket frame around terminal stage
    const bx = safe.x;
    const by = H * 0.18;
    const bw = W - safe.x * 2;
    const bh = H * 0.64;
    ctx.save();
    ctx.fillStyle = withAlpha(pal.surface, 0.9);
    ctx.strokeStyle = pal.accent;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(bx, by, bw, bh, 18);
    ctx.fill();
    ctx.stroke();
    // Window top dots
    ctx.fillStyle = pal.danger; ctx.beginPath(); ctx.arc(bx + 34, by + 30, 8, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = pal.accent2; ctx.beginPath(); ctx.arc(bx + 60, by + 30, 8, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = pal.accent; ctx.beginPath(); ctx.arc(bx + 86, by + 30, 8, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    _drawLogoCircle(ctx, bx + bw - 82, by + 96, 42, pal.accent, clamp(enter, 0.6, 1));

    if (eyebrow) {
      stage.drawChip(eyebrow, bx + 52, by + 108, {
        bg: pal.accent,
        color: "#0D1114",
        size: 20,
        family: f.mono,
        padX: 16,
        padY: 8,
        radius: 6,
        align: "left",
        alpha,
      });
    }

    stage.drawText(brand, bx + 52, by + bh * 0.44 + (1 - enter) * 20, {
      size: isPortrait ? 58 : 82,
      weight: 800,
      family: f.sans,
      color: pal.ink,
      align: "left",
      baseline: "middle",
      maxWidth: bw - 180,
      alpha,
      role: "headline",
    });

    const revealChars = Math.floor(hook.length * clamp((t - 0.3) / 1.5));
    const cursorOn = Math.floor(t * 2.5) % 2 === 0 ? "_" : " ";
    stage.drawText(`> ${hook.slice(0, revealChars)}${cursorOn}`, bx + 52, by + bh * 0.72, {
      size: isPortrait ? 26 : 30,
      weight: 600,
      family: f.mono,
      color: pal.accent,
      align: "left",
      baseline: "middle",
      maxWidth: bw - 104,
      alpha: exit,
      role: "sub",
    });
    drawVignette(ctx, W, H, 0.35, "#000000");
    return;
  }

  if (preset === "atmospheric") {
    // Deep moody vignette + slow drifting dust motes + ceremonial real logo + slow serif fade-rise
    ctx.fillStyle = pal.bg;
    ctx.fillRect(0, 0, W, H);
    drawRadialGlow(ctx, W * 0.5, H * 0.44, Math.min(W, H) * 0.62, pal.accent, 0.22);

    // Deterministic drifting dust motes (zero Math.random())
    ctx.save();
    for (let i = 0; i < 28; i++) {
      const mx = ((noise2D(i * 1.7, 0.5, 42) * 0.5 + 0.5) * W + t * (12 + (i % 5) * 6)) % W;
      const my = ((noise2D(0.5, i * 2.3, 99) * 0.5 + 0.5) * H - t * (8 + (i % 4) * 5) + H) % H;
      const mr = 1.6 + (i % 3) * 1.4;
      ctx.fillStyle = withAlpha(pal.accent2, 0.16 + (i % 4) * 0.08);
      ctx.beginPath();
      ctx.arc(mx, my, mr, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();

    const cx = W / 2;
    const slowEnter = Easing.easeOutQuart(clamp(t / 1.1));
    _drawLogoCircle(ctx, cx, H * (isPortrait ? 0.30 : 0.28), isPortrait ? 78 : 88, pal.accent2, clamp(slowEnter, 0.7, 1));

    // Glowing hairline divider
    const lineW = W * 0.34 * slowEnter;
    ctx.fillStyle = pal.accent2;
    ctx.fillRect(cx - lineW / 2, H * 0.44, lineW, 3);

    stage.drawText(brand, cx, H * 0.54 + (1 - slowEnter) * 24, {
      size: isPortrait ? 66 : 92,
      weight: 700,
      family: f.display,
      color: pal.ink,
      align: "center",
      baseline: "middle",
      alpha: slowEnter * exit,
      role: "headline",
    });

    if (hook) {
      stage.drawText(hook, cx, H * 0.66 + (1 - slowEnter) * 16, {
        size: isPortrait ? 30 : 36,
        weight: 400,
        family: f.display,
        color: pal.soft,
        align: "center",
        baseline: "middle",
        maxWidth: isPortrait ? W - 160 : W - 380,
        alpha: Easing.easeOutCubic(clamp((t - 0.45) / 0.7)) * exit,
        role: "sub",
      });
    }
    drawVignette(ctx, W, H, 0.58, "#000000");
    return;
  }

  // Default: `editorial` (strong asymmetric color block + yellow marker highlight wipe + crisp ticker hairline)
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, W, H);
  // Strong brand side block (keeps real channel palette front & center)
  const blockW = isPortrait ? W : W * 0.32;
  const blockH = isPortrait ? H * 0.26 : H;
  ctx.fillStyle = pal.accent;
  ctx.fillRect(0, 0, blockW, blockH);
  // Bold accent2 stripe
  ctx.fillStyle = pal.accent2;
  if (isPortrait) {
    ctx.fillRect(0, blockH - 16, W, 16);
  } else {
    ctx.fillRect(blockW - 18, 0, 18, H);
  }

  const logoX = isPortrait ? W / 2 : blockW / 2;
  const logoY = isPortrait ? blockH * 0.5 : H * 0.46;
  const hasLogo = _drawLogoCircle(ctx, logoX, logoY, isPortrait ? 62 : 96, "#FFFFFF", clamp(enter, 0.55, 1));
  if (!hasLogo) {
    ctx.save();
    ctx.fillStyle = pal.accent2;
    ctx.beginPath();
    ctx.roundRect(logoX - 58, logoY - 58, 116, 116, 22);
    ctx.fill();
    ctx.fillStyle = pal.ink;
    ctx.beginPath();
    ctx.arc(logoX, logoY, 24, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  const tx = isPortrait ? safe.x : blockW + 92;
  const maxTw = isPortrait ? W - safe.x * 2 : W - blockW - 170;
  const baseY = isPortrait ? blockH + 170 : H * 0.44;

  if (eyebrow) {
    stage.drawChip(eyebrow, tx, baseY - (isPortrait ? 86 : 112), {
      bg: pal.danger,
      color: "#FFFFFF",
      size: 22,
      family: f.sans,
      padX: 18,
      padY: 8,
      radius: 6,
      align: "left",
      alpha,
    });
  }

  // Animated marker highlight sweeping UNDER brand title
  const wipe = Easing.easeOutExpo(clamp((t - 0.15) / 0.55));
  drawHighlighter(ctx, tx, baseY + 12, Math.min(maxTw, isPortrait ? 560 : 720), isPortrait ? 28 : 34, wipe, pal.accent2, 0.9);

  stage.drawText(brand, tx, baseY + (1 - enter) * 28, {
    size: isPortrait ? 68 : 96,
    weight: 800,
    family: f.sans,
    color: pal.ink,
    align: "left",
    baseline: "middle",
    maxWidth: maxTw,
    alpha,
    role: "headline",
  });

  if (hook) {
    stage.drawText(hook, tx, baseY + (isPortrait ? 130 : 126), {
      size: isPortrait ? 32 : 36,
      weight: 600,
      family: f.sans,
      color: pal.soft,
      align: "left",
      baseline: "middle",
      maxWidth: maxTw,
      alpha: Easing.easeOutCubic(clamp((t - 0.32) / 0.5)) * exit,
      role: "sub",
    });
  }

  // Crisp ticker hairline along bottom
  ctx.fillStyle = pal.ink;
  ctx.fillRect(0, H - 14, W * clamp(t / dur), 14);
}

/**
 * Branded outro bumper — respects the same `bumper_preset` colors, logo & real fonts.
 */
export function renderOutroBumper(stage, beat, localT, dur, theme = {}) {
  const { ctx, W, H, isPortrait, safe } = stage;
  const pal = _safePalette(theme);
  const f = _fonts(theme);
  const preset = _resolvePreset(beat, theme);
  const t = clamp(localT, 0, Math.max(0.1, dur));
  const enter = spring(t, { stiffness: 170, damping: 21, mass: 1 });
  const alpha = clamp(enter, 0, 1);

  const brand = String(beat.brand || theme.name || "CHANNEL").toUpperCase();
  const headline = String(beat.headline || beat.title || "");
  const cta = String(beat.cta || "");
  const nextLabel = String(beat.next_label || "");

  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, W, H);
  if (preset === "dossier") {
    ctx.fillStyle = pal.danger;
    ctx.fillRect(0, 0, isPortrait ? 24 : 34, H);
    drawVignette(ctx, W, H, 0.32, "#14110C");
  } else if (preset === "terminal") {
    drawScanlines(ctx, W, H, 0.06, 4);
    drawRadialGlow(ctx, W * 0.5, H * 0.35, Math.min(W, H) * 0.65, pal.accent, 0.14);
  } else if (preset === "atmospheric") {
    drawRadialGlow(ctx, W * 0.5, H * 0.35, Math.min(W, H) * 0.62, pal.accent, 0.2);
    drawVignette(ctx, W, H, 0.52, "#000000");
  } else {
    ctx.fillStyle = pal.accent;
    ctx.fillRect(0, 0, W, 22);
    ctx.fillStyle = pal.accent2;
    ctx.fillRect(0, H - 18, W, 18);
  }

  const cx = W / 2;
  const titleFont = preset === "terminal" ? f.mono : preset === "editorial" ? f.sans : f.display;
  const bodyFont = preset === "dossier" || preset === "terminal" ? f.mono : f.sans;

  _drawLogoCircle(ctx, cx, H * 0.13 + (1 - enter) * 18, isPortrait ? 44 : 48, pal.accent, clamp(enter, 0.6, 1));

  stage.drawText(brand, cx, H * 0.24 + (1 - enter) * 20, {
    size: isPortrait ? 46 : 54,
    weight: 700,
    family: titleFont,
    color: preset === "dossier" ? pal.danger : pal.accent,
    align: "center",
    baseline: "middle",
    alpha,
    role: "brand",
  });

  if (headline) {
    stage.drawText(headline, cx, H * 0.34 + (1 - enter) * 20, {
      size: isPortrait ? 44 : 56,
      weight: 700,
      family: titleFont,
      color: pal.ink,
      align: "center",
      baseline: "middle",
      maxWidth: isPortrait ? W - safe.x * 2 : W - 320,
      alpha,
      role: "headline",
    });
  }

  const cardW = isPortrait ? W - 180 : 620;
  const cardH = isPortrait ? 320 : 348;
  const cardX = cx - cardW / 2;
  const cardY = H * 0.44 + (1 - enter) * 24;
  ctx.save();
  ctx.fillStyle = pal.surface;
  ctx.strokeStyle = preset === "dossier" ? pal.danger : pal.accent;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.roundRect(cardX, cardY, cardW, cardH, preset === "dossier" ? 6 : 18);
  ctx.fill();
  ctx.stroke();
  const py = cardY + cardH * 0.46;
  ctx.fillStyle = withAlpha(pal.accent, 0.22);
  ctx.beginPath(); ctx.arc(cx, py, 44, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = preset === "dossier" ? pal.danger : pal.accent;
  ctx.beginPath(); ctx.moveTo(cx - 12, py - 18); ctx.lineTo(cx + 22, py); ctx.lineTo(cx - 12, py + 18); ctx.closePath(); ctx.fill();
  ctx.restore();

  if (nextLabel) {
    stage.drawText(nextLabel, cx, cardY + cardH - 54, {
      size: 24,
      weight: 600,
      family: bodyFont,
      color: pal.soft,
      align: "center",
      baseline: "middle",
      maxWidth: cardW - 64,
      alpha,
    });
  }

  if (cta) {
    stage.drawChip(cta, cx, H * 0.85, {
      bg: preset === "dossier" ? pal.danger : pal.accent2,
      color: preset === "dossier" ? "#F5F0E6" : "#0B0F17",
      size: 26,
      family: bodyFont,
      padX: 30,
      padY: 14,
      radius: preset === "dossier" ? 6 : 12,
      align: "center",
      alpha: Easing.easeOutCubic(clamp((t - 0.25) / 0.45)),
    });
  }
}

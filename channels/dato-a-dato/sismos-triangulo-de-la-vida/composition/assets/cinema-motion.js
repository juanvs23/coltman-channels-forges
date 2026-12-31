/* Dato vs Dato — Reusable deterministic cinematic motion & camera library.
 *
 * Pure functions only (HyperFrames `hf-seek` safe: no rAF, no Math.random, no timers).
 * Shared across 9:16 Shorts and 16:9 long-form compositions.
 */
(function (global) {
  "use strict";

  function clamp01(v) {
    return v < 0 ? 0 : v > 1 ? 1 : v;
  }

  function lerp(a, b, p) {
    return a + (b - a) * p;
  }

  function easeOutCubic(p) {
    const u = clamp01(p);
    return 1 - Math.pow(1 - u, 3);
  }

  function easeOutExpo(p) {
    const u = clamp01(p);
    return u === 1 ? 1 : 1 - Math.pow(2, -10 * u);
  }

  function easeOutBack(p, overshoot) {
    const u = clamp01(p);
    const c1 = overshoot == null ? 1.5 : overshoot;
    const c3 = c1 + 1;
    return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);
  }

  // Deterministic entrance transform for cards, headers, logos, and overlays.
  function enterStyle(t, start, dur, opts) {
    const o = opts || {};
    const d = Math.max(0.05, dur || 0.28);
    const raw = clamp01((t - start) / d);
    const e = o.back ? easeOutBack(raw, o.overshoot || 1.35) : easeOutExpo(raw);
    const fromX = o.fromX || 0;
    const fromY = o.fromY == null ? 36 : o.fromY;
    const fromScale = o.fromScale == null ? 0.92 : o.fromScale;
    const fromRot = o.fromRot || 0;
    const tx = lerp(fromX, 0, e);
    const ty = lerp(fromY, 0, e);
    const sc = lerp(fromScale, 1, e);
    const rot = lerp(fromRot, 0, e);
    const op = clamp01(raw * 2.1);
    return {
      opacity: op,
      transform: `translate3d(${tx.toFixed(1)}px, ${ty.toFixed(1)}px, 0) scale(${sc.toFixed(4)}) rotate(${rot.toFixed(2)}deg)`,
    };
  }

  // Punchy slam-in for stamps & official logos (1.35 -> 1.0 settle).
  function stampPop(t, start, dur) {
    const d = Math.max(0.05, dur || 0.22);
    const raw = clamp01((t - start) / d);
    if (raw <= 0) return { opacity: 0, transform: "scale(1.38) rotate(-8deg)" };
    const e = easeOutBack(raw, 1.8);
    const sc = lerp(1.38, 1.0, e);
    const rot = lerp(-8, -2, e);
    return {
      opacity: clamp01(raw * 2.6),
      transform: `scale(${sc.toFixed(4)}) rotate(${rot.toFixed(2)}deg)`,
    };
  }

  // Smooth camera transition between named framing presets {x, y, scale, rot}.
  function lerpCamera(a, b, p) {
    const e = easeOutCubic(p);
    return {
      x: lerp(a.x || 0, b.x || 0, e),
      y: lerp(a.y || 0, b.y || 0, e),
      scale: lerp(a.scale == null ? 1 : a.scale, b.scale == null ? 1 : b.scale, e),
      rot: lerp(a.rot || 0, b.rot || 0, e),
    };
  }

  // Foley-synced decaying micro-shake.
  function hitShake(t, hitAt, dur, amp) {
    if (hitAt == null) return { x: 0, y: 0, env: 0 };
    const dt = t - hitAt;
    if (dt < 0 || dt > (dur || 0.8)) return { x: 0, y: 0, env: 0 };
    const env = Math.exp(-dt * 3.2) * Math.min(1, dt / 0.04);
    const a = (amp == null ? 16 : amp) * env;
    return {
      x: Math.sin(dt * 68) * a,
      y: Math.cos(dt * 54) * a * 0.6,
      env,
    };
  }

  function applyTransform(el, styleObj) {
    if (!el || !styleObj) return;
    if (styleObj.opacity != null) el.style.opacity = styleObj.opacity.toFixed(3);
    if (styleObj.transform != null) el.style.transform = styleObj.transform;
  }

  global.DDCinema = {
    clamp01, lerp, easeOutCubic, easeOutExpo, easeOutBack,
    enterStyle, stampPop, lerpCamera, hitShake, applyTransform,
  };
})(window);

/* Tecnología Sin Humo — Deterministic SVG diagram helper (progress 0..1)
 * Safe for HyperFrames hf-seek: pure function of `p`, zero timers or randomness.
 */
(function (root) {
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const seg = (p, a, b) => clamp((p - a) / (b - a));
  const easeOut = t => 1 - Math.pow(1 - t, 3);

  function renderFlowDiagram(svgEl, p) {
    p = clamp(p);
    const n1 = svgEl.querySelector('#fn1');
    const n2 = svgEl.querySelector('#fn2');
    const n3 = svgEl.querySelector('#fn3');
    const e1 = svgEl.querySelector('#fe1');
    const e2 = svgEl.querySelector('#fe2');
    const pulse = svgEl.querySelector('#fPulse');

    const applyNode = (el, a, b) => {
      if (!el) return;
      const t = easeOut(seg(p, a, b));
      el.style.opacity = t.toFixed(3);
      el.setAttribute('transform', `translate(0, ${((1 - t) * 14).toFixed(2)})`);
    };

    applyNode(n1, 0.00, 0.22);
    applyNode(n2, 0.24, 0.46);
    applyNode(n3, 0.48, 0.70);

    if (e1) {
      const len = 140;
      const t = easeOut(seg(p, 0.16, 0.34));
      e1.setAttribute('stroke-dasharray', len);
      e1.setAttribute('stroke-dashoffset', (len * (1 - t)).toFixed(2));
    }
    if (e2) {
      const len = 140;
      const t = easeOut(seg(p, 0.40, 0.58));
      e2.setAttribute('stroke-dasharray', len);
      e2.setAttribute('stroke-dashoffset', (len * (1 - t)).toFixed(2));
    }
    if (pulse) {
      // Signal packet travels smoothly left -> right from 0.58 to 0.96
      const t = seg(p, 0.58, 0.96);
      const x = 160 + t * 580;
      pulse.style.opacity = (p > 0.58 && p < 0.98) ? '1' : '0';
      pulse.setAttribute('cx', x.toFixed(1));
    }
  }

  function renderTimeline(svgEl, p) {
    p = clamp(p);
    const line = svgEl.querySelector('#tlLine');
    if (line) {
      const len = 760;
      const t = easeOut(seg(p, 0.00, 0.72));
      line.setAttribute('stroke-dasharray', len);
      line.setAttribute('stroke-dashoffset', (len * (1 - t)).toFixed(2));
    }
    [0, 1, 2, 3].forEach(i => {
      const g = svgEl.querySelector('#tlNode' + i);
      if (!g) return;
      const a = 0.08 + i * 0.2;
      const t = easeOut(seg(p, a, a + 0.22));
      g.style.opacity = t.toFixed(3);
      g.setAttribute('transform', `translate(0, ${((1 - t) * 12).toFixed(2)})`);
    });
  }

  function renderDonuts(containerEl, p) {
    p = clamp(p);
    const CIRC = 2 * Math.PI * 52; // 326.73
    containerEl.querySelectorAll('.tsh-donut-card').forEach((card, i) => {
      const target = parseFloat(card.dataset.pct || 0);
      const t = easeOut(seg(p, i * 0.14, i * 0.14 + 0.52));
      const arc = card.querySelector('.donut-arc');
      const num = card.querySelector('.donut-num');
      if (arc) {
        arc.setAttribute('stroke-dasharray', CIRC.toFixed(2));
        arc.setAttribute('stroke-dashoffset', (CIRC * (1 - (target / 100) * t)).toFixed(2));
      }
      if (num) num.textContent = Math.round(target * t) + '%';
    });
  }

  function renderInkConnector(svgEl, p) {
    p = clamp(p);
    const path = svgEl.querySelector('#inkPath');
    if (path) {
      const len = 180;
      const t = easeOut(seg(p, 0.18, 0.62));
      path.setAttribute('stroke-dasharray', len);
      path.setAttribute('stroke-dashoffset', (len * (1 - t)).toFixed(2));
    }
    const head = svgEl.querySelector('#inkHead');
    if (head) head.style.opacity = p > 0.58 ? easeOut(seg(p, 0.58, 0.72)).toFixed(3) : '0';
  }

  root.TSHVisuals = { renderFlowDiagram, renderTimeline, renderDonuts, renderInkConnector, clamp, seg, easeOut };
})(window);

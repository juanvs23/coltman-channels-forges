#!/usr/bin/env python3
"""Build the Bathory HyperFrames composition — PER-LINE granularity.

Adapted from the proven scene-based builder
(`tests/e2e/full-episode-desde-el-inmaterium/build_composition.py`) to the
chapter's real shape: 229 lines, one `visual{shot}` per line, so ONE STILL PER
LINE (workers/images.md: one still per visual intent). Scenes are interleaved
(37 runs of 6 types) and are NOT the clip unit; the LINE is.

Layers (workers/render.md v2/v5/v9):

- **per-line stills** — 229 `<img>` clips, each on its manifest span
  (duration_s + pause_after_ms, exact ms, never estimated); each extends
  ~0.6 s past its line end onto the next for a crossfade; Ken Burns cycles
  deterministically by line index.
- **crossfade** — GSAP opacity in/out over the 0.6 s overlap, absolute
  timeline (paused, seeked — a function of timeline time, never wall-clock).
- **banners** — the 24 lines carrying `visual{banner}` get a transient lower-
  third card (in +0.5 s, gone ~+7.6 s). Banners never overlap (v9 text-
  exclusivity): a banner whose window would collide with the previous one is
  deferred to the next free slot, the shift recorded in the audit.
- **ticker** — top-bar bursts ONLY at the five act boundaries (opening + four
  transitions), each ≤ 20 s, scrolling at the episode reading speed, linear.
  The ticker strip is its own zone and exempt from text-exclusivity.
- **SVG overlay** — corner marks + a thin timeline rule with ticks at the FIVE
  act boundaries (the labelled timeline shows only at intro / dated scenes /
  closure; the progress sense is transient too — no always-on element).
- **text-window audit** — per-line text windows emitted and asserted pairwise
  non-overlapping; the build FAILS on any overlap (v9.1/v9.2).

Audio: the finished mix (narration + music already laid) is the single track —
`bathory-musica.wav`, never a raw bed.

Usage:
  python3 build_composition.py            # defaults to the episode folder
  python3 build_composition.py --placeholder-images   # grey stills, for testing
"""
import argparse
import html
import json
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent          # the episode's composition/
BATH = HERE.parent                              # channels/pasado-oscuro/bathory-2026-12-18
# Repo root by marker walk-up, not by depth: a parents[N] index breaks
# silently when the episode folder moves (this one already moved).
ROOT = next(p for p in (BATH, *BATH.parents) if (p / "AGENTS.md").is_file())

FADE_S = 0.6
# Deterministic Ken Burns variants: (scale_from, scale_to, x_from, x_to, y_from, y_to)
KEN_BURNS = [
    (1.05, 1.16, 0, 0, 0, 0),        # slow zoom in
    (1.16, 1.05, 0, 0, 0, 0),        # slow zoom out
    (1.12, 1.12, -22, 22, 0, 0),     # slow pan right
    (1.12, 1.12, 0, 0, -14, 14),     # slow pan down
]
# v5 transient windows (seconds from the owning line's start).
BANNER_IN_S = 0.5
BANNER_DWELL_S = 6.5         # readable dwell; exit starts here, gone +0.6 later
BANNER_FADE_S = 0.6
# Act boundaries (0-based first line, 0-based last line) — the five-act
# structure of the chapter (matches the music plan / feature doc). There is no
# `act` field on the lines; the acts are this production's declared structure.
ACTS = [
    ("prologo", 0, 23),
    ("acto-1", 24, 74),
    ("acto-2", 75, 125),
    ("acto-3", 126, 177),
    ("epilogo", 178, 228),
]
TICKER_BURST_S = 18.0        # ≤ 20 s per burst (v5)
TIMELINE_IN_S = 0.3          # labelled-timeline window at each act start
TIMELINE_EXIT_S = 7.5        # gone at +8.1 (fade 0.6)


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def grey_png(path: Path, w=1280, h=720, rgb=(40, 44, 52)):
    """Minimal solid-colour PNG for placeholder testing (no external deps)."""
    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)
    row = bytes(rgb) * w
    raw = b"".join(b"\x00" + row for _ in range(h))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


def probe_duration(path: Path) -> float:
    """Exact media duration in seconds (ffprobe), for the audio slot."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return round(float(r.stdout.strip()), 3)


def schedule_banners(banner_lines, spans):
    """Assign each banner line a non-overlapping transient window (v9).

    banner_lines: list of 0-based line indices carrying a banner.
    spans: list of (start, duration) per line.
    Returns list of (line_idx, window_start, window_dur) in line order, with
    collisions deferred forward to the next free slot (shift recorded).
    """
    scheduled = []
    prev_end = -1.0
    shifts = []
    for idx in banner_lines:
        start, dur = spans[idx]
        want = start + BANNER_IN_S
        w_dur = min(BANNER_DWELL_S + BANNER_FADE_S + 0.2, dur)  # cap to the line
        got = max(want, prev_end + 0.1)                          # no overlap
        # cap so the card still leaves inside its own line when possible
        got = min(got, start + max(dur - BANNER_FADE_S - 0.4, 1.2))
        if got < want:                       # line too short after deferral
            got = want                       # keep the beat, audit will flag
        if abs(got - want) > 0.05:
            shifts.append((idx + 1, round(want, 2), round(got, 2)))
        scheduled.append((idx, round(got, 3), round(w_dur, 3)))
        prev_end = got + w_dur
    return scheduled, shifts


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--segmented", default=str(BATH / "segmented-capitulo.yaml"))
    ap.add_argument("--manifest", default=str(BATH / "fragments" / "manifest.json"))
    ap.add_argument("--mix", default=str(BATH / "bathory-musica.wav"))
    ap.add_argument("--images-dir", default=str(BATH / "images"))
    ap.add_argument("--out-dir", default=str(HERE))
    ap.add_argument("--gsap", default=str(
        ROOT / "tests" / "e2e" / "narrator-intent-mini" / "composition" / "gsap.min.js"))
    ap.add_argument("--placeholder-images", action="store_true",
                    help="emit grey stills instead of requiring real ones (testing)")
    args = ap.parse_args()

    manifest = json.loads(Path(args.manifest).read_text())["fragments"]
    lines = yaml.safe_load(Path(args.segmented).read_text())["lines"]
    assert len(manifest) == len(lines), (len(manifest), len(lines))

    images_dir = Path(args.images_dir)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Exact per-line spans from the manifest (never estimated).
    spans, t = [], 0.0
    for frag in manifest:
        d = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((round(t, 3), round(d, 3)))
        t += d
    total = round(t, 3)

    # Act boundaries as (start, duration) for tickers / timeline.
    act_spans = []
    for name, a, b in ACTS:
        start = spans[a][0]
        end = spans[b][0] + spans[b][1]
        act_spans.append((name, round(start, 3), round(end - start, 3)))

    # Banner lines (0-based) in order.
    banner_lines = [i for i, l in enumerate(lines)
                    if (l.get("visual") or {}).get("banner")]
    scheduled, shifts = schedule_banners(banner_lines, spans)

    clips, tweens, text_windows = [], [], []
    for i, line in enumerate(lines):
        n = i + 1
        start, dur = spans[i]
        src_name = f"line-{n:03d}.png"
        src = images_dir / src_name
        if args.placeholder_images:
            grey_png(out / src_name)          # testing: never touch real stills
        else:
            if not src.is_file():
                raise SystemExit(f"missing still for line {n}: {src}")
            shutil.copy2(src, out / src_name)

        extended = dur + (FADE_S if i < len(lines) - 1 else 0.0)
        clips.append(
            f'      <img id="ln{i}" class="clip still" src="{src_name}" '
            f'data-start="{start:.3f}" data-duration="{extended:.3f}" '
            f'data-track-index="{i}" />'
        )
        s0, s1, x0, x1, y0, y1 = KEN_BURNS[i % len(KEN_BURNS)]
        tweens.append(
            f'      tl.fromTo("#ln{i}", {{scale:{s0}, x:{x0}, y:{y0}}}, '
            f'{{scale:{s1}, x:{x1}, y:{y1}, duration:{extended:.3f}, ease:"none"}}, {start:.3f});'
        )
        fade_in = 0.8 if i == 0 else FADE_S
        tweens.append(
            f'      tl.fromTo("#ln{i}", {{opacity:0}}, {{opacity:1, duration:{fade_in}, ease:"none"}}, {start:.3f});'
        )
        if i < len(lines) - 1:
            tweens.append(
                f'      tl.to("#ln{i}", {{opacity:0, duration:{FADE_S}, ease:"none"}}, '
                f'{start + dur:.3f});'
            )

    # Banners (transient, non-overlapping — scheduled above).
    for idx, ws, wd in scheduled:
        b = lines[idx]["visual"]["banner"]
        n = idx + 1
        clips.append(
            f'      <div id="bnr{n}" class="clip banner" style="opacity:0" '
            f'data-start="{ws:.3f}" data-duration="{wd:.3f}" data-track-index="{300 + n}">\n'
            f'        <svg class="medallion" viewBox="0 0 128 64" width="128" height="64">'
            f'<ellipse cx="64" cy="32" rx="62" ry="29" fill="rgba(200,168,106,0.08)" stroke="#c8a86a" stroke-width="1.5"/>'
            f'<ellipse cx="64" cy="32" rx="54" ry="23" fill="none" stroke="#c8a86a" stroke-width="0.75" opacity="0.7"/>'
            f'<text x="64" y="37" text-anchor="middle" font-size="10" fill="#e8ddc9" data-layout-ignore>{esc(b.get("date",""))}</text></svg>\n'
            f'        <div class="banner-body"><div class="banner-date">{esc(b.get("date",""))}</div>'
            f'<div class="banner-title">{esc(b.get("title",""))}</div>'
            f'<div class="banner-key">{esc(b.get("key_point",""))}</div></div>\n'
            f'      </div>'
        )
        tweens.append(
            f'      tl.fromTo("#bnr{n}", {{opacity:0, y:16}}, '
            f'{{opacity:1, y:0, duration:{BANNER_FADE_S}, ease:"power2.out"}}, {ws:.3f});'
        )
        tweens.append(
            f'      tl.to("#bnr{n}", {{opacity:0, y:12, duration:{BANNER_FADE_S}, ease:"power2.in"}}, '
            f'{ws + wd - BANNER_FADE_S:.3f});'
        )
        text_windows.append(("banner", n, ws, ws + wd))

    # Ticker bursts at the five act boundaries (opening + four transitions).
    def collect_ticker(a, b):
        seen, items = set(), []
        for i in range(a, b + 1):
            for it in (lines[i].get("visual") or {}).get("ticker") or []:
                key = (it.get("date", ""), it.get("text", ""))
                if key not in seen:
                    seen.add(key)
                    items.append(it)
        return items

    for ai, (name, a, b) in enumerate(ACTS):
        items = collect_ticker(a, b)
        if not items:
            continue
        a_start, a_dur = spans[a][0], None
        burst = min(TICKER_BURST_S, act_spans[ai][2])
        pct = -50.0 * burst / act_spans[ai][2] if act_spans[ai][2] else 0.0
        one_set = "".join(
            f'<span class="tick"><b>{esc(it.get("date",""))}</b> {esc(it.get("text",""))}</span>'
            for it in items)
        clips.append(
            f'      <div id="tkr{ai}" class="clip ticker" data-start="{a_start:.3f}" '
            f'data-duration="{burst:.3f}" data-track-index="400">'
            f'<div class="ticker-track" id="tkr-track{ai}">{one_set}{one_set}</div></div>'
        )
        tweens.append(
            f'      tl.fromTo("#tkr-track{ai}", {{xPercent:0}}, '
            f'{{xPercent:{pct:.4f}, duration:{burst:.3f}, ease:"none"}}, {a_start:.3f});'
        )
        # ticker is its own zone — not in text_windows (exempt from exclusivity)

    # SVG overlay: corner marks + timeline rule with a tick per ACT boundary.
    def rule_x(at):
        return 80 + 1120 * (at / total if total else 0.0)

    ticks = []
    for ai, (name, a, b) in enumerate(ACTS):
        x = rule_x(act_spans[ai][1])
        ticks.append(
            f'<line x1="{x:.1f}" y1="684" x2="{x:.1f}" y2="696" stroke="#c8a86a" stroke-width="1.5"/>'
            f'<circle cx="{x:.1f}" cy="690" r="3.5" fill="#c8a86a"/>'
            f'<text x="{x:.1f}" y="678" text-anchor="middle" font-size="11" fill="#c8a86a" data-layout-ignore>{ai + 1}</text>'
        )
    end_x = rule_x(total)
    ticks.append(f'<line x1="{end_x:.1f}" y1="684" x2="{end_x:.1f}" y2="696" stroke="#c8a86a" stroke-width="1.5"/>')
    clips.append(
        f'      <div id="svg-overlay" class="clip" data-start="0" data-duration="{total}" data-track-index="500">'
        f'<svg viewBox="0 0 1280 720" width="1280" height="720">'
        f'<g id="tl-progress-group" opacity="0">'
        f'<line x1="80" y1="690" x2="1200" y2="690" stroke="#c8a86a" stroke-width="1" opacity="0.45"/></g>'
        f'<g id="tl-labels" opacity="0">'
        f'<g fill="none" stroke="#c8a86a" stroke-width="2" opacity="0.85">'
        f'<path d="M28 68 V28 H68"/><path d="M1212 28 H1252 V68"/>'
        f'<path d="M28 652 V692 H68"/><path d="M1212 692 H1252 V652"/></g>'
        f'{"".join(ticks)}</g></svg></div>'
    )
    # Labelled timeline + progress show only at the five act starts (transient).
    # Both start hidden (opacity="0" attribute), so to() from the resting state
    # is correct and avoids repeated-fromTo baseline seeks.
    for name, a_start, a_dur in act_spans:
        w_in = a_start + TIMELINE_IN_S
        exit_at = a_start + TIMELINE_EXIT_S
        tweens.append(
            f'      tl.to("#tl-labels", {{opacity:1, duration:0.6, ease:"none"}}, {w_in:.3f});')
        tweens.append(
            f'      tl.to("#tl-labels", {{opacity:0, duration:0.6, ease:"none"}}, {exit_at:.3f});')
        tweens.append(
            f'      tl.to("#tl-progress-group", {{opacity:1, duration:0.6, ease:"none"}}, {w_in:.3f});')
        tweens.append(
            f'      tl.to("#tl-progress-group", {{opacity:0, duration:0.6, ease:"none"}}, {exit_at:.3f});')

    # ---- v9 text-exclusivity audit: banners must not overlap ----
    banners_sorted = sorted(text_windows, key=lambda w: w[2])
    overlaps = []
    for (k1, n1, s1, e1), (k2, n2, s2, e2) in zip(banners_sorted, banners_sorted[1:]):
        if s2 < e1 - 1e-6:
            overlaps.append((n1, n2, round(s2, 2), round(e1, 2)))
    audit = {
        "total_s": total,
        "lines": len(lines),
        "stills": len(lines),
        "banners": len(scheduled),
        "banner_shifts": shifts,
        "text_windows": len(text_windows),
        "overlaps": overlaps,
        "act_boundaries": [(name, round(s, 2)) for name, s, _ in act_spans],
    }
    (out / "text-window-audit.json").write_text(json.dumps(audit, indent=1)[:40000])
    if overlaps:
        raise SystemExit(f"TEXT-EXCLUSIVITY VIOLATION: {len(overlaps)} overlaps: {overlaps[:5]}")

    shutil.copy2(args.mix, out / "mix.wav")
    shutil.copy2(args.gsap, out / "gsap.min.js")
    # The audio slot uses the mix's REAL length (the manifest total includes the
    # last line's closing pause, which the joined mix does not carry): the root
    # keeps the manifest total so the final still breathes in silence, and the
    # audio ends where the media ends (no clip_media_fit overhang).
    audio_dur = probe_duration(out / "mix.wav")

    html_doc = f"""<!doctype html>
<html lang="es" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1280, height=720" />
    <script src="gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1280px; height:720px; overflow:hidden; background:#0b0a09; }}
      #root {{ width:100%; height:100%; position:relative; }}
      .still {{ position:absolute; inset:0; width:1280px; height:720px; object-fit:cover; }}
      .banner {{ position:absolute; left:64px; bottom:92px; width:800px; display:flex; gap:18px;
                 align-items:center; padding:18px 22px; background:rgba(12,10,8,0.84);
                 border-left:3px solid #c8a86a; }}
      .banner-date {{ font-family:Georgia, serif; font-size:19px; letter-spacing:3px;
                      text-transform:uppercase; color:#c8a86a; }}
      .banner-title {{ font-family:Georgia, serif; font-size:31px; line-height:1.15; color:#f0e6d2; margin-top:2px; }}
      .banner-key {{ font-family:Georgia, serif; font-style:italic; font-size:19px; color:#cdbfa4; margin-top:4px; }}
      .ticker {{ position:absolute; top:0; left:0; width:1280px; height:40px; overflow:hidden;
                 background:rgba(10,8,6,0.88); border-bottom:1px solid rgba(200,168,106,0.55);
                 display:flex; align-items:center; }}
      .ticker-track {{ width:max-content; display:flex; white-space:nowrap; }}
      .tick {{ margin-right:56px; font-family:Georgia, serif; font-size:19px; color:#ddd0b8; }}
      .tick b {{ color:#c8a86a; font-weight:normal; letter-spacing:1px; margin-right:10px; }}
      #svg-overlay {{ position:absolute; inset:0; pointer-events:none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1280" data-height="720">
{chr(10).join(clips)}
      <audio id="a-roll-audio" src="mix.wav" data-start="0" data-duration="{audio_dur}" data-track-index="600" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
    (out / "index.html").write_text(html_doc, encoding="utf-8")
    (out / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2) + "\n", encoding="utf-8")
    (out / "package.json").write_text(json.dumps({
        "name": "bathory", "private": True, "type": "module",
        "scripts": {"check": "npx --yes hyperframes@0.9.104 check",
                    "render": "npx --yes hyperframes@0.9.104 render"}}, indent=2) + "\n", encoding="utf-8")

    print(f"composition: total={total}s audio={audio_dur}s lines={len(lines)} stills={len(lines)} "
          f"banners={len(scheduled)} shifts={len(shifts)} overlaps={len(overlaps)} "
          f"acts={[(n, round(s, 1)) for n, s, _ in act_spans]} out={out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
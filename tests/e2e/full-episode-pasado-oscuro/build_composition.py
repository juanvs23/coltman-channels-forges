#!/usr/bin/env python3
"""Build a HyperFrames composition from a fragments manifest (v2 pattern).

This is the worked builder for the assembler's composition contract
(`agents/assembler/SKILL.md` section *The composition*, `workers/render.md`
*Composition inputs*). Scene spans are the manifest's exact line spans
(duration_s + pause_after_ms) summed per scene —never guessed.

Composition v2 layers (present when the writer intent carries them, absent
cleanly otherwise — a v1 segmented file with only `shot` still builds):

- **crossfade** — each still (except the last) extends ~0.6 s past its scene
  end onto its own track while the next still fades in over it (GSAP opacity
  on the absolute timeline, deterministic in timeline time);
- **Ken Burns** — a slow zoom/pan per still over its whole span (GSAP
  scale/translate, direction cycling deterministically by scene index);
- **lower-third banner** — when a scene's lines carry
  `visual.banner {title, date, key_point}`, an HTML card (with an inline-SVG
  date medallion) animated in/out synced to that scene's manifest span;
- **top ticker** — a marquee bar whose GSAP track translation is a function
  of timeline time: items from the current scene's `visual.ticker`, or —when
  the scene carries none— the episode-level collected ticker (every scene's
  items deduplicated in order of first appearance); an episode with no
  ticker anywhere shows no bar;
- **inline SVG accents** — grave-register corner marks and a timeline rule
  with a tick/dot per scene boundary, spanning the whole composition.

**Transient rule (v5, operator verdict 2026-12-15).** Every HTML text layer
has an entrance, a readable dwell and an exit; nothing textual dwells a
whole scene. The banner is in at scene start +0.5 s and gone by +7.6 s;
the ticker exists only in bursts (opening 20 s, then 16 s at each scene
transition), scrolling at the v1 reading speed inside its window;
the labelled SVG timeline (ticks + labels, corner marks) shows only at
the opening and scene transitions. The progress bars are transient too —
top bar and bottom rule appear only in those windows (opening, act
transitions, closure); no element is always on, so between windows the
frame is still + narration only. Where the script calls for it, an early
full-screen timeline TAKEOVER (still yields, crossfade in/out) centers
the scene-boundary markers at their narration-time fractions.

Usage:
  python3 build_composition.py <episode-dir> [--segmented P] [--fragments P]
      [--mix P] [--out-dir P] [--images-dir P] [--gsap P]

Reads <episode-dir>/segmented.yaml + evidence/fragments/manifest.json +
evidence/episodio-mezcla.wav by default; writes <episode-dir>/composition/
(+ hyperframes.json/package.json, image and mix copies, inlined gsap).
"""

import argparse
import html
import json
import shutil
import sys
from pathlib import Path

import yaml

FADE_S = 0.6
# Deterministic Ken Burns variants: (scale_from, scale_to, x_from, x_to, y_from, y_to)
KEN_BURNS = [
    (1.05, 1.16, 0, 0, 0, 0),        # slow zoom in
    (1.16, 1.05, 0, 0, 0, 0),        # slow zoom out
    (1.12, 1.12, -22, 22, 0, 0),     # slow pan right
    (1.12, 1.12, 0, 0, -14, 14),     # slow pan down
]
# v5 transient windows (seconds from the owning scene's start).
BANNER_IN_S = 0.5
BANNER_EXIT_S = 7.0        # exit starts; gone at +7.6 (fade 0.6)
BANNER_FADE_S = 0.6
TICKER_OPENING_S = 20.0
TICKER_BURST_S = 16.0
TIMELINE_IN_S = 0.3        # labelled-timeline windows at transitions
TIMELINE_EXIT_S = 7.5      # gone at +8.1 (fade 0.6)


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def scene_visuals(lines: list[dict]) -> list[dict]:
    """Per-scene banner/ticker: the first line of the scene carrying one wins
    (the segmenter carries scene intent on every line of the scene)."""
    scenes: list[dict] = []
    for line in lines:
        if not scenes or scenes[-1]["scene"] != line["scene"]:
            scenes.append({"scene": line["scene"], "banner": None, "ticker": None})
        visual = line.get("visual") or {}
        if scenes[-1]["banner"] is None and visual.get("banner"):
            scenes[-1]["banner"] = visual["banner"]
        if scenes[-1]["ticker"] is None and visual.get("ticker"):
            scenes[-1]["ticker"] = visual["ticker"]
    return scenes


def episode_ticker(scenes: list[dict]) -> list[dict]:
    seen, out = set(), []
    for scene in scenes:
        for item in scene["ticker"] or []:
            key = (item["date"], item["text"])
            if key not in seen:
                seen.add(key)
                out.append(item)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("episode_dir")
    parser.add_argument("--segmented", help="default: <episode-dir>/segmented.yaml")
    parser.add_argument("--fragments", help="default: <episode-dir>/evidence/fragments")
    parser.add_argument("--mix", help="default: <episode-dir>/evidence/episodio-mezcla.wav")
    parser.add_argument("--out-dir", help="default: <episode-dir>/composition")
    parser.add_argument("--images-dir", help="default: <episode-dir>/images")
    parser.add_argument("--gsap", help="default: the narrator-intent-mini composition's inlined gsap")
    args = parser.parse_args()

    ep = Path(args.episode_dir).resolve()
    comp = Path(args.out_dir).resolve() if args.out_dir else ep / "composition"
    comp.mkdir(parents=True, exist_ok=True)
    segmented_path = Path(args.segmented) if args.segmented else ep / "segmented.yaml"
    fragments_dir = Path(args.fragments) if args.fragments else ep / "evidence" / "fragments"
    mix_path = Path(args.mix) if args.mix else ep / "evidence" / "episodio-mezcla.wav"
    images_dir = Path(args.images_dir) if args.images_dir else ep / "images"
    gsap_path = Path(args.gsap) if args.gsap else (
        ep.parents[0] / "narrator-intent-mini" / "composition" / "gsap.min.js")

    manifest = json.loads((fragments_dir / "manifest.json").read_text(encoding="utf-8"))
    lines = yaml.safe_load(segmented_path.read_text(encoding="utf-8"))["lines"]

    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        d = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, d, line["scene"]))
        t += d
    total = round(t, 3)

    scenes: list[dict] = []
    for start, dur, scene in spans:
        if scenes and scenes[-1]["scene"] == scene:
            scenes[-1]["duration"] += dur
        else:
            scenes.append({"scene": scene, "start": start, "duration": dur})
    if not scenes:
        raise SystemExit("no scenes: the fragments manifest / segmented lines are empty")

    visuals = scene_visuals(lines)
    assert [v["scene"] for v in visuals] == [s["scene"] for s in scenes], (visuals, scenes)
    for scene, visual in zip(scenes, visuals):
        scene.update(visual)
    collected_ticker = episode_ticker(scenes)

    clips: list[str] = []
    tweens: list[str] = []
    for i, s in enumerate(scenes, 1):
        src = images_dir / f"escena-{i}-{s['scene']}.png"
        if not src.is_file():
            raise SystemExit(f"missing still for scene {i} ({s['scene']}): {src}")
        shutil.copy2(src, comp / src.name)
        extended = s["duration"] + (FADE_S if i < len(scenes) else 0.0)
        clips.append(
            f'      <img id="esc{i}" class="clip escena" src="{src.name}" '
            f'data-start="{s["start"]:.3f}" data-duration="{extended:.3f}" data-track-index="{i - 1}" />'
        )
        s0, s1, x0, x1, y0, y1 = KEN_BURNS[(i - 1) % len(KEN_BURNS)]
        tweens.append(
            f'      tl.fromTo("#esc{i}", {{scale:{s0}, x:{x0}, y:{y0}}}, '
            f'{{scale:{s1}, x:{x1}, y:{y1}, duration:{extended:.3f}, ease:"none"}}, {s["start"]:.3f});'
        )
        # Crossfade: in over the first FADE_S of the scene (from black for the
        # first still), out over the FADE_S overlap past the scene end.
        fade_in_dur = 0.8 if i == 1 else FADE_S
        tweens.append(
            f'      tl.fromTo("#esc{i}", {{opacity:0}}, {{opacity:1, duration:{fade_in_dur}, ease:"none"}}, {s["start"]:.3f});'
        )
        if i < len(scenes):
            tweens.append(
                f'      tl.to("#esc{i}", {{opacity:0, duration:{FADE_S}, ease:"none"}}, '
                f'{s["start"] + s["duration"]:.3f});'
            )

        if s["banner"]:
            b = s["banner"]
            # Transient: in at +0.5 s, exit at +7.0 s, gone +7.6 s (a short
            # scene caps the exit so the card still shows and leaves inside it).
            b_exit = min(BANNER_EXIT_S, max(s["duration"] - BANNER_FADE_S - 0.4, 1.2))
            b_clip_dur = min(s["duration"], b_exit + BANNER_FADE_S + 0.2)
            clips.append(
                f'      <div id="banner{i}" class="clip banner" data-start="{s["start"]:.3f}" '
                f'data-duration="{b_clip_dur:.3f}" data-track-index="{20 + i}">\n'
                f'        <svg class="medallion" viewBox="0 0 128 64" width="128" height="64">'
                f'<ellipse cx="64" cy="32" rx="62" ry="29" fill="rgba(200,168,106,0.08)" stroke="#c8a86a" stroke-width="1.5"/>'
                f'<ellipse cx="64" cy="32" rx="54" ry="23" fill="none" stroke="#c8a86a" stroke-width="0.75" opacity="0.7"/>'
                f'<text x="64" y="37" text-anchor="middle" font-size="10" fill="#e8ddc9">{esc(b["date"])}</text></svg>\n'
                f'        <div class="banner-body"><div class="banner-date">{esc(b["date"])}</div>'
                f'<div class="banner-title">{esc(b["title"])}</div>'
                f'<div class="banner-key">{esc(b["key_point"])}</div></div>\n'
                f'      </div>'
            )
            tweens.append(
                f'      tl.fromTo("#banner{i}", {{opacity:0, y:16}}, '
                f'{{opacity:1, y:0, duration:{BANNER_FADE_S}, ease:"power2.out"}}, '
                f'{s["start"] + BANNER_IN_S:.3f});'
            )
            tweens.append(
                f'      tl.to("#banner{i}", {{opacity:0, y:12, duration:{BANNER_FADE_S}, ease:"power2.in"}}, '
                f'{s["start"] + b_exit:.3f});'
            )

        items = s["ticker"] or collected_ticker
        if items:
            # Burst only: opening 20 s, then 16 s at each scene transition,
            # scrolling at the v1 speed (50% per scene span) inside the burst.
            burst = min(TICKER_OPENING_S if i == 1 else TICKER_BURST_S, s["duration"])
            pct = -50.0 * burst / s["duration"] if s["duration"] else 0.0
            one_set = "".join(
                f'<span class="tick"><b>{esc(it["date"])}</b> {esc(it["text"])}</span>' for it in items
            )
            clips.append(
                f'      <div id="ticker{i}" class="clip ticker" data-start="{s["start"]:.3f}" '
                f'data-duration="{burst:.3f}" data-track-index="30">'
                f'<div class="ticker-track" id="ticker-track{i}">{one_set}{one_set}</div></div>'
            )
            tweens.append(
                f'      tl.fromTo("#ticker-track{i}", {{xPercent:0}}, '
                f'{{xPercent:{pct:.4f}, duration:{burst:.3f}, ease:"none"}}, {s["start"]:.3f});'
            )

    # Inline SVG overlay: corner marks + the timeline rule with one tick/dot
    # per scene boundary (positions are exact fractions of the manifest total).
    def rule_x(at: float) -> float:
        return 80 + 1120 * (at / total if total else 0.0)

    ticks = []
    for i, s in enumerate(scenes, 1):
        x = rule_x(s["start"])
        ticks.append(
            f'<line x1="{x:.1f}" y1="684" x2="{x:.1f}" y2="696" stroke="#c8a86a" stroke-width="1.5"/>'
            f'<circle cx="{x:.1f}" cy="690" r="3.5" fill="#c8a86a"/>'
            f'<text x="{x:.1f}" y="678" text-anchor="middle" font-size="11" fill="#c8a86a">{i}</text>'
        )
    end_x = rule_x(total)
    ticks.append(f'<line x1="{end_x:.1f}" y1="684" x2="{end_x:.1f}" y2="696" stroke="#c8a86a" stroke-width="1.5"/>')
    clips.append(
        f'      <div id="svg-overlay" class="clip" data-start="0" data-duration="{total}" data-track-index="40">'
        f'<svg viewBox="0 0 1280 720" width="1280" height="720">'
        f'<g id="tl-progress-group" opacity="0">'
        f'<line x1="80" y1="690" x2="1200" y2="690" stroke="#c8a86a" stroke-width="1" opacity="0.45"/></g>'
        f'<g id="tl-labels" opacity="0">'
        f'<g fill="none" stroke="#c8a86a" stroke-width="2" opacity="0.85">'
        f'<path d="M28 68 V28 H68"/><path d="M1212 28 H1252 V68"/>'
        f'<path d="M28 652 V692 H68"/><path d="M1212 692 H1252 V652"/></g>'
        f'{"".join(ticks)}</g></svg></div>'
    )
    # Labelled ticks, corner marks and the thin progress rule show only at
    # the opening / scene transitions (transient progress: no always-on
    # element; between windows the frame is still + narration only).
    for s in scenes:
        w_in = s["start"] + TIMELINE_IN_S
        exit_at = s["start"] + TIMELINE_EXIT_S
        tweens.append(
            f'      tl.fromTo("#tl-labels", {{opacity:0}}, '
            f'{{opacity:1, duration:0.6, ease:"none"}}, {w_in:.3f});')
        tweens.append(
            f'      tl.to("#tl-labels", {{opacity:0, duration:0.6, ease:"none"}}, {exit_at:.3f});')
        tweens.append(
            f'      tl.fromTo("#tl-progress-group", {{opacity:0}}, '
            f'{{opacity:1, duration:0.6, ease:"none"}}, {w_in:.3f});')
        tweens.append(
            f'      tl.to("#tl-progress-group", {{opacity:0, duration:0.6, ease:"none"}}, {exit_at:.3f});')

    # Early full-screen timeline takeover (generic): after the opening
    # burst, if the first scene is long enough, the still yields for 20 s
    # to a centered rule whose markers sit at their narration-time
    # fractions (labels = the writer's own scene names / banner titles).
    takeover = False
    first_banner = scenes[0].get("banner") if scenes else None
    if scenes and total > 300 and scenes[0]["duration"] > 48 and first_banner:
        tk0, tk_len = 24.0, 20.0
        tk1 = tk0 + tk_len
        markers_html = ""
        for k, s in enumerate(scenes):
            frac = s["start"] / total if total else 0.0
            left_pct = min(max(frac * 100.0, 4.0), 96.0)
            cap = (s.get("banner") or {}).get("title", "")
            markers_html += (
                f'<div class="take-marker" id="tltake-m{k}" style="left:{left_pct:.2f}%;opacity:0">'
                f'<div class="take-dot"></div><div class="take-year">{esc(s["scene"])}</div>'
                f'<div class="take-cap">{esc(cap)}</div></div>')
        clips.append(
            f'      <div id="tltake" class="clip takeover" style="opacity:0" data-start="{tk0:.3f}" '
            f'data-duration="{tk_len:.3f}" data-track-index="85">'
            f'<div class="take-stage">'
            f'<div class="take-kicker" id="tltake-kicker" style="opacity:0">{esc(first_banner["title"])}</div>'
            f'<div class="take-rulewrap"><div id="tltake-rule"></div>{markers_html}</div>'
            f'</div></div>')
        tweens.append(
            f'      tl.fromTo("#tltake", {{opacity:0}}, {{opacity:1, duration:1, ease:"none"}}, {tk0:.3f});')
        tweens.append(
            f'      tl.to("#tltake", {{opacity:0, duration:1, ease:"none"}}, {tk1 - 1:.3f});')
        tweens.append(
            f'      tl.to("#esc1", {{opacity:0, duration:1, ease:"none"}}, {tk0:.3f});')
        tweens.append(
            f'      tl.to("#esc1", {{opacity:1, duration:1, ease:"none"}}, {tk1 - 1:.3f});')
        tweens.append(
            f'      tl.fromTo("#tltake-kicker", {{opacity:0, y:16}}, '
            f'{{opacity:1, y:0, duration:0.8, ease:"power2.out"}}, {tk0 + 0.3:.3f});')
        draw_dur = tk_len - 5.0
        tweens.append(
            f'      tl.fromTo("#tltake-rule", {{scaleX:0}}, '
            f'{{scaleX:1, duration:{draw_dur}, ease:"none"}}, {tk0 + 1.0:.3f});')
        for k, s in enumerate(scenes):
            frac = s["start"] / total if total else 0.0
            tweens.append(
                f'      tl.fromTo("#tltake-m{k}", {{opacity:0, y:12}}, '
                f'{{opacity:1, y:0, duration:0.6, ease:"power2.out"}}, '
                f'{tk0 + 1.0 + frac * draw_dur:.3f});')
        takeover = True

    shutil.copy2(mix_path, comp / "mix.wav")
    shutil.copy2(gsap_path, comp / "gsap.min.js")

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
      .escena {{ position:absolute; inset:0; width:1280px; height:720px; object-fit:cover; }}
      .banner {{ position:absolute; left:64px; bottom:92px; width:800px; display:flex; gap:18px;
                 align-items:center; padding:18px 22px; background:rgba(12,10,8,0.84);
                 border-left:3px solid #c8a86a; }}
      .banner-date {{ font-family:Georgia, serif; font-size:14px; letter-spacing:3px;
                      text-transform:uppercase; color:#c8a86a; }}
      .banner-title {{ font-family:Georgia, serif; font-size:31px; line-height:1.15; color:#f0e6d2; margin-top:2px; }}
      .banner-key {{ font-family:Georgia, serif; font-style:italic; font-size:19px; color:#cdbfa4; margin-top:4px; }}
      .ticker {{ position:absolute; top:0; left:0; width:1280px; height:40px; overflow:hidden;
                 background:rgba(10,8,6,0.88); border-bottom:1px solid rgba(200,168,106,0.55);
                 display:flex; align-items:center; }}
      .ticker-track {{ width:max-content; display:flex; white-space:nowrap; }}
      .tick {{ margin-right:56px; font-family:Georgia, serif; font-size:17px; color:#ddd0b8; }}
      .tick b {{ color:#c8a86a; font-weight:normal; letter-spacing:1px; margin-right:10px; }}
      .takeover {{ position:absolute; inset:0; background:#0b0908; z-index:85;
                   display:flex; align-items:center; justify-content:center; }}
      .take-stage {{ width:1120px; text-align:center; }}
      .take-kicker {{ font-family:Georgia, serif; font-size:52px; letter-spacing:4px; color:#f0e6d2; }}
      .take-rulewrap {{ position:relative; height:210px; margin-top:56px; }}
      #tltake-rule {{ position:absolute; left:0; right:0; top:62px; height:3px; background:#c8a86a; transform-origin:left center; }}
      .take-marker {{ position:absolute; top:0; width:200px; margin-left:-100px; text-align:center; }}
      .take-dot {{ width:16px; height:16px; border-radius:50%; background:#c8a86a; margin:54px auto 16px; }}
      .take-year {{ font-family:Georgia, serif; font-size:30px; letter-spacing:2px; color:#e8ddc9; }}
      .take-cap {{ font-family:Georgia, serif; font-style:italic; font-size:17px; color:#cdbfa4; margin-top:8px; line-height:1.35; }}
      #svg-overlay {{ position:absolute; inset:0; pointer-events:none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1280" data-height="720">
{chr(10).join(clips)}
      <audio id="a-roll-audio" src="mix.wav" data-start="0" data-duration="{total}" data-track-index="50" data-volume="1"></audio>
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
    (comp / "index.html").write_text(html_doc, encoding="utf-8")
    (comp / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2) + "\n", encoding="utf-8")
    (comp / "package.json").write_text(json.dumps({
        "name": ep.name, "private": True, "type": "module",
        "scripts": {"check": "npx --yes hyperframes@0.9.104 check",
                    "render": "npx --yes hyperframes@0.9.104 render"}}, indent=2) + "\n", encoding="utf-8")
    print(f"composition: total={total}s scenes={[(s['scene'], round(s['start'], 3), round(s['duration'], 3)) for s in scenes]} "
          f"banners={[bool(s['banner']) for s in scenes]} ticker_items={len(collected_ticker)} takeover={takeover} out={comp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

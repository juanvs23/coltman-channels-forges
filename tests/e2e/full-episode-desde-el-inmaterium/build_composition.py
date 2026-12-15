#!/usr/bin/env python3
"""Build a HyperFrames composition from a fragments manifest (T8).

Scene spans are the manifest's exact line spans (duration_s +
pause_after_ms) summed per scene —never guessed. Usage:
  python3 build_composition.py <episode-dir>
Reads <episode-dir>/segmented.yaml + evidence/fragments/manifest.json +
evidence/episodio-mezcla.wav; writes <episode-dir>/composition/index.html
(+ hyperframes.json/package.json, image and mix copies, inlined gsap).
"""

import json
import shutil
import sys
from pathlib import Path

import yaml

SCENE_ORDER = ["hook", "context", "escalation", "reveal", "closure"]


def main() -> int:
    ep = Path(sys.argv[1]).resolve()
    comp = ep / "composition"
    comp.mkdir(exist_ok=True)
    manifest = json.loads((ep / "evidence" / "fragments" / "manifest.json").read_text())
    lines = yaml.safe_load((ep / "segmented.yaml").read_text(encoding="utf-8"))["lines"]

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
    assert [s["scene"] for s in scenes] == SCENE_ORDER, scenes

    imgs = []
    for i, s in enumerate(scenes, 1):
        src = ep / "images" / f"escena-{i}-{s['scene']}.png"
        shutil.copy2(src, comp / src.name)
        imgs.append(
            f'      <img id="esc{i}" class="clip escena" src="{src.name}" '
            f'data-start="{s["start"]:.3f}" data-duration="{s["duration"]:.3f}" data-track-index="0" />'
        )
    shutil.copy2(ep / "evidence" / "episodio-mezcla.wav", comp / "mix.wav")
    mini_gsap = ep.parents[0] / "narrator-intent-mini" / "composition" / "gsap.min.js"
    shutil.copy2(mini_gsap, comp / "gsap.min.js")

    html = f"""<!doctype html>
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
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1280" data-height="720">
{chr(10).join(imgs)}
      <audio id="a-roll-audio" src="mix.wav" data-start="0" data-duration="{total}" data-track-index="2" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
    (comp / "index.html").write_text(html, encoding="utf-8")
    (comp / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2) + "\n", encoding="utf-8")
    (comp / "package.json").write_text(json.dumps({
        "name": ep.name, "private": True, "type": "module",
        "scripts": {"check": "npx --yes hyperframes@0.9.104 check",
                    "render": "npx --yes hyperframes@0.9.104 render"}}, indent=2) + "\n", encoding="utf-8")
    print(f"composition: total={total}s scenes={[(s['scene'], round(s['start'],3), round(s['duration'],3)) for s in scenes]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

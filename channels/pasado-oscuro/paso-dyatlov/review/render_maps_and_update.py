#!/usr/bin/env python3
"""Render the 4 SVG+HTML forensic maps to 1920x1080 PNG plates and update FableCut (no subtitles)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

EP = Path("/mnt/1TB/IA/video-channels/channel-studio/channels/pasado-oscuro/paso-dyatlov")
PREVIEW = EP / "composition" / "maps" / "preview.html"
OUT_DIR = EP / "composition" / "maps" / "plates"
REVIEW = EP / "review"
MEDIA = REVIEW / "media"

MAPS = [
    (0, "map-01-ruta-urales.png", 215.0, 42.0, "MAPA 1 · Ruta Sverdlovsk → Urales"),
    (1, "map-02-corte-ladera.png", 610.0, 45.0, "DIAGRAMA 2 · Corte de la ladera este"),
    (2, "map-03-plano-forense.png", 935.0, 58.0, "MAPA 3 · Plano forense (1.5 km · 4 puntos)"),
    (3, "map-04-hipotesis-losa.png", 1150.0, 48.0, "DIAGRAMA 4 · Onda expansiva vs. losa"),
]

BASE_PROPS = {
    "x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1, "volume": 1, "pan": 0,
    "anchorX": 0, "anchorY": 0, "trimStart": 0, "trimEnd": 100, "trimOffset": 0,
    "autoOrient": False, "pathOffset": 0, "pathAlign": "start", "motionBlur": 0,
    "motionBlurSamples": 8, "gain": 0, "channelMode": "stereo", "duck": 0, "speed": 1,
    "brightness": 100, "contrast": 100, "saturation": 100, "hue": 0, "blur": 0,
    "grayscale": 0, "sepia": 0, "invert": 0, "temperature": 0, "tint": 0, "vignette": 0,
    "filterPreset": "none", "fit": "cover", "cropL": 0, "cropT": 0, "cropR": 0, "cropB": 0,
    "flipH": False, "flipV": False, "cornerRadius": 0, "blend": "normal", "chromaKey": "",
    "chromaTolerance": 26, "chromaSoftness": 12, "bgRemove": False, "shake": 0,
    "shakeSpeed": 8, "rgbSplit": 0, "grain": 0, "text": "Title", "fontSize": 72,
    "color": "#ffffff", "color2": "", "font": "Segoe UI", "bold": True, "italic": False,
    "weight": 0, "align": "center", "letterSpacing": 0, "lineHeight": 1.2,
    "uppercase": False, "textShadow": 12, "glow": 0, "glowColor": "", "textAnim": "none",
    "wordRate": 0.15, "direction": "auto", "highlightColor": "#ffd166", "count": 0,
    "countDecimals": 0, "countSeparator": "", "strokeWidth": 0, "strokeColor": "#000000",
    "bgColor": "#000000", "bgOpacity": 0, "bgShape": "lines", "boxW": 0, "boxH": 0,
    "boxFit": False, "vAlign": "middle",
}


def render_plate(scene_idx: int, out_png: Path) -> None:
    src_html = PREVIEW.read_text(encoding="utf-8")
    # Build single-scene full-bleed 1920x1080 HTML (hide header/tabs/dock)
    override_css = """
    <style>
      body { padding: 0 !important; margin: 0 !important; overflow: hidden !important; background: #0c0f13 !important; }
      header, .tabs, .dock { display: none !important; }
      .stage-wrap { max-width: none !important; width: 1920px !important; height: 1080px !important; border: none !important; border-radius: 0 !important; box-shadow: none !important; }
      .scene { display: none !important; }
      #scene-IDX { display: block !important; }
    </style>
    """.replace("IDX", str(scene_idx))
    tmp_html = OUT_DIR / f"_tmp_scene_{scene_idx}.html"
    tmp_html.write_text(src_html.replace("</head>", override_css + "\n</head>"), encoding="utf-8")

    subprocess.run([
        "/usr/bin/google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--window-size=1920,1080",
        f"--screenshot={out_png}",
        f"file://{tmp_html}",
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tmp_html.unlink(missing_ok=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)

    for idx, fname, _, _, _ in MAPS:
        out_png = OUT_DIR / fname
        render_plate(idx, out_png)
        print(f"RENDERED {fname} ({out_png.stat().st_size/1024:.0f} KB)")

    proj_path = REVIEW / "project.json"
    proj = json.loads(proj_path.read_text(encoding="utf-8"))

    # 1. Remove ALL V2 subtitle clips (c_cap_*)
    before = len(proj["clips"])
    proj["clips"] = [c for c in proj["clips"] if not (c.get("track") == "V2" and c.get("kind") == "text")]
    removed_caps = before - len(proj["clips"])

    # 2. Remove any previous map clips/media if re-running
    proj["clips"] = [c for c in proj["clips"] if not c.get("id", "").startswith("c_map_")]
    proj["media"] = [m for m in proj["media"] if not m.get("id", "").startswith("m_map_")]

    # 3. Link plates and place on V2
    for idx, fname, start, dur, label in MAPS:
        src = OUT_DIR / fname
        dst = MEDIA / fname
        if dst.exists():
            dst.unlink()
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)
        mid = f"m_map_{idx:02d}"
        proj["media"].append({
            "id": mid, "name": fname, "kind": "image", "src": f"/media/{fname}",
            "duration": dur, "folderId": None, "size": dst.stat().st_size,
        })
        proj["clips"].append({
            "id": f"c_map_{idx:02d}", "mediaId": mid, "kind": "image", "track": "V2",
            "start": start, "in": 0, "duration": dur, "name": label,
            "props": {**BASE_PROPS, "fit": "cover", "opacity": 0.96},
        })

    proj["revision"] = int(proj.get("revision", 1)) + 1
    proj_path.write_text(json.dumps(proj, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK project.json rev={proj['revision']} | removed_subtitles={removed_caps} | added_maps={len(MAPS)} | total_clips={len(proj['clips'])}")


if __name__ == "__main__":
    main()

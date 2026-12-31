#!/usr/bin/env python3
"""Build the 3 vertical 9:16 (1080×1920) v3 shorts for La Peste Negra remake.

Uses:
  - Intact audio cuts: ../../shorts/audio/short-{1,2,3}-mix.wav
  - NEW images ONLY: ../images/line-XXX.(jpg|png) (never old images/)
  - Exact same brand.yaml v3 tokens via ../composition/v3_components.py
  - Real Natural Earth coastlines for vertical route strips in Shorts 1 & 2
  - 9:16 safe zones (top >= 160px clear, bottom >= 340px clear for Shorts UI)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REMAKE = HERE.parent
EP = REMAKE.parent
CHANNEL = EP.parent

sys.path.insert(0, str(REMAKE / "composition"))
import v3_components as v3  # noqa: E402

FADE_S = 0.45

SHORTS_SPEC = [
    {
        "n": 1,
        "lines": (1, 6),  # 1-based inclusive
        "light": "leyenda",
        "eyebrow": "§ Mesina · Octubre 1347",
        "hook_title": "El barco que trajo la muerte",
        "hook_sub": "Tres galeras llegan sin soldados",
        "route": {
            "line_idx": 3,  # L004 (0-based inside short)
            "eyebrow": "Recorte · Ruta desde Mesina",
            "title": "Hacia el Mediterráneo",
            "viewbox": (-390, -20, 760, 440),
            "routes": [
                {"points": [(15.55, 38.19), (8.95, 44.41)], "color": v3.PALETTE["slate"]},
                {"points": [(15.55, 38.19), (5.37, 43.30)], "color": v3.PALETTE["slate"], "dashed": True},
            ],
            "ports": [
                {"name": "MESINA", "lon": 15.55, "lat": 38.19, "anchor": "start", "dy": -14},
                {"name": "GÉNOVA", "lon": 8.95, "lat": 44.41, "anchor": "start", "dy": -12},
                {"name": "MARSELLA", "lon": 5.37, "lat": 43.30, "anchor": "end", "dy": -14},
            ],
        },
        "cta_label": "Expediente completo",
        "cta_line": "La historia entera está en el canal",
        "cta_sub": "Video relacionado abajo ↓",
        "emblem": "leyenda",
    },
    {
        "n": 2,
        "lines": (71, 76),
        "light": "registro",
        "eyebrow": "§ Génova · Diciembre 1347",
        "hook_title": "Cerraron las puertas... igual entró",
        "hook_sub": "Flechas de fuego y un desvío fatal",
        "route": {
            "line_idx": 3,  # L074
            "eyebrow": "Recorte · El desvío",
            "title": "Génova → Marsella → Aviñón",
            "viewbox": (-390, -20, 760, 440),
            "routes": [
                {"points": [(15.55, 38.19), (9.1, 42.1), (8.95, 44.41)], "color": v3.PALETTE["slate"]},
                {"points": [(8.95, 44.41), (5.37, 43.30), (4.81, 43.95)], "color": v3.PALETTE["blood"], "dashed": True},
            ],
            "ports": [
                {"name": "MESINA", "lon": 15.55, "lat": 38.19, "anchor": "start", "dy": -14},
                {"name": "GÉNOVA", "lon": 8.95, "lat": 44.41, "anchor": "start", "dy": -12},
                {"name": "MARSELLA", "lon": 5.37, "lat": 43.30, "anchor": "end", "dy": -14},
            ],
        },
        "cta_label": "Expediente completo",
        "cta_line": "Sigue el mapa en el documental",
        "cta_sub": "Video relacionado abajo ↓",
        "emblem": "guerra",
    },
    {
        "n": 3,
        "lines": (95, 100),
        "light": "leyenda",
        "eyebrow": "§ Florencia · 1348",
        "hook_title": "Abandonaron a los suyos",
        "hook_sub": "Lo que vio Giovanni Boccaccio",
        "route": None,
        "cta_label": "Expediente completo",
        "cta_line": "El relato entero está en el canal",
        "cta_sub": "Video relacionado abajo ↓",
        "emblem": "leyenda",
    },
]


def grey_png(path: Path, w: int = 1280, h: int = 720, rgb: tuple[int, int, int] = (30, 34, 38)) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    row = bytes(rgb) * w
    raw = b"".join(b"\x00" + row for _ in range(h))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    path.write_bytes(png)


def hardlink_or_copy(src: Path, dst: Path) -> None:
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def probe_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return round(float(r.stdout.strip()), 3)


def chunk_caption(text: str, max_chars: int = 44) -> list[str]:
    words = text.split()
    out, cur, cl = [], [], 0
    for w in words:
        if cur and cl + 1 + len(w) > max_chars:
            out.append(" ".join(cur))
            cur, cl = [w], len(w)
        else:
            cur.append(w)
            cl += len(w) + (1 if len(cur) > 1 else 0)
    if cur:
        out.append(" ".join(cur))
    return out


def vertical_css() -> str:
    base = v3.base_css(1080, 1920)
    extra = """
/* 9:16 Vertical Shorts v3 overrides (safe zone: top>=170px, bottom>=350px) */
.v-hook-wrap {
  position: absolute;
  left: 72px;
  right: 124px;
  top: 300px;
  padding: 26px 32px 24px;
  color: var(--ink);
  border: 2px solid rgba(20, 17, 12, 0.36);
  box-shadow: 0 4px 0 rgba(20, 17, 12, 0.14), 12px 16px 0 rgba(10, 8, 6, 0.38);
  transform: rotate(-1.0deg);
  text-align: center;
}
.v-hook-eyebrow { font-family: 'Special Elite', monospace; font-size: 22px; letter-spacing: 0.18em; text-transform: uppercase; margin-bottom: 10px; position: relative; z-index: 3; }
.v-hook-title { font-family: 'Cormorant Garamond', serif; font-weight: 700; font-size: 64px; line-height: 0.98; color: var(--ink); position: relative; z-index: 3; }
.v-hook-sub { font-family: 'Cormorant Garamond', serif; font-style: italic; font-weight: 500; font-size: 32px; color: var(--ink-soft); margin-top: 10px; position: relative; z-index: 3; }

.v-route-wrap {
  position: absolute;
  left: 64px;
  right: 124px;
  top: 310px;
  height: 520px;
  padding: 22px 24px;
  border: 2px solid rgba(20, 17, 12, 0.34);
  box-shadow: 0 4px 0 rgba(20, 17, 12, 0.14), 12px 14px 0 rgba(10, 8, 6, 0.36);
  transform: rotate(0.7deg);
}
.v-route-eyebrow { font-family: 'Special Elite', monospace; font-size: 19px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--slate); position: relative; z-index: 3; }
.v-route-title { font-family: 'Cormorant Garamond', serif; font-weight: 600; font-size: 46px; line-height: 1.04; color: var(--ink); margin: 4px 0 14px; position: relative; z-index: 3; }

.v-cta-wrap {
  position: absolute;
  left: 72px;
  right: 132px;
  bottom: 510px;
  padding: 26px 34px 26px 136px;
  border: 2px solid rgba(20, 17, 12, 0.36);
  box-shadow: 0 4px 0 rgba(20, 17, 12, 0.14), 12px 16px 0 rgba(10, 8, 6, 0.40);
  transform: rotate(-0.8deg);
}
.v-cta-ribbon { position: absolute; right: 34px; top: -18px; width: 28px; height: 68px; clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 78%, 0 100%); z-index: 7; }
.v-cta-emblem { position: absolute; left: -18px; top: 50%; width: 122px; height: 122px; margin-top: -61px; background: var(--paper); padding: 6px; border: 2px solid rgba(20,17,12,0.55); box-shadow: 5px 6px 0 rgba(10,8,6,0.28); transform: rotate(-3.2deg); z-index: 6; }
.v-cta-emblem img { width: 100%; height: 100%; object-fit: cover; display: block; }
.v-cta-label { font-family: 'Special Elite', monospace; font-size: 20px; letter-spacing: 0.18em; text-transform: uppercase; margin-bottom: 6px; position: relative; z-index: 3; }
.v-cta-line { font-family: 'Cormorant Garamond', serif; font-weight: 700; font-size: 46px; line-height: 1.04; color: var(--ink); position: relative; z-index: 3; }
.v-cta-sub { font-family: 'Special Elite', monospace; font-size: 21px; color: var(--ink-soft); margin-top: 8px; position: relative; z-index: 3; }

.v-caption-box {
  position: absolute;
  left: 72px;
  right: 132px;
  bottom: 485px;
  text-align: center;
  font-family: 'Cormorant Garamond', serif;
  font-weight: 700;
  font-size: 52px;
  line-height: 1.16;
  color: var(--caption);
  text-shadow: 0 3px 5px rgba(0,0,0,0.98), 0 0 22px rgba(0,0,0,0.88);
}
"""
    return base + extra


def build_one(spec: dict, plan: dict, manifest: list, lines: list, allow_missing: bool) -> dict:
    n = spec["n"]
    sdir = HERE / f"composition-short-{n}"
    assets = sdir / "assets"
    for sub in ("fonts", "logos", "images"):
        (assets / sub).mkdir(parents=True, exist_ok=True)

    # Copy fonts & emblems
    fonts_src = CHANNEL / "branding" / "fonts"
    for fp in fonts_src.iterdir():
        if fp.is_file():
            shutil.copy2(fp, assets / "fonts" / fp.name)
    for lp in (CHANNEL / "branding" / "logos").glob("emblema-*.jpg"):
        shutil.copy2(lp, assets / "logos" / lp.name)
    shutil.copy2(REMAKE / "samples" / "gsap.min.js", sdir / "gsap.min.js")

    audio_src = EP / "shorts" / "audio" / f"short-{n}-mix.wav"
    hardlink_or_copy(audio_src, assets / "mix.wav")
    total_dur = probe_duration(audio_src)

    # Map line -> image entry
    line_to_img: dict[int, dict] = {}
    for img in plan["images"]:
        for ln in img["covers_lines"]:
            line_to_img[ln] = img

    l_start, l_end = spec["lines"]
    spans: list[tuple[float, float]] = []
    t = 0.0
    for idx in range(l_start - 1, l_end):
        f = manifest[idx]
        d = f["duration_s"] + f["pause_after_ms"] / 1000.0
        spans.append((round(t, 3), round(d, 3)))
        t += d
    total_dur = max(total_dur, round(t, 3))

    scene_parts: list[str] = []
    js_lines: list[str] = []
    missing = 0
    for off, ln_num in enumerate(range(l_start, l_end + 1)):
        st, du = spans[off]
        img_info = line_to_img.get(ln_num) or plan["images"][0]
        src_jpg = REMAKE / "images" / f"{img_info['id']}.jpg"
        src_png = REMAKE / "images" / f"{img_info['id']}.png"
        found = next((p for p in (src_jpg, src_png) if p.exists() and p.stat().st_size > 0), None)
        if found is not None:
            dst = assets / "images" / f"{img_info['id']}{found.suffix}"
            hardlink_or_copy(found, dst)
            img_rel = f"assets/images/{img_info['id']}{found.suffix}"
        elif allow_missing:
            dst = assets / "images" / f"{img_info['id']}.png"
            grey_png(dst)
            img_rel = f"assets/images/{img_info['id']}.png"
            missing += 1
        else:
            raise SystemExit(f"Short {n}: missing {img_info['id']} (wait for R4 or pass --allow-missing)")

        clip_du = du + (FADE_S if off < len(spans) - 1 else 0.0)
        # Alternate gentle vertical-safe drift/zoom (center vertical third!)
        if off % 2 == 0:
            sf, st_s, xf, xt = 1.06, 1.15, -14, 14
        else:
            sf, st_s, xf, xt = 1.15, 1.06, 14, -14
        scene_parts.append(
            f'  <div id="sbg-{off}" class="clip scene-clip" data-start="{st:.3f}" data-duration="{clip_du:.3f}" data-track-index="0">\n'
            f'    <img id="simg-{off}" class="scene-img" src="{img_rel}" alt="" />\n'
            f'  </div>'
        )
        if off > 0:
            js_lines.append(f"tl.fromTo('#simg-{off}', {{opacity:0}}, {{opacity:1, duration:{FADE_S:.2f}, ease:'power1.inOut'}}, {st:.3f});")
        js_lines.append(f"tl.fromTo('#simg-{off}', {{scale:{sf}, x:{xf}}}, {{scale:{st_s}, x:{xt}, duration:{clip_du:.3f}, ease:'none'}}, {st:.3f});")

    stock = f"stock-{spec['light']}"
    overlays: list[str] = []

    # 1. Opening Hook card (0.0 -> 3.0 s; payoff right in first frames!)
    hook_dur = min(3.4, spans[0][1] - 0.5)
    overlays.append(f"""
  <div id="v-hook" class="clip" style="z-index:20;" data-start="0.000" data-duration="{hook_dur:.3f}" data-track-index="1">
    <div id="v-hook-card" class="v-hook-wrap grain torn-strip {stock}">
      <div class="tape tape-tl"></div>
      <div class="tape tape-tr"></div>
      <div class="v-hook-eyebrow accent-text">{v3.esc(spec['eyebrow'])}</div>
      <div class="v-hook-title">{v3.esc(spec['hook_title'])}</div>
      <div class="v-hook-sub">{v3.esc(spec['hook_sub'])}</div>
    </div>
  </div>""")
    js_lines.extend([
        "tl.fromTo('#v-hook-card', {y:-26, rotation:-2.2, opacity:0}, {y:0, rotation:-1.0, opacity:1, duration:0.24, ease:'power2.out'}, 0.0);",
        f"tl.to('#v-hook-card', {{y:-18, opacity:0, duration:0.24, ease:'power2.in'}}, {hook_dur - 0.26:.3f});",
    ])

    # 2. Optional vertical route card (Shorts 1 & 2)
    if spec["route"]:
        rt = spec["route"]
        rs, rd = spans[rt["line_idx"]]
        r_dur = min(6.2, rd - 0.4)
        vx, vy, vw, vh = rt["viewbox"]
        land_svg = v3.load_land_polygons()
        rt_paths = []
        for r_i, r_item in enumerate(rt["routes"]):
            d_str, length = v3._svg_route_d(r_item["points"])
            dash = 'stroke-dasharray="14 10"' if r_item.get("dashed") else f'stroke-dasharray="{length}" stroke-dashoffset="{length}"'
            rt_paths.append(
                f'<path id="vrt-{r_i}" d="{d_str}" fill="none" stroke="{r_item["color"]}" stroke-width="5.5" '
                f'stroke-linecap="round" stroke-linejoin="round" {dash} {"opacity=\"0\"" if r_item.get("dashed") else ""} />'
            )
            if r_item.get("dashed"):
                js_lines.append(f"tl.to('#vrt-{r_i}', {{opacity:0.9, duration:0.45}}, {rs + 0.8:.3f});")
            else:
                js_lines.append(f"tl.to('#vrt-{r_i}', {{strokeDashoffset:0, duration:1.8, ease:'power1.inOut'}}, {rs + 0.45:.3f});")
        pt_svg = []
        for p_i, pt in enumerate(rt["ports"]):
            px, py = v3.lonlat_to_xy(pt["lon"], pt["lat"])
            dx = 16 if pt["anchor"] == "start" else -16
            dy = pt.get("dy", -12)
            pt_svg.append(
                f'<g id="vpt-{p_i}" opacity="0"><circle cx="{px}" cy="{py}" r="8" fill="{v3.PALETTE["ink"]}"/>'
                f'<text x="{px+dx}" y="{py+dy}" text-anchor="{pt["anchor"]}" font-family="\'Special Elite\', monospace" font-size="24" fill="{v3.PALETTE["ink"]}">{v3.esc(pt["name"])}</text></g>'
            )
            js_lines.append(f"tl.to('#vpt-{p_i}', {{opacity:1, duration:0.16}}, {rs + 0.55 + p_i*0.5:.3f});")
        overlays.append(f"""
  <div id="v-route" class="clip" style="z-index:18;" data-start="{rs:.3f}" data-duration="{r_dur:.3f}" data-track-index="2">
    <div id="v-route-card" class="v-route-wrap grain torn-strip stock-registro">
      <div class="tape tape-tl"></div>
      <div class="tape tape-tr"></div>
      <div class="v-route-eyebrow">{v3.esc(rt['eyebrow'])}</div>
      <div class="v-route-title">{v3.esc(rt['title'])}</div>
      <div style="position:relative;width:100%;height:386px;border:1.5px solid rgba(20,17,12,0.28);overflow:hidden;background:{v3.PALETTE['paper_cool_shade']};z-index:3;">
        <svg viewBox="{vx} {vy} {vw} {vh}" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" style="display:block;">
          <rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{v3.PALETTE['paper_cool_shade']}"/>
          {land_svg}
          {''.join(rt_paths)}
          {''.join(pt_svg)}
        </svg>
      </div>
    </div>
  </div>""")
        js_lines.extend([
            f"tl.fromTo('#v-route-card', {{y:26, opacity:0}}, {{y:0, opacity:1, duration:0.28, ease:'power2.out'}}, {rs:.3f});",
            f"tl.to('#v-route-card', {{y:-16, opacity:0, duration:0.24, ease:'power2.in'}}, {rs + r_dur - 0.26:.3f});",
        ])

    # 3. Closing CTA marcapáginas (last 5.4 s; captions stop before CTA!)
    cta_dur = 5.4
    cta_start = round(total_dur - cta_dur, 3)
    emblem_src = v3.EMBLEMS.get(spec["emblem"], v3.EMBLEMS["default"])
    overlays.append(f"""
  <div id="v-cta" class="clip" style="z-index:22;" data-start="{cta_start:.3f}" data-duration="{cta_dur:.3f}" data-track-index="3">
    <div id="v-cta-card" class="v-cta-wrap grain torn-strip {stock}">
      <div class="v-cta-ribbon accent-bg"></div>
      <div class="tape tape-tl"></div>
      <div class="v-cta-emblem"><img src="{v3.esc(emblem_src)}" alt="" /></div>
      <div class="v-cta-label accent-text">{v3.esc(spec['cta_label'])}</div>
      <div class="v-cta-line">{v3.esc(spec['cta_line'])}</div>
      <div class="v-cta-sub">{v3.esc(spec['cta_sub'])}</div>
    </div>
  </div>""")
    js_lines.extend([
        f"tl.fromTo('#v-cta-card', {{x:36, opacity:0}}, {{x:0, opacity:1, duration:0.28, ease:'power2.out'}}, {cta_start:.3f});",
    ])

    # 4. Captions (above CTA zone, ending cleanly before closing CTA!)
    cap_parts: list[str] = []
    for off, ln_num in enumerate(range(l_start, l_end + 1)):
        st, _ = spans[off]
        speech_s = manifest[ln_num - 1]["duration_s"]
        chunks = chunk_caption(lines[ln_num - 1]["text"], max_chars=42)
        tot_c = max(1, sum(len(c) for c in chunks))
        ct = st
        for c_i, ch in enumerate(chunks):
            cd = max(0.7, speech_s * (len(ch) / tot_c))
            if ct >= cta_start - 0.15:
                break
            if ct + cd > cta_start - 0.1:
                cd = max(0.35, cta_start - 0.1 - ct)
            cap_parts.append(
                f'  <div id="vc-{off}-{c_i}" class="clip" style="z-index:25;" data-start="{ct:.3f}" data-duration="{cd:.3f}" data-track-index="4">'
                f'<div class="v-caption-box">{v3.esc(ch)}</div></div>'
            )
            ct += cd

    doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>La Peste Negra — Short {n} v3</title>
<script src="gsap.min.js"></script>
<style>{vertical_css()}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.3f}" data-width="1080" data-height="1920">
  <audio id="short-mix" src="assets/mix.wav" data-start="0" data-duration="{total_dur:.3f}" data-volume="1.0"></audio>
{chr(10).join(scene_parts)}
  <div class="clip scrim-vignette" data-start="0" data-duration="{total_dur:.3f}" data-track-index="0"></div>
  <div class="clip scrim-bottom" data-start="0" data-duration="{total_dur:.3f}" data-track-index="0"></div>
{chr(10).join(overlays)}
{chr(10).join(cap_parts)}
</div>
<script>
  (function() {{
    const tl = gsap.timeline({{ paused: true }});
    {chr(10) + "    ".join(js_lines)}
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  }})();
</script>
</body>
</html>
"""
    (sdir / "index.html").write_text(doc, encoding="utf-8")
    (sdir / "hyperframes.json").write_text(
        json.dumps({"entry": "index.html", "width": 1080, "height": 1920, "fps": 30}, indent=2) + "\n",
        encoding="utf-8",
    )
    (sdir / "package.json").write_text(
        json.dumps({"name": f"peste-negra-short-{n}-v3", "private": True, "version": "3.0.0"}, indent=2) + "\n",
        encoding="utf-8",
    )
    return {"short": n, "duration_s": total_dur, "missing_images": missing}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--allow-missing", action="store_true")
    args = ap.parse_args()

    plan = json.loads((REMAKE / "image-plan.json").read_text(encoding="utf-8"))
    manifest = json.loads((EP / "fragments" / "manifest.json").read_text(encoding="utf-8"))["fragments"]
    lines = yaml.safe_load((EP / "segmented-capitulo.yaml").read_text(encoding="utf-8"))["lines"]

    for spec in SHORTS_SPEC:
        res = build_one(spec, plan, manifest, lines, args.allow_missing)
        print(f"OK short-{res['short']} v3 duration={res['duration_s']:.2f}s placeholders={res['missing_images']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

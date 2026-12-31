#!/usr/bin/env python3
"""Build La Peste Negra remake v3 HyperFrames composition (1280×720, hybrid plan).

Reads:
  - ../segmented-capitulo.yaml (228 lines)
  - ../fragments/manifest.json (exact ms timings)
  - ../peste-musica.wav (intact audio mix: narration + music)
  - ../remake-v3/image-plan.json (92 unique generated scenes + 16 HTML plates)
  - ../remake-v3/images/line-XXX.(jpg|png) (NEW images only — never old images/)
  - ../../branding/brand.yaml v3 tokens via v3_components.py

Writes:
  - index.html, hyperframes.json, package.json, text-window-audit.json
  - assets/{fonts,logos,images,mix.wav} (hardlinks for audio/images; zero disk waste)
"""

from __future__ import annotations

import argparse
import json
import os
import re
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
ROOT = next(p for p in (EP, *EP.parents) if (p / "AGENTS.md").is_file())

sys.path.insert(0, str(HERE))
import v3_components as v3  # noqa: E402

FADE_S = 0.55

# Motion presets derived from cinematography-director virtual_camera_motion
MOTION_PRESETS = [
    (1.04, 1.13, 0, 0, 0, 0),          # slow push-in
    (1.13, 1.04, 0, 0, 0, 0),          # slow pull-back
    (1.11, 1.11, -18, 18, 0, 0),       # horizontal drift right
    (1.11, 1.11, 18, -18, 0, 0),       # horizontal drift left
    (1.10, 1.10, 0, 0, -10, 10),       # gentle tilt drift down
    (1.08, 1.14, -10, 8, -4, 4),       # diagonal push-in
]

# Theme emblems (by block content — never by era!)
def pick_emblem(title: str) -> str:
    low = title.lower()
    if any(k in low for k in ("asedio", "rebelion", "rechaz", "cerco", "flagel")):
        return "guerra"
    if any(k in low for k in ("culpable", "milan", "milán", "veneno", "pozo")):
        return "crimen"
    if any(k in low for k in ("saldo", "enemigo", "estatuto", "cuarentena", "registro", "mundo")):
        return "archivo"
    if any(k in low for k in ("danza", "juicio", "fantasma", "mesina", "boccaccio")):
        return "leyenda"
    return "default"


def grey_png(path: Path, w: int = 1280, h: int = 720, rgb: tuple[int, int, int] = (34, 38, 42)) -> None:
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


def chunk_caption_text(text: str, max_chars: int = 76) -> list[str]:
    """Split a narration line into concise subtitle phrases for comfortable reading."""
    words = text.split()
    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for w in words:
        if cur and cur_len + 1 + len(w) > max_chars:
            chunks.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += len(w) + (1 if len(cur) > 1 else 0)
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def motion_for_index(idx: int, camera_note: str) -> tuple[float, float, float, float, float, float]:
    low = camera_note.lower()
    if "pull-back" in low or "withdraw" in low:
        return MOTION_PRESETS[1]
    if "pan right" in low or "left-to-right" in low:
        return MOTION_PRESETS[2]
    if "drift" in low and idx % 2 == 1:
        return MOTION_PRESETS[3]
    if "tilt" in low:
        return MOTION_PRESETS[4]
    if "push-in" in low:
        return MOTION_PRESETS[0] if idx % 2 == 0 else MOTION_PRESETS[5]
    return MOTION_PRESETS[idx % len(MOTION_PRESETS)]


def check_non_overlap(windows: list[dict], label: str) -> None:
    """Fail build if any two dominant text windows overlap."""
    ordered = sorted(windows, key=lambda w: w["start"])
    overlaps = []
    for a, b in zip(ordered, ordered[1:]):
        if a["end"] > b["start"] + 0.001:
            overlaps.append((a["id"], round(a["start"], 2), round(a["end"], 2), b["id"], round(b["start"], 2), round(b["end"], 2)))
    if overlaps:
        msg = "\n".join(f"  OVERLAP {label}: {o}" for o in overlaps)
        raise SystemExit(f"TEXT EXCLUSIVITY VIOLATION:\n{msg}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--allow-missing", action="store_true", help="fill missing generated images with dark slate placeholders for QA preview")
    args = ap.parse_args()

    plan = json.loads((REMAKE / "image-plan.json").read_text(encoding="utf-8"))
    manifest = json.loads((EP / "fragments" / "manifest.json").read_text(encoding="utf-8"))["fragments"]
    lines = yaml.safe_load((EP / "segmented-capitulo.yaml").read_text(encoding="utf-8"))["lines"]
    assert len(manifest) == len(lines) == 228

    # Exact per-line spans from manifest
    spans: list[tuple[float, float]] = []
    t = 0.0
    for f in manifest:
        d = f["duration_s"] + f["pause_after_ms"] / 1000.0
        spans.append((round(t, 3), round(d, 3)))
        t += d
    audio_path = EP / "peste-musica.wav"
    total_dur = max(round(t, 3), probe_duration(audio_path))

    # Prepare assets/ inside composition/
    assets = HERE / "assets"
    fonts_dst = assets / "fonts"
    logos_dst = assets / "logos"
    imgs_dst = assets / "images"
    for d in (fonts_dst, logos_dst, imgs_dst):
        d.mkdir(parents=True, exist_ok=True)

    # Copy local fonts + licenses
    fonts_src = CHANNEL / "branding" / "fonts"
    if not fonts_src.exists():
        fonts_src = REMAKE / "samples" / "assets" / "fonts"
    for fp in fonts_src.iterdir():
        if fp.is_file():
            shutil.copy2(fp, fonts_dst / fp.name)

    # Copy paper woodcut emblems
    logos_src = CHANNEL / "branding" / "logos"
    for lp in logos_src.glob("emblema-*.jpg"):
        shutil.copy2(lp, logos_dst / lp.name)

    # Hardlink audio mix
    hardlink_or_copy(audio_path, assets / "mix.wav")

    # Copy gsap.min.js locally
    gsap_src = REMAKE / "samples" / "gsap.min.js"
    shutil.copy2(gsap_src, HERE / "gsap.min.js")

    # Map every script line (1..228) to its image entry
    line_to_img: dict[int, dict] = {}
    missing_imgs: list[str] = []
    real_count = 0
    for img in plan["images"]:
        src_jpg = REMAKE / "images" / f"{img['id']}.jpg"
        src_png = REMAKE / "images" / f"{img['id']}.png"
        found = next((p for p in (src_jpg, src_png) if p.exists() and p.stat().st_size > 0), None)
        if found is not None:
            ext = found.suffix
            dst = imgs_dst / f"{img['id']}{ext}"
            hardlink_or_copy(found, dst)
            img_rel = f"assets/images/{img['id']}{ext}"
            real_count += 1
        elif args.allow_missing:
            dst = imgs_dst / f"{img['id']}.png"
            grey_png(dst, rgb=(28, 32, 36))
            img_rel = f"assets/images/{img['id']}.png"
            missing_imgs.append(img["id"])
        else:
            missing_imgs.append(img["id"])
            img_rel = ""
        img["_src"] = img_rel
        for ln in img["covers_lines"]:
            line_to_img[ln] = img

    if missing_imgs and not args.allow_missing:
        raise SystemExit(f"Missing {len(missing_imgs)} images (first 10: {missing_imgs[:10]}). Wait for R4 or pass --allow-missing.")

    # Background stills: one clip per line (1..228), using the assigned image with distinct framing per line
    # Lines covered by full-page HTML plates keep the previous scene underneath for smooth fades!
    land_svg = v3.load_land_polygons()
    scene_html_parts: list[str] = []
    js_lines: list[str] = []

    last_img = plan["images"][0]
    for ln_idx in range(228):
        ln_num = ln_idx + 1
        start, dur = spans[ln_idx]
        img_info = line_to_img.get(ln_num, last_img)
        last_img = img_info
        clip_dur = dur + (FADE_S if ln_idx < 227 else 0.0)
        sf, st, xf, xt, yf, yt = motion_for_index(ln_idx, img_info.get("camera_motion", ""))
        # If two consecutive lines share the same image, step in tighter on the follow-up line (match cut!)
        if ln_idx > 0 and line_to_img.get(ln_idx) and line_to_img.get(ln_idx)["id"] == img_info["id"]:
            sf = round(sf + 0.06, 2)
            st = round(st + 0.07, 2)
        cid = f"bg-{ln_num:03d}"
        iid = f"img-{ln_num:03d}"
        scene_html_parts.append(
            f'  <div id="{cid}" class="clip scene-clip" data-start="{start:.3f}" data-duration="{clip_dur:.3f}" data-track-index="0">\n'
            f'    <img id="{iid}" class="scene-img" src="{img_info["_src"]}" alt="" />\n'
            f'  </div>'
        )
        # Opacity crossfade on child <img> (never on .clip!)
        if ln_idx > 0:
            js_lines.append(f"tl.fromTo('#{iid}', {{opacity:0}}, {{opacity:1, duration:{FADE_S:.2f}, ease:'power1.inOut'}}, {start:.3f});")
        js_lines.append(
            f"tl.fromTo('#{iid}', {{scale:{sf}, x:{xf}, y:{yf}}}, {{scale:{st}, x:{xt}, y:{yt}, duration:{clip_dur:.3f}, ease:'none'}}, {start:.3f});"
        )

    # Dominant overlay windows (MUST be pairwise non-overlapping!)
    overlay_html_parts: list[str] = []
    dominant_windows: list[dict] = []

    def add_overlay(oid: str, kind: str, start: float, dur: float, markup: str, ojs: list[str]) -> None:
        overlay_html_parts.append(markup)
        js_lines.extend(ojs)
        dominant_windows.append({"id": oid, "kind": kind, "start": round(start, 3), "end": round(start + dur, 3), "dur": round(dur, 3)})

    # Helper to get exact line window
    def lwin(ln_num: int) -> tuple[float, float]:
        return spans[ln_num - 1]

    # --- 1. PORTADILLAS (full-page chapter cards, 2.8–3.8 s) ---
    s, d = lwin(4)
    m, ojs = v3.build_portadilla_html(
        "port-prologo", s, min(3.8, d - 0.3), 1, "leyenda",
        "Prólogo · 1347", "El barco sin soldados",
        "Una galera sin ejército abre las puertas de Europa.",
        "I", "EXPEDIENTE", "01",
    )
    add_overlay("port-prologo", "portadilla", s, min(3.8, d - 0.3), m, ojs)

    s, d = lwin(75)
    m, ojs = v3.build_portadilla_html(
        "port-acto2", s, min(3.4, d - 0.3), 1, "leyenda",
        "Acto II · 1348", "La plaga en tierra firme",
        "De los puertos al corazón de Europa occidental.",
        "II", "CRÓNICA", "02",
    )
    add_overlay("port-acto2", "portadilla", s, min(3.4, d - 0.3), m, ojs)

    s, d = lwin(154)
    m, ojs = v3.build_portadilla_html(
        "port-acto3", s, min(4.2, d - 0.3), 1, "registro",
        "Acto III · Revelación", "El enemigo invisible",
        "Lo que ningún médico, rey ni cronista pudo ver.",
        "III", "REGISTRO", "03",
    )
    add_overlay("port-acto3", "portadilla", s, min(4.2, d - 0.3), m, ojs)

    s, d = lwin(223)
    m, ojs = v3.build_portadilla_html(
        "port-cierre", s, min(3.6, d - 0.3), 1, "leyenda",
        "Epílogo · 1352", "El juicio de la historia",
        "¿Catástrofe biológica o quiebre del mundo medieval?",
        "IV", "ABIERTO", "04",
    )
    add_overlay("port-cierre", "portadilla", s, min(3.6, d - 0.3), m, ojs)

    # --- 2. FULL-PAGE NAUTICAL MAPS (Plan Híbrido: 4 full maps) ---
    s, d = lwin(24)
    m, ojs = v3.build_map_plate_html(
        "map-01-med", s, d - 0.2, 2,
        "Lámina 01 · Geografía comercial", "El mar, una autopista",
        "Rutas de Génova y Venecia entre el Mediterráneo y el Mar Negro (1346)",
        "Folio 04 · Carta marítima",
        (-220, -40, 1140, 440),
        [
            {"points": [(8.95, 44.41), (12.32, 45.44), (15.55, 38.19), (26.0, 38.2), (28.98, 41.01), (35.38, 45.03)], "color": v3.PALETTE["slate"]},
        ],
        [
            {"name": "GÉNOVA", "date": "república", "lon": 8.95, "lat": 44.41, "anchor": "end", "dy": -10},
            {"name": "VENECIA", "date": "república", "lon": 12.32, "lat": 45.44, "anchor": "start", "dy": -10},
            {"name": "MESINA", "date": "Sicilia", "lon": 15.55, "lat": 38.19, "anchor": "end", "dy": -8},
            {"name": "CONSTANTINOPLA", "date": "Bósforo", "lon": 28.98, "lat": 41.01, "anchor": "start", "dy": -10},
            {"name": "CAFFA", "date": "Crimea · 1346", "lon": 35.38, "lat": 45.03, "anchor": "end", "dy": -12},
        ],
        ["Génova ↔ Caffa (Crimea)", "Venecia ↔ Oriente", "Escala: Constantinopla"],
        land_svg,
        legend_pos="br",
    )
    add_overlay("map-01-med", "map_full", s, d - 0.2, m, ojs)

    s, d = lwin(45)
    m, ojs = v3.build_map_plate_html(
        "map-02-regreso", s, d - 0.2, 2,
        "Lámina 02 · Carta de derrota", "La derrota del regreso",
        "Doce galeras genovesas: Caffa → Constantinopla → Egeo → Mesina (1346–1347)",
        "Folio 08 · Carta marítima",
        (0, 10, 1000, 400),
        [
            {"points": [(35.38, 45.03), (28.98, 41.01), (26.0, 38.2), (15.55, 38.19)], "color": v3.PALETTE["slate"]},
        ],
        [
            {"name": "CAFFA", "date": "1346", "lon": 35.38, "lat": 45.03, "anchor": "start", "dy": -10},
            {"name": "CONSTANTINOPLA", "date": "1347", "lon": 28.98, "lat": 41.01, "anchor": "start", "dy": -10},
            {"name": "EGEO", "date": "verano 1347", "lon": 26.0, "lat": 38.2, "anchor": "start", "dy": -14},
            {"name": "MESINA", "date": "oct. 1347", "lon": 15.55, "lat": 38.19, "anchor": "end", "dy": -14},
        ],
        ["1. Caffa (sitio, 1346)", "2. Constantinopla (escala)", "3. Mar Egeo (verano)", "4. Mesina (oct. 1347)"],
        land_svg,
        legend_pos="tl",
    )
    add_overlay("map-02-regreso", "map_full", s, d - 0.2, m, ojs)

    s, d = lwin(74)
    m, ojs = v3.build_map_plate_html(
        "map-03-desvio", s, d - 0.2, 2,
        "Lámina 03 · El desvío", "Las puertas de Europa",
        "Mesina → Cerdeña/Córcega → Génova rechazada → Marsella → Ródano → Aviñón",
        "Folio 14 · Carta marítima",
        (-450, -40, 820, 440),
        [
            {"points": [(15.55, 38.19), (9.2, 40.2), (9.1, 42.1), (8.95, 44.41)], "color": v3.PALETTE["slate"]},
            {"points": [(8.95, 44.41), (5.37, 43.30), (4.81, 43.95)], "color": v3.PALETTE["blood"], "dashed": True},
        ],
        [
            {"name": "MESINA", "date": "oct. 1347", "lon": 15.55, "lat": 38.19, "anchor": "start", "dy": -12},
            {"name": "CÓRCEGA", "date": "escala", "lon": 9.1, "lat": 42.1, "anchor": "start", "dy": -6},
            {"name": "GÉNOVA", "date": "rechaza · dic. 1347", "lon": 8.95, "lat": 44.41, "anchor": "start", "dy": -10},
            {"name": "MARSELLA", "date": "ene. 1348", "lon": 5.37, "lat": 43.30, "anchor": "end", "dy": 22},
            {"name": "AVIÑÓN", "date": "Ródano · 1348", "lon": 4.81, "lat": 43.95, "anchor": "end", "dy": -10},
        ],
        ["Mesina → Córcega", "Génova cierra puerto", "Desvío a Marsella", "Ródano → Aviñón"],
        land_svg,
        legend_pos="right",
    )
    add_overlay("map-03-desvio", "map_full", s, d - 0.2, m, ojs)

    s, d = lwin(170)
    m, ojs = v3.build_map_plate_html(
        "map-04-norte", s, d - 0.2, 2,
        "Lámina 04 · Frente norte", "Tierras heladas",
        "1349 Noruega y mar Báltico · 1351 Moscú",
        "Folio 26 · Carta marítima",
        (-500, -660, 1580, 640),
        [
            {"points": [(5.32, 60.39), (10.75, 59.91), (18.06, 59.33), (37.62, 55.75)], "color": v3.PALETTE["slate"]},
        ],
        [
            {"name": "NORUEGA", "date": "1349", "lon": 5.32, "lat": 60.39, "anchor": "start", "dy": -12},
            {"name": "BÁLTICO", "date": "1349–1350", "lon": 18.06, "lat": 59.33, "anchor": "start", "dy": -12},
            {"name": "MOSCÚ", "date": "1351", "lon": 37.62, "lat": 55.75, "anchor": "end", "dy": -12},
        ],
        ["Bergen / Noruega (1349)", "Costa del Báltico", "Moscú (1351): cede ola"],
        land_svg,
        legend_pos="bl",
    )
    add_overlay("map-04-norte", "map_full", s, d - 0.2, m, ojs)

    # --- 3. INTEGRATED ROUTE CLIPPINGS (Hybrid Plan B strips over live scenes) ---
    s, d = lwin(22)
    m, ojs = v3.build_route_strip_html(
        "strip-01-mesina", s + 0.3, min(6.8, d - 0.6), 2,
        "Recorte · Ruta desde Mesina", "Dos salidas hacia Europa",
        (-390, -20, 760, 440),
        [
            {"points": [(15.55, 38.19), (8.95, 44.41)], "color": v3.PALETTE["slate"]},
            {"points": [(15.55, 38.19), (5.37, 43.30)], "color": v3.PALETTE["slate"], "dashed": True},
        ],
        [
            {"name": "MESINA", "lon": 15.55, "lat": 38.19, "anchor": "start", "dy": -14},
            {"name": "GÉNOVA", "lon": 8.95, "lat": 44.41, "anchor": "start", "dy": -10},
            {"name": "MARSELLA", "lon": 5.37, "lat": 43.30, "anchor": "end", "dy": -14},
        ],
        land_svg,
    )
    add_overlay("strip-01-mesina", "route_strip", s + 0.3, min(6.8, d - 0.6), m, ojs)

    s, d = lwin(123)
    m, ojs = v3.build_route_strip_html(
        "strip-02-mitad", s + 0.3, min(6.4, d - 0.6), 2,
        "Recorte · 1348", "La mitad del camino",
        (-620, -210, 740, 440),
        [
            {"points": [(4.81, 43.95), (2.35, 48.85), (-0.12, 51.51)], "color": v3.PALETTE["slate"], "dashed": True},
            {"points": [(4.81, 43.95), (7.75, 48.57)], "color": v3.PALETTE["slate"], "dashed": True},
        ],
        [
            {"name": "AVIÑÓN", "lon": 4.81, "lat": 43.95, "anchor": "start", "dy": 8},
            {"name": "PARÍS", "lon": 2.35, "lat": 48.85, "anchor": "end", "dy": -8},
            {"name": "LONDRES", "lon": -0.12, "lat": 51.51, "anchor": "start", "dy": -12},
            {"name": "RIN", "lon": 7.75, "lat": 48.57, "anchor": "start", "dy": -8},
        ],
        land_svg,
    )
    add_overlay("strip-02-mitad", "route_strip", s + 0.3, min(6.4, d - 0.6), m, ojs)

    # --- 4. PARCHMENT FACSIMILES HTML (R0 decision: L085 & L183) ---
    s, d = lwin(85)
    m, ojs = v3.build_parchment_facsimile_html(
        "fac-chauliac", s, d - 0.2, 2, "leyenda",
        "Expediente · Aviñón, 1348", "Notas del médico papal",
        "TESTIMONIO", "Folio 16 · Guy de Chauliac · reconstrucción editorial",
        mode="quote",
        quote="Los médicos no sabían qué hacer, y sentían vergüenza de su propia impotencia.",
        attribution="Guy de Chauliac, médico de Clemente VI (según crónica citada)",
    )
    add_overlay("fac-chauliac", "parchment_html", s, d - 0.2, m, ojs)

    s, d = lwin(183)
    m, ojs = v3.build_parchment_facsimile_html(
        "fac-parroquia", s, d - 0.2, 2, "registro",
        "Expediente · Censo parroquial", "Nombres tachados con tinta",
        "REGISTRADO", "Folio 29 · Esquema ilustrativo de registro parroquial (sin nombres reales inventados)",
        mode="register",
        entries=[
            ("Casa del molinero — linaje completo", "1348", True),
            ("Hogar del herrero — sin sucesores", "1348", True),
            ("Parcela norte — dos sobrevivientes", "1349", False),
            ("Familia del tejedor — yermo", "1349", True),
            ("Huerto de la ermita — sin labrar", "1350", True),
        ],
    )
    add_overlay("fac-parroquia", "parchment_html", s, d - 0.2, m, ojs)

    # --- 5. FULL-PAGE TIMELINES (2) ---
    s, d = lwin(179)
    m, ojs = v3.build_timeline_plate_html(
        "tl-01-cuatro", s, d - 0.2, 2,
        "Lámina 05 · Cronología I", "Cuatro años",
        "Del sitio de Caffa al respiro de 1352",
        "Folio 28 · Registro temporal",
        [
            ("1346", "Caffa", True),
            ("1347", "Mesina · Génova", False),
            ("1348", "Aviñón · París", True),
            ("1349", "Flagelantes · Noruega", False),
            ("1351", "Moscú · cede ola", True),
            ("1352", "Otro mundo", False),
        ],
        bracket_label="PRIMERA OLEADA · 1347–1351 · 1/3–1/2 DE EUROPA",
    )
    add_overlay("tl-01-cuatro", "timeline_full", s, d - 0.2, m, ojs)

    s1, d1 = lwin(212)
    s2, d2 = lwin(213)
    m, ojs = v3.build_timeline_plate_html(
        "tl-02-oleadas", s1, (s2 + d2 - s1) - 0.2, 2,
        "Lámina 06 · Cronología II", "Las olas",
        "Un golpe inicial y más de tres siglos de regresos",
        "Folio 34 · Registro temporal",
        [
            ("1347", "Primera ola", True),
            ("1351", "Cede primera", False),
            ("1361", "Regresa", True),
            ("+300 años", "Oleadas sucesivas", False),
        ],
    )
    add_overlay("tl-02-oleadas", "timeline_full", s1, (s2 + d2 - s1) - 0.2, m, ojs)

    # --- 6. EVIDENCE / DATA CARDS (fichas rayadas) ---
    evidence_cards = [
        (131, "registro", "LONDRES · SMITHFIELD", "~200 / día", "Cuerpos enterrados en fosas comunes, según crónicas.", ""),
        (135, "registro", "PARÍS · 1348", "~800 / día", "Estimación de las crónicas en el momento cumbre.", "ESTIMADO"),
        (149, "leyenda", "ESTRASBURGO · FEB. 1349", "~2.000", "Personas conducidas a la pira comunal.", "REGISTRADO"),
        (151, "registro", "CLEMENTE VI · 1348–49", "2 bulas", "Defendieron la inocencia de los acusados.", "SELLADO"),
        (178, "registro", "SALDO DEMOGRÁFICO", "1/3 – 1/2", "Más de 30 millones de ~80 millones en Europa.", "ESTIMADO"),
        (191, "registro", "INGLATERRA · DECRETO", "Salarios", "El Estatuto de los Trabajadores intentó fijarlos por ley.", "ARCHIVO"),
    ]
    for ln_num, light, lbl, val, note, verdict in evidence_cards:
        s, d = lwin(ln_num)
        dur_dc = min(5.0, d - 0.6)
        m, ojs = v3.build_data_card_html(f"dc-{ln_num:03d}", s + 0.4, dur_dc, 2, light, lbl, val, note, verdict)
        add_overlay(f"dc-{ln_num:03d}", "data_card", s + 0.4, dur_dc, m, ojs)

    # --- 7. LOWER THIRDS (recorte pegado v3) ---
    # Curated selection respecting >= ~60s cadence & never colliding with full plates/data cards/CTAs/first 15s
    lt_defs = [
        (29, "leyenda", "§ Acto I · Crimea", "La factoría de Caffa", "Plaza genovesa junto al mar Negro", "1346"),
        (40, "leyenda", "§ Acto I · Asedio", "El asedio de Caffa", "Catapultas y la leyenda del contagio", "1346"),
        (55, "registro", "§ Acto I · Sicilia", "Llegada a Sicilia", "Doce galeras avistan Mesina", "1347"),
        (71, "leyenda", "§ Acto I · Liguria", "Rechazadas en Génova", "Flechas de fuego impiden el atraque", "1347"),
        (79, "registro", "§ Acto II · Provenza", "Aviñón y el Papa", "Sede pontificia de Clemente VI", "1348"),
        (93, "leyenda", "§ Acto II · Toscana", "Florencia y Boccaccio", "Crónica del Decamerón", "1348"),
        (105, "registro", "§ Acto II · Véneto", "Nace la cuarentena", "Cuarenta días en la laguna veneciana", "1348"),
        (113, "leyenda", "§ Acto II · Lombardía", "El cerco de Milán", "Puertas selladas por orden de Visconti", "1348"),
        (126, "registro", "§ Acto II · Canal", "La peste en Inglaterra", "Del mar a la costa de Dorset", "1348"),
        (139, "leyenda", "§ Acto II · Rin", "Los flagelantes", "Penitencia y fervor en los caminos", "1349"),
        (157, "registro", "§ Acto III · Hallazgo", "Yersinia pestis", "Una bacteria invisible cinco siglos", "1347"),
        (171, "registro", "§ Acto III · Norte", "Barco fantasma", "Encalla en las costas de Noruega", "1349"),
        (188, "leyenda", "§ Epílogo · Tierra", "La quiebra del feudalismo", "El trabajo campesino vuelve a valer", "1352"),
        (195, "leyenda", "§ Epílogo · Revuelta", "Rebeliones campesinas", "Jacquerie y Wat Tyler", "1358"),
        (206, "leyenda", "§ Epílogo · Arte", "La Danza Macabra", "Reyes y mendigos ante el sepulcro", "S. XIV"),
    ]
    for ln_num, light, lbl, title, sub, yr in lt_defs:
        s, d = lwin(ln_num)
        dur_lt = min(5.4, d - 0.6)
        emb = pick_emblem(title)
        m, ojs = v3.build_lower_third_html(f"lt-{ln_num:03d}", s + 0.4, dur_lt, 2, light, lbl, title, sub, yr, emb)
        add_overlay(f"lt-{ln_num:03d}", "lower_third", s + 0.4, dur_lt, m, ojs)

    # --- 8. CTAs (marcapáginas v3, >= 3 required by AGENTS.md §9; never in first 15s) ---
    cta_defs = [
        (66, "leyenda", "Archivo abierto", "¿Qué harías ante ese puerto?", "Sigue la ruta hacia Génova y Marsella", "leyenda"),
        (137, "registro", "Expediente", "Suscríbete a Pasado Oscuro", "Cada expediente termina en el registro", "archivo"),
        (169, "registro", "Archivo abierto", "El origen ya tiene nombre", "Ahora mira cómo cambió el continente", "archivo"),
        (227, "leyenda", "Próximo expediente", "Deja tu veredicto abajo", "Suscríbete para el siguiente caso del archivo", "default"),
    ]
    for ln_num, light, lbl, line_txt, sub, emb in cta_defs:
        s, d = lwin(ln_num)
        dur_cta = min(5.8, d - 0.5)
        m, ojs = v3.build_cta_bookmark_html(f"cta-{ln_num:03d}", s + 0.4, dur_cta, 3, light, lbl, line_txt, sub, emb)
        add_overlay(f"cta-{ln_num:03d}", "cta", s + 0.4, dur_cta, m, ojs)

    # Strict pairwise exclusivity check on ALL dominant overlays!
    check_non_overlap(dominant_windows, "long-form v3")

    # --- 9. CAPTIONS (bottom serif strip, chunked by reading length) ---
    cap_parts: list[str] = []
    for ln_idx, ln in enumerate(lines):
        s, d = spans[ln_idx]
        speech_s = manifest[ln_idx]["duration_s"]
        chunks = chunk_caption_text(ln["text"], max_chars=74)
        total_chars = max(1, sum(len(c) for c in chunks))
        ct = s
        for c_i, chunk in enumerate(chunks):
            cd = speech_s * (len(chunk) / total_chars)
            cd = max(0.8, cd)
            if ct + cd > s + speech_s:
                cd = max(0.4, s + speech_s - ct)
            cap_id = f"cap-{ln_idx+1:03d}-{c_i}"
            cap_parts.append(
                f'  <div id="{cap_id}" class="clip caption-clip" data-start="{ct:.3f}" data-duration="{cd:.3f}" data-track-index="4">'
                f'<div class="caption-box">{v3.esc(chunk)}</div></div>'
            )
            ct += cd

    css = v3.base_css(1280, 720)
    html_doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1280, height=720" />
<title>La Peste Negra (1347–1353) — remake v3</title>
<script src="gsap.min.js"></script>
<style>{css}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur:.3f}" data-width="1280" data-height="720">
  <audio id="episode-mix" src="assets/mix.wav" data-start="0" data-duration="{total_dur:.3f}" data-volume="1.0"></audio>
{chr(10).join(scene_html_parts)}
  <div class="clip scrim-vignette" data-start="0" data-duration="{total_dur:.3f}" data-track-index="0"></div>
  <div class="clip scrim-bottom" data-start="0" data-duration="{total_dur:.3f}" data-track-index="0"></div>
{chr(10).join(overlay_html_parts)}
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
    (HERE / "index.html").write_text(html_doc, encoding="utf-8")

    (HERE / "hyperframes.json").write_text(
        json.dumps({"entry": "index.html", "width": 1280, "height": 720, "fps": 30}, indent=2) + "\n",
        encoding="utf-8",
    )
    (HERE / "package.json").write_text(
        json.dumps({"name": "peste-negra-remake-v3", "private": True, "version": "3.0.0"}, indent=2) + "\n",
        encoding="utf-8",
    )
    audit = {
        "episode": "pasado-oscuro/peste-negra/remake-v3",
        "format": "hybrid",
        "total_duration_s": total_dur,
        "unique_images_plan": len(plan["images"]),
        "unique_images_real": real_count,
        "missing_images": missing_imgs,
        "dominant_overlays_count": len(dominant_windows),
        "ctas_count": len(cta_defs),
        "portadillas_count": 4,
        "maps_full_count": 4,
        "route_strips_count": 2,
        "timelines_full_count": 2,
        "parchment_facsimiles_count": 2,
        "data_cards_count": len(evidence_cards),
        "lower_thirds_count": len(lt_defs),
        "first_15s_clear": all(w["start"] >= 15.0 for w in dominant_windows),
        "overlaps": 0,
        "windows": sorted(dominant_windows, key=lambda w: w["start"]),
    }
    (HERE / "text-window-audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"OK remake-v3 index.html duration={total_dur:.2f}s images={real_count}/{len(plan['images'])} "
        f"(placeholders={len(missing_imgs)}) overlays={len(dominant_windows)} ctas={len(cta_defs)} overlaps=0 "
        f"first_15s_clear={audit['first_15s_clear']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

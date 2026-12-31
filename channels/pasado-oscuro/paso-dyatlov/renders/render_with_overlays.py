#!/usr/bin/env python3
"""Render Paso Dyatlov v3 (28:18) directly to H.265 NVENC cq23 with V3 marquees + floating location callouts."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "pasado-oscuro" / "paso-dyatlov"
REVIEW = EP / "review"
MEDIA = REVIEW / "media"
RENDERS = EP / "renders"
WORK = RENDERS / "work"
MASTER_WAV = WORK / "master-mix.wav"
OUT_DELIVERY = RENDERS / "paso-dyatlov-v3-delivery.mp4"

# Brand v3 floating documentary callouts (bottom-left, 7.5s each on photo scenes only)
LOCATIONS = [
    (2.0,   "26 DE FEBRERO DE 1959", "Ladera este · Kholat Syakhl (Urales del Norte)", "FOTO DE ARCHIVO REAL · DOMINIO PÚBLICO"),
    (97.0,  "RECONSTRUCCIÓN",        "Interior de la tienda · lona rajada desde adentro", "ESTIMACIÓN FORENSE DEL EXPEDIENTE"),
    (190.0, "ENERO DE 1959",         "Sverdlovsk, URSS (hoy Ekaterimburgo)", "INICIO DE LA EXPEDICIÓN · 10 INTEGRANTES"),
    (292.0, "RUTA DEL NORTE",        "Río Auspiya · distrito de Ivdel, Urales", "FOTO DE ARCHIVO · CC BY-SA 4.0"),
    (392.0, "TRAVESÍA CATEGORÍA III","Bosque de cedros · ascenso hacia la cresta", "9 EXCURSIONISTAS EN MARCHA"),
    (492.0, "DESTINO DE LA RUTA",    "Monte Otorten · norte de los Urales", "FOTO DE ARCHIVO · CC BY-SA 4.0"),
    (587.0, "1 DE FEBRERO DE 1959",  "Plataforma cavada en la pendiente abierta", "SIN ABRIGO FRENTE A LA VENTISCA"),
    (697.0, "DESCENSO ~1.5 KM",      "Huellas paralelas hacia el límite del bosque", "PIES DESCALZOS Y CALCETINES · -40 °C"),
    (812.0, "27 DE FEBRERO DE 1959", "Cedro siberiano · ramas rotas a 4–5 m", "HOGUERA Y PRIMEROS 2 CUERPOS"),
    (927.0, "MAYO DE 1959",          "Búsqueda con sondas metálicas en el barranco", "4 M BAJO LA NIEVE · ÚLTIMOS 4 CUERPOS"),
    (1032.0,"CRESTA DE LOS URALES",  "Vista desde el macizo de Otorten", "FOTO DE ARCHIVO · CC BY 3.0"),
    (1132.0,"MODELO FÍSICO 2021",    "Losa de nieve compacta sobre el corte", "REVISIÓN TÉCNICA · ETH ZURICH"),
    (1328.3,"MAYO DE 1959",          "Oficinas de Sverdlovsk · expediente sellado", "CIERRE FIRMADO POR LEV IVANOV"),
    (1478.3,"MEMORIAL DE ARCHIVO",   "Retratos del grupo en la placa funeraria", "FOTO DE ARCHIVO · DOMINIO PÚBLICO"),
    (1606.8,"EKATERIMBURGO",         "Cementerio Mikháilovskoye · monumento", "FOTO DE ARCHIVO · DOMINIO PÚBLICO"),
    (1646.8,"PASO DYATLOV",          "Memorial y tumbas · registro 2024", "FOTO DE ARCHIVO · CC BY-SA 4.0"),
    (1680.5,"1959 – ACTUALIDAD",     "Ladera este del Kholat Syakhl", "PASADO OSCURO"),
]

# Act marquees (top-left, 6.8s each)
MARQUEES = [
    (0.0,    "PRÓLOGO",  "Lo que hallaron en la nieve"),
    (188.1,  "ACTO I",   "La expedición"),
    (584.9,  "ACTO II",  "La noche de la ladera"),
    (923.7,  "ACTO III", "Hipótesis y física"),
    (1326.3, "ACTO IV",  "El expediente sellado (1959)"),
    (1604.8, "EPÍLOGO",  "Sesenta años después"),
]


def fmt_ass(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs == 100:
        s += 1
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_ass(total_dur: float, out_ass: Path) -> None:
    lines = ["""[Script Info]
Title: Paso Dyatlov v3 — Marquees & Location Callouts
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: MqEyebrow,DejaVu Sans Mono,20,&H0088CBE8,&H000000FF,&H000C0F13,&HCC0C0F13,1,0,0,0,100,100,4,0,3,10,0,7,84,84,64,1
Style: MqTitle,DejaVu Serif,42,&H00D2E6F0,&H000000FF,&H000C0F13,&HCC0C0F13,1,0,0,0,100,100,1,0,3,14,0,7,84,84,104,1
Style: LocEyebrow,DejaVu Sans Mono,18,&H0088CBE8,&H000000FF,&H000B0A09,&HCC0B0A09,1,0,0,0,100,100,3,0,3,8,0,1,84,84,142,1
Style: LocTitle,DejaVu Serif,32,&H00D2E6F0,&H000000FF,&H000B0A09,&HD80B0A09,1,0,0,0,100,100,0.5,0,3,11,0,1,84,84,96,1
Style: LocNote,DejaVu Sans Mono,15,&H00A8B4B8,&H000000FF,&H000B0A09,&HCC0B0A09,0,0,0,0,100,100,2,0,3,7,0,1,84,84,62,1
Style: Bug,DejaVu Sans Mono,16,&H88D2E6F0,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,4,0,1,2,1,9,54,54,48,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""]
    # Top-right corner intentionally left clear (YouTube info cards / clean archival frame)

    # Act marquees (top-left)
    for st, eyebrow, title in MARQUEES:
        en = min(total_dur, st + 6.8)
        lines.append(f"Dialogue: 3,{fmt_ass(st)},{fmt_ass(en)},MqEyebrow,,0,0,0,,{{\\fad(350,550)}}{eyebrow}  ·  EXPEDIENTE 1959\n")
        lines.append(f"Dialogue: 3,{fmt_ass(st+0.12)},{fmt_ass(en)},MqTitle,,0,0,0,,{{\\fad(400,550)}}{title}\n")

    # Floating location / archive callouts (bottom-left)
    for st, eyebrow, title, note in LOCATIONS:
        dur = 7.5 if st < 1675 else max(4.0, total_dur - st - 0.5)
        en = min(total_dur, st + dur)
        # Offset slightly when coinciding with a top marquee for breathing room
        loc_st = st + (7.2 if any(abs(st - m[0]) < 3.0 for m in MARQUEES) else 0.0)
        if loc_st >= en - 1.5:
            loc_st = st
        lines.append(f"Dialogue: 2,{fmt_ass(loc_st)},{fmt_ass(en+1.0)},LocEyebrow,,0,0,0,,{{\\fad(300,500)}}{eyebrow}\n")
        lines.append(f"Dialogue: 2,{fmt_ass(loc_st+0.08)},{fmt_ass(en+1.0)},LocTitle,,0,0,0,,{{\\fad(350,500)}}{title}\n")
        lines.append(f"Dialogue: 2,{fmt_ass(loc_st+0.16)},{fmt_ass(en+1.0)},LocNote,,0,0,0,,{{\\fad(350,500)}}{note}\n")

    out_ass.write_text("".join(lines), encoding="utf-8")


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    proj = json.loads((REVIEW / "project.json").read_text(encoding="utf-8"))
    media_by_id = {m["id"]: m for m in proj["media"]}
    total_dur = max(float(c["start"]) + float(c["duration"]) for c in proj["clips"] if c.get("track") == "A1")

    ass_path = WORK / "overlays-v3.ass"
    build_ass(total_dur, ass_path)
    print(f"ASS OK: {ass_path} ({len(MARQUEES)} marquees, {len(LOCATIONS)} location callouts)")

    v1 = sorted([c for c in proj["clips"] if c.get("track") == "V1"], key=lambda x: x["start"])
    v2 = sorted([c for c in proj["clips"] if c.get("track") == "V2" and c.get("kind") == "image"], key=lambda x: x["start"])

    points = {0.0, total_dur}
    for c in v1 + v2:
        points.add(max(0.0, min(total_dur, float(c["start"]))))
        points.add(max(0.0, min(total_dur, float(c["start"]) + float(c["duration"]))))
    ts = sorted(points)

    segs = []
    for a, b in zip(ts, ts[1:]):
        if b - a < 0.15:
            continue
        mid = (a + b) / 2.0
        chosen, is_map = None, False
        for c in v2:
            if c["start"] <= mid <= c["start"] + c["duration"]:
                chosen, is_map = c, True
                break
        if chosen is None:
            for c in v1:
                if c["start"] <= mid <= c["start"] + c["duration"]:
                    chosen = c
                    break
        if chosen is None:
            chosen = v1[-1]
        segs.append((MEDIA / media_by_id[chosen["mediaId"]]["name"], a, b - a, is_map))

    concat_list = WORK / "concat_ov.txt"
    lines = []
    for i, (img, st, dur, is_map) in enumerate(segs):
        seg_mp4 = WORK / f"ov_seg_{i:02d}.mp4"
        frames = max(1, int(round(dur * 30)))
        if is_map:
            vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,fps=30,format=yuv420p"
        else:
            vf = (
                "scale=2112:1188:force_original_aspect_ratio=increase,"
                f"crop=1920:1080:'(iw-1920)*0.5*(1-0.4*n/{frames})':'(ih-1080)*0.5',"
                "eq=contrast=1.06:brightness=-0.03:saturation=0.92,"
                "setsar=1,fps=30,format=yuv420p"
            )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img),
            "-vf", vf,
            "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
            "-b:v", "0", "-pix_fmt", "yuv420p", "-an",
            str(seg_mp4),
        ], check=True)
        lines.append(f"file '{seg_mp4}'\n")
        print(f"  seg {i:02d}/{len(segs)-1}: {img.name} ({dur:.1f}s)")
    concat_list.write_text("".join(lines), encoding="utf-8")

    # Single final NVENC pass burning ASS marquees + floating location badges over full timeline + master audio
    esc_ass = str(ass_path).replace(":", r"\:")
    tmp_out = RENDERS / "paso-dyatlov-v3-delivery-ov.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-i", str(MASTER_WAV),
        "-vf", f"subtitles='{esc_ass}'",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-tag:v", "hvc1",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total_dur:.3f}",
        "-movflags", "+faststart",
        str(tmp_out),
    ], check=True)
    tmp_out.replace(OUT_DELIVERY)
    print(f"DELIVERY OK: {OUT_DELIVERY} ({OUT_DELIVERY.stat().st_size/1e6:.1f} MB, {total_dur:.1f}s)")


if __name__ == "__main__":
    main()

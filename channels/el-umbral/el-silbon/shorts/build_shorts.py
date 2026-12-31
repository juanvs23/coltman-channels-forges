#!/usr/bin/env python3
"""Build 3 self-contained 9:16 Shorts (<=90s) from approved El Silbon v3."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
COMP_HTML = EP / "composition-v3" / "index.html"
ASSETS = EP / "composition-v3" / "assets"
MASTER_MIX = ASSETS / "master-mix.wav"
SHORTS_DIR = EP / "shorts"

SHORTS = [
    {
        "id": "s1",
        "slug": "el-silbon-s1-rompio-el-trato",
        "start": 0.00,
        "end": 89.60,
        "hook": "EL LLANO TIENE REGLAS",
        "subhook": "Y ÉL ROMPIÓ EL TRATO",
        "cta": "Relato completo en el video relacionado",
        "images": [
            ("s01_prologue_a.jpg", 0.0, 36.17),
            ("s02_prologue_b.jpg", 36.17, 89.60),
        ],
    },
    {
        "id": "s2",
        "slug": "el-silbon-s2-el-silbido-lejano",
        "start": 1453.20,
        "end": 1539.20,
        "hook": "SI SUENA LEJOS...",
        "subhook": "ESTÁ ENCIMA DE TI",
        "cta": "Descubre qué pasó en el video relacionado",
        "images": [
            ("s11_act3_a.jpg", 0.0, 44.0),
            ("s12_act3_b.jpg", 44.0, 86.0),
        ],
    },
    {
        "id": "s3",
        "slug": "el-silbon-s3-el-boleto-en-el-umbral",
        "start": 2344.55,
        "end": 2430.00,
        "hook": "NO HABÍA SANGRE",
        "subhook": "SOLO UN BOLETO CON BARRO",
        "cta": "Escucha el relato completo en EL UMBRAL",
        "images": [
            ("s18_epilogue.jpg", 0.0, 50.0),
            ("s17_act4_c.jpg", 50.0, 85.45),
        ],
    },
]


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs == 100:
        s += 1
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def load_captions() -> list[dict]:
    txt = COMP_HTML.read_text(encoding="utf-8")
    m = re.search(r"const TL = (\{.*?\});", txt)
    if not m:
        raise RuntimeError("Could not find TL JSON in composition-v3/index.html")
    return json.loads(m.group(1))["v2"]


def wrap_caption(text: str, max_chars: int = 34) -> str:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return r"\N".join(lines[:3])


def write_ass(spec: dict, captions: list[dict], out_ass: Path) -> None:
    dur = round(spec["end"] - spec["start"], 2)
    header = """[Script Info]
Title: El Silbon Short
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Brand,DejaVu Sans,34,&H0062B5E5,&H000000FF,&H00000000,&H80000000,1,0,0,0,100,100,4,0,1,3,1,8,80,80,140,1
Style: Hook,DejaVu Sans,68,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,1,0,0,0,100,100,2,0,1,6,2,5,80,80,0,1
Style: SubHook,DejaVu Sans,44,&H0045C8FF,&H000000FF,&H00000000,&H90000000,1,0,0,0,100,100,3,0,1,4,2,5,80,80,0,1
Style: Cap,DejaVu Sans,52,&H00FFFFFF,&H000000FF,&H00000000,&H99000000,1,0,0,0,100,100,0,0,1,5,2,2,90,90,340,1
Style: CTA,DejaVu Sans,44,&H00FFFFFF,&H000000FF,&H00101010,&HC0000000,1,0,0,0,100,100,1,0,3,14,0,2,80,80,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    # Persistent channel bug
    lines.append(f"Dialogue: 2,0:00:00.00,{fmt_ass_time(dur)},Brand,,0,0,0,,EL UMBRAL\n")
    # Hook card (0.0 -> 3.0s)
    lines.append(
        f"Dialogue: 3,0:00:00.00,0:00:03.00,Hook,,0,0,0,,{{\\fad(120,300)\\pos(540,760)}}{spec['hook']}\n"
    )
    lines.append(
        f"Dialogue: 3,0:00:00.20,0:00:03.00,SubHook,,0,0,0,,{{\\fad(180,300)\\pos(540,845)}}{spec['subhook']}\n"
    )
    # Captions synced inside window
    s0, s1 = spec["start"], spec["end"]
    for c in captions:
        if c["end"] <= s0 or c["start"] >= s1:
            continue
        cs = max(0.0, c["start"] - s0)
        ce = min(dur - 0.1, c["end"] - s0)
        if ce - cs < 0.2:
            continue
        txt = wrap_caption(c["text"])
        lines.append(f"Dialogue: 1,{fmt_ass_time(cs)},{fmt_ass_time(ce)},Cap,,0,0,0,,{txt}\n")
    # Final 5s spoken/visual pointer to long-form video
    cta_start = max(0.0, dur - 5.2)
    lines.append(
        f"Dialogue: 4,{fmt_ass_time(cta_start)},{fmt_ass_time(dur)},CTA,,0,0,0,,{{\\fad(250,150)}}{spec['cta']}  ▼\n"
    )
    out_ass.write_text("".join(lines), encoding="utf-8")


def build_short(spec: dict, captions: list[dict]) -> None:
    dur = round(spec["end"] - spec["start"], 3)
    out_dir = SHORTS_DIR / spec["id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    ass_path = out_dir / f"{spec['slug']}.ass"
    wav_path = out_dir / f"{spec['slug']}.wav"
    out_mp4 = out_dir / f"{spec['slug']}-delivery.mp4"

    write_ass(spec, captions, ass_path)

    # 1. Extract exact audio slice with short 0.25s fade-in and 0.6s fade-out
    fade_out_st = max(0.0, dur - 0.6)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{spec['start']:.3f}",
            "-t", f"{dur:.3f}",
            "-i", str(MASTER_MIX),
            "-af", f"afade=t=in:st=0:d=0.25,afade=t=out:st={fade_out_st:.3f}:d=0.6",
            "-ar", "48000", "-ac", "2",
            str(wav_path),
        ],
        check=True,
    )

    # 2. Build 1080x1920 Ken Burns segments from approved artwork + concat + ASS subtitles
    inputs = []
    vfilters = []
    concat_inputs = []
    for idx, (img_name, t0, t1) in enumerate(spec["images"]):
        seg_dur = round(t1 - t0, 3)
        img_path = ASSETS / img_name
        inputs += ["-loop", "1", "-t", f"{seg_dur:.3f}", "-i", str(img_path)]
        # Smooth horizontal pan inside 16:9 image cropped to 9:16 + dark atmospheric vignette
        frames = max(1, int(round(seg_dur * 30)))
        pan_expr = (
            f"scale=3413:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920:'(iw-1080)*(0.35+0.30*n/{frames})':0,"
            f"eq=brightness=-0.06:contrast=1.08:saturation=0.92,"
            f"setsar=1,fps=30,format=yuv420p"
            if idx % 2 == 0
            else f"scale=3413:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920:'(iw-1080)*(0.65-0.30*n/{frames})':0,"
            f"eq=brightness=-0.06:contrast=1.08:saturation=0.92,"
            f"setsar=1,fps=30,format=yuv420p"
        )
        vfilters.append(f"[{idx}:v]{pan_expr}[v{idx}]")
        concat_inputs.append(f"[v{idx}]")

    audio_idx = len(spec["images"])
    inputs += ["-i", str(wav_path)]
    esc_ass = str(ass_path).replace(":", r"\:")
    fc = (
        ";".join(vfilters)
        + ";"
        + "".join(concat_inputs)
        + f"concat=n={len(spec['images'])}:v=1:a=0[vcat];"
        + f"[vcat]subtitles='{esc_ass}'[vout]"
    )

    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            *inputs,
            "-filter_complex", fc,
            "-map", "[vout]",
            "-map", f"{audio_idx}:a",
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-b:v", "6M", "-maxrate", "8M", "-bufsize", "12M",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    print(f"OK {spec['id']}: {out_mp4.name} ({dur:.2f}s, {out_mp4.stat().st_size/1e6:.1f} MB)")


def main() -> None:
    caps = load_captions()
    for spec in SHORTS:
        build_short(spec, caps)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build 3 self-contained 9:16 Shorts (<=90s) for Paso Dyatlov v3 with SPOKEN subscribe CTAs."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

EP = Path("/mnt/1TB/IA/video-channels/channel-studio/channels/pasado-oscuro/paso-dyatlov")
MEDIA = EP / "review" / "media"
MASTER_MIX = EP / "renders" / "work" / "master-mix.wav"
SHORTS_DIR = EP / "shorts"
CTA_DIR = SHORTS_DIR / "cta-audio"

SHORTS = [
    {
        "id": "s1",
        "slug": "paso-dyatlov-s1-tienda-rajada",
        "start": 0.00,
        "body_dur": 81.20,
        "cta_idx": 0,
        "stamp": "EXPEDIENTE 1959",
        "hook": "LA TIENDA RAJADA",
        "subhook": "DESDE ADENTRO",
        "cta": "Suscríbete a PASADO OSCURO",
        "images": [
            ("dyatlov-tent-found-1959.jpg", 0.0, 40.0),
            ("g04_tent_night_slashed.jpg", 40.0, 88.0),
        ],
    },
    {
        "id": "s2",
        "slug": "paso-dyatlov-s2-huellas-al-cedro",
        "start": 627.40,
        "body_dur": 80.50,
        "cta_idx": 1,
        "stamp": "1.5 KM · -40 °C",
        "hook": "HUELLAS DESCALZAS",
        "subhook": "HACIA EL CEDRO",
        "cta": "Suscríbete a PASADO OSCURO",
        "images": [
            ("g05_barefoot_footprints.jpg", 0.0, 42.0),
            ("g06_cedar_tree_dark.jpg", 42.0, 88.0),
        ],
    },
    {
        "id": "s3",
        "slug": "paso-dyatlov-s3-expediente-sellado",
        "start": 1339.70,
        "body_dur": 80.50,
        "cta_idx": 2,
        "stamp": "CASO CERRADO · MAYO 1959",
        "hook": "EXPEDIENTE SELLADO",
        "subhook": "¿QUÉ OCULTARON?",
        "cta": "Suscríbete a PASADO OSCURO",
        "images": [
            ("g08_secret_dossier_desk.jpg", 0.0, 42.0),
            ("g07_searchers_probes.jpg", 42.0, 88.0),
        ],
    },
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


def build_short(spec: dict, cta_frags: list[dict]) -> None:
    cta_item = cta_frags[spec["cta_idx"]]
    cta_wav = CTA_DIR / cta_item["file"]
    cta_dur = float(cta_item["duration_s"])
    gap = 0.45
    total_dur = round(spec["body_dur"] + gap + cta_dur + 0.35, 3)

    out_dir = SHORTS_DIR / spec["id"]
    out_dir.mkdir(parents=True, exist_ok=True)
    ass_path = out_dir / f"{spec['slug']}.ass"
    wav_path = out_dir / f"{spec['slug']}-mix.wav"
    out_mp4 = out_dir / f"{spec['slug']}-delivery.mp4"

    cta_st = round(spec["body_dur"] + gap, 2)
    ass_txt = f"""[Script Info]
Title: {spec['slug']}
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Brand,DejaVu Serif,34,&H0088CBE8,&H000000FF,&H00000000,&H90000000,1,0,0,0,100,100,4,0,1,3,2,8,80,80,145,1
Style: Stamp,DejaVu Sans Mono,28,&H00D2E6F0,&H000000FF,&H002C337A,&HFF2C337A,1,0,0,0,100,100,3,0,3,12,0,5,80,80,0,1
Style: Hook,DejaVu Serif,78,&H00D2E6F0,&H000000FF,&H00000000,&HAA000000,1,0,0,0,100,100,2,0,1,6,3,5,60,60,0,1
Style: SubHook,DejaVu Sans,48,&H0088CBE8,&H000000FF,&H00000000,&HAA000000,1,0,0,0,100,100,3,0,1,4,2,5,60,60,0,1
Style: CTA,DejaVu Sans,42,&H00D2E6F0,&H000000FF,&H002C337A,&HEE2C337A,1,0,0,0,100,100,1,0,3,18,0,2,70,70,220,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,0:00:00.00,{fmt_ass(total_dur)},Brand,,0,0,0,,PASADO OSCURO
Dialogue: 3,0:00:00.00,0:00:03.60,Stamp,,0,0,0,,{{\\fad(120,300)\\pos(540,680)}}{spec['stamp']}
Dialogue: 3,0:00:00.00,0:00:03.60,Hook,,0,0,0,,{{\\fad(120,300)\\pos(540,795)}}{spec['hook']}
Dialogue: 3,0:00:00.18,0:00:03.60,SubHook,,0,0,0,,{{\\fad(180,300)\\pos(540,895)}}{spec['subhook']}
Dialogue: 4,{fmt_ass(cta_st)},{fmt_ass(total_dur)},CTA,,0,0,0,,{{\\fad(200,150)}}{spec['cta']}  ▼
"""
    ass_path.write_text(ass_txt, encoding="utf-8")

    # Mix body audio (with smooth 0.5s fade out before CTA) + spoken CTA + tiny tail
    body_fo = max(0.0, spec["body_dur"] - 0.45)
    cta_delay_ms = int(round(cta_st * 1000))
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-ss", f"{spec['start']:.3f}", "-t", f"{spec['body_dur']:.3f}", "-i", str(MASTER_MIX),
        "-i", str(cta_wav),
        "-filter_complex",
        f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:st=0:d=0.25,afade=t=out:st={body_fo:.3f}:d=0.45[b];"
        f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.05,adelay={cta_delay_ms}|{cta_delay_ms}[c];"
        f"[0:a][b][c]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92[aout]",
        "-map", "[aout]", "-ar", "48000", "-ac", "2", "-t", f"{total_dur:.3f}",
        str(wav_path),
    ], check=True)

    # Render 1080x1920 video
    img1, _, t1 = spec["images"][0]
    img2, _, _ = spec["images"][1]
    d1 = round(t1, 3)
    d2 = round(total_dur - d1, 3)
    f1 = max(1, int(round(d1 * 30)))
    f2 = max(1, int(round(d2 * 30)))
    esc_ass = str(ass_path).replace(":", r"\:")
    fc = (
        f"[0:v]scale=3413:1920:force_original_aspect_ratio=increase,"
        f"crop=1080:1920:'(iw-1080)*(0.35+0.30*n/{f1})':0,eq=brightness=-0.05:contrast=1.08:saturation=0.90,setsar=1,fps=30,format=yuv420p[v0];"
        f"[1:v]scale=3413:1920:force_original_aspect_ratio=increase,"
        f"crop=1080:1920:'(iw-1080)*(0.65-0.30*n/{f2})':0,eq=brightness=-0.05:contrast=1.08:saturation=0.90,setsar=1,fps=30,format=yuv420p[v1];"
        f"[v0][v1]concat=n=2:v=1:a=0[vc];[vc]subtitles='{esc_ass}'[vout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-t", f"{d1:.3f}", "-i", str(MEDIA / img1),
        "-loop", "1", "-t", f"{d2:.3f}", "-i", str(MEDIA / img2),
        "-i", str(wav_path),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "2:a",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-b:v", "6M", "-maxrate", "8M", "-bufsize", "12M",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", str(out_mp4),
    ], check=True)
    print(f"OK {spec['id']}: {out_mp4.name} ({total_dur:.2f}s, cta@{cta_st:.1f}s, {out_mp4.stat().st_size/1e6:.1f} MB)")


def main() -> None:
    cta_frags = json.loads((CTA_DIR / "manifest.json").read_text(encoding="utf-8"))["fragments"]
    for spec in SHORTS:
        build_short(spec, cta_frags)


if __name__ == "__main__":
    main()

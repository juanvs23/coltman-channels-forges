#!/usr/bin/env python3
"""Clean full-timeline Brand v3 render for Paso Dyatlov v3 (El Silbon pattern):
- Original unbroken master-mix.wav (ZERO audio cut inside the video!)
- Intro plate overlaid with smooth alpha fade RIGHT ON spoken 'Esto es Pasado Oscuro' (129.7-132.1s)
- Outro End Screen (16.0s) cleanly at the end (no -c copy splice!)
- Scene 1 uses scene01_polaroid_tent.png (zero shimmer)
- Real transparent Brand v3 PNG marquees & location cards
- Zero .ass text boxes, zero top-right bug
- Single clean H.265 NVENC cq 23 delivery
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "pasado-oscuro" / "paso-dyatlov"
REVIEW = EP / "review"
MEDIA = REVIEW / "media"
OV = EP / "composition" / "brand-v3-overlays"
RENDERS = EP / "renders"
WORK = RENDERS / "work"
ORIG_WAV = WORK / "master-mix.wav"
FULL_WAV = WORK / "master-mix-with-outro.wav"
MUSIC_BED = ROOT / "assets" / "music" / "documentary-cold" / "aftermath.mp3"
OUT_DELIVERY = RENDERS / "paso-dyatlov-v3-delivery.mp4"

OUTRO_DUR = 16.0

# Overlay schedule (original unbroken audio timeline!)
OVERLAYS = [
    ("mq_00_prologo.png",      0.5,    6.5),
    ("loc_00_kholat.png",      7.5,    8.0),
    # Exact spoken "Esto es Pasado Oscuro." (129.73-132.10s) — smooth alpha overlay!
    ("_qa_kit_intro.png",    128.5,    7.5),
    ("mq_01_acto1.png",      188.5,    6.5),
    ("loc_02_sverdlovsk.png",195.5,    8.0),
    ("loc_03_auspiya.png",   292.0,    8.0),
    ("loc_05_otorten.png",   492.0,    8.0),
    ("mq_02_acto2.png",      585.5,    6.5),
    ("loc_08_cedro.png",     812.0,    8.0),
    ("mq_03_acto3.png",      924.2,    6.5),
    ("loc_09_barranco.png",  931.5,    7.5),
    ("mq_04_acto4.png",     1326.8,    6.5),
    ("mq_05_epilogo.png",   1605.3,    6.5),
]


def build_audio_with_outro(orig_dur: float) -> float:
    total = round(orig_dur + OUTRO_DUR, 3)
    outro_delay = int(round(orig_dur * 1000))
    fc = (
        f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo[a_main];"
        f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{OUTRO_DUR:.3f},asetpts=PTS-STARTPTS,"
        f"volume=0.22,afade=t=in:st=0:d=0.7,afade=t=out:st={OUTRO_DUR-1.8:.3f}:d=1.8,"
        f"adelay={outro_delay}|{outro_delay}[a_outro];"
        f"[0:a][a_main][a_outro]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92[aout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
        "-i", str(ORIG_WAV),
        "-ss", "120", "-t", f"{OUTRO_DUR:.3f}", "-i", str(MUSIC_BED),
        "-filter_complex", fc,
        "-map", "[aout]", "-ar", "48000", "-ac", "2", "-t", f"{total:.3f}",
        str(FULL_WAV),
    ], check=True)
    print(f"AUDIO OK: {FULL_WAV.name} ({total:.2f}s, {FULL_WAV.stat().st_size/1e6:.1f} MB)")
    return total


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    proj = json.loads((REVIEW / "project.json").read_text(encoding="utf-8"))
    media_by_id = {m["id"]: m for m in proj["media"]}
    orig_dur = max(float(c["start"]) + float(c["duration"]) for c in proj["clips"] if c.get("track") == "A1")

    total_dur = build_audio_with_outro(orig_dur)

    v1 = sorted([c for c in proj["clips"] if c.get("track") == "V1"], key=lambda x: x["start"])
    v2 = sorted([c for c in proj["clips"] if c.get("track") == "V2" and c.get("kind") == "image"], key=lambda x: x["start"])

    points = {0.0, orig_dur}
    for c in v1 + v2:
        points.add(max(0.0, min(orig_dur, float(c["start"]))))
        points.add(max(0.0, min(orig_dur, float(c["start"]) + float(c["duration"]))))
    ts = sorted(points)

    segs = []
    for a, b in zip(ts, ts[1:]):
        if b - a < 0.15:
            continue
        mid = (a + b) / 2.0
        chosen = None
        for c in v2:
            if c["start"] <= mid <= c["start"] + c["duration"]:
                chosen = c
                break
        if chosen is None:
            for c in v1:
                if c["start"] <= mid <= c["start"] + c["duration"]:
                    chosen = c
                    break
        if chosen is None:
            chosen = v1[-1]
        img = MEDIA / media_by_id[chosen["mediaId"]]["name"]
        if img.name == "dyatlov-tent-found-1959.jpg":
            img = OV / "scene01_polaroid_tent.png"
        segs.append((img, b - a, False))

    # Append clean Outro plate at the end
    segs.append((OV / "_qa_kit_outro.png", OUTRO_DUR, True))

    concat_list = WORK / "concat_ov_clean.txt"
    lines = []
    for i, (img, dur, is_outro) in enumerate(segs):
        seg_mp4 = WORK / f"ovc_seg_{i:02d}.mp4"
        if is_outro:
            fo = max(0.0, dur - 1.0)
            vf = (
                "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                f"fade=t=in:st=0:d=0.6,fade=t=out:st={fo:.2f}:d=1.0,"
                "setsar=1,fps=30,format=yuv420p"
            )
        else:
            vf = (
                "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                "eq=contrast=1.05:brightness=-0.02:saturation=0.92,"
                "setsar=1,fps=30,format=yuv420p"
            )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(img),
            "-vf", vf,
            "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
            "-b:v", "0", "-pix_fmt", "yuv420p", "-g", "30", "-an",
            str(seg_mp4),
        ], check=True)
        lines.append(f"file '{seg_mp4}'\n")
        print(f"  seg {i:02d}/{len(segs)-1}: {img.name} ({dur:.1f}s)")
    concat_list.write_text("".join(lines), encoding="utf-8")

    inputs = ["-f", "concat", "-safe", "0", "-i", str(concat_list), "-i", str(FULL_WAV)]
    fc_parts = []
    last = "[0:v]"
    for idx, (fname, st, dur) in enumerate(OVERLAYS):
        in_i = idx + 2
        inputs += ["-loop", "1", "-t", f"{dur:.2f}", "-i", str(OV / fname)]
        ov_lbl = f"ov{idx}"
        out_lbl = f"v{idx}"
        fo_st = max(0.0, dur - 0.55)
        fc_parts.append(
            f"[{in_i}:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1,fade=t=out:st={fo_st:.2f}:d=0.55:alpha=1,"
            f"setpts=PTS-STARTPTS+{st:.2f}/TB[{ov_lbl}]"
        )
        fc_parts.append(
            f"{last}[{ov_lbl}]overlay=0:0:enable='between(t,{st:.2f},{st+dur:.2f})':eof_action=pass[{out_lbl}]"
        )
        last = f"[{out_lbl}]"

    tmp_out = RENDERS / "paso-dyatlov-v3-delivery-final.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", last, "-map", "1:a",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-g", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total_dur:.3f}",
        "-movflags", "+faststart",
        str(tmp_out),
    ], check=True)
    tmp_out.replace(OUT_DELIVERY)

    for f in WORK.glob("ovc_seg_*.mp4"):
        f.unlink(missing_ok=True)
    for f in WORK.glob("clean_seg_*.mp4"):
        f.unlink(missing_ok=True)
    concat_list.unlink(missing_ok=True)
    print(f"PERFECT FINAL OK: {OUT_DELIVERY} ({OUT_DELIVERY.stat().st_size/1e6:.1f} MB, {total_dur:.2f}s)")


if __name__ == "__main__":
    main()

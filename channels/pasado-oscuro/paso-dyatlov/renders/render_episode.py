#!/usr/bin/env python3
"""Render Paso Dyatlov v3 (28:18) master H.264 8M from verified FableCut project.json."""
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


def build_master_audio(proj: dict, total_dur: float, out_wav: Path) -> None:
    """Mix A1 (narration-full.wav) + A2 (CC BY stems with fades) + A3 (SFX)."""
    media_by_id = {m["id"]: m for m in proj["media"]}
    inputs = ["-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    filters = []
    mix_labels = ["[0:a]"]
    idx = 1

    # A1 — full joined narration (exact authored pauses already baked inside)
    narr = EP / "audio" / "narration-full.wav"
    inputs += ["-i", str(narr)]
    filters.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[a1]")
    mix_labels.append("[a1]")
    idx += 1

    # A2 — music clips with gentle fade-in/out & track gain
    a2_clips = [c for c in proj["clips"] if c.get("track") == "A2"]
    for i, c in enumerate(a2_clips):
        m = media_by_id[c["mediaId"]]
        p = MEDIA / m["name"]
        if not p.exists():
            continue
        dur = float(c["duration"])
        st_ms = int(round(float(c["start"]) * 1000))
        vol = float(c.get("props", {}).get("volume", 0.16)) * 0.42  # track gain -9dB feel under voice
        fi = min(2.0, dur * 0.2)
        fo_st = max(0.0, dur - min(2.5, dur * 0.2))
        inputs += ["-i", str(p)]
        lbl = f"m{i}"
        filters.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d={fi:.2f},afade=t=out:st={fo_st:.2f}:d=2.2,"
            f"volume={vol:.4f},adelay={st_ms}|{st_ms}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")
        idx += 1

    # A3 — SFX clips
    a3_clips = [c for c in proj["clips"] if c.get("track") == "A3"]
    for i, c in enumerate(a3_clips):
        m = media_by_id[c["mediaId"]]
        p = MEDIA / m["name"]
        if not p.exists():
            continue
        st_ms = int(round(float(c["start"]) * 1000))
        vol = float(c.get("props", {}).get("volume", 0.28)) * 0.56
        inputs += ["-i", str(p)]
        lbl = f"s{i}"
        filters.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"volume={vol:.4f},adelay={st_ms}|{st_ms}[{lbl}]"
        )
        mix_labels.append(f"[{lbl}]")
        idx += 1

    fc = (
        ";".join(filters)
        + ";"
        + "".join(mix_labels)
        + f"amix=inputs={len(mix_labels)}:duration=first:normalize=0,alimiter=limit=0.92[aout]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        *inputs,
        "-filter_complex", fc,
        "-map", "[aout]",
        "-ar", "48000", "-ac", "2", "-t", f"{total_dur:.3f}",
        str(out_wav),
    ], check=True)
    print(f"AUDIO OK: {out_wav.name} ({out_wav.stat().st_size/1e6:.1f} MB, {total_dur:.1f}s)")


def build_video_segments(proj: dict, total_dur: float) -> Path:
    """Build flat non-overlapping 1920x1080 timeline segments from V1 + V2 forensic plates."""
    media_by_id = {m["id"]: m for m in proj["media"]}
    v1 = sorted([c for c in proj["clips"] if c.get("track") == "V1"], key=lambda x: x["start"])
    v2 = sorted([c for c in proj["clips"] if c.get("track") == "V2" and c.get("kind") == "image"], key=lambda x: x["start"])

    # Build event boundaries so V2 forensic map plates cleanly replace V1 during their spans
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
        chosen = None
        is_map = False
        for c in v2:
            if c["start"] <= mid <= c["start"] + c["duration"]:
                chosen = c
                is_map = True
                break
        if chosen is None:
            for c in v1:
                if c["start"] <= mid <= c["start"] + c["duration"]:
                    chosen = c
                    break
        if chosen is None:
            chosen = v1[-1]
        img = MEDIA / media_by_id[chosen["mediaId"]]["name"]
        segs.append((img, b - a, is_map))

    concat_list = WORK / "concat.txt"
    lines = []
    for i, (img, dur, is_map) in enumerate(segs):
        seg_mp4 = WORK / f"seg_{i:02d}.mp4"
        frames = max(1, int(round(dur * 30)))
        if is_map:
            vf = (
                "scale=1920:1080:force_original_aspect_ratio=increase,"
                "crop=1920:1080,setsar=1,fps=30,format=yuv420p"
            )
        else:
            # Subtle slow zoom-in documentary motion (zero jitter)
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
            "-c:v", "libx264", "-preset", "veryfast", "-b:v", "8M", "-maxrate", "8M", "-bufsize", "16M",
            "-pix_fmt", "yuv420p", "-an",
            str(seg_mp4),
        ], check=True)
        lines.append(f"file '{seg_mp4}'\n")
        print(f"  seg {i:02d}/{len(segs)-1}: {img.name} ({dur:.1f}s, map={is_map})")

    concat_list.write_text("".join(lines), encoding="utf-8")
    return concat_list


def main() -> None:
    RENDERS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    proj = json.loads((REVIEW / "project.json").read_text(encoding="utf-8"))
    total_dur = max(float(c["start"]) + float(c["duration"]) for c in proj["clips"] if c.get("track") == "A1")

    master_wav = WORK / "master-mix.wav"
    build_master_audio(proj, total_dur, master_wav)
    concat_list = build_video_segments(proj, total_dur)

    master_mp4 = RENDERS / "paso-dyatlov-v3-master.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-i", str(master_wav),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total_dur:.3f}",
        "-movflags", "+faststart",
        str(master_mp4),
    ], check=True)
    print(f"MASTER OK: {master_mp4} ({master_mp4.stat().st_size/1e6:.1f} MB, {total_dur:.1f}s)")


if __name__ == "__main__":
    main()

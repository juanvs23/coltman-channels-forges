#!/usr/bin/env python3
"""Generalized deterministic 2.5D render tool (reusable from render_v5_25d.py).

CLI: python3 tools/render_25d.py <plan.yaml> [--dry-run]

Plan YAML declares:
  channel: str
  episode_dir: str
  narration_wav: str
  output_mp4: str
  outro_png: str
  outro_dur_s: float (default 16.0)
  fps: int (default 30)
  width: int (default 1920)
  height: int (default 1080)
  timeline: list of {file, start_s, end_s, motion: push|pull|drift, particles: dust|ash|none, host: bool}
  music_beds: list of {file, start_s, end_s, volume}
  overlays: list of {file, start_s, duration_s}
  sfx_cues: list of {time_s, kind: whoosh|impact}

Deterministic logic preserved from render_v5_25d.py:
- 12s reusable dust/ash particle loops (seeded RNG)
- 4K supersampled zoompan (push/pull/drift)
- Candlelight pulse on host:true frames
- Music beds with crossfade and lowpass 3200
- SFX (whoosh/impact)
- Overlays with fade alpha
- Outro segment
- Single-pass hevc_nvenc cq 23 uniform -g 30 (ZERO -c copy splices)
"""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Deterministic 2.5D render from plan YAML")
    ap.add_argument("plan", type=Path, help="Path to plan.yaml")
    ap.add_argument("--dry-run", action="store_true", help="Validate only, do not run ffmpeg")
    return ap.parse_args()


def load_plan(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve_path(base: Path, rel: str) -> Path:
    p = Path(rel)
    if p.is_absolute():
        return p
    return (base / rel).resolve()


def probe_dur(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path)
        ],
        text=True,
    ).strip()
    return float(out)


def gen_particle_loop(
    out_mov: Path, duration_s: float, mode: str, fps: int, width: int, height: int
) -> None:
    """Reusable deterministic 12s transparent particle loop (tiled via -stream_loop -1)."""
    from PIL import Image, ImageDraw

    n_frames = int(round(duration_s * fps))
    seed = 50101 if mode == "dust" else 50102
    rng = random.Random(seed)
    count = 85 if mode == "dust" else 120

    particles = [{
        "x": rng.uniform(0, width), "y": rng.uniform(0, height),
        "r": rng.uniform(1.4, 3.6) if mode == "dust" else rng.uniform(1.2, 3.0),
        "vx": rng.uniform(-12, 12) if mode == "dust" else rng.uniform(-38, -14),
        "vy": rng.uniform(-22, -8) if mode == "dust" else rng.uniform(10, 28),
        "a": rng.uniform(0.16, 0.54) if mode == "dust" else rng.uniform(0.15, 0.45),
        "ph": rng.uniform(0, math.tau),
    } for _ in range(count)]

    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(fps),
        "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(out_mov),
    ], stdin=subprocess.PIPE)

    assert proc.stdin is not None
    for f in range(n_frames):
        t = f / fps
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        for p in particles:
            x = (p["x"] + p["vx"] * t + math.sin(t * math.tau / duration_s + p["ph"]) * 10.0) % width
            y = (p["y"] + p["vy"] * t) % height
            tw = 0.65 + 0.35 * math.sin(t * math.tau * 2 / duration_s + p["ph"])
            al = int(255 * p["a"] * tw)
            col = (232, 198, 118, al) if mode == "dust" else (205, 194, 174, al)
            r = p["r"]
            dr.ellipse((x - r, y - r, x + r, y + r), fill=col)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"particle loop failed: {mode}")
    print(f"OK particle loop ({mode}, {duration_s:.1f}s)")


def build_audio(
    plan: dict[str, Any], work_dir: Path, total_dur: float, orig_dur: float,
    narration_wav: Path, music_root: Path, sfx_whoosh: Path, sfx_impact: Path,
    fps: int
) -> Path:
    """Build master audio mix. Returns path to mixed WAV."""
    full_wav = work_dir / "master-mix.wav"
    inputs = [
        "-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", f"anullsrc=r=48000:cl=stereo",
        "-i", str(narration_wav)
    ]
    fc = ["[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0[narr]"]
    labels = ["[0:a]", "[narr]"]
    idx = 2

    for i, bed in enumerate(plan.get("music_beds", [])):
        rel = bed["file"]
        st = float(bed["start_s"])
        en = float(bed["end_s"])
        vol = float(bed["volume"])
        ec = min(en, total_dur)
        dur = ec - st
        if dur <= 1.0:
            continue
        inputs += ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(music_root / rel)]
        dm = int(round(st * 1000))
        lbl = f"m{i}"
        fc.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,lowpass=f=3200,volume={vol:.3f},"
            f"afade=t=in:st=0:d=2.0,afade=t=out:st={max(0.0, dur-2.5):.2f}:d=2.5,adelay={dm}|{dm}[{lbl}]"
        )
        labels.append(f"[{lbl}]")
        idx += 1

    for j, cue in enumerate(plan.get("sfx_cues", [])):
        st = float(cue["time_s"])
        kind = cue["kind"]
        if st >= total_dur - 0.5:
            continue
        src = sfx_whoosh if kind == "whoosh" else sfx_impact
        vol = 0.20 if kind == "whoosh" else 0.16
        inputs += ["-i", str(src)]
        dm = int(round(st * 1000))
        lbl = f"s{j}"
        fc.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol:.3f},adelay={dm}|{dm}[{lbl}]"
        )
        labels.append(f"[{lbl}]")
        idx += 1

    fc.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.92[aout]")

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", *inputs,
        "-filter_complex", ";".join(fc), "-map", "[aout]",
        "-ar", "48000", "-ac", "2", "-t", f"{total_dur:.3f}", str(full_wav),
    ], check=True)
    print(f"AUDIO OK: {full_wav.name} ({total_dur:.2f}s, {full_wav.stat().st_size / 1e6:.1f} MB)")
    return full_wav


def build_segment(
    img_path: Path, pmov: Path, seg_out: Path, dur: float, nf: int,
    mode: str, is_host: bool, fps: int, width: int, height: int
) -> None:
    """Build a single timeline segment with 2.5D motion, particles, grading, vignette."""
    if mode == "push":
        zp = (
            f"zoompan=z='1+0.065*(on/{nf})':"
            f"x='iw/2-(iw/zoom/2)':y='ih*0.44-(ih/zoom*0.44)':"
            f"d={nf}:s={width}x{height}:fps={fps}"
        )
    elif mode == "pull":
        zp = (
            f"zoompan=z='1.065-0.060*(on/{nf})':"
            f"x='iw/2-(iw/zoom/2)':y='ih*0.46-(ih/zoom*0.46)':"
            f"d={nf}:s={width}x{height}:fps={fps}"
        )
    else:  # drift
        zp = (
            f"zoompan=z='1.02+0.05*(on/{nf})':"
            f"x='(iw/2-(iw/zoom/2))+(iw*0.03*(on/{nf}))':"
            f"y='ih*0.46-(ih/zoom*0.46)':"
            f"d={nf}:s={width}x{height}:fps={fps}"
        )

    grade = (
        "eq=brightness='0.012*sin(2*PI*t*1.8)+0.007*sin(2*PI*t*4.1)':contrast=1.04:saturation=1.02"
        if is_host else "eq=contrast=1.05:saturation=0.98"
    )

    fc = (
        f"[0:v]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,{zp},format=rgba,{grade}[bg];"
        f"[bg][1:v]overlay=0:0:shortest=1:format=auto,"
        f"fade=t=in:st=0:d=0.45,fade=t=out:st={max(0.0, dur-0.45):.2f}:d=0.45,"
        f"vignette=angle=PI/4.6,format=yuv420p[vout]"
    )

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(img_path), "-stream_loop", "-1", "-i", str(pmov),
        "-filter_complex", fc, "-map", "[vout]",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-g", "30", "-t", f"{dur:.3f}", "-an",
        str(seg_out),
    ], check=True)


def build_outro(
    outro_png: Path, outro_mp4: Path, outro_dur: float, fps: int, width: int, height: int
) -> None:
    """Build outro segment."""
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-t", f"{outro_dur:.3f}", "-i", str(outro_png),
        "-vf", (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"fade=t=in:st=0:d=0.6,fade=t=out:st={outro_dur-1.0:.2f}:d=1.0,setsar=1,fps={fps},format=yuv420p"
        ),
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-g", "30", "-an",
        str(outro_mp4),
    ], check=True)


def build_final(
    concat_list: Path, full_wav: Path, tmp_out: Path, plan: dict[str, Any],
    overlays_dir: Path, total_dur: float, fps: int, width: int, height: int
) -> None:
    """Final pass: composite overlays onto continuous video + audio."""
    inputs = ["-f", "concat", "-safe", "0", "-i", str(concat_list), "-i", str(full_wav)]
    fc_parts = []
    last = "[0:v]"

    for idx, ov in enumerate(plan.get("overlays", [])):
        fname = ov["file"]
        st = float(ov["start_s"])
        dur = float(ov["duration_s"])
        in_i = idx + 2
        inputs += ["-loop", "1", "-t", f"{dur:.2f}", "-i", str(overlays_dir / fname)]
        ov_lbl, out_lbl = f"ov{idx}", f"v{idx}"
        fo_st = max(0.0, dur - 0.55)
        fc_parts.append(
            f"[{in_i}:v]format=rgba,fade=t=in:st=0:d=0.45:alpha=1,fade=t=out:st={fo_st:.2f}:d=0.55:alpha=1,"
            f"setpts=PTS-STARTPTS+{st:.2f}/TB[{ov_lbl}]"
        )
        fc_parts.append(
            f"{last}[{ov_lbl}]overlay=0:0:enable='between(t,{st:.2f},{st+dur:.2f})':eof_action=pass[{out_lbl}]"
        )
        last = f"[{out_lbl}]"

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", last, "-map", "1:a",
        "-c:v", "hevc_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23",
        "-b:v", "0", "-pix_fmt", "yuv420p", "-tag:v", "hvc1", "-g", "30",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total_dur:.3f}", "-movflags", "+faststart",
        str(tmp_out),
    ], check=True)


def main() -> int:
    args = parse_args()

    plan = load_plan(args.plan)
    plan_dir = args.plan.parent

    # Resolve paths relative to plan directory
    episode_dir = resolve_path(plan_dir, plan["episode_dir"])
    narration_wav = resolve_path(plan_dir, plan["narration_wav"])
    output_mp4 = resolve_path(plan_dir, plan["output_mp4"])
    outro_png = resolve_path(plan_dir, plan["outro_png"])

    outro_dur = float(plan.get("outro_dur_s", 16.0))
    fps = int(plan.get("fps", 30))
    width = int(plan.get("width", 1920))
    height = int(plan.get("height", 1080))

    timeline = plan.get("timeline", [])
    music_beds = plan.get("music_beds", [])
    overlays = plan.get("overlays", [])
    sfx_cues = plan.get("sfx_cues", [])

    # Global asset roots (same as original)
    ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
    MUSIC_ROOT = ROOT / "assets" / "music"
    SFX_WHOOSH = ROOT / "assets" / "sfx" / "whoosh-short.mp3"
    SFX_IMPACT = ROOT / "assets" / "sfx" / "impact-bass-1.mp3"

    # Validation
    if not narration_wav.exists():
        print(f"ERROR: narration_wav not found: {narration_wav}", file=sys.stderr)
        return 1
    if not outro_png.exists():
        print(f"ERROR: outro_png not found: {outro_png}", file=sys.stderr)
        return 1
    if not SFX_WHOOSH.exists():
        print(f"ERROR: SFX whoosh not found: {SFX_WHOOSH}", file=sys.stderr)
        return 1
    if not SFX_IMPACT.exists():
        print(f"ERROR: SFX impact not found: {SFX_IMPACT}", file=sys.stderr)
        return 1

    missing = []
    for item in timeline:
        p = episode_dir / "assets" / "generated" / item["file"]
        if not p.exists():
            missing.append(p)
    for bed in music_beds:
        p = MUSIC_ROOT / bed["file"]
        if not p.exists():
            missing.append(p)
    overlays_dir = episode_dir / "composition" / "brand-v3-overlays"
    for ov in overlays:
        p = overlays_dir / ov["file"]
        if not p.exists():
            missing.append(p)

    if missing:
        for p in missing:
            print(f"ERROR: missing asset: {p}", file=sys.stderr)
        return 1

    # Dry-run summary
    host_count = sum(1 for t in timeline if t.get("host", False))
    dust_count = sum(1 for t in timeline if t.get("particles") == "dust")
    ash_count = sum(1 for t in timeline if t.get("particles") == "ash")
    none_count = sum(1 for t in timeline if t.get("particles") == "none")

    print("=== DRY RUN VALIDATION ===")
    print(f"Plan: {args.plan}")
    print(f"Episode dir: {episode_dir}")
    print(f"Narration: {narration_wav}")
    print(f"Output: {output_mp4}")
    print(f"Outro: {outro_png} ({outro_dur}s)")
    print(f"Resolution: {width}x{height} @ {fps}fps")
    print(f"Timeline scenes: {len(timeline)} (host={host_count}, dust={dust_count}, ash={ash_count}, none={none_count})")
    print(f"Music beds: {len(music_beds)}")
    print(f"Overlays: {len(overlays)}")
    print(f"SFX cues: {len(sfx_cues)}")
    print("All files exist. Ready to render.")
    if args.dry_run:
        return 0

    # --- Actual render ---
    work_dir = episode_dir / "renders" / "work_25d"
    renders_dir = episode_dir / "renders"
    work_dir.mkdir(parents=True, exist_ok=True)
    renders_dir.mkdir(parents=True, exist_ok=True)

    orig_dur = probe_dur(narration_wav)
    total_dur = round(orig_dur + outro_dur, 3)

    # Build audio
    full_wav = build_audio(
        plan, work_dir, total_dur, orig_dur,
        narration_wav, MUSIC_ROOT, SFX_WHOOSH, SFX_IMPACT, fps
    )

    # Generate particle loops (12s reusable)
    dust_mov = work_dir / "dust_loop.mov"
    ash_mov = work_dir / "ash_loop.mov"
    if not dust_mov.exists():
        gen_particle_loop(dust_mov, 12.0, "dust", fps, width, height)
    if not ash_mov.exists():
        gen_particle_loop(ash_mov, 12.0, "ash", fps, width, height)

    # Build timeline segments
    concat_list = work_dir / "concat_25d.txt"
    lines = []
    generated_dir = episode_dir / "assets" / "generated"

    for i, item in enumerate(timeline):
        img = generated_dir / item["file"]
        st = float(item["start_s"])
        en = float(item["end_s"])
        mode = item["motion"]
        pmode = item["particles"]
        is_host = bool(item.get("host", False))

        end_t = orig_dur if i == len(timeline) - 1 else en
        dur = end_t - st
        nf = max(1, int(round(dur * fps)))
        seg_mp4 = work_dir / f"seg_{i:02d}.mp4"

        pmov = dust_mov if pmode == "dust" else ash_mov
        build_segment(img, pmov, seg_mp4, dur, nf, mode, is_host, fps, width, height)

        lines.append(f"file '{seg_mp4}'\n")
        print(f"  seg {i:02d}/{len(timeline)}: {item['file']} ({dur:.1f}s, {mode}, {pmode}{' HOST' if is_host else ''})", flush=True)

    # Outro segment
    outro_mp4 = work_dir / f"seg_{len(timeline):02d}_outro.mp4"
    build_outro(outro_png, outro_mp4, outro_dur, fps, width, height)
    lines.append(f"file '{outro_mp4}'\n")

    concat_list.write_text("".join(lines), encoding="utf-8")

    # Final composite
    tmp_out = renders_dir / f"{output_mp4.stem}-tmp.mp4"
    build_final(concat_list, full_wav, tmp_out, plan, overlays_dir, total_dur, fps, width, height)

    tmp_out.replace(output_mp4)

    # Cleanup work files
    for f in work_dir.glob("seg_*.mp4"):
        f.unlink(missing_ok=True)
    concat_list.unlink(missing_ok=True)

    print(f"PERFECT 2.5D DELIVERY OK: {output_mp4} ({output_mp4.stat().st_size / 1e6:.1f} MB, {total_dur:.2f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
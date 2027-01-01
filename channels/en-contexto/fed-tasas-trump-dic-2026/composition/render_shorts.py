#!/usr/bin/env python3
"""Deterministic 1080x1920 @ 30fps vertical Short renderer for fed-tasas-trump-dic-2026 (en-contexto).

Uses En Contexto 'pizarra-editorial' branding, bold kinetic captions synced to voice-forge
fragments manifest, safe-zone aware layout (clears TikTok/Reels/Shorts bottom & right UI),
and overlays channels/en-contexto/templates/components/short-endcard-1080x1920.png on the final 5.5s.
"""
from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
EP = Path(__file__).resolve().parent.parent
ENDCARD = ROOT / "channels/en-contexto/templates/components/short-endcard-1080x1920.png"
MUSIC = ROOT / "assets/music/documentary-cold/crypto.mp3"
W, H = 1080, 1920
FPS = 30

BG = (244, 245, 242)
SURFACE = (255, 255, 255)
GRID = (224, 228, 223)
INK = (20, 25, 31)
SOFT = (74, 85, 99)
BLUE = (30, 91, 132)
RED = (214, 59, 47)
YELLOW = (242, 201, 76)

BADGES = {
    "s1": ("ACTA PENAL · 2026", "POWELL vs DOJ", RED),
    "s2": ("GIRO IRÓNICO · DIC 2026", "WARSH SUBE 12–0", BLUE),
    "s3": ("SIN HUMO · 2027", "TASAS vs DEUDA", YELLOW),
}

_FC: dict[tuple[bool, int], ImageFont.FreeTypeFont] = {}


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    k = (bold, size)
    if k in _FC:
        return _FC[k]
    cands = (
        ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf")
        if bold else
        ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf")
    )
    for c in cands:
        if Path(c).exists():
            _FC[k] = ImageFont.truetype(c, size)
            return _FC[k]
    return ImageFont.load_default()


def render_short(s: dict) -> Path:
    sid = s["id"]
    sdir = EP / "shorts" / sid
    nar_wav = sdir / "narration.wav"
    man = json.loads((sdir / "fragments/manifest.json").read_text(encoding="utf-8"))
    frags = man["fragments"]
    nar_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(nar_wav)],
        text=True,
    ).strip())

    # Pad 2.5s cleanly if needed so end-card has room and duration clears >60s Creator Rewards floor
    total_dur = max(62.5, min(88.0, nar_dur + 1.2))
    mixed_wav = sdir / "short-master.wav"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(nar_wav),
        "-stream_loop", "-1", "-i", str(MUSIC),
        "-filter_complex",
        f"[0:a]apad=whole_dur={total_dur:.3f},aresample=48000[vox];"
        f"[1:a]atrim=0:{total_dur:.3f},volume=0.075,afade=t=in:st=0:d=1.2,afade=t=out:st={max(0, total_dur-2.5):.3f}:d=2.5,aresample=48000[bed];"
        f"[vox][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.891:level=disabled[out]",
        "-map", "[out]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(mixed_wav),
    ], check=True)

    # Build fragment timeline
    lines = []
    t = 0.0
    for fr in frags:
        d_s = float(fr["duration_s"])
        p_s = float(fr.get("pause_after_ms", 0)) / 1000.0
        lines.append((t, t + d_s, str(fr["text"])))
        t += d_s + p_s

    # Static base vertical canvas
    eyebrow, big_tag, accent = BADGES.get(sid, ("EN CONTEXTO", "2026", BLUE))
    base = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(base)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rectangle([(0, 0), (W, 20)], fill=BLUE)
    d.rectangle([(0, 20), (18, H)], fill=accent)

    # Top brand header
    d.rounded_rectangle((62, 76, 114, 128), radius=12, fill=BLUE, outline=INK, width=4)
    d.ellipse((78, 92, 98, 112), fill=YELLOW)
    d.text((134, 83), "EN CONTEXTO", font=font(34), fill=INK)

    # Eyebrow pill
    f_ey = font(28)
    eb = d.textbbox((0, 0), eyebrow, font=f_ey)
    pw = (eb[2] - eb[0]) + 48
    d.rounded_rectangle((62, 186, 62 + pw, 248), radius=12, fill=YELLOW, outline=INK, width=4)
    d.text((86, 200), eyebrow, font=f_ey, fill=INK)

    # Hero title card (upper middle, stays clear of right/bottom UI chrome)
    cx0, cy0, cx1, cy1 = 62, 290, 960, 740
    d.rounded_rectangle((cx0 + 10, cy0 + 10, cx1 + 10, cy1 + 10), radius=24, fill=INK)
    d.rounded_rectangle((cx0, cy0, cx1, cy1), radius=24, fill=SURFACE, outline=INK, width=5)
    d.rectangle((cx0, cy0 + 28, cx0 + 20, cy1 - 28), fill=accent)
    f_hero = font(60)
    tlines = textwrap.wrap(s["title"], width=18)[:5]
    hy = cy0 + max(48, ((cy1 - cy0) - len(tlines) * 76) // 2)
    for tl in tlines:
        d.text((cx0 + 54, hy), tl, font=f_hero, fill=INK)
        hy += 76

    # Accent tag bar below hero
    d.rounded_rectangle((62, 778, 560, 846), radius=12, fill=BLUE if accent != BLUE else RED, outline=INK, width=4)
    d.text((92, 794), big_tag, font=font(32), fill=SURFACE)

    raw_mp4 = sdir / f"{sid}-raw.mp4"
    deliv_mp4 = sdir / f"fed-tasas-{sid}-delivery.mp4"
    total_frames = int(round(total_dur * FPS))
    proc = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(mixed_wav),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "6M", "-bufsize", "12M",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(raw_mp4),
    ], stdin=subprocess.PIPE)
    assert proc.stdin is not None

    li = 0
    cached_key = None
    cached_bytes = b""
    for fidx in range(total_frames):
        ts = fidx / FPS
        while li + 1 < len(lines) and ts >= lines[li + 1][0]:
            li += 1
        sub = lines[li][2] if (lines[li][0] <= ts <= lines[li][1] + 0.3) else ""
        pstep = fidx // 6
        key = (sub, pstep)
        if key != cached_key:
            fr_img = base.copy()
            fd = ImageDraw.Draw(fr_img)
            # Safe-zone caption card (above end-card y=1310!)
            if sub:
                bx0, by0, bx1, by1 = 62, 910, 940, 1260
                fd.rounded_rectangle((bx0 + 8, by0 + 8, bx1 + 8, by1 + 8), radius=20, fill=BLUE)
                fd.rounded_rectangle((bx0, by0, bx1, by1), radius=20, fill=INK)
                f_sub = font(42)
                slines = textwrap.wrap(sub, width=28)[:5]
                sy = by0 + max(28, ((by1 - by0) - len(slines) * 56) // 2)
                for sl in slines:
                    sb = fd.textbbox((0, 0), sl, font=f_sub)
                    sx = bx0 + ((bx1 - bx0) - (sb[2] - sb[0])) // 2
                    fd.text((sx, sy), sl, font=f_sub, fill=SURFACE)
                    sy += 56
            # Top thin progress bar
            fd.rectangle([(0, 0), (int(W * min(1.0, ts / total_dur)), 20)], fill=RED)
            cached_bytes = fr_img.tobytes()
            cached_key = key
        proc.stdin.write(cached_bytes)

    proc.stdin.close()
    assert proc.wait() == 0, f"ffmpeg failed on {sid}"

    # Apply official 9:16 end-card on final 5.5s via factory tool
    subprocess.run([
        "python3", str(ROOT / "tools/apply_short_endcard.py"),
        "en-contexto", str(raw_mp4), str(deliv_mp4), "--seconds", "5.5",
    ], check=True)
    raw_mp4.unlink(missing_ok=True)
    print(f"OK {sid} -> {deliv_mp4.name} ({total_dur:.2f}s, {deliv_mp4.stat().st_size / (1024*1024):.1f} MB)")
    return deliv_mp4


def main() -> int:
    ss = yaml.safe_load((EP / "script/shorts-scripts.yaml").read_text(encoding="utf-8"))
    for s in ss["shorts"]:
        render_short(s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

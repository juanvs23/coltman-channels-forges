#!/usr/bin/env python3
"""Deterministic 1920x1080 @ 30fps persistent-canvas renderer for fed-tasas-trump-dic-2026 (en-contexto).

Drives all 22 beats from assets/canvas-timeline.yaml + real subtitles from audio/timings.json,
styled with En Contexto's exact 'pizarra-editorial' palette from layout-contract.yaml.
Pipes raw RGB frames straight to ffmpeg H.264 8M master -> recode H.265 NVENC cq 23 delivery.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import textwrap
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

EP = Path(__file__).resolve().parent.parent
W, H = 1920, 1080
FPS = 30

# En Contexto — pizarra-editorial palette
BG = (244, 245, 242)      # #F4F5F2
SURFACE = (255, 255, 255) # #FFFFFF
GRID = (224, 228, 223)
INK = (20, 25, 31)        # #14191F
SOFT = (74, 85, 99)       # #4A5563
BLUE = (30, 91, 132)      # #1E5B84
RED = (214, 59, 47)       # #D63B2F
GREEN = (22, 122, 91)     # #167A5B
YELLOW = (242, 201, 76)   # #F2C94C

BOARD_META = {
    "headline_board":   ("ACTAS FOMC",      "30 DIC 2026",     RED,    "chart"),
    "intro_board":      ("EN CONTEXTO",     "31 DIC 2026",     BLUE,   "title"),
    "rate_mechanics":   ("MECÁNICA",        "TASA BASE",       BLUE,   "bars"),
    "brake_gas_diagram":("ANALOGÍA",        "FRENO vs GAS",    YELLOW, "scale"),
    "fiscal_debt_board":("DEUDA EE.UU.",    "FY2026 > $1T",    RED,    "bars"),
    "tradeoff_matrix":  ("EL DILEMA",       "CUERDA FLOJA",    BLUE,   "split"),
    "timeline_2026":    ("CRONOLOGÍA",      "ENE–ABR 2026",    RED,    "timeline"),
    "senate_board":     ("SENADO EE.UU.",   "BLOQUEO",         RED,    "lock"),
    "vote_scoreboard":  ("VOTACIÓN FOMC",   "12–0 UNÁNIME",    GREEN,  "score"),
    "macro_drivers":    ("MOTORES",         "PIB · IA · IPC",  BLUE,   "bars"),
    "clash_quote":      ("CHOQUE PÚBLICO",  "TRUTH SOCIAL",    RED,    "quote"),
    "cfo_survey_board": ("RICHMOND FED",    "CFO SURVEY",      YELLOW, "pie"),
    "impact_grid":      ("IMPACTO 2027",    "BOLSILLO · USD",  BLUE,   "impact"),
    "specialist_board": ("ANÁLISIS",        "KPMG · 2027",     RED,    "quote"),
    "closing_board":    ("CIERRE",          "EN CONTEXTO",     BLUE,   "title"),
}

_FONT_CACHE: dict[tuple[bool, int], ImageFont.FreeTypeFont] = {}


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    key = (bold, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    cands = (
        ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf")
        if bold else
        ("/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf")
    )
    f = None
    for c in cands:
        if Path(c).exists():
            f = ImageFont.truetype(c, size)
            break
    if f is None:
        f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def make_base_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    # Top editorial bar
    d.rectangle([(0, 0), (W, 74)], fill=SURFACE)
    d.rectangle([(0, 74), (W, 79)], fill=INK)
    # Mini logo badge
    d.rounded_rectangle((44, 15, 88, 59), radius=10, fill=BLUE, outline=INK, width=3)
    d.ellipse((58, 29, 74, 45), fill=YELLOW)
    d.text((104, 21), "EN CONTEXTO", font=font(28, True), fill=INK)
    d.rounded_rectangle((W - 256, 17, W - 44, 57), radius=8, fill=RED)
    d.ellipse((W - 236, 30, W - 222, 44), fill=SURFACE)
    d.text((W - 210, 25), "ACTUALIDAD", font=font(20, True), fill=SURFACE)
    return img


def draw_diagram(d: ImageDraw.ImageDraw, kind: str, box: tuple[int, int, int, int], accent: tuple[int, int, int]) -> None:
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "chart":
        pts = [(x0 + 40, y1 - 80), (x0 + 160, y1 - 80), (x0 + 160, y1 - 165),
               (x0 + 290, y1 - 165), (x0 + 290, y1 - 245), (x1 - 45, y0 + 90)]
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill=RED, width=10)
        for px, py in [pts[0], pts[2], pts[4], pts[5]]:
            d.ellipse((px - 12, py - 12, px + 12, py + 12), fill=RED, outline=SURFACE, width=4)
        d.text((x0 + 40, y1 - 62), "3.75%", font=font(24), fill=SOFT)
        d.text((x0 + 178, y1 - 208), "4.25%", font=font(28), fill=INK)
        d.text((x1 - 145, y0 + 38), "4.6%?", font=font(34), fill=RED)
    elif kind == "bars":
        vals = [("2025", 0.50, SOFT), ("SEP 26", 0.70, BLUE), ("DIC 26", 0.85, RED), ("2027*", 0.96, YELLOW)]
        bw = (x1 - x0 - 120) // len(vals)
        for i, (lbl, frac, col) in enumerate(vals):
            bx0 = x0 + 45 + i * (bw + 16)
            bh = int((y1 - y0 - 140) * frac)
            by0 = y1 - 75 - bh
            d.rounded_rectangle((bx0 + 4, by0 + 4, bx0 + bw - 8 + 4, y1 - 75 + 4), radius=8, fill=INK)
            d.rounded_rectangle((bx0, by0, bx0 + bw - 8, y1 - 75), radius=8, fill=col, outline=INK, width=3)
            d.text((bx0 + 6, y1 - 58), lbl, font=font(20), fill=INK)
    elif kind == "scale":
        d.line([(x0 + 70, cy + 40), (x1 - 70, cy - 20)], fill=INK, width=10)
        d.polygon([(cx - 32, y1 - 60), (cx + 32, y1 - 60), (cx, cy + 12)], fill=BLUE, outline=INK)
        d.rounded_rectangle((x0 + 40, cy - 30, x0 + 190, cy + 32), radius=10, fill=GREEN, outline=INK, width=3)
        d.text((x0 + 60, cy - 14), "IPC 2%", font=font(24), fill=SURFACE)
        d.rounded_rectangle((x1 - 190, cy - 90, x1 - 40, cy - 28), radius=10, fill=RED, outline=INK, width=3)
        d.text((x1 - 172, cy - 74), "DEUDA", font=font(24), fill=SURFACE)
    elif kind == "timeline":
        d.line([(x0 + 40, cy), (x1 - 40, cy)], fill=INK, width=8)
        marks = [("ENE", RED), ("MAR", BLUE), ("ABR", GREEN), ("DIC", RED)]
        step = (x1 - x0 - 120) // (len(marks) - 1)
        for i, (m, col) in enumerate(marks):
            mx = x0 + 60 + i * step
            d.ellipse((mx - 24, cy - 24, mx + 24, cy + 24), fill=col, outline=INK, width=4)
            d.text((mx - 24, cy + 36), m, font=font(22), fill=INK)
    elif kind == "score":
        d.rounded_rectangle((x0 + 40, cy - 105, x1 - 40, cy + 65), radius=20, fill=BLUE, outline=INK, width=5)
        f_big = font(110)
        txt = "12 – 0"
        bb = d.textbbox((0, 0), txt, font=f_big)
        tx = x0 + ((x1 - x0) - (bb[2] - bb[0])) // 2
        d.text((tx, cy - 82), txt, font=f_big, fill=SURFACE)
        d.text((x0 + 110, cy + 88), "UNANIMIDAD FOMC", font=font(26), fill=INK)
    elif kind == "pie":
        r = min((x1 - x0), (y1 - y0)) // 2 - 48
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start=0, end=270, fill=RED, outline=INK, width=4)
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start=270, end=360, fill=GREEN, outline=INK, width=4)
        d.text((x0 + 38, y1 - 56), "75% caja / deuda", font=font(24), fill=RED)
        d.text((x1 - 210, y1 - 56), "25% otro", font=font(24), fill=GREEN)
    elif kind == "split":
        mid = cx
        d.rounded_rectangle((x0 + 28, y0 + 50, mid - 12, y1 - 50), radius=14, fill=YELLOW, outline=INK, width=4)
        d.rounded_rectangle((mid + 12, y0 + 50, x1 - 28, y1 - 50), radius=14, fill=BLUE, outline=INK, width=4)
        d.text((x0 + 56, cy - 20), "BAJAS", font=font(34), fill=INK)
        d.text((mid + 44, cy - 20), "ALTAS", font=font(34), fill=SURFACE)
    elif kind == "lock":
        d.arc((cx - 72, cy - 132, cx + 72, cy + 12), start=180, end=0, fill=INK, width=18)
        d.rounded_rectangle((cx - 102, cy - 58, cx + 102, cy + 88), radius=20, fill=RED, outline=INK, width=6)
        d.ellipse((cx - 22, cy - 6, cx + 22, cy + 38), fill=SURFACE)
        d.rectangle((cx - 10, cy + 28, cx + 10, cy + 62), fill=SURFACE)
        d.text((cx - 140, cy + 114), "VETO · HASTA ABR", font=font(26), fill=INK)
    elif kind == "impact":
        labels = [("TESORO", RED), ("HIPOTECAS", BLUE), ("USD↑ LATAM", YELLOW)]
        bh = 82
        for i, (lbl, col) in enumerate(labels):
            ry = y0 + 96 + i * 116
            d.rounded_rectangle((x0 + 52, ry + 6, x1 - 44, ry + bh + 6), radius=14, fill=INK)
            d.rounded_rectangle((x0 + 44, ry, x1 - 52, ry + bh), radius=14, fill=col, outline=INK, width=4)
            fg = INK if col == YELLOW else SURFACE
            d.text((x0 + 82, ry + 24), lbl, font=font(30), fill=fg)
    elif kind == "quote":
        d.text((x0 + 36, y0 + 24), "“", font=font(140), fill=accent)
        d.line([(x0 + 44, y1 - 76), (x1 - 44, y1 - 76)], fill=INK, width=6)
        d.text((x0 + 44, y1 - 58), "FUENTE: FED · 2026", font=font(22), fill=SOFT)
    else:
        r = 110
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=accent, outline=INK, width=6)
        d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill=YELLOW, outline=INK, width=4)


def render_beat_card(base: Image.Image, beat: dict, idx: int, total: int) -> Image.Image:
    img = base.copy()
    d = ImageDraw.Draw(img)
    bname = beat.get("board", "headline_board")
    eyebrow, badge, accent, kind = BOARD_META.get(bname, ("ANÁLISIS", "2026", BLUE, "chart"))

    # Eyebrow pill
    f_ey = font(24, True)
    eb = d.textbbox((0, 0), f"{eyebrow}  ·  {badge}", font=f_ey)
    pw = (eb[2] - eb[0]) + 44
    d.rounded_rectangle((74, 128, 74 + pw, 180), radius=10, fill=YELLOW, outline=INK, width=4)
    d.text((96, 140), f"{eyebrow}  ·  {badge}", font=f_ey, fill=INK)

    # Beat counter
    d.text((W - 190, 142), f"{idx:02d} / {total:02d}", font=font(24, True), fill=SOFT)

    # Main editorial card (left) with hard offset shadow
    lx0, ly0, lx1, ly1 = 74, 212, 1140, 770
    d.rounded_rectangle((lx0 + 12, ly0 + 12, lx1 + 12, ly1 + 12), radius=22, fill=INK)
    d.rounded_rectangle((lx0, ly0, lx1, ly1), radius=22, fill=SURFACE, outline=INK, width=5)
    d.rectangle((lx0, ly0 + 26, lx0 + 18, ly1 - 26), fill=accent)

    # Wrapped anti-calco headline text
    txt = str(beat.get("on_screen_text", "")).strip()
    f_head = font(56, True)
    lines = textwrap.wrap(txt, width=25)
    if len(lines) > 5:
        f_head = font(46, True)
        lines = textwrap.wrap(txt, width=30)
    ty = ly0 + max(56, ((ly1 - ly0) - len(lines) * int(f_head.size * 1.28)) // 2)
    for ln in lines[:6]:
        d.text((lx0 + 58, ty), ln, font=f_head, fill=INK)
        ty += int(f_head.size * 1.28)

    # Right diagram card with hard offset shadow
    rx0, ry0, rx1, ry1 = 1184, 212, 1846, 770
    d.rounded_rectangle((rx0 + 12, ry0 + 12, rx1 + 12, ry1 + 12), radius=22, fill=INK)
    d.rounded_rectangle((rx0, ry0, rx1, ry1), radius=22, fill=SURFACE, outline=INK, width=5)
    draw_diagram(d, kind, (rx0, ry0, rx1, ry1), accent)

    return img


def draw_subtitle_and_bar(card: Image.Image, sub_text: str, progress: float) -> Image.Image:
    img = card.copy()
    d = ImageDraw.Draw(img)
    # Lower-third caption bar
    bx0, by0, bx1, by1 = 110, 842, W - 110, 1020
    d.rounded_rectangle((bx0 + 6, by0 + 6, bx1 + 6, by1 + 6), radius=18, fill=BLUE)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=18, fill=INK)
    if sub_text:
        f_sub = font(34, False)
        slines = textwrap.wrap(sub_text, width=68)[:3]
        sy = by0 + max(24, ((by1 - by0) - len(slines) * 44) // 2)
        for sl in slines:
            sb = d.textbbox((0, 0), sl, font=f_sub)
            sx = bx0 + ((bx1 - bx0) - (sb[2] - sb[0])) // 2
            d.text((sx, sy), sl, font=f_sub, fill=SURFACE)
            sy += 44
    # Bottom progress bar
    d.rectangle([(0, H - 12), (W, H)], fill=GRID)
    d.rectangle([(0, H - 12), (int(W * max(0.0, min(1.0, progress))), H)], fill=RED)
    return img


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa-only", action="store_true")
    args = ap.parse_args()

    ct = yaml.safe_load((EP / "assets/canvas-timeline.yaml").read_text(encoding="utf-8"))
    beats = sorted(ct["beats"], key=lambda b: float(b["at_s"]))
    tm_data = json.loads((EP / "audio/timings.json").read_text(encoding="utf-8"))
    sub_lines = tm_data["lines"]
    duration_s = float(ct["duration_s"])
    audio_path = EP / "audio/episode-master.wav"
    renders = EP / "renders"
    renders.mkdir(parents=True, exist_ok=True)
    master_mp4 = renders / "fed-tasas-trump-master.mp4"
    delivery_mp4 = renders / "fed-tasas-trump-delivery.mp4"

    base = make_base_bg()
    beat_cards = [render_beat_card(base, b, i + 1, len(beats)) for i, b in enumerate(beats)]

    if args.qa_only:
        for i in (0, 6, 12, len(beats) - 1):
            p = renders / f"qa-canvas-{i+1:02d}.jpg"
            draw_subtitle_and_bar(beat_cards[i], sub_lines[min(i * 3, len(sub_lines) - 1)]["text"], (i + 1) / len(beats)).save(p, "JPEG", quality=90)
            print(f"QA -> {p}")
        return 0

    total_frames = int(round(duration_s * FPS))
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio_path),
        "-c:v", "libx264", "-preset", "veryfast", "-b:v", "8M", "-maxrate", "8M", "-bufsize", "16M",
        "-pix_fmt", "yuv420p", "-g", "30", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(master_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    bi = 0
    si = 0
    cached_key = None
    cached_bytes = b""

    for fidx in range(total_frames):
        t = fidx / FPS
        while bi + 1 < len(beats) and t >= float(beats[bi + 1]["at_s"]):
            bi += 1
        while si + 1 < len(sub_lines) and t >= float(sub_lines[si + 1]["start_s"]):
            si += 1
        sub_txt = sub_lines[si]["text"] if (float(sub_lines[si]["start_s"]) <= t <= float(sub_lines[si]["end_s"]) + 0.35) else ""
        # Update progress bar smoothly at 5 Hz (zero visual stutter, huge speed win)
        prog_step = fidx // 6
        key = (bi, sub_txt, prog_step)
        if key != cached_key:
            cached_bytes = draw_subtitle_and_bar(beat_cards[bi], sub_txt, t / duration_s).tobytes()
            cached_key = key
        proc.stdin.write(cached_bytes)

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg failed rc={rc}")

    # Recode H.265 NVENC cq 23 delivery
    subprocess.run([str(EP.parent.parent.parent / "tools/recode_h265_nvenc.sh"), str(master_mp4), str(delivery_mp4), "23"], check=True)
    # Save 3 quick QA frames
    for idx, ts in ((1, 5.0), (2, 310.0), (3, 520.0)):
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", str(delivery_mp4),
            "-frames:v", "1", "-q:v", "2", str(renders / f"qa-final-{idx}.jpg"),
        ], check=True)
    # Remove intermediate master once delivery passed
    if delivery_mp4.exists() and delivery_mp4.stat().st_size > 1_000_000:
        master_mp4.unlink(missing_ok=True)
    print(f"OK DELIVERY: {delivery_mp4} ({delivery_mp4.stat().st_size / (1024*1024):.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

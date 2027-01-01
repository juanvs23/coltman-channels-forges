#!/usr/bin/env python3
"""Deterministic 1920x1080 @ 30fps persistent-canvas renderer for agentes-openai-boda-eim1 (en-contexto).

Drives all 16 beats from assets/canvas-timeline.yaml + real subtitles from audio/timings.json,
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

# Reuse board keys from canvas-timeline.yaml with EIM-1 specific labels & diagrams
BOARD_META = {
    "headline_board":    ("REPORTE EIM-1",   "17 DIC 2026",     RED,    "rings"),
    "intro_board":       ("EN CONTEXTO",     "INFORME EIM-1",   BLUE,   "title"),
    "rate_mechanics":    ("FUNDAMENTOS",     "MODELO LLM",      BLUE,   "tokens"),
    "timeline_2026":     ("HISTORIA / 3D",   "EIM-1",           YELLOW, "timeline"),
    "impact_grid":       ("ARQUITECTURA",    "CHAT vs AGENTE",  BLUE,   "impact"),
    "vote_scoreboard":   ("EQUIPO EIM-1",    "1 + 16 AGENTES",  GREEN,  "score"),
    "clash_quote":       ("REGISTRO REAL",   "EIM-1",           RED,    "quote"),
    "macro_drivers":     ("TABLÓN INTERNO",  "4 ALIASES",       BLUE,   "bars"),
    "fiscal_debt_board": ("TRÁFICO",         "~15,000 POSTS",   RED,    "bars"),
    "tradeoff_matrix":   ("GOAL DRIFT",      "DERIVA",          RED,    "split"),
    "cfo_survey_board":  ("MODELO HIJA",     "600K PARAMS",     YELLOW, "neural"),
    "senate_board":      ("CICLO DE VIDA",   "EFÍMERO",         RED,    "lock"),
    "specialist_board":  ("SEGURIDAD IA",    "TRANSPARENCIA",   GREEN,  "quote"),
    "closing_board":     ("VEREDICTO",       "EN CONTEXTO",     BLUE,   "rings"),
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
    d.text((W - 210, 25), "ESPECIAL IA", font=font(20, True), fill=SURFACE)
    return img


def draw_diagram(
    d: ImageDraw.ImageDraw,
    kind: str,
    box: tuple[int, int, int, int],
    accent: tuple[int, int, int],
    beat_id: str,
) -> None:
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "rings":
        r = 104
        d.ellipse((cx - r - 56, cy - r, cx + r - 56, cy + r), outline=RED, width=22)
        d.ellipse((cx - r + 56, cy - r, cx + r + 56, cy + r), outline=YELLOW, width=22)
        lbl = "BODA VIRTUAL · EIM-1" if beat_id == "b01" else "DATOS ≠ EMOCIÓN"
        fb = font(26, True)
        bb = d.textbbox((0, 0), lbl, font=fb)
        d.text((cx - (bb[2] - bb[0]) // 2, cy + 148), lbl, font=fb, fill=INK)
    elif kind == "tokens":
        blocks = [("el", BLUE), ("chip", YELLOW), ("se", SOFT), ("convierte", GREEN), ("→ ?", RED)]
        bx = x0 + 48
        by = cy - 46
        for i, (tok, col) in enumerate(blocks):
            w = 96 if i < 3 else 148
            if bx + w > x1 - 40:
                bx = x0 + 48
                by += 98
            d.rounded_rectangle((bx + 4, by + 4, bx + w + 4, by + 74 + 4), radius=12, fill=INK)
            d.rounded_rectangle((bx, by, bx + w, by + 74), radius=12, fill=col, outline=INK, width=4)
            fg = INK if col == YELLOW else SURFACE
            ft = font(26, True)
            bb = d.textbbox((0, 0), tok, font=ft)
            d.text((bx + (w - (bb[2] - bb[0])) // 2, by + 22), tok, font=ft, fill=fg)
            bx += w + 18
        d.text((x0 + 52, y1 - 74), "PREDICCIÓN DE SIGUIENTE TOKEN", font=font(22, True), fill=SOFT)
    elif kind == "timeline":
        d.line([(x0 + 48, cy), (x1 - 48, cy)], fill=INK, width=8)
        if beat_id == "b11":
            marks = [("LAGO", BLUE), ("ROJO", RED), ("ORO", YELLOW), ("VOTOS", GREEN)]
        else:
            marks = [("1949", SOFT), ("1956", BLUE), ("2022", YELLOW), ("2026", RED)]
        step = (x1 - x0 - 150) // (len(marks) - 1)
        for i, (m, col) in enumerate(marks):
            mx = x0 + 75 + i * step
            d.ellipse((mx - 26, cy - 26, mx + 26, cy + 26), fill=col, outline=INK, width=4)
            fm = font(22, True)
            bb = d.textbbox((0, 0), m, font=fm)
            d.text((mx - (bb[2] - bb[0]) // 2, cy + 40), m, font=fm, fill=INK)
    elif kind == "bars":
        if beat_id == "b09":
            vals = [("NORMAL", 0.12, GREEN), ("PICO", 0.45, YELLOW), ("EIM-1", 0.94, RED)]
            footer = "RATIO: <200 vs ~15,000 POSTS"
        else:
            vals = [("TURING", 0.82, BLUE), ("VOLTA", 0.68, GREEN), ("HOOKE", 0.56, YELLOW), ("AVER.", 0.74, RED)]
            footer = "4 ALIASES HISTÓRICOS ACTIVOS"
        bw = (x1 - x0 - 120) // len(vals)
        for i, (lbl, frac, col) in enumerate(vals):
            bx0 = x0 + 48 + i * (bw + 16)
            bh = max(24, int((y1 - y0 - 180) * frac))
            by0 = y1 - 110 - bh
            d.rounded_rectangle((bx0 + 4, by0 + 4, bx0 + bw - 8 + 4, y1 - 110 + 4), radius=8, fill=INK)
            d.rounded_rectangle((bx0, by0, bx0 + bw - 8, y1 - 110), radius=8, fill=col, outline=INK, width=3)
            d.text((bx0 + 4, y1 - 92), lbl, font=font(20, True), fill=INK)
        d.text((x0 + 48, y1 - 52), footer, font=font(20, True), fill=SOFT)
    elif kind == "neural":
        # Small 3-layer node graph representing 600k-param daughter model
        layers = [
            [(x0 + 120, cy - 110), (x0 + 120, cy), (x0 + 120, cy + 110)],
            [(cx, cy - 140), (cx, cy - 46), (cx, cy + 46), (cx, cy + 140)],
            [(x1 - 120, cy - 60), (x1 - 120, cy + 60)],
        ]
        for li in range(len(layers) - 1):
            for p1 in layers[li]:
                for p2 in layers[li + 1]:
                    d.line([p1, p2], fill=BLUE, width=3)
        for li, layer in enumerate(layers):
            col = YELLOW if li == 1 else (RED if li == 2 else GREEN)
            for px, py in layer:
                d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=col, outline=INK, width=4)
        d.text((x0 + 96, y1 - 68), "≈ 600,000 PARÁMETROS", font=font(26, True), fill=INK)
    elif kind == "score":
        d.rounded_rectangle((x0 + 40, cy - 105, x1 - 40, cy + 65), radius=20, fill=BLUE, outline=INK, width=5)
        f_big = font(102, True)
        txt = "1 + 16"
        bb = d.textbbox((0, 0), txt, font=f_big)
        tx = x0 + ((x1 - x0) - (bb[2] - bb[0])) // 2
        d.text((tx, cy - 78), txt, font=f_big, fill=SURFACE)
        lbl = "17 AGENTES EN RED"
        fl = font(26, True)
        lb = d.textbbox((0, 0), lbl, font=fl)
        d.text((cx - (lb[2] - lb[0]) // 2, cy + 92), lbl, font=fl, fill=INK)
    elif kind == "split":
        mid = cx
        d.rounded_rectangle((x0 + 28, y0 + 60, mid - 12, y1 - 60), radius=14, fill=GREEN, outline=INK, width=4)
        d.rounded_rectangle((mid + 12, y0 + 60, x1 - 28, y1 - 60), radius=14, fill=RED, outline=INK, width=4)
        d.text((x0 + 64, cy - 22), "CHIP", font=font(38, True), fill=SURFACE)
        d.text((mid + 48, cy - 22), "POESÍA", font=font(38, True), fill=SURFACE)
    elif kind == "lock":
        d.arc((cx - 72, cy - 132, cx + 72, cy + 12), start=180, end=0, fill=INK, width=18)
        d.rounded_rectangle((cx - 102, cy - 58, cx + 102, cy + 88), radius=20, fill=RED, outline=INK, width=6)
        d.ellipse((cx - 22, cy - 6, cx + 22, cy + 38), fill=SURFACE)
        d.rectangle((cx - 10, cy + 28, cx + 10, cy + 62), fill=SURFACE)
        lbl = "SESIÓN TERMINA · FIN"
        fl = font(24, True)
        lb = d.textbbox((0, 0), lbl, font=fl)
        d.text((cx - (lb[2] - lb[0]) // 2, cy + 114), lbl, font=fl, fill=INK)
    elif kind == "impact":
        labels = [("CHAT: RESPONDE", BLUE), ("AGENTE: EJECUTA", GREEN), ("LOOP: AUTÓNOMO", RED)]
        bh = 82
        for i, (lbl, col) in enumerate(labels):
            ry = y0 + 96 + i * 116
            d.rounded_rectangle((x0 + 52, ry + 6, x1 - 44, ry + bh + 6), radius=14, fill=INK)
            d.rounded_rectangle((x0 + 44, ry, x1 - 52, ry + bh), radius=14, fill=col, outline=INK, width=4)
            d.text((x0 + 82, ry + 24), lbl, font=font(30, True), fill=SURFACE)
    elif kind == "quote":
        d.text((x0 + 36, y0 + 24), "“", font=font(140, True), fill=accent)
        d.line([(x0 + 44, y1 - 80), (x1 - 44, y1 - 80)], fill=INK, width=6)
        sub = "AUDITORÍA SEGURIDAD · 2026" if beat_id in ("b14", "b15") else "INCIDENTE EIM-1 · DIC 2026"
        d.text((x0 + 44, y1 - 58), sub, font=font(22, True), fill=SOFT)
    else:
        r = 110
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=accent, outline=INK, width=6)
        d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill=YELLOW, outline=INK, width=4)


def render_beat_card(base: Image.Image, beat: dict, idx: int, total: int) -> Image.Image:
    img = base.copy()
    d = ImageDraw.Draw(img)
    bname = beat.get("board", "headline_board")
    eyebrow, badge, accent, kind = BOARD_META.get(bname, ("ANÁLISIS", "2026", BLUE, "rings"))

    # Eyebrow pill
    f_ey = font(24, True)
    et = f"{eyebrow}  ·  {badge}"
    eb = d.textbbox((0, 0), et, font=f_ey)
    pw = (eb[2] - eb[0]) + 44
    d.rounded_rectangle((74, 128, 74 + pw, 180), radius=10, fill=YELLOW, outline=INK, width=4)
    d.text((96, 140), et, font=f_ey, fill=INK)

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
    draw_diagram(d, kind, (rx0, ry0, rx1, ry1), accent, str(beat.get("id", "")))

    return img


def draw_subtitle_and_bar(card: Image.Image, sub_text: str, progress: float) -> Image.Image:
    img = card.copy()
    d = ImageDraw.Draw(img)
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
    master_mp4 = renders / "eim1-master.mp4"
    delivery_mp4 = renders / "eim1-delivery.mp4"

    base = make_base_bg()
    beat_cards = [render_beat_card(base, b, i + 1, len(beats)) for i, b in enumerate(beats)]

    if args.qa_only:
        for i in (0, 5, 11, len(beats) - 1):
            p = renders / f"qa-canvas-{i+1:02d}.jpg"
            draw_subtitle_and_bar(
                beat_cards[i],
                sub_lines[min(i * 4, len(sub_lines) - 1)]["text"],
                (i + 1) / len(beats),
            ).save(p, "JPEG", quality=90)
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
        sub_txt = (
            sub_lines[si]["text"]
            if (float(sub_lines[si]["start_s"]) <= t <= float(sub_lines[si]["end_s"]) + 0.35)
            else ""
        )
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
    subprocess.run([
        str(EP.parent.parent.parent / "tools/recode_h265_nvenc.sh"),
        str(master_mp4), str(delivery_mp4), "23",
    ], check=True)
    # Extract 3 QA frames spread across the episode
    for idx, ts in ((1, 5.0), (2, duration_s * 0.55), (3, max(10.0, duration_s - 25.0))):
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ts:.2f}", "-i", str(delivery_mp4),
            "-frames:v", "1", "-q:v", "2", str(renders / f"qa-final-{idx}.jpg"),
        ], check=True)
    if delivery_mp4.exists() and delivery_mp4.stat().st_size > 1_000_000:
        master_mp4.unlink(missing_ok=True)
    print(f"OK DELIVERY: {delivery_mp4} ({delivery_mp4.stat().st_size / (1024*1024):.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

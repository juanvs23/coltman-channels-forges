#!/usr/bin/env python3
"""Render high-contrast 1280x720 thumbnail for Episode #2 (Triángulo de las Bermudas)."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "triangulo-de-las-bermudas" / "thumbnail" / "thumb-1280x720.png"
LOGO = Path(__file__).resolve().parents[1] / "assets" / "branding" / "logo-dd-transparent.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

W, H = 1280, 720
img = Image.new("RGBA", (W, H), (10, 18, 26, 255))

# Proper alpha-composited radial glows (never overwrite RGB alpha!)
for cx, cy, col, rmax in [(940, 360, (253, 139, 3), 430), (260, 340, (3, 247, 253), 400)]:
    for r in range(rmax, 40, -28):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(col[0], col[1], col[2], 5))
        img = Image.alpha_composite(img, ov)

d = ImageDraw.Draw(img)
for x in range(0, W, 64):
    d.line([(x, 0), (x, H)], fill=(255, 255, 255, 12), width=1)
for y in range(0, H, 64):
    d.line([(0, y), (W, y)], fill=(255, 255, 255, 12), width=1)

# Alpha-composited Bermuda Triangle polygon
tri = [(660, 560), (960, 120), (1185, 585)]
tri_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
td = ImageDraw.Draw(tri_ov)
td.polygon(tri, fill=(253, 139, 3, 62))
for i in range(3):
    td.line([tri[i], tri[(i + 1) % 3]], fill=(253, 139, 3, 255), width=12)
for p in tri:
    td.ellipse([p[0] - 18, p[1] - 18, p[0] + 18, p[1] + 18], fill=(253, 139, 3, 255))
img = Image.alpha_composite(img, tri_ov)
d = ImageDraw.Draw(img)

def font(size: int):
    for fp in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
    ):
        if Path(fp).is_file():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()

f_xl = font(118)
f_badge = font(42)

d.text((66, 118), "NO ESTÁ", font=f_xl, fill=(3, 247, 253, 255))
d.text((66, 252), "EN EL", font=f_xl, fill=(255, 255, 255, 255))
d.text((66, 386), "TOP 10", font=f_xl, fill=(253, 139, 3, 255))

# Auto-sized crisp badge box
badge_txt = "DATOS WWF · NOAA"
bb = d.textbbox((0, 0), badge_txt, font=f_badge)
bw, bh = bb[2] - bb[0], bb[3] - bb[1]
bx, by = 66, 558
d.rounded_rectangle([bx, by, bx + bw + 56, by + bh + 34], radius=16, fill=(12, 18, 24, 240), outline=(24, 168, 122, 255), width=6)
d.text((bx + 28, by + 13), badge_txt, font=f_badge, fill=(24, 168, 122, 255))

# Bold X inside triangle (exact bbox center)
xf = font(176)
xt = "✕"
xb = d.textbbox((0, 0), xt, font=xf)
d.text((942 - (xb[2] - xb[0]) // 2, 412 - (xb[3] - xb[1]) // 2 - xb[1]), xt, font=xf, fill=(255, 255, 255, 245))

if LOGO.is_file():
    lg = Image.open(LOGO).convert("RGBA").resize((92, 92))
    img.alpha_composite(lg, (W - 124, 28))

img.convert("RGB").save(OUT, quality=95)
print("WROTE THUMB:", OUT, OUT.stat().st_size, "bytes")

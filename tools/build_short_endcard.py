#!/usr/bin/env python3
"""Deterministic 9:16 'VE A YOUTUBE' end-card overlay PNG generator (last 5.5 s).

Honors docs/short-youtube-funnel-design.md safe-area law (1080x1920):
  - Band strictly inside x=[56, 910], y=[1300, 1500]
  - High-contrast YouTube play badge (#FF0000) + channel-specific headline + searchable name
  - Zero literal URLs or competitor watermarks baked on screen (TikTok-safe)

Usage:
  python3 tools/build_short_endcard.py <channel_id> <out.png>
  python3 tools/build_short_endcard.py --all   # builds templates/endcard-1080x1920.png per active channel
"""
from __future__ import annotations

import argparse
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_ENDCARD_STYLE: dict[str, str] = {
    "bg": "#141414",
    "fg": "#F5F5F5",
    "accent": "#FF9500",
    "sub": "#B8B8B8",
    "headline": "VIDEO COMPLETO EN YOUTUBE",
}


def _discover_channels_with_endcard() -> list[str]:
    out = []
    for p in sorted((ROOT / "channels").glob("*/layout-contract.yaml")):
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        if isinstance(data.get("short_endcard"), dict):
            out.append(p.parent.name)
    return out

FONT_CANDIDATES_BOLD = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf",
    "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
)
FONT_CANDIDATES_REG = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
    "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf",
    "/usr/share/fonts/google-noto/NotoSans-Regular.ttf",
)


def _hex_rgba(hx: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def _load_font(paths: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def build_endcard(channel_id: str, out_path: Path) -> Path:
    ch_dir = ROOT / "channels" / channel_id
    prof_path = ch_dir / "profile.yaml"
    contract_path = ch_dir / "layout-contract.yaml"
    prof = yaml.safe_load(prof_path.read_text(encoding="utf-8")) if prof_path.exists() else {}
    contract = yaml.safe_load(contract_path.read_text(encoding="utf-8")) if contract_path.exists() else {}
    ch_name = ((prof.get("channel") or {}).get("name") or prof.get("name") or channel_id).strip()
    st = {**DEFAULT_ENDCARD_STYLE, **(contract.get("short_endcard") or {})}

    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Safe-area card: x=[56, 910], y=[1310, 1498]
    x0, y0, x1, y1 = 56, 1310, 910, 1498
    radius = 22
    # Subtle drop shadow
    d.rounded_rectangle((x0 + 4, y0 + 6, x1 + 4, y1 + 6), radius=radius, fill=(0, 0, 0, 115))
    # Card fill
    d.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=_hex_rgba(st["bg"], 242),
                        outline=_hex_rgba(st["accent"], 255), width=4)
    # Bold left accent stripe
    d.rounded_rectangle((x0, y0, x0 + 18, y1), radius=8, fill=_hex_rgba(st["accent"], 255))

    # YouTube play badge (#FF0000)
    bx0, by0, bx1, by1 = x0 + 42, y0 + 49, x0 + 166, y0 + 139
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=20, fill=(255, 0, 0, 255))
    cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
    d.polygon([(cx - 14, cy - 22), (cx - 14, cy + 22), (cx + 24, cy)], fill=(255, 255, 255, 255))

    # Typography fitted inside x=[bx1+28, x1-24]
    tx = bx1 + 28
    max_w = (x1 - 24) - tx
    headline = st["headline"]
    h_size = 38
    while h_size >= 22:
        f_head = _load_font(FONT_CANDIDATES_BOLD, h_size)
        bb = d.textbbox((0, 0), headline, font=f_head)
        if (bb[2] - bb[0]) <= max_w:
            break
        h_size -= 2

    sub_text = f"Búscalo: {ch_name}"
    f_sub = _load_font(FONT_CANDIDATES_REG, 30)
    d.text((tx, y0 + 46), headline, font=f_head, fill=_hex_rgba(st["fg"], 255))
    d.text((tx, y0 + 104), sub_text, font=f_sub, fill=_hex_rgba(st["sub"], 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate 9:16 'VE A YOUTUBE' Short end-card PNG overlay.")
    ap.add_argument("channel_id", nargs="?")
    ap.add_argument("out_png", nargs="?")
    ap.add_argument("--all", action="store_true", help="Build end-cards for all 6 active channels")
    args = ap.parse_args()

    if args.all:
        for cid in _discover_channels_with_endcard():
            out = ROOT / "channels" / cid / "templates" / "components" / "short-endcard-1080x1920.png"
            build_endcard(cid, out)
            print(f"OK {cid:22s} -> {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
        return 0

    if not args.channel_id or not args.out_png:
        raise SystemExit("Usage: build_short_endcard.py <channel_id> <out.png>  OR  --all")
    out = build_endcard(args.channel_id, Path(args.out_png))
    print(f"OK {args.channel_id} -> {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Render official Pasado Oscuro YouTube branding assets (brand.yaml v3)."""
from __future__ import annotations

import subprocess
from pathlib import Path

BRAND = Path("/mnt/1TB/IA/video-channels/channel-studio/channels/pasado-oscuro/branding")
FONTS = BRAND / "fonts"
EMBLEM = BRAND / "logos" / "emblema-luz-papel-v1.jpg"
OUT = BRAND / "v3-youtube"

FONT_CSS = f"""
@font-face {{
  font-family: 'Cormorant Garamond';
  src: url('file://{FONTS}/cormorantgaramond-normal-latin.woff2') format('woff2');
  font-weight: 400 700; font-style: normal; font-display: block;
}}
@font-face {{
  font-family: 'Cormorant Garamond';
  src: url('file://{FONTS}/cormorantgaramond-italic-latin.woff2') format('woff2');
  font-weight: 400 700; font-style: italic; font-display: block;
}}
@font-face {{
  font-family: 'Special Elite';
  src: url('file://{FONTS}/specialelite-400-normal-latin.woff2') format('woff2');
  font-weight: 400; font-style: normal; font-display: block;
}}
"""


def shot(html: str, out_png: Path, w: int, h: int, transparent: bool = False) -> None:
    tmp = OUT / f"_tmp_{out_png.stem}.html"
    tmp.write_text(html, encoding="utf-8")
    cmd = [
        "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", f"--window-size={w},{h}",
    ]
    if transparent:
        cmd.append("--default-background-color=00000000")
    cmd += [f"--screenshot={out_png}", f"file://{tmp}"]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tmp.unlink(missing_ok=True)
    print(f"OK {out_png.name} ({w}x{h}, {out_png.stat().st_size/1024:.0f} KB)")


def build_avatar() -> None:
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 800px; height: 800px; overflow: hidden;
      background:
        radial-gradient(circle at 50% 45%, rgba(255,255,255,0.35), transparent 68%),
        linear-gradient(145deg, #F0E6D2 0%, #DED0B3 100%);
      display: flex; align-items: center; justify-content: center; position: relative;
    }}
    .ring {{
      position: absolute; inset: 44px; border-radius: 50%;
      border: 6px solid #14110C;
      outline: 2px solid #8E5226; outline-offset: -14px;
    }}
    .print {{
      width: 470px; height: 470px; border-radius: 50%; overflow: hidden;
      border: 4px solid #14110C;
      box-shadow: 0 18px 40px rgba(20,17,12,0.32);
      background: #F0E6D2;
    }}
    .print img {{ width: 100%; height: 100%; object-fit: cover; filter: contrast(1.08); }}
    </style></head><body>
      <div class="ring"></div>
      <div class="print"><img src="file://{EMBLEM}" /></div>
    </body></html>"""
    shot(html, OUT / "avatar-v3-800x800.png", 800, 800)


def build_banner() -> None:
    # Safe area on 2560x1440 is centered 1546x423 (x: 507..2053, y: 508..931)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 2560px; height: 1440px; overflow: hidden; position: relative;
      background: #1B1712;
    }}
    .sheet {{
      position: absolute; inset: 420px 180px;
      background:
        radial-gradient(ellipse at 50% 45%, rgba(255,255,255,0.40), transparent 72%),
        linear-gradient(155deg, #F0E6D2 0%, #DED0B3 52%, #CAD2CF 100%);
      border: 2px solid #14110C;
      box-shadow: 0 24px 70px rgba(0,0,0,0.65);
    }}
    .safe {{
      position: absolute; left: 507px; top: 508px; width: 1546px; height: 423px;
      display: flex; align-items: center; justify-content: center; gap: 58px;
      padding: 0 40px;
    }}
    .emb {{
      width: 270px; height: 270px; flex-shrink: 0; position: relative;
      background: #F0E6D2; padding: 10px; border: 2px solid #14110C;
      box-shadow: 10px 12px 0 rgba(20,17,12,0.22);
      transform: rotate(-2deg);
    }}
    .emb img {{ width: 100%; height: 100%; object-fit: cover; }}
    .tape {{
      position: absolute; top: -18px; left: 68px; width: 120px; height: 30px;
      background: rgba(217,198,154,0.78); border: 1px solid rgba(20,17,12,0.16);
      transform: rotate(-4deg);
    }}
    .copy {{ display: flex; flex-direction: column; gap: 10px; color: #14110C; }}
    .eye {{
      font-family: 'Special Elite', monospace; font-size: 24px; letter-spacing: 0.22em;
      color: #45646D; text-transform: uppercase;
    }}
    .title {{
      font-family: 'Cormorant Garamond', Georgia, serif; font-size: 112px; font-weight: 700;
      letter-spacing: 0.05em; line-height: 0.96; text-transform: uppercase;
    }}
    .orn {{ display: flex; align-items: center; gap: 16px; margin: 4px 0; }}
    .orn .r1 {{ width: 140px; height: 2px; background: #14110C; }}
    .orn .d {{ width: 12px; height: 12px; background: #8E5226; transform: rotate(45deg); }}
    .orn .r2 {{ width: 220px; height: 2px; background: #8E5226; }}
    .sub {{
      font-family: 'Cormorant Garamond', Georgia, serif; font-style: italic;
      font-size: 36px; color: #4A3D2F;
    }}
    .stamp {{
      position: absolute; top: 48px; right: 56px;
      font-family: 'Special Elite', monospace; font-size: 20px; letter-spacing: 0.16em;
      color: #7A332C; border: 2.5px solid #7A332C; outline: 1px solid #7A332C; outline-offset: -6px;
      padding: 8px 18px; transform: rotate(4deg);
    }}
    </style></head><body>
      <div class="sheet"><div class="stamp">ARCHIVO · V3</div></div>
      <div class="safe">
        <div class="emb"><div class="tape"></div><img src="file://{EMBLEM}" /></div>
        <div class="copy">
          <div class="eye">CRÓNICA DE EXPEDIENTE</div>
          <div class="title">Pasado Oscuro</div>
          <div class="orn"><div class="r1"></div><div class="d"></div><div class="r2"></div></div>
          <div class="sub">Secretos que la historia oficial enterró</div>
        </div>
      </div>
    </body></html>"""
    shot(html, OUT / "banner-v3-2560x1440.png", 2560, 1440)


def build_watermark() -> None:
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 150px; height: 150px; background: transparent; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
    .seal {{
      width: 132px; height: 132px; border-radius: 50%; overflow: hidden;
      border: 4px solid #14110C; background: #F0E6D2;
      box-shadow: 0 3px 10px rgba(0,0,0,0.45);
      opacity: 0.92;
    }}
    .seal img {{ width: 100%; height: 100%; object-fit: cover; filter: contrast(1.1); }}
    </style></head><body>
      <div class="seal"><img src="file://{EMBLEM}" /></div>
    </body></html>"""
    shot(html, OUT / "watermark-v3-150x150.png", 150, 150, transparent=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    build_avatar()
    build_banner()
    build_watermark()


if __name__ == "__main__":
    main()

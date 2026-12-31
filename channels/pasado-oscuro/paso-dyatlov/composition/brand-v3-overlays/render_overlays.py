#!/usr/bin/env python3
"""Render real Brand v3 ('crónica de expediente') transparent PNG marquees, location callouts, and Scene 1 Polaroid."""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
EP = ROOT / "channels" / "pasado-oscuro" / "paso-dyatlov"
FONTS = ROOT / "channels" / "pasado-oscuro" / "branding" / "fonts"
OUT = EP / "composition" / "brand-v3-overlays"

MARQUEES = [
    ("mq_00_prologo.png", "PRÓLOGO · EXPEDIENTE 1959", "Lo que hallaron en la nieve"),
    ("mq_01_acto1.png",   "ACTO I · EXPEDIENTE 1959",  "La expedición"),
    ("mq_02_acto2.png",   "ACTO II · EXPEDIENTE 1959", "La noche de la ladera"),
    ("mq_03_acto3.png",   "ACTO III · EXPEDIENTE 1959","Hipótesis y física"),
    ("mq_04_acto4.png",   "ACTO IV · EXPEDIENTE 1959", "El expediente sellado (1959)"),
    ("mq_05_epilogo.png", "EPÍLOGO · EXPEDIENTE 1959", "Sesenta años después"),
]

LOCATIONS = [
    ("loc_00_kholat.png",    "26 DE FEBRERO DE 1959", "Ladera este · Kholat Syakhl", "Foto de archivo real · Dominio público"),
    ("loc_02_sverdlovsk.png","ENERO DE 1959",         "Sverdlovsk, URSS",            "Inicio de la expedición · 10 integrantes"),
    ("loc_03_auspiya.png",   "RUTA DEL NORTE",        "Río Auspiya · Urales",        "Foto de archivo · CC BY-SA 4.0"),
    ("loc_05_otorten.png",   "DESTINO DE LA RUTA",    "Monte Otorten",               "Foto de archivo · CC BY-SA 4.0"),
    ("loc_08_cedro.png",     "27 DE FEBRERO DE 1959", "Cedro siberiano · 1.5 km",    "Ramas rotas a 4–5 m · 2 cuerpos"),
    ("loc_09_barranco.png",  "MAYO DE 1959",          "Barranco del arroyo · 4 m",   "Últimos 4 cuerpos bajo la nieve"),
]

FONT_CSS = f"""
@font-face {{
  font-family: 'Cormorant Garamond';
  src: url('file://{FONTS}/cormorantgaramond-normal-latin.woff2') format('woff2');
  font-weight: 400 700; font-display: block;
}}
@font-face {{
  font-family: 'Special Elite';
  src: url('file://{FONTS}/specialelite-400-normal-latin.woff2') format('woff2');
  font-weight: 400; font-display: block;
}}
"""


def chrome_shot(html: str, out_png: Path, transparent: bool = True) -> None:
    tmp = OUT / f"_tmp_{out_png.stem}.html"
    tmp.write_text(html, encoding="utf-8")
    cmd = [
        "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", "--window-size=1920,1080",
    ]
    if transparent:
        cmd.append("--default-background-color=00000000")
    cmd += [f"--screenshot={out_png}", f"file://{tmp}"]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tmp.unlink(missing_ok=True)


def render_marquee(fname: str, eyebrow: str, title: str) -> None:
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1920px; height: 1080px; background: transparent; overflow: hidden; }}
    .wrap {{
      position: absolute; top: 56px; left: 68px;
      background: linear-gradient(155deg, rgba(240,230,210,0.96), rgba(222,208,179,0.95));
      border-left: 6px solid #8E5226;
      border-top: 1px solid rgba(20,17,12,0.22);
      border-right: 1px solid rgba(20,17,12,0.22);
      border-bottom: 2px solid rgba(20,17,12,0.34);
      padding: 18px 34px 20px 26px;
      box-shadow: 0 14px 36px rgba(11,10,9,0.55);
      transform: rotate(-0.6deg);
    }}
    .tape {{
      position: absolute; top: -11px; right: 26px; width: 76px; height: 20px;
      background: rgba(217,198,154,0.82); border: 1px solid rgba(20,17,12,0.16);
      transform: rotate(4deg);
    }}
    .eye {{
      font-family: 'Special Elite', monospace; font-size: 16px; letter-spacing: 0.16em;
      color: #45646D; margin-bottom: 6px;
    }}
    .title {{
      font-family: 'Cormorant Garamond', Georgia, serif; font-size: 46px; font-weight: 700;
      color: #14110C; line-height: 1.05;
    }}
    </style></head><body>
      <div class="wrap"><div class="tape"></div><div class="eye">{eyebrow}</div><div class="title">{title}</div></div>
    </body></html>"""
    chrome_shot(html, OUT / fname, transparent=True)


def render_location(fname: str, eyebrow: str, title: str, note: str) -> None:
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1920px; height: 1080px; background: transparent; overflow: hidden; }}
    .card {{
      position: absolute; bottom: 64px; left: 68px;
      background: linear-gradient(160deg, rgba(226,229,223,0.96), rgba(202,210,207,0.95));
      border-left: 5px solid #45646D;
      border-top: 1px solid rgba(20,17,12,0.22);
      border-right: 1px solid rgba(20,17,12,0.24);
      border-bottom: 2px solid rgba(20,17,12,0.34);
      padding: 16px 28px 16px 22px;
      box-shadow: 0 12px 30px rgba(11,10,9,0.52);
      transform: rotate(0.5deg);
    }}
    .tape {{
      position: absolute; top: -10px; left: 20px; width: 66px; height: 18px;
      background: rgba(217,198,154,0.82); border: 1px solid rgba(20,17,12,0.16);
      transform: rotate(-5deg);
    }}
    .eye {{
      font-family: 'Special Elite', monospace; font-size: 14px; letter-spacing: 0.14em;
      color: #8E5226; margin-bottom: 4px;
    }}
    .title {{
      font-family: 'Cormorant Garamond', Georgia, serif; font-size: 36px; font-weight: 700;
      color: #14110C; line-height: 1.08;
    }}
    .note {{
      font-family: 'Special Elite', monospace; font-size: 13px; letter-spacing: 0.08em;
      color: #4A3D2F; margin-top: 5px;
    }}
    </style></head><body>
      <div class="card"><div class="tape"></div><div class="eye">{eyebrow}</div><div class="title">{title}</div><div class="note">{note}</div></div>
    </body></html>"""
    chrome_shot(html, OUT / fname, transparent=True)


def render_scene1_polaroid() -> None:
    photo = EP / "assets" / "archival" / "dyatlov-tent-found-1959.jpg"
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1920px; height: 1080px; overflow: hidden; }}
    body {{
      background:
        radial-gradient(ellipse at 50% 45%, rgba(255,255,255,0.42), transparent 72%),
        radial-gradient(ellipse at 12% 10%, rgba(69,100,109,0.18), transparent 55%),
        linear-gradient(160deg, #E2E5DF 0%, #CAD2CF 100%);
      position: relative;
    }}
    .frame {{
      position: absolute; inset: 34px; border: 1.5px solid rgba(69,100,109,0.52);
    }}
    .polaroid {{
      position: absolute; left: 50%; top: 52%;
      transform: translate(-50%, -50%) rotate(-1.6deg);
      background: #F4EFE3;
      padding: 26px 26px 86px 26px;
      border: 1px solid rgba(20,17,12,0.22);
      box-shadow: 0 28px 68px rgba(11,10,9,0.45);
    }}
    .polaroid img {{
      display: block; width: 920px; height: 690px; object-fit: cover;
      filter: contrast(1.08) sepia(0.08);
      border: 1px solid rgba(20,17,12,0.16);
    }}
    .cap {{
      position: absolute; bottom: 26px; left: 30px; right: 30px;
      display: flex; justify-content: space-between; align-items: baseline;
      font-family: 'Special Elite', monospace; color: #14110C;
    }}
    .cap .main {{ font-size: 23px; letter-spacing: 0.04em; }}
    .cap .date {{ font-size: 18px; color: #45646D; letter-spacing: 0.1em; }}
    .tape {{
      position: absolute; width: 132px; height: 30px;
      background: rgba(217,198,154,0.78); border: 1px solid rgba(20,17,12,0.15);
      box-shadow: 0 3px 6px rgba(0,0,0,0.16);
    }}
    .tape.tl {{ top: -14px; left: 36px; transform: rotate(-6deg); }}
    .tape.tr {{ top: -12px; right: 38px; transform: rotate(5deg); }}
    .stamp {{
      position: absolute; top: 82px; right: 108px;
      font-family: 'Special Elite', monospace; font-size: 22px; letter-spacing: 0.16em;
      color: #7A332C; border: 3px solid #7A332C; padding: 10px 22px;
      transform: rotate(6deg); background: rgba(240,230,210,0.45);
    }}
    </style></head><body>
      <div class="frame"></div>
      <div class="stamp">ARCHIVO REAL · 1959</div>
      <div class="polaroid">
        <div class="tape tl"></div><div class="tape tr"></div>
        <img src="file://{photo}" />
        <div class="cap">
          <span class="main">Tienda del grupo Diátlov · Ladera este</span>
          <span class="date">26 FEB 1959</span>
        </div>
      </div>
    </body></html>"""
    chrome_shot(html, OUT / "scene01_polaroid_tent.png", transparent=False)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for fn, eye, tit in MARQUEES:
        render_marquee(fn, eye, tit)
        print("OK", fn)
    for fn, eye, tit, note in LOCATIONS:
        render_location(fn, eye, tit, note)
        print("OK", fn)
    render_scene1_polaroid()
    print("OK scene01_polaroid_tent.png")


if __name__ == "__main__":
    main()

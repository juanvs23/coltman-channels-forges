#!/usr/bin/env python3
"""Render official Brand v1 ('grimdark-archivo-imperial') transparent PNG overlays,
Intro plate, Outro End Screen, and Thumbnail for Cap 003: La Guerra en el Cielo.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/mnt/1TB/IA/video-channels/channel-studio")
CH = ROOT / "channels" / "desde-el-inmaterium"
EP = CH / "cap-003-guerra-en-el-cielo"
FONTS = CH / "branding" / "fonts"
LOGOS = CH / "branding" / "logos"
OUT = EP / "composition" / "brand-v3-overlays"
THUMB_DIR = EP / "thumbnail"

MARQUEES = [
    ("mq_00_prologo.png", "PRÓLOGO · ARCHIVO ANCESTRAL", "La guerra que no dejó nombre"),
    ("mq_01_relato1.png", "RELATO I · NECRONTYR", "La carne que envidió a las estrellas"),
    ("mq_02_relato2.png", "RELATO II · LA BRECHA", "La guerra que quemó el cielo"),
    ("mq_03_relato3.png", "RELATO III · EL GRAN SUEÑO", "El rey que apagó a sus dioses"),
    ("mq_04_epilogo.png", "EPÍLOGO · FUERA DEL TIEMPO", "Lo que queda en el archivo"),
]

# Lower-third callouts & Bibliotecario moralejas (exact spoken anchors!)
LOCATIONS = [
    ("loc_01_necrontyr.png", "CRÓNICA I · ORIGEN", "Mundo natal necrontyr", "Codex: Necrons · 3.ª / 5.ª ed."),
    ("loc_02_biotransfer.png", "HORNOS DE BIOTRANSFERENCIA", "El pacto con los C'tan", "Cuerpo eterno a cambio del alma"),
    ("loc_03_moraleja1.png", "EL BIBLIOTECARIO · REFLEXIÓN I", "Un enemigo en el cielo", "«Para no mirar el polvo que tiene en las manos»"),
    ("loc_04_telarana.png", "DOMINIO DE LOS ANTIGUOS", "La Telaraña y las Razas Jóvenes", "Aeldari · Krork · Tensiones de canon"),
    ("loc_05_plaga.png", "CAÍDA DEL INMATERIUM", "La Plaga de los Esclavizadores", "Códices antiguos frente a registros modernos"),
    ("loc_06_moraleja2.png", "EL BIBLIOTECARIO · REFLEXIÓN II", "Nadie dentro de la armadura", "«Ya no quedará nadie para celebrar la paz»"),
    ("loc_07_fragmentacion.png", "REBELIÓN DE SZAREKH", "Fragmentación de los C'tan", "Dioses rotos en esquirlas vivientes"),
    ("loc_08_moraleja3.png", "EL BIBLIOTECARIO · REFLEXIÓN III", "Ruinas envenenadas", "«El arma que te salvó sigue encendida dentro de casa»"),
]

# Character Presentation Marquees (Dramatis Personae) — Brand v1
# (filename, role_eyebrow, name, epithet, faction_tag, emblem_file, accent_hex)
CHARACTERS = [
    ("chr_01_sorekh.png", "RELATO I · NECRONTYR", "SOREKH",
     "Escriba de los sepulcros bajos · Testigo del nacimiento del rencor",
     "Dinastías Necrontyr · Bajo el sol moribundo", "emblema-archivo-v1.jpg", "#D4AF37"),
    ("chr_02_menkhur.png", "RELATO II · FORJA Y CENIZA", "MENKHUR",
     "Artesano de ciudad-forja · Testigo de la pérdida del alma",
     "Era de la Biotransferencia · Necrodermis", "emblema-mechanicus-generado-v1.jpg", "#5D7F73"),
    ("chr_03_ilyrae.png", "RELATO III · AELDARI", "ILYRAE",
     "Guerrera del borde occidental · Testigo de un universo herido",
     "Razas Jóvenes · Cicatriz del Inmaterium", "emblema-imperio-generado-v1.jpg", "#D4AF37"),
    ("chr_04_bibliotecario.png", "NARRADOR DEL ARCHIVO", "EL BIBLIOTECARIO",
     "Custodio de crónicas antiguas · Fuera del tiempo lineal",
     "Desde el Inmaterium · Sello de Cera", "sello-lacre-v2.jpg", "#7A1F1C"),
]

FONT_CSS = f"""
@font-face {{
  font-family: 'Cinzel';
  src: url('file://{FONTS}/cinzel-400-normal-latin.woff2') format('woff2');
  font-weight: 400; font-style: normal; font-display: block;
}}
@font-face {{
  font-family: 'Cinzel';
  src: url('file://{FONTS}/cinzel-700-normal-latin.woff2') format('woff2');
  font-weight: 700; font-style: normal; font-display: block;
}}
@font-face {{
  font-family: 'Cinzel';
  src: url('file://{FONTS}/cinzel-900-normal-latin.woff2') format('woff2');
  font-weight: 900; font-style: normal; font-display: block;
}}
@font-face {{
  font-family: 'IM Fell English';
  src: url('file://{FONTS}/imfellenglish-400-normal-latin.woff2') format('woff2');
  font-weight: 400; font-style: normal; font-display: block;
}}
@font-face {{
  font-family: 'IM Fell English';
  src: url('file://{FONTS}/imfellenglish-400-italic-latin.woff2') format('woff2');
  font-weight: 400; font-style: italic; font-display: block;
}}
"""


def chrome_shot(html: str, out_png: Path, width: int = 1920, height: int = 1080, transparent: bool = True) -> None:
    tmp = out_png.parent / f"_tmp_{out_png.stem}.html"
    tmp.write_text(html, encoding="utf-8")
    cmd = [
        "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
        "--hide-scrollbars", f"--window-size={width},{height}",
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
      background: linear-gradient(90deg, rgba(30,27,24,0.96) 0%, rgba(20,18,16,0.78) 100%);
      border-left: 5px solid #D4AF37;
      border-top: 1px solid rgba(212,175,55,0.34);
      border-bottom: 1px solid rgba(212,175,55,0.34);
      border-right: 1px solid rgba(212,175,55,0.16);
      padding: 18px 46px 20px 28px;
      box-shadow: 0 18px 44px rgba(0,0,0,0.72);
    }}
    .wrap::before {{
      content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
      background: linear-gradient(90deg, #7A1F1C 0%, #D4AF37 55%, transparent 100%);
    }}
    .eye {{
      font-family: 'Cinzel', Georgia, serif; font-size: 15px; font-weight: 700;
      letter-spacing: 0.24em; text-transform: uppercase; color: #D4AF37; margin-bottom: 6px;
    }}
    .title {{
      font-family: 'Cinzel', Georgia, serif; font-size: 40px; font-weight: 700;
      color: #F2E8D5; letter-spacing: 0.05em; line-height: 1.08;
    }}
    </style></head><body>
      <div class="wrap"><div class="eye">{eyebrow}</div><div class="title">{title}</div></div>
    </body></html>"""
    chrome_shot(html, OUT / fname, transparent=True)


def render_location(fname: str, eyebrow: str, title: str, note: str) -> None:
    is_moraleja = "moraleja" in fname
    accent = "#7A1F1C" if is_moraleja else "#D4AF37"
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1920px; height: 1080px; background: transparent; overflow: hidden; }}
    .card {{
      position: absolute; bottom: 64px; left: 68px;
      background: linear-gradient(90deg, rgba(30,27,24,0.96) 0%, rgba(20,18,16,0.72) 100%);
      border-left: 5px solid {accent};
      border-top: 1px solid rgba(212,175,55,0.22);
      border-bottom: 1px solid rgba(212,175,55,0.28);
      padding: 15px 40px 16px 24px;
      box-shadow: 0 14px 38px rgba(0,0,0,0.7);
      max-width: 980px;
    }}
    .eye {{
      font-family: 'Cinzel', Georgia, serif; font-size: 13px; font-weight: 700;
      letter-spacing: 0.22em; color: #D4AF37; text-transform: uppercase;
    }}
    .title {{
      font-family: 'Cinzel', Georgia, serif; font-size: 31px; font-weight: 700;
      color: #F2E8D5; margin-top: 4px; letter-spacing: 0.04em;
    }}
    .note {{
      font-family: 'IM Fell English', Georgia, serif; font-style: italic;
      font-size: 20px; color: #E6D8B5; opacity: 0.9; margin-top: 4px;
    }}
    </style></head><body>
      <div class="card"><div class="eye">{eyebrow}</div><div class="title">{title}</div><div class="note">{note}</div></div>
    </body></html>"""
    chrome_shot(html, OUT / fname, transparent=True)


def render_intro_overlay() -> None:
    """Semi-transparent Brand v1 Intro plate overlaid cleanly right on spoken 'Desde el Inmaterium' (71.6s)."""
    seal = LOGOS / "sello-lacre-v2.jpg"
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1920px; height: 1080px; background: transparent; overflow: hidden; }}
    .veil {{
      position: absolute; inset: 0;
      background: radial-gradient(ellipse at center, rgba(10,10,10,0.68) 0%, rgba(10,10,10,0.88) 100%);
      display: flex; flex-direction: column; align-items: center; justify-content: center;
    }}
    .border {{
      position: absolute; inset: 48px;
      border: 1.5px solid rgba(212,175,55,0.45);
      box-shadow: inset 0 0 0 6px rgba(10,10,10,0.35), inset 0 0 0 7px rgba(138,106,47,0.3);
    }}
    .seal {{
      width: 112px; height: 112px; border-radius: 50%; object-fit: cover;
      border: 3px solid #D4AF37; box-shadow: 0 0 40px rgba(212,175,55,0.28), 0 12px 32px rgba(0,0,0,0.8);
      margin-bottom: 28px;
    }}
    .kicker {{
      font-family: 'Cinzel', Georgia, serif; font-size: 17px; letter-spacing: 0.34em;
      color: #D4AF37; text-transform: uppercase; margin-bottom: 14px;
    }}
    .brand {{
      font-family: 'Cinzel', Georgia, serif; font-size: 86px; font-weight: 900;
      color: #F2E8D5; letter-spacing: 0.08em; text-shadow: 0 6px 26px rgba(0,0,0,0.85);
      text-align: center; line-height: 1.05;
    }}
    .rule {{
      width: 520px; height: 2px; margin: 22px 0 20px;
      background: linear-gradient(90deg, transparent, #7A1F1C 20%, #D4AF37 50%, #7A1F1C 80%, transparent);
    }}
    .sub {{
      font-family: 'IM Fell English', Georgia, serif; font-style: italic;
      font-size: 28px; color: #E6D8B5; letter-spacing: 0.03em;
    }}
    </style></head><body>
      <div class="veil">
        <div class="border"></div>
        <img class="seal" src="file://{seal}" />
        <div class="kicker">Archivo Ancestral · Capítulo III</div>
        <div class="brand">DESDE EL INMATERIUM</div>
        <div class="rule"></div>
        <div class="sub">La Guerra en el Cielo · No abrimos el pasado para admirar ruinas</div>
      </div>
    </body></html>"""
    chrome_shot(html, OUT / "_qa_kit_intro.png", transparent=True)


def render_outro_plate() -> None:
    """Clean 16s Outro End Screen with YouTube card placeholders."""
    seal = LOGOS / "sello-lacre-v2.jpg"
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #0A0A0A; }}
    .bg {{
      position: absolute; inset: 0;
      background: radial-gradient(ellipse at 50% 25%, rgba(122,31,28,0.20) 0%, transparent 55%),
                  radial-gradient(ellipse at 50% 80%, rgba(212,175,55,0.10) 0%, transparent 60%),
                  linear-gradient(160deg, #141210 0%, #0A0A0A 100%);
    }}
    .frame {{
      position: absolute; inset: 42px; border: 1.5px solid rgba(212,175,55,0.42);
    }}
    .top {{
      position: absolute; top: 96px; left: 0; right: 0; text-align: center;
    }}
    .kicker {{
      font-family: 'Cinzel', Georgia, serif; font-size: 16px; letter-spacing: 0.34em;
      color: #D4AF37; text-transform: uppercase;
    }}
    .title {{
      font-family: 'Cinzel', Georgia, serif; font-size: 62px; font-weight: 900;
      color: #F2E8D5; letter-spacing: 0.08em; margin-top: 10px;
    }}
    .rule {{
      width: 420px; height: 2px; margin: 18px auto 14px;
      background: linear-gradient(90deg, transparent, #D4AF37, transparent);
    }}
    .sub {{
      font-family: 'IM Fell English', Georgia, serif; font-style: italic;
      font-size: 25px; color: #E6D8B5;
    }}
    .slot {{
      position: absolute; bottom: 138px; width: 520px; height: 292px;
      border: 1.5px dashed rgba(212,175,55,0.38); background: rgba(30,27,24,0.42);
      display: flex; align-items: center; justify-content: center;
      font-family: 'Cinzel', Georgia, serif; font-size: 15px; letter-spacing: 0.22em; color: rgba(230,216,181,0.55);
    }}
    .slot.l {{ left: 156px; }}
    .slot.r {{ right: 156px; }}
    .seal {{
      position: absolute; left: 50%; bottom: 204px; transform: translateX(-50%);
      width: 152px; height: 152px; border-radius: 50%; object-fit: cover;
      border: 3px solid #D4AF37; box-shadow: 0 0 36px rgba(212,175,55,0.22);
    }}
    .cta {{
      position: absolute; left: 0; right: 0; bottom: 72px; text-align: center;
      font-family: 'Cinzel', Georgia, serif; font-size: 18px; letter-spacing: 0.26em; color: #D4AF37;
    }}
    </style></head><body>
      <div class="bg"></div>
      <div class="frame"></div>
      <div class="top">
        <div class="kicker">Gracias por entrar al archivo</div>
        <div class="title">DESDE EL INMATERIUM</div>
        <div class="rule"></div>
        <div class="sub">El archivo nunca se cierra del todo</div>
      </div>
      <div class="slot l">SIGUIENTE CRÓNICA</div>
      <img class="seal" src="file://{seal}" />
      <div class="slot r">CRÓNICA RECOMENDADA</div>
      <div class="cta">SUSCRÍBETE · ACTIVA LA CAMPANA</div>
    </body></html>"""
    chrome_shot(html, OUT / "_qa_kit_outro.png", transparent=False)


def render_thumbnail() -> None:
    """Mandatory 1280x720 thumbnail (<= 2.00 MB) with bold 2-5 word impact text."""
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    bg = EP / "assets" / "generated" / "g03_biotransfer_furnaces.png"
    out_png = THUMB_DIR / "thumb-1280x720.png"
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1280px; height: 720px; overflow: hidden; background: #0A0A0A; position: relative; }}
    .bg {{
      position: absolute; inset: 0; width: 1280px; height: 720px; object-fit: cover;
      filter: contrast(1.16) saturate(1.10) brightness(0.86);
    }}
    .grad {{
      position: absolute; inset: 0;
      background: linear-gradient(90deg, rgba(10,10,10,0.92) 0%, rgba(10,10,10,0.68) 48%, rgba(10,10,10,0.12) 100%),
                  linear-gradient(0deg, rgba(10,10,10,0.65) 0%, transparent 40%);
    }}
    .border {{
      position: absolute; inset: 14px; border: 2px solid rgba(212,175,55,0.55);
      pointer-events: none;
    }}
    .copy {{
      position: absolute; left: 56px; top: 50%; transform: translateY(-50%); max-width: 720px;
    }}
    .badge {{
      display: inline-block; background: #7A1F1C; color: #F2E8D5;
      font-family: 'Cinzel', Georgia, serif; font-size: 20px; font-weight: 700;
      letter-spacing: 0.2em; padding: 8px 20px; border: 1.5px solid #D4AF37;
      margin-bottom: 22px; text-transform: uppercase;
    }}
    .headline {{
      font-family: 'Cinzel', Georgia, serif; font-size: 96px; font-weight: 900;
      color: #F2E8D5; line-height: 0.96; letter-spacing: 0.02em;
      text-shadow: 0 8px 30px rgba(0,0,0,0.95), 0 0 18px rgba(10,10,10,0.9);
      text-transform: uppercase;
    }}
    .headline .gold {{ color: #D4AF37; display: block; }}
    .sub {{
      font-family: 'IM Fell English', Georgia, serif; font-style: italic;
      font-size: 30px; color: #E6D8B5; margin-top: 22px;
      text-shadow: 0 4px 12px rgba(0,0,0,0.9);
    }}
    </style></head><body>
      <img class="bg" src="file://{bg}" />
      <div class="grad"></div>
      <div class="border"></div>
      <div class="copy">
        <div class="badge">La Guerra en el Cielo</div>
        <div class="headline">VENDIERON<span class="gold">SU ALMA</span></div>
        <div class="sub">El origen maldito de los Necrones</div>
      </div>
    </body></html>"""
    chrome_shot(html, out_png, width=1280, height=720, transparent=False)
    print(f"OK {out_png.name} ({out_png.stat().st_size / 1024:.1f} KB)")


def render_character(fname: str, role: str, name: str, epithet: str, tag: str, emblem_file: str, accent: str) -> None:
    """Brand v1 Character Presentation Marquee (Ficha de Personaje)."""
    emb = LOGOS / emblem_file
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
    {FONT_CSS}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 1920px; height: 1080px; background: transparent; overflow: hidden; }}
    .card {{
      position: absolute; bottom: 72px; left: 68px;
      display: flex; align-items: stretch;
      background: linear-gradient(90deg, rgba(20,18,16,0.97) 0%, rgba(30,27,24,0.90) 74%, rgba(20,18,16,0.62) 100%);
      border-top: 1px solid rgba(212,175,55,0.44);
      border-bottom: 1px solid rgba(212,175,55,0.44);
      border-right: 1px solid rgba(212,175,55,0.18);
      border-left: 7px solid {accent};
      box-shadow: 0 22px 54px rgba(0,0,0,0.82);
      max-width: 960px;
    }}
    .emb {{
      width: 138px; flex: 0 0 138px;
      display: flex; align-items: center; justify-content: center;
      background: radial-gradient(circle, rgba(212,175,55,0.14) 0%, rgba(10,10,10,0.88) 100%);
      border-right: 1px solid rgba(212,175,55,0.32);
      padding: 16px;
    }}
    .emb img {{
      width: 98px; height: 98px; border-radius: 50%; object-fit: cover;
      border: 2.5px solid #D4AF37;
      box-shadow: 0 0 22px rgba(212,175,55,0.28), 0 8px 20px rgba(0,0,0,0.7);
    }}
    .body {{
      padding: 20px 44px 19px 28px;
      display: flex; flex-direction: column; justify-content: center;
    }}
    .role {{
      font-family: 'Cinzel', Georgia, serif; font-size: 15px; font-weight: 700;
      letter-spacing: 0.24em; color: #D4AF37; text-transform: uppercase; margin-bottom: 4px;
    }}
    .name {{
      font-family: 'Cinzel', Georgia, serif; font-size: 48px; font-weight: 900;
      color: #F2E8D5; letter-spacing: 0.06em; line-height: 1.02;
      text-shadow: 0 3px 14px rgba(0,0,0,0.75);
    }}
    .rule {{
      height: 2px; width: 220px; margin: 9px 0 8px;
      background: linear-gradient(90deg, {accent} 0%, #D4AF37 62%, transparent 100%);
    }}
    .epithet {{
      font-family: 'IM Fell English', Georgia, serif; font-style: italic;
      font-size: 24px; color: #E6D8B5; line-height: 1.25;
    }}
    .tag {{
      font-family: 'Cinzel', Georgia, serif; font-size: 12px; font-weight: 700;
      letter-spacing: 0.2em; color: #B8B2A8; text-transform: uppercase; margin-top: 7px;
    }}
    </style></head><body>
      <div class="card">
        <div class="emb"><img src="file://{emb}" /></div>
        <div class="body">
          <div class="role">{role}</div>
          <div class="name">{name}</div>
          <div class="rule"></div>
          <div class="epithet">{epithet}</div>
          <div class="tag">{tag}</div>
        </div>
      </div>
    </body></html>"""
    chrome_shot(html, OUT / fname, transparent=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for fn, eye, tit in MARQUEES:
        render_marquee(fn, eye, tit)
        print("OK", fn)
    for fn, eye, tit, note in LOCATIONS:
        render_location(fn, eye, tit, note)
        print("OK", fn)
    for row in CHARACTERS:
        render_character(*row)
        print("OK", row[0])
    render_intro_overlay()
    print("OK _qa_kit_intro.png")
    render_outro_plate()
    print("OK _qa_kit_outro.png")
    bg = EP / "assets" / "generated" / "g03_biotransfer_furnaces.png"
    if bg.exists():
        render_thumbnail()
    else:
        print("SKIP thumbnail (waiting for g03_biotransfer_furnaces.png)")


if __name__ == "__main__":
    main()

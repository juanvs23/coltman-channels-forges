"""Generate 4 language-agnostic V2 avatar symbol options for En Contexto (ES + future EN twin).

Preserves exactly what the operator approved from V2:
  - Light editorial grid background (#F4F5F2) + outer atlas blue ring (#1E5B84)
  - Dark rounded square (#14191F) with hard offset shadow (#1E5B84)
  - Red REC/live indicator dot top-right (#D63B2F with #F4F5F2 rim)
  - Yellow highlighter accent (#F2C94C)
  - ZERO letters -> 100% reusable on Phase 3 English twin channel.
"""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
CHROME = Path("/home/juanvs23/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell")


def v2_shell(inner_svg: str) -> str:
    return f"""
<svg viewBox="0 0 800 800" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <rect width="800" height="800" fill="#F4F5F2"/>
  <g stroke="#14191F" stroke-opacity="0.08" stroke-width="4">
    <line x1="160" y1="0" x2="160" y2="800"/>
    <line x1="320" y1="0" x2="320" y2="800"/>
    <line x1="480" y1="0" x2="480" y2="800"/>
    <line x1="640" y1="0" x2="640" y2="800"/>
    <line x1="0" y1="160" x2="800" y2="160"/>
    <line x1="0" y1="320" x2="800" y2="320"/>
    <line x1="0" y1="480" x2="800" y2="480"/>
    <line x1="0" y1="640" x2="800" y2="640"/>
  </g>
  <!-- dark ink card centered inside circular safe crop -->
  <rect x="200" y="200" width="420" height="420" rx="52" fill="#1E5B84"/>
  <rect x="182" y="182" width="420" height="420" rx="52" fill="#14191F"/>
  {inner_svg}
  <!-- red REC/live indicator dot top right -->
  <circle cx="556" cy="236" r="38" fill="#D63B2F" stroke="#F4F5F2" stroke-width="12"/>
  <!-- outer atlas ring -->
  <circle cx="400" cy="400" r="380" fill="none" stroke="#1E5B84" stroke-width="24"/>
</svg>
"""


OPTIONS = {
    "a": (
        "avatar-v2a-titular-800.png",
        "A · Titular + Marcador",
        "El más editorial: la noticia con lo clave subrayado.",
        """
        <!-- clean 3-line headline with bold yellow highlighter slab -->
        <rect x="252" y="286" width="214" height="36" rx="9" fill="#FFFFFF"/>
        <rect x="242" y="362" width="300" height="72" rx="12" fill="#F2C94C"/>
        <rect x="262" y="384" width="218" height="28" rx="7" fill="#14191F"/>
        <rect x="252" y="472" width="244" height="32" rx="9" fill="#8B98A5"/>
        """,
    ),
    "b": (
        "avatar-v2b-nodos-800.png",
        "B · Conexión de Contexto",
        "3 piezas conectadas: causa → mecanismo → impacto.",
        """
        <line x1="278" y1="454" x2="394" y2="338" stroke="#FFFFFF" stroke-width="24" stroke-linecap="round"/>
        <line x1="394" y1="338" x2="508" y2="454" stroke="#F2C94C" stroke-width="24" stroke-linecap="round"/>
        <circle cx="278" cy="454" r="44" fill="#FFFFFF"/>
        <circle cx="394" cy="338" r="52" fill="#F2C94C" stroke="#14191F" stroke-width="10"/>
        <circle cx="508" cy="454" r="44" fill="#14191F" stroke="#FFFFFF" stroke-width="18"/>
        """,
    ),
    "c": (
        "avatar-v2c-enfoque-800.png",
        "C · Lupa / Foco",
        "Hacer zoom sobre cualquier hecho para explicarlo.",
        """
        <!-- yellow highlighter pill accent behind lens -->
        <rect x="234" y="440" width="272" height="58" rx="12" fill="#F2C94C"/>
        <!-- bold minimalist magnifying lens -->
        <circle cx="364" cy="376" r="102" fill="#14191F" stroke="#FFFFFF" stroke-width="30"/>
        <circle cx="364" cy="376" r="34" fill="#F2C94C"/>
        <line x1="438" y1="450" x2="508" y2="520" stroke="#FFFFFF" stroke-width="36" stroke-linecap="round"/>
        """,
    ),
    "d": (
        "avatar-v2d-barras-800.png",
        "D · Claves / Datos + Base",
        "Resumen visual de hechos y efecto (muy moderno/Vox).",
        """
        <!-- 3 ascending clean pillars over yellow baseline -->
        <rect x="256" y="394" width="66" height="96" rx="12" fill="#8B98A5"/>
        <rect x="358" y="328" width="66" height="162" rx="12" fill="#FFFFFF"/>
        <rect x="460" y="272" width="66" height="218" rx="12" fill="#F2C94C"/>
        <rect x="242" y="510" width="300" height="22" rx="8" fill="#FFFFFF"/>
        """,
    ),
}


def sheet_html() -> str:
    cards = ""
    for key, (fname, title, desc, _svg) in OPTIONS.items():
        rec_cls = " pick" if key == "a" else ""
        star = " ★" if key == "a" else ""
        cards += f"""
        <div class="opt-card{rec_cls}">
          <img class="big" src="{fname}" alt="{title}">
          <div class="opt-title">{title}{star}</div>
          <div class="opt-desc">{desc}</div>
          <div class="sizes">
            <div><img class="s48" src="{fname}"><span>48px</span></div>
            <div><img class="s32" src="{fname}"><span>32px</span></div>
          </div>
          <div class="twins">
            <div class="yt dark">
              <img src="{fname}">
              <div><b>En Contexto</b><span>ES · Noticias explicadas</span></div>
            </div>
            <div class="yt light">
              <img src="{fname}">
              <div><b>In Context</b><span>EN · News explained</span></div>
            </div>
          </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>En Contexto — 4 Opciones de Símbolo V2 (Sin Letras · ES + EN)</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #181a1f; color: #f1f3f5; font-family: 'Inter', sans-serif; padding: 28px 34px; }}
  .head {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 1px solid #303540; padding-bottom: 14px; margin-bottom: 22px; }}
  .head h1 {{ font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 23px; letter-spacing: -0.02em; }}
  .head p {{ color: #9ca3af; font-size: 13px; margin-top: 4px; }}
  .badge {{ font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #4ade80; border: 1px solid rgba(74,222,128,0.4); background: rgba(74,222,128,0.1); padding: 6px 10px; border-radius: 6px; }}
  .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }}
  .opt-card {{ background: #22262e; border: 1px solid #343a46; border-radius: 12px; padding: 18px 16px; display: flex; flex-direction: column; align-items: center; text-align: center; }}
  .opt-card.pick {{ border: 2px solid #f2c94c; }}
  .opt-card img.big {{ width: 176px; height: 176px; border-radius: 50%; margin-bottom: 14px; box-shadow: 0 8px 24px rgba(0,0,0,0.35); }}
  .opt-title {{ font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 15px; color: #fff; }}
  .opt-desc {{ font-size: 12px; color: #9ca3af; margin-top: 5px; min-height: 34px; line-height: 1.35; }}
  .sizes {{ display: flex; justify-content: center; align-items: flex-end; gap: 18px; width: 100%; margin: 14px 0; padding: 10px 0; border-top: 1px solid #303540; border-bottom: 1px solid #303540; }}
  .sizes div {{ display: flex; flex-direction: column; align-items: center; gap: 4px; font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #9ca3af; }}
  .s48 {{ width: 48px; height: 48px; border-radius: 50%; }}
  .s32 {{ width: 32px; height: 32px; border-radius: 50%; }}
  .twins {{ width: 100%; display: flex; flex-direction: column; gap: 8px; }}
  .yt {{ display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 8px; text-align: left; }}
  .yt img {{ width: 38px; height: 38px; border-radius: 50%; flex-shrink: 0; }}
  .yt b {{ display: block; font-size: 12px; line-height: 1.15; }}
  .yt span {{ display: block; font-size: 10px; }}
  .yt.dark {{ background: #0f0f0f; color: #fff; border: 1px solid #2e323a; }}
  .yt.dark span {{ color: #9ca3af; }}
  .yt.light {{ background: #f9f9f9; color: #0f0f0f; }}
  .yt.light span {{ color: #606060; }}
  .note {{ margin-top: 18px; background: #1e222a; border-left: 3px solid #f2c94c; padding: 12px 14px; border-radius: 6px; font-size: 12px; color: #cbd5e1; }}
</style></head>
<body>
  <div class="head">
    <div>
      <h1>En Contexto — Opciones V2 sin letras (válidas para ES y futuro EN)</h1>
      <p>Misma base aprobada: fondo claro con grilla + recuadro negro bordeado + indicador REC rojo arriba a la derecha.</p>
    </div>
    <div class="badge">0% IDIOMA · REUTILIZABLE FASE 3</div>
  </div>
  <div class="grid">{cards}</div>
  <div class="note">
    <b>Nota de criterio:</b> <b>A (Titular + Marcador)</b> es la más directa para un canal de <i>noticias explicadas</i> (se lee en 0.3 s incluso a 32 px y combina perfecto con el barrido amarillo de los videos). <b>B (Conexión)</b> comunica muy bien «contexto + relación», y <b>C (Lupa)</b> es el clásico universal de análisis. El banner se actualizará al símbolo que elijas.
  </div>
</body></html>"""


def render_html(html_path: Path, png_path: Path, w: int, h: int, tag: str) -> None:
    cmd = [
        str(CHROME),
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-crash-reporter",
        f"--user-data-dir=/tmp/ec-v2-{tag}",
        f"--window-size={w},{h}",
        f"--screenshot={png_path}",
        f"file://{html_path}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    for key, (fname, _t, _d, inner) in OPTIONS.items():
        hp = ROOT / f"_tmp_v2_{key}.html"
        hp.write_text(
            f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0;}}body{{width:800px;height:800px;overflow:hidden;}}</style></head><body>{v2_shell(inner)}</body></html>',
            encoding="utf-8",
        )
        render_html(hp, ROOT / fname, 800, 800, key)
        hp.unlink()

    sh = ROOT / "avatar-v2-options.html"
    sh.write_text(sheet_html(), encoding="utf-8")
    render_html(sh, ROOT / "avatar-v2-options.png", 1600, 720, "sheet")
    print("Generated 4 language-agnostic V2 avatar options in", ROOT)


if __name__ == "__main__":
    main()

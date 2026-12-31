"""Build official branding outputs for En Contexto (Model C + rounded-square geometry).

Reads channels/en-contexto/branding/logos/logo-mark.svg and outputs:
  - channels/en-contexto/branding/logos/avatar-800.png
  - channels/en-contexto/branding/logos/banner-2560x1440.png
  - channels/en-contexto/branding/logos/banner-2560x1440-safe.png
"""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
LOGOS = ROOT / "logos"
CHROME = Path("/home/juanvs23/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell")


def logo_svg() -> str:
    return (LOGOS / "logo-mark.svg").read_text(encoding="utf-8")


def banner_html(show_guides: bool) -> str:
    guides = ""
    if show_guides:
        guides = """
        <div style="position:absolute;left:0;top:508px;width:2560px;height:423px;border-top:3px dashed #1E5B84;border-bottom:3px dashed #1E5B84;background:rgba(30,91,132,0.06);pointer-events:none;">
          <span style="position:absolute;left:48px;top:14px;font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:700;color:#1E5B84;">ESCRITORIO 2560×423</span>
        </div>
        <div style="position:absolute;left:507px;top:508px;width:1546px;height:423px;border:3px dashed #F2C94C;pointer-events:none;"></div>
        <div style="position:absolute;left:662px;top:551px;width:1235px;height:338px;border:4px solid #D63B2F;border-radius:16px;background:rgba(214,59,47,0.04);pointer-events:none;">
          <span style="position:absolute;right:14px;bottom:10px;font-family:'JetBrains Mono',monospace;font-size:20px;font-weight:700;color:#D63B2F;">ZONA SEGURA MÓVIL 1235×338</span>
        </div>
        """

    # Inline compact lens mark matching logo-mark.svg (rounded dark square + lens + yellow bar + REC dot)
    mark = """
    <svg viewBox="0 0 460 460" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <rect x="34" y="34" width="400" height="400" rx="52" fill="#1E5B84"/>
      <rect x="18" y="18" width="400" height="400" rx="52" fill="#14191F"/>
      <rect x="68" y="274" width="268" height="58" rx="12" fill="#F2C94C"/>
      <circle cx="196" cy="212" r="98" fill="#14191F" stroke="#FFFFFF" stroke-width="28"/>
      <circle cx="196" cy="212" r="32" fill="#F2C94C"/>
      <line x1="268" y1="284" x2="338" y2="354" stroke="#FFFFFF" stroke-width="34" stroke-linecap="round"/>
      <circle cx="378" cy="70" r="36" fill="#D63B2F" stroke="#F4F5F2" stroke-width="11"/>
    </svg>
    """

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ width: 2560px; height: 1440px; overflow: hidden; background: #F4F5F2; font-family: 'Inter', sans-serif; }}
  .canvas {{
    position: relative; width: 2560px; height: 1440px;
    background: #F4F5F2;
    background-image:
      linear-gradient(to right, rgba(20,25,31,0.055) 2px, transparent 2px),
      linear-gradient(to bottom, rgba(20,25,31,0.055) 2px, transparent 2px);
    background-size: 64px 64px;
    overflow: hidden;
  }}
  .edge-left {{ position: absolute; left: 0; top: 0; bottom: 0; width: 32px; background: #1E5B84; }}
  .edge-right {{ position: absolute; right: 0; top: 0; bottom: 0; width: 32px; background: #D63B2F; }}
  .tv-bg {{ position: absolute; inset: 0; pointer-events: none; }}
  /* strictly inside mobile safe area 1235x338: x=662..1897, y=551..889 */
  .safe-lockup {{
    position: absolute;
    left: 690px; top: 575px;
    width: 1180px; height: 290px;
    display: flex; align-items: center; gap: 44px;
  }}
  .emblem {{
    width: 248px; height: 248px; flex-shrink: 0;
  }}
  .text-col {{ display: flex; flex-direction: column; justify-content: center; gap: 15px; }}
  .kicker {{
    display: inline-flex; align-items: center; gap: 12px;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 800; font-size: 22px; letter-spacing: 0.08em;
    color: #D63B2F; text-transform: uppercase;
  }}
  .kicker i {{ width: 15px; height: 15px; background: #D63B2F; border-radius: 50%; display: inline-block; }}
  .wordmark {{
    font-family: 'Montserrat', 'Inter Display', sans-serif;
    font-weight: 900; font-size: 102px; line-height: 0.94;
    letter-spacing: -0.035em; color: #14191F;
  }}
  .promise {{
    display: inline-block;
    font-family: 'Inter', sans-serif;
    font-weight: 800; font-size: 31px; line-height: 1.2;
    color: #14191F;
    background: #F2C94C;
    border: 3px solid #14191F;
    border-radius: 10px;
    box-shadow: 4px 4px 0 #1E5B84;
    padding: 5px 16px;
    width: fit-content;
  }}
  .pill-row {{ display: flex; gap: 14px; margin-top: 2px; }}
  .pill {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 18px; font-weight: 800;
    color: #14191F; background: #FFFFFF;
    border: 3px solid #14191F;
    border-radius: 10px;
    box-shadow: 4px 4px 0 #14191F;
    padding: 6px 14px; text-transform: uppercase; letter-spacing: 0.04em;
  }}
  .pill.blue {{ background: #1E5B84; color: #FFFFFF; box-shadow: 4px 4px 0 #14191F; }}
</style></head>
<body>
<div class="canvas">
  <div class="edge-left"></div>
  <div class="edge-right"></div>

  <svg class="tv-bg" viewBox="0 0 2560 1440" xmlns="http://www.w3.org/2000/svg">
    <!-- Top-left editorial card (rounded square echoing logo) -->
    <g transform="translate(-20,115) rotate(-5)">
      <rect x="10" y="10" width="450" height="270" rx="28" fill="#1E5B84"/>
      <rect x="0" y="0" width="450" height="270" rx="28" fill="#FFFFFF" stroke="#14191F" stroke-width="5"/>
      <rect x="34" y="38" width="120" height="22" rx="6" fill="#D63B2F"/>
      <rect x="34" y="84" width="350" height="26" rx="7" fill="#14191F"/>
      <rect x="34" y="128" width="305" height="36" rx="9" fill="#F2C94C"/>
      <rect x="34" y="186" width="365" height="16" rx="5" fill="#CBD5E1"/>
      <rect x="34" y="218" width="280" height="16" rx="5" fill="#CBD5E1"/>
    </g>

    <!-- Top-right chart card -->
    <g transform="translate(2110,95) rotate(5)">
      <rect x="10" y="10" width="420" height="270" rx="28" fill="#14191F"/>
      <rect x="0" y="0" width="420" height="270" rx="28" fill="#D6E7F2" stroke="#14191F" stroke-width="5"/>
      <rect x="52" y="156" width="54" height="80" rx="10" fill="#1E5B84"/>
      <rect x="132" y="108" width="54" height="128" rx="10" fill="#1E5B84"/>
      <rect x="212" y="136" width="54" height="100" rx="10" fill="#F2C94C" stroke="#14191F" stroke-width="4"/>
      <rect x="292" y="68" width="54" height="168" rx="10" fill="#D63B2F"/>
      <line x1="34" y1="238" x2="374" y2="238" stroke="#14191F" stroke-width="5" stroke-linecap="round"/>
    </g>

    <!-- Bottom-left flow card -->
    <g transform="translate(80,1060) rotate(4)">
      <rect x="10" y="10" width="440" height="240" rx="28" fill="#1E5B84"/>
      <rect x="0" y="0" width="440" height="240" rx="28" fill="#14191F"/>
      <rect x="38" y="90" width="92" height="62" rx="14" fill="#FFFFFF"/>
      <rect x="174" y="90" width="92" height="62" rx="14" fill="#F2C94C"/>
      <rect x="310" y="90" width="92" height="62" rx="14" fill="#D63B2F"/>
      <line x1="130" y1="121" x2="174" y2="121" stroke="#FFFFFF" stroke-width="6"/>
      <line x1="266" y1="121" x2="310" y2="121" stroke="#FFFFFF" stroke-width="6"/>
      <circle cx="404" cy="36" r="14" fill="#D63B2F" stroke="#F4F5F2" stroke-width="4"/>
    </g>

    <!-- Bottom-right node card -->
    <g transform="translate(2050,1080) rotate(-4)">
      <rect x="10" y="10" width="450" height="240" rx="28" fill="#1E5B84"/>
      <rect x="0" y="0" width="450" height="240" rx="28" fill="#FFFFFF" stroke="#14191F" stroke-width="5"/>
      <line x1="90" y1="145" x2="210" y2="74" stroke="#1E5B84" stroke-width="6" stroke-dasharray="12 10"/>
      <line x1="210" y1="74" x2="350" y2="132" stroke="#1E5B84" stroke-width="6" stroke-dasharray="12 10"/>
      <line x1="90" y1="145" x2="260" y2="188" stroke="#D63B2F" stroke-width="6"/>
      <circle cx="90" cy="145" r="24" fill="#1E5B84"/>
      <circle cx="210" cy="74" r="18" fill="#F2C94C" stroke="#14191F" stroke-width="4"/>
      <circle cx="350" cy="132" r="22" fill="#D63B2F"/>
      <circle cx="260" cy="188" r="16" fill="#14191F"/>
    </g>

    <!-- Desktop wing cards (rounded + atlas shadow + REC dot echo) -->
    <g transform="translate(120,655)">
      <rect x="8" y="8" width="320" height="106" rx="18" fill="#1E5B84"/>
      <rect x="0" y="0" width="320" height="106" rx="18" fill="#FFFFFF" stroke="#14191F" stroke-width="4"/>
      <circle cx="294" cy="24" r="8" fill="#1E5B84"/>
      <text x="24" y="42" fill="#1E5B84" font-family="JetBrains Mono, monospace" font-weight="800" font-size="19">01 · SE TOMA Y EXPLICA</text>
      <text x="24" y="78" fill="#14191F" font-family="Montserrat, sans-serif" font-weight="900" font-size="26">Cómo funciona</text>
    </g>
    <g transform="translate(2120,655)">
      <rect x="8" y="8" width="320" height="106" rx="18" fill="#14191F"/>
      <rect x="0" y="0" width="320" height="106" rx="18" fill="#FFFFFF" stroke="#14191F" stroke-width="4"/>
      <circle cx="294" cy="24" r="8" fill="#D63B2F"/>
      <text x="24" y="42" fill="#D63B2F" font-family="JetBrains Mono, monospace" font-weight="800" font-size="19">02 · IMPACTO REAL</text>
      <text x="24" y="78" fill="#14191F" font-family="Montserrat, sans-serif" font-weight="900" font-size="26">A quién afecta</text>
    </g>
    <line x1="452" y1="708" x2="592" y2="708" stroke="#1E5B84" stroke-width="6" stroke-dasharray="16 12" stroke-linecap="round"/>
    <polygon points="612,708 586,692 586,724" fill="#1E5B84"/>
    <line x1="1960" y1="708" x2="2096" y2="708" stroke="#D63B2F" stroke-width="6" stroke-dasharray="16 12" stroke-linecap="round"/>
    <polygon points="2114,708 2088,692 2088,724" fill="#D63B2F"/>
  </svg>

  <div class="safe-lockup">
    <div class="emblem">{mark}</div>
    <div class="text-col">
      <div class="kicker"><i></i>Actualidad · Economía · Tech · Mundo</div>
      <div class="wordmark">EN CONTEXTO</div>
      <div class="promise">Qué pasó · Cómo funciona · A quién afecta</div>
      <div class="pill-row">
        <span class="pill blue">Noticias explicadas</span>
        <span class="pill">Con fuentes</span>
        <span class="pill">Sin relleno</span>
      </div>
    </div>
  </div>

  {guides}
</div>
</body></html>"""


def render_html(html_path: Path, png_path: Path, w: int, h: int, tag: str) -> None:
    cmd = [
        str(CHROME),
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-crash-reporter",
        f"--user-data-dir=/tmp/ec-final-{tag}",
        f"--window-size={w},{h}",
        f"--screenshot={png_path}",
        f"file://{html_path}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    LOGOS.mkdir(parents=True, exist_ok=True)
    av_html = ROOT / "_tmp_av.html"
    av_html.write_text(
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0;}}body{{width:800px;height:800px;overflow:hidden;}}</style></head><body>{logo_svg()}</body></html>',
        encoding="utf-8",
    )
    render_html(av_html, LOGOS / "avatar-800.png", 800, 800, "av")
    av_html.unlink()

    for key, show, out in [("bn", False, "banner-2560x1440.png"), ("bns", True, "banner-2560x1440-safe.png")]:
        hp = ROOT / f"_tmp_{key}.html"
        hp.write_text(banner_html(show), encoding="utf-8")
        render_html(hp, LOGOS / out, 2560, 1440, key)
        hp.unlink()

    print("Built official Model-C rounded branding assets in", LOGOS)


if __name__ == "__main__":
    main()

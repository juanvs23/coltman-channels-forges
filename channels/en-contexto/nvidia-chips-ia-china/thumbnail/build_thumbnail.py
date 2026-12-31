"""Build crisp 1280x720 high-CTR editorial thumbnail for Pilot #1 (En Contexto)."""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
LOGO = ROOT.parents[1] / "branding" / "logos" / "avatar-800.png"
CHROME = Path("/home/juanvs23/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell")

HTML = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1280px; height: 720px; overflow: hidden;
    background: #F4F5F2;
    background-image:
      linear-gradient(to right, rgba(20,25,31,0.065) 2px, transparent 2px),
      linear-gradient(to bottom, rgba(20,25,31,0.065) 2px, transparent 2px);
    background-size: 52px 52px;
    font-family: 'Montserrat', 'Inter Display', sans-serif;
    position: relative;
  }}
  .edge-l {{ position: absolute; left: 0; top: 0; bottom: 0; width: 22px; background: #1E5B84; }}
  .edge-r {{ position: absolute; right: 0; top: 0; bottom: 0; width: 22px; background: #D63B2F; }}
  .wrap {{
    position: absolute; inset: 46px 56px;
    display: grid; grid-template-columns: 1.24fr 0.76fr; gap: 36px; align-items: center;
  }}
  .left {{ display: flex; flex-direction: column; gap: 18px; }}
  .kicker {{
    display: inline-flex; align-items: center; gap: 10px; width: fit-content;
    background: #14191F; color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace; font-weight: 800; font-size: 24px;
    padding: 8px 18px; border-radius: 12px; box-shadow: 5px 5px 0 #D63B2F;
  }}
  .kicker i {{ width: 14px; height: 14px; border-radius: 50%; background: #D63B2F; display: inline-block; }}
  h1 {{
    font-weight: 900; font-size: 76px; line-height: 0.98;
    letter-spacing: -0.04em; color: #14191F;
  }}
  .hl {{
    background: #F2C94C; padding: 2px 12px 6px; border-radius: 12px;
    border: 4px solid #14191F; box-shadow: 6px 6px 0 #1E5B84;
    display: inline-block; margin-top: 6px;
  }}
  .vote {{
    font-family: 'JetBrains Mono', monospace; font-weight: 800; font-size: 28px;
    color: #1E5B84;
  }}
  .vote b {{
    background: #D63B2F; color: #FFFFFF; padding: 4px 14px; border-radius: 10px;
    margin-right: 8px;
  }}
  .right {{
    background: #1E5B84; border: 6px solid #14191F; border-radius: 26px;
    box-shadow: 12px 12px 0 #14191F; height: 590px;
    display: flex; align-items: center; justify-content: center;
    position: relative; padding: 18px;
  }}
  .logo-badge {{
    position: absolute; bottom: -16px; right: -16px;
    width: 96px; height: 96px; border-radius: 50%;
    border: 5px solid #14191F; background: #F4F5F2;
  }}
</style></head>
<body>
  <div class="edge-l"></div>
  <div class="edge-r"></div>
  <div class="wrap">
    <div class="left">
      <div class="kicker"><i></i>NVIDIA · LEY DE CHIPS IA</div>
      <h1>UN<br><span class="hl">SECADOR</span><br>BURLÓ LA LEY</h1>
      <div class="vote"><b>331–0</b> ¿A quién afecta de verdad?</div>
    </div>
    <div class="right">
      <svg viewBox="0 0 380 480" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
        <!-- Bold AI chip -->
        <rect x="76" y="42" width="228" height="196" rx="22" fill="#14191F" stroke="#F4F5F2" stroke-width="6"/>
        <rect x="120" y="84" width="140" height="112" rx="14" fill="#F2C94C" stroke="#14191F" stroke-width="5"/>
        <text x="190" y="154" text-anchor="middle" fill="#14191F" font-family="Montserrat, sans-serif" font-weight="900" font-size="44">IA</text>
        <!-- Red hair dryer aiming straight up at chip -->
        <g transform="translate(88,365) rotate(-52)">
          <rect x="38" y="64" width="46" height="132" rx="14" fill="#D63B2F" stroke="#14191F" stroke-width="8"/>
          <rect x="6" y="8" width="174" height="86" rx="43" fill="#D63B2F" stroke="#14191F" stroke-width="8"/>
          <rect x="174" y="22" width="48" height="58" rx="12" fill="#14191F"/>
          <path d="M236,36 Q262,22 288,36" fill="none" stroke="#F2C94C" stroke-width="10" stroke-linecap="round"/>
          <path d="M236,56 Q262,42 288,56" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round"/>
          <path d="M236,76 Q262,62 288,76" fill="none" stroke="#F2C94C" stroke-width="10" stroke-linecap="round"/>
        </g>
      </svg>
      <img class="logo-badge" src="file://{LOGO}" alt="EC">
    </div>
  </div>
</body></html>
"""

hp = ROOT / "_thumb.html"
hp.write_text(HTML, encoding="utf-8")
out = ROOT / "thumb-1280x720.png"
subprocess.run(
    [
        str(CHROME), "--disable-gpu", "--no-sandbox", "--disable-dev-shm-usage", "--disable-crash-reporter",
        "--user-data-dir=/tmp/ec-thumb", "--window-size=1280,720", f"--screenshot={out}", f"file://{hp}",
    ],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
hp.unlink()
print("WROTE", out)

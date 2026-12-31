"""Generate proposed universal news-explainer branding assets for En Contexto.

Topic-agnostic design (NOT geopolitics-only): covers ANY news beat (economy, tech/AI,
politics, society, science, world) through one lens:
  se toma (la noticia) -> se explica (como funciona) -> a quien afecta y como.

Outputs inside channels/en-contexto/branding/proposed/:
  - avatar-v1-enfoque-800.png     (800x800, V1: highlighted news card + focus bracket + red dot)
  - avatar-v2-monogram-800.png    (800x800, V2: editorial EC monogram + highlighter + red dot)
  - banner-2560x1440.png          (2560x1440, YouTube banner, safe area 1235x338 clean)
  - banner-2560x1440-safe.png     (2560x1440, with desktop/mobile safe-area guide overlays)
  - approval-sheet.html           (interactive before vs after approval board)
  - approval-sheet.png            (1600x1290 rendered snapshot)
"""

from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
CHROME = Path("/home/juanvs23/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell")

# V1: Universal news-explainer mark — stylized article/news page with yellow
# highlighter bar, focus lens bracket, and red live-context dot (zero globe/map lock-in).
EMBLEM_1_SVG = """
<svg viewBox="0 0 800 800" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <rect width="800" height="800" fill="#1E5B84"/>
  <!-- subtle editorial grid (universal: charts, tech, press, maps) -->
  <g stroke="#FFFFFF" stroke-opacity="0.11" stroke-width="4">
    <line x1="160" y1="0" x2="160" y2="800"/>
    <line x1="320" y1="0" x2="320" y2="800"/>
    <line x1="480" y1="0" x2="480" y2="800"/>
    <line x1="640" y1="0" x2="640" y2="800"/>
    <line x1="0" y1="160" x2="800" y2="160"/>
    <line x1="0" y1="320" x2="800" y2="320"/>
    <line x1="0" y1="480" x2="800" y2="480"/>
    <line x1="0" y1="640" x2="800" y2="640"/>
  </g>
  <!-- hard offset shadow -->
  <rect x="218" y="192" width="388" height="444" rx="34" fill="#14191F"/>
  <!-- crisp white news/document sheet -->
  <rect x="192" y="166" width="388" height="444" rx="34" fill="#F4F5F2" stroke="#14191F" stroke-width="24"/>
  <!-- kicker bar + red dot -->
  <circle cx="268" cy="242" r="22" fill="#D63B2F"/>
  <rect x="308" y="226" width="150" height="32" rx="8" fill="#1E5B84"/>
  <!-- headline lines -->
  <rect x="246" y="294" width="278" height="32" rx="8" fill="#14191F"/>
  <!-- highlighted key takeaway line (yellow marker) -->
  <rect x="234" y="346" width="310" height="62" rx="10" fill="#F2C94C" stroke="#14191F" stroke-width="10"/>
  <rect x="252" y="366" width="218" height="22" rx="6" fill="#14191F"/>
  <!-- body lines -->
  <rect x="246" y="438" width="268" height="24" rx="7" fill="#9AA6B2"/>
  <rect x="246" y="484" width="222" height="24" rx="7" fill="#9AA6B2"/>
  <rect x="246" y="530" width="160" height="24" rx="7" fill="#9AA6B2"/>
  <!-- red focus bracket / corner crop marks ("en contexto") -->
  <g stroke="#D63B2F" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M128,230 L128,128 L230,128"/>
    <path d="M570,128 L672,128 L672,230"/>
    <path d="M672,570 L672,672 L570,672"/>
    <path d="M230,672 L128,672 L128,570"/>
  </g>
  <!-- magnifying badge accent bottom right -->
  <circle cx="536" cy="534" r="64" fill="#F2C94C" stroke="#14191F" stroke-width="20"/>
  <path d="M536,496 L536,546 M536,570 L536,572" stroke="#14191F" stroke-width="22" stroke-linecap="round"/>
  <!-- outer ring for YouTube dark & light contrast -->
  <circle cx="400" cy="400" r="380" fill="none" stroke="#F4F5F2" stroke-width="22" stroke-opacity="0.92"/>
</svg>
"""

# V2: Minimal editorial monogram EC (magazine/newsroom timeless identity).
EMBLEM_2_SVG = """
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
  <!-- yellow highlighter bar under EC -->
  <rect x="224" y="446" width="336" height="84" rx="10" fill="#F2C94C"/>
  <!-- crisp geometric EC monogram -->
  <text x="392" y="482" text-anchor="middle" fill="#FFFFFF" font-family="Montserrat, Inter Display, sans-serif" font-weight="900" font-size="246" letter-spacing="-14">EC</text>
  <!-- red live-context pinpoint dot top right -->
  <circle cx="556" cy="236" r="38" fill="#D63B2F" stroke="#F4F5F2" stroke-width="12"/>
  <!-- outer atlas ring -->
  <circle cx="400" cy="400" r="380" fill="none" stroke="#1E5B84" stroke-width="24"/>
</svg>
"""


def banner_html(show_guides: bool) -> str:
    guides = ""
    if show_guides:
        guides = """
        <div style="position:absolute;left:0;top:508px;width:2560px;height:423px;border-top:3px dashed #1E5B84;border-bottom:3px dashed #1E5B84;background:rgba(30,91,132,0.06);pointer-events:none;">
          <span style="position:absolute;left:42px;top:12px;font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:700;color:#1E5B84;">ESCRITORIO 2560×423</span>
        </div>
        <div style="position:absolute;left:507px;top:508px;width:1546px;height:423px;border:3px dashed #F2C94C;pointer-events:none;"></div>
        <div style="position:absolute;left:662px;top:551px;width:1235px;height:338px;border:4px solid #D63B2F;background:rgba(214,59,47,0.04);pointer-events:none;">
          <span style="position:absolute;right:12px;bottom:8px;font-family:'JetBrains Mono',monospace;font-size:20px;font-weight:700;color:#D63B2F;">ZONA SEGURA MÓVIL 1235×338</span>
        </div>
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
    display: flex; align-items: center; gap: 46px;
  }}
  .emblem {{
    width: 242px; height: 242px; flex-shrink: 0;
    border-radius: 50%;
    overflow: hidden;
    box-shadow: 10px 10px 0 #14191F;
    border: 6px solid #14191F;
  }}
  .text-col {{ display: flex; flex-direction: column; justify-content: center; gap: 15px; }}
  .kicker {{
    display: inline-flex; align-items: center; gap: 12px;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 800; font-size: 22px; letter-spacing: 0.08em;
    color: #D63B2F; text-transform: uppercase;
  }}
  .kicker i {{ width: 15px; height: 15px; background: #D63B2F; border-radius: 3px; display: inline-block; }}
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
    background: linear-gradient(transparent 14%, #F2C94C 14%, #F2C94C 94%, transparent 94%);
    padding: 2px 10px 4px 4px;
    width: fit-content;
  }}
  .pill-row {{ display: flex; gap: 14px; margin-top: 2px; }}
  .pill {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 19px; font-weight: 800;
    color: #14191F; background: #FFFFFF;
    border: 3px solid #14191F;
    box-shadow: 4px 4px 0 #14191F;
    padding: 5px 14px; text-transform: uppercase; letter-spacing: 0.04em;
  }}
  .pill.blue {{ background: #1E5B84; color: #FFFFFF; }}
</style></head>
<body>
<div class="canvas">
  <div class="edge-left"></div>
  <div class="edge-right"></div>

  <!-- Universal newsroom background accents (NO geopolitics/map lock-in) -->
  <svg class="tv-bg" viewBox="0 0 2560 1440" xmlns="http://www.w3.org/2000/svg">
    <!-- subtle angled editorial cards in TV zones (top/bottom corners) -->
    <g transform="translate(-30,110) rotate(-6)">
      <rect x="0" y="0" width="460" height="280" rx="14" fill="#FFFFFF" stroke="#14191F" stroke-width="5"/>
      <rect x="34" y="38" width="120" height="22" rx="4" fill="#D63B2F"/>
      <rect x="34" y="84" width="360" height="26" rx="5" fill="#14191F"/>
      <rect x="34" y="128" width="310" height="36" rx="5" fill="#F2C94C"/>
      <rect x="34" y="186" width="380" height="16" rx="4" fill="#CBD5E1"/>
      <rect x="34" y="218" width="290" height="16" rx="4" fill="#CBD5E1"/>
    </g>

    <g transform="translate(2120,90) rotate(5)">
      <rect x="0" y="0" width="420" height="280" rx="14" fill="#D6E7F2" stroke="#1E5B84" stroke-width="5"/>
      <!-- simple universal bar chart (economy / data / tech) -->
      <rect x="52" y="160" width="54" height="82" rx="4" fill="#1E5B84"/>
      <rect x="132" y="112" width="54" height="130" rx="4" fill="#1E5B84"/>
      <rect x="212" y="140" width="54" height="102" rx="4" fill="#F2C94C" stroke="#14191F" stroke-width="4"/>
      <rect x="292" y="70" width="54" height="172" rx="4" fill="#D63B2F"/>
      <line x1="34" y1="242" x2="374" y2="242" stroke="#14191F" stroke-width="5"/>
    </g>

    <g transform="translate(80,1060) rotate(4)">
      <rect x="0" y="0" width="440" height="250" rx="14" fill="#EAE6DC" stroke="#2C353D" stroke-width="5"/>
      <!-- universal flow nodes (cause -> mechanism -> effect) -->
      <rect x="38" y="96" width="90" height="58" rx="8" fill="#FFFFFF" stroke="#14191F" stroke-width="4"/>
      <rect x="174" y="96" width="90" height="58" rx="8" fill="#F2C94C" stroke="#14191F" stroke-width="4"/>
      <rect x="310" y="96" width="90" height="58" rx="8" fill="#D63B2F" stroke="#14191F" stroke-width="4"/>
      <line x1="128" y1="125" x2="174" y2="125" stroke="#14191F" stroke-width="5"/>
      <line x1="264" y1="125" x2="310" y2="125" stroke="#14191F" stroke-width="5"/>
    </g>

    <g transform="translate(2060,1090) rotate(-4)">
      <rect x="0" y="0" width="460" height="250" rx="14" fill="#FFFFFF" stroke="#1E5B84" stroke-width="5"/>
      <!-- clean abstract tech/network + world node motif -->
      <line x1="90" y1="150" x2="210" y2="78" stroke="#1E5B84" stroke-width="5" stroke-dasharray="12 10"/>
      <line x1="210" y1="78" x2="350" y2="136" stroke="#1E5B84" stroke-width="5" stroke-dasharray="12 10"/>
      <line x1="90" y1="150" x2="260" y2="195" stroke="#D63B2F" stroke-width="5"/>
      <circle cx="90" cy="150" r="24" fill="#1E5B84"/>
      <circle cx="210" cy="78" r="18" fill="#F2C94C" stroke="#14191F" stroke-width="4"/>
      <circle cx="350" cy="136" r="22" fill="#D63B2F"/>
      <circle cx="260" cy="195" r="16" fill="#14191F"/>
    </g>

    <!-- desktop wing workflow cards (2560x423 safe strip) -->
    <g transform="translate(120,655)">
      <rect x="7" y="7" width="320" height="106" fill="#14191F"/>
      <rect x="0" y="0" width="320" height="106" fill="#FFFFFF" stroke="#14191F" stroke-width="4"/>
      <text x="24" y="40" fill="#1E5B84" font-family="JetBrains Mono, monospace" font-weight="800" font-size="20">01 · SE TOMA Y EXPLICA</text>
      <text x="24" y="76" fill="#14191F" font-family="Montserrat, sans-serif" font-weight="900" font-size="26">Cómo funciona</text>
    </g>
    <g transform="translate(2120,655)">
      <rect x="7" y="7" width="320" height="106" fill="#14191F"/>
      <rect x="0" y="0" width="320" height="106" fill="#FFFFFF" stroke="#14191F" stroke-width="4"/>
      <text x="24" y="40" fill="#D63B2F" font-family="JetBrains Mono, monospace" font-weight="800" font-size="20">02 · IMPACTO REAL</text>
      <text x="24" y="76" fill="#14191F" font-family="Montserrat, sans-serif" font-weight="900" font-size="26">A quién afecta</text>
    </g>
    <!-- subtle dashed connectors pointing gently into safe center -->
    <line x1="450" y1="708" x2="590" y2="708" stroke="#1E5B84" stroke-width="6" stroke-dasharray="16 12"/>
    <polygon points="610,708 584,692 584,724" fill="#1E5B84"/>
    <line x1="1960" y1="708" x2="2100" y2="708" stroke="#D63B2F" stroke-width="6" stroke-dasharray="16 12"/>
    <polygon points="2118,708 2092,692 2092,724" fill="#D63B2F"/>
  </svg>

  <!-- Main lockup strictly inside mobile safe area -->
  <div class="safe-lockup">
    <div class="emblem">{EMBLEM_1_SVG}</div>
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


def square_html(svg: str, bg: str = "#F4F5F2") -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>*{{margin:0;padding:0;}} body{{width:800px;height:800px;overflow:hidden;background:{bg};}}</style>
</head><body>{svg}</body></html>"""


def approval_sheet_html() -> str:
    return """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>En Contexto — Aprobación de Marca Universal (v2)</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #181a1f; color: #f1f3f5; font-family: 'Inter', sans-serif; padding: 28px 34px 36px; }
  .head { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 1px solid #303540; padding-bottom: 14px; margin-bottom: 20px; }
  .head h1 { font-family: 'Montserrat', sans-serif; font-weight: 900; font-size: 24px; letter-spacing: -0.02em; }
  .head p { color: #9ca3af; font-size: 13px; margin-top: 4px; }
  .badge { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #f2c94c; border: 1px solid rgba(242,201,76,0.4); background: rgba(242,201,76,0.1); padding: 6px 10px; border-radius: 6px; }
  .grid-top { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
  .card { background: #22262e; border: 1px solid #343a46; border-radius: 10px; padding: 16px; }
  .card.rec { border: 2px solid #f2c94c; }
  .card-title { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 800; text-transform: uppercase; }
  .tag-old { color: #f87171; }
  .tag-new { color: #4ade80; }
  .banner-img { width: 100%; border-radius: 6px; border: 1px solid rgba(255,255,255,0.14); display: block; }
  .avatar-row { display: flex; align-items: center; gap: 18px; margin-top: 14px; background: #171a20; padding: 12px 14px; border-radius: 8px; }
  .av-big { width: 92px; height: 92px; border-radius: 50%; object-fit: cover; border: 2px solid rgba(255,255,255,0.2); }
  .av-sm { width: 44px; height: 44px; border-radius: 50%; object-fit: cover; }
  .av-xs { width: 28px; height: 28px; border-radius: 50%; object-fit: cover; }
  .av-meta { font-size: 12px; color: #cbd5e1; line-height: 1.45; }
  .av-meta b { color: #fff; }
  .grid-bot { display: grid; grid-template-columns: 0.9fr 1.1fr; gap: 20px; }
  .emblem-compare { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  .emb-box { background: #171a20; border-radius: 8px; padding: 14px; text-align: center; border: 1px solid #303540; }
  .emb-box.pick { border: 2px solid #f2c94c; }
  .emb-box img.big { width: 140px; height: 140px; border-radius: 50%; display: block; margin: 0 auto 10px; }
  .tiny-strip { display: flex; justify-content: center; align-items: center; gap: 10px; margin-top: 8px; padding-top: 8px; border-top: 1px solid #2b303a; }
  .tiny-strip img.c98 { width: 48px; height: 48px; border-radius: 50%; }
  .tiny-strip img.c36 { width: 32px; height: 32px; border-radius: 50%; }
  .emb-box p { font-size: 11px; color: #9ca3af; margin-top: 4px; }
  .emb-box b { font-size: 12px; color: #fff; }
  .yt-mock { border-radius: 8px; overflow: hidden; border: 1px solid #343a46; }
  .yt-head { background: #0f0f0f; padding: 14px 16px; display: flex; align-items: center; gap: 14px; }
  .yt-head img { width: 64px; height: 64px; border-radius: 50%; }
  .yt-name { font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 18px; }
  .yt-handle { font-size: 12px; color: #aaaaaa; margin-top: 2px; }
  .yt-sub { margin-left: auto; background: #fff; color: #0f0f0f; font-size: 12px; font-weight: 700; padding: 7px 14px; border-radius: 999px; }
  .yt-light { background: #f9f9f9; color: #0f0f0f; border-top: 1px solid #343a46; }
  .yt-light .yt-handle { color: #606060; }
  .yt-light .yt-sub { background: #0f0f0f; color: #fff; }
  .why-list { margin-top: 12px; font-size: 12px; color: #cbd5e1; line-height: 1.5; padding-left: 16px; }
  .why-list li { margin-bottom: 4px; }
  .pal-row { display: flex; gap: 8px; margin-top: 10px; }
  .pal-chip { flex: 1; padding: 7px 8px; border-radius: 6px; font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; border: 1px solid rgba(255,255,255,0.16); }
</style></head>
<body>
  <div class="head">
    <div>
      <h1>En Contexto — Marca Universal de Noticias Explicadas (v2)</h1>
      <p>Sin encasillamiento de geopolítica: economía, tecnología/IA, política, sociedad y mundo bajo un mismo ángulo.</p>
    </div>
    <div class="badge">SOLO MAQUETA — NADA SUBIDO A YOUTUBE</div>
  </div>

  <div class="grid-top">
    <div class="card">
      <div class="card-title"><span>Actual (vivo hoy en YouTube)</span><span class="tag-old">Choca con Dato vs Dato</span></div>
      <img class="banner-img" src="../../assets/branding/banner-2560x1440.png" alt="Banner actual">
      <div class="avatar-row">
        <img class="av-big" src="../../assets/branding/avatar-800.png" alt="Avatar actual">
        <img class="av-sm" src="../../assets/branding/avatar-800.png" alt="44px">
        <img class="av-xs" src="../../assets/branding/avatar-800.png" alt="28px">
        <div class="av-meta">
          <b>Problemas medidos:</b><br>
          • Fondo <code>#0A1018</code> + teal <code>#00B4AA</code> + naranja <code>#FFAA3C</code> ≈ <b>Dato vs Dato</b>.<br>
          • Anillo del avatar con letras rotas (<code>TITICITI...</code>).<br>
          • No muestra el ángulo: <i>qué pasó → cómo funciona → a quién afecta</i>.
        </div>
      </div>
    </div>

    <div class="card rec">
      <div class="card-title"><span>Propuesta v2 · Noticias explicadas (universal)</span><span class="tag-new">Recomendada · 0 colisión</span></div>
      <img class="banner-img" src="banner-2560x1440.png" alt="Banner propuesto v2">
      <div class="pal-row">
        <div class="pal-chip" style="background:#F4F5F2;color:#14191F;">#F4F5F2<br>Papel prensa</div>
        <div class="pal-chip" style="background:#14191F;color:#fff;">#14191F<br>Tinta</div>
        <div class="pal-chip" style="background:#1E5B84;color:#fff;">#1E5B84<br>Azul editorial</div>
        <div class="pal-chip" style="background:#D63B2F;color:#fff;">#D63B2F<br>Rojo señal</div>
        <div class="pal-chip" style="background:#F2C94C;color:#14191F;">#F2C94C<br>Marcador</div>
      </div>
      <ul class="why-list">
        <li><b>Sirve para cualquier tema:</b> IA, inflación, leyes, ciencia, sociedad o geopolítica (los mapas son solo un recurso cuando toca geografía).</li>
        <li><b>Promesa exacta:</b> «Qué pasó · Cómo funciona · A quién afecta» — entendible en 0.5 s.</li>
        <li><b>Máximo contraste en feed:</b> único canal claro editorial frente a noticieros/canales IA oscuros.</li>
      </ul>
    </div>
  </div>

  <div class="grid-bot">
    <div class="card">
      <div class="card-title"><span>Elige el Avatar (universal, sin globo/mapas)</span><span>2 variantes</span></div>
      <div class="emblem-compare">
        <div class="emb-box pick">
          <img class="big" src="avatar-v1-enfoque-800.png" alt="Avatar V1 Enfoque">
          <b>V1 · Noticia + Subrayado ★</b>
          <p>Recomendado: grita «noticia explicada» para cualquier tema.</p>
          <div class="tiny-strip">
            <img class="c98" src="avatar-v1-enfoque-800.png" alt="48px">
            <img class="c36" src="avatar-v1-enfoque-800.png" alt="32px">
          </div>
        </div>
        <div class="emb-box">
          <img class="big" src="avatar-v2-monogram-800.png" alt="Avatar V2 EC">
          <b>V2 · Monograma «EC»</b>
          <p>Más revista/medio (atemporal y neutro).</p>
          <div class="tiny-strip">
            <img class="c98" src="avatar-v2-monogram-800.png" alt="48px">
            <img class="c36" src="avatar-v2-monogram-800.png" alt="32px">
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-title"><span>Prueba YouTube (Dark &amp; Light Mode)</span><span>avatar V1 + safe area</span></div>
      <div class="yt-mock">
        <div class="yt-head">
          <img src="avatar-v1-enfoque-800.png" alt="YT dark">
          <div>
            <div class="yt-name">En Contexto</div>
            <div class="yt-handle">@encontextoexplica · Qué pasó · Cómo funciona · A quién afecta</div>
          </div>
          <div class="yt-sub">Suscribirse</div>
        </div>
        <div class="yt-head yt-light">
          <img src="avatar-v1-enfoque-800.png" alt="YT light">
          <div>
            <div class="yt-name">En Contexto</div>
            <div class="yt-handle">@encontextoexplica · Noticias explicadas · Con fuentes</div>
          </div>
          <div class="yt-sub">Suscribirse</div>
        </div>
      </div>
      <div style="margin-top:12px;">
        <div style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#9ca3af;margin-bottom:6px;">GUÍA ZONA SEGURA MÓVIL (1235×338) Y ESCRITORIO (2560×423)</div>
        <img class="banner-img" src="banner-2560x1440-safe.png" alt="Banner safe guides">
      </div>
    </div>
  </div>
</body></html>"""


def render_html(html_path: Path, png_path: Path, w: int, h: int, profile_name: str) -> None:
    cmd = [
        str(CHROME),
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-crash-reporter",
        f"--user-data-dir=/tmp/ec-brand-{profile_name}",
        f"--window-size={w},{h}",
        f"--screenshot={png_path}",
        f"file://{html_path}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    # remove obsolete map-locked avatar if present
    old_atlas = ROOT / "avatar-v1-atlas-800.png"
    if old_atlas.exists():
        old_atlas.unlink()

    files = {
        "av1": (square_html(EMBLEM_1_SVG, "#1E5B84"), 800, 800, "avatar-v1-enfoque-800.png"),
        "av2": (square_html(EMBLEM_2_SVG, "#F4F5F2"), 800, 800, "avatar-v2-monogram-800.png"),
        "bn": (banner_html(False), 2560, 1440, "banner-2560x1440.png"),
        "bns": (banner_html(True), 2560, 1440, "banner-2560x1440-safe.png"),
    }
    for key, (html, w, h, out_name) in files.items():
        hp = ROOT / f"_tmp_{key}.html"
        hp.write_text(html, encoding="utf-8")
        render_html(hp, ROOT / out_name, w, h, key)
        hp.unlink()

    sheet_html = ROOT / "approval-sheet.html"
    sheet_html.write_text(approval_sheet_html(), encoding="utf-8")
    render_html(sheet_html, ROOT / "approval-sheet.png", 1600, 1300, "sheet")
    print("Generated universal branding v2 assets in", ROOT)


if __name__ == "__main__":
    main()

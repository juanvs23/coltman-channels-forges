#!/usr/bin/env python3
"""Build 3 self-contained 9:16 (1080x1920) Shorts (85-88s, <=90s max) from WireGuard v3."""
import html
import json
import subprocess
from pathlib import Path

EP = Path("/mnt/1TB/IA/video-channels/channel-studio/channels/tecnologia-sin-humo/wireguard-vpn")
AUDIO_SRC = EP / "audio-v3" / "episode-master-v3.wav"
TIMINGS = json.loads((EP / "audio-v3" / "timings-v3.json").read_text())["items"]

LOGO_SVG = """<svg viewBox="0 0 280 280" width="84" height="84" xmlns="http://www.w3.org/2000/svg">
  <circle cx="140" cy="140" r="128" fill="none" stroke="#85E639" stroke-width="10"/>
  <rect x="64" y="64" width="152" height="152" rx="28" fill="#F4F6F8" stroke="#090D10" stroke-width="10"/>
  <g fill="#85E639">
    <rect x="92" y="34" width="18" height="26" rx="5"/><rect x="131" y="34" width="18" height="26" rx="5"/><rect x="170" y="34" width="18" height="26" rx="5"/>
    <rect x="92" y="220" width="18" height="26" rx="5"/><rect x="131" y="220" width="18" height="26" rx="5"/><rect x="170" y="220" width="18" height="26" rx="5"/>
    <rect x="34" y="92" width="26" height="18" rx="5"/><rect x="34" y="131" width="26" height="18" rx="5"/><rect x="34" y="170" width="26" height="18" rx="5"/>
    <rect x="220" y="92" width="26" height="18" rx="5"/><rect x="220" y="131" width="26" height="18" rx="5"/><rect x="220" y="170" width="26" height="18" rx="5"/>
  </g>
  <path d="M90 144 L126 180 L206 96" fill="none" stroke="#090D10" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M90 144 L126 180 L206 96" fill="none" stroke="#85E639" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

SHORTS = [
    {
        "id": "s1",
        "slug": "wireguard-s1-que-es",
        "badge": "01 · QUÉ ES",
        "title": "WIREGUARD",
        "subtitle": "No es magia: es un túnel de kernel",
        "accent": "#85E639",
        "indices": [0, 1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 13],
        "tail_s": 0.4,
        "src": "wireguard.com · NDSS 2017",
    },
    {
        "id": "s2",
        "slug": "wireguard-s2-como-funciona",
        "badge": "02 · CÓMO FUNCIONA",
        "title": "POR DENTRO",
        "subtitle": "UDP, criptografía fija y silencio",
        "accent": "#5EEAD4",
        "indices": [19, 20, 21, 24, 25, 39, 40, 41, 42, 43, 44, 45],
        "tail_s": 0.4,
        "src": "Noise_IKpsk2 · mac1/mac2",
    },
    {
        "id": "s3",
        "slug": "wireguard-s3-costo-y-uso",
        "badge": "03 · COSTO Y USO",
        "title": "¿CUÁNTO CUESTA?",
        "subtitle": "$0 de licencia, pero sí el extremo",
        "accent": "#F5A623",
        "indices": [60, 61, 62, 63, 64, 66, 67, 68, 70, 71, 72, 74],
        "tail_s": 0.4,
        "src": "Hetzner / DO / Mullvad",
    },
]

def run(cmd):
    subprocess.run(cmd, check=True)

def build_audio(sh):
    out_dir = EP / "shorts" / sh["id"]
    comp_assets = out_dir / "composition" / "assets"
    comp_assets.mkdir(parents=True, exist_ok=True)

    parts = []
    meta = []
    cursor = 0.0
    for k, idx in enumerate(sh["indices"]):
        item = TIMINGS[idx]
        s = float(item["start_s"])
        dur = float(item["slot_s"])
        e = s + dur
        part = out_dir / f"part_{k}.wav"
        run([
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{s:.3f}", "-to", f"{e:.3f}",
            "-i", str(AUDIO_SRC),
            "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(0.0, dur-0.06):.3f}:d=0.06",
            "-ar", "48000", "-ac", "2", str(part)
        ])
        parts.append(part)
        meta.append({
            "start": round(cursor, 3),
            "dur": round(dur, 3),
            "text": item["text"],
            "anim": item.get("anim", "anim-slide"),
            "emotion": item.get("emotion", "calm"),
        })
        cursor += dur

    tail = sh["tail_s"]
    if tail > 0:
        sil = out_dir / "tail.wav"
        run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
            "-t", f"{tail:.3f}", str(sil)
        ])
        parts.append(sil)
        cursor += tail

    concat_txt = out_dir / "concat.txt"
    concat_txt.write_text("".join(f"file '{p.name}'\n" for p in parts))
    out_wav = comp_assets / "short-audio.wav"
    run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c:a", "pcm_s16le", str(out_wav)
    ])
    for p in parts:
        p.unlink(missing_ok=True)
    concat_txt.unlink(missing_ok=True)
    return round(cursor, 2), meta

def build_html(sh, total_dur, meta):
    accent = sh["accent"]
    sections = []
    for i, m in enumerate(meta):
        is_last = (i == len(meta) - 1)
        sec_dur = m["dur"] + (sh["tail_s"] if is_last else 0.0)
        tag = {"disgusted": "SIN HUMO", "afraid": "ALERTA", "surprised": "DATO CLAVE", "happy": "VERIFICADO"}.get(m["emotion"], "EN DETALLE")
        tcol = "#F87171" if m["emotion"] == "disgusted" else ("#F5A623" if m["emotion"] == "afraid" else accent)
        body = html.escape(m["text"])
        sections.append(f"""
  <section class="scene" id="sc-{i}" data-start="{m['start']:.2f}" data-duration="{sec_dur:.2f}">
    <div class="header">
      <div class="badge" style="border-color:{accent};color:{accent}">{html.escape(sh['badge'])}</div>
      <div class="src-pill">{html.escape(sh['src'])}</div>
    </div>
    <div class="hero">
      <div class="logo-row">{LOGO_SVG}<span>TECNOLOGÍA <b style="color:{accent}">SIN HUMO</b></span></div>
      <h1 class="title">{html.escape(sh['title'])}</h1>
      <p class="subtitle">{html.escape(sh['subtitle'])}</p>
    </div>
    <div class="card {m['anim']}" style="border-color:{tcol}">
      <div class="card-kicker" style="color:{tcol}">{tag}</div>
      <div class="card-body">{body}</div>
    </div>
    <div class="cta-pill" style="background:{accent}">Video completo en el canal · WireGuard (15:02) ↓</div>
  </section>""")

    doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<title>{sh['slug']}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: #090D10; color: #F4F6F8;
    font-family: "Inter", system-ui, sans-serif;
  }}
  .bg-grid {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(133,230,57,0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(133,230,57,0.06) 1px, transparent 1px);
    background-size: 64px 64px;
  }}
  .progress-wrap {{ position: absolute; top: 0; left: 0; width: 1080px; height: 12px; background: #141A1F; z-index: 20; }}
  .progress-bar {{ height: 100%; width: 0%; background: {accent}; }}
  .scene {{
    position: absolute; inset: 0; padding: 110px 64px 160px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .header {{ display: flex; justify-content: space-between; align-items: center; }}
  .badge {{
    border: 2px solid {accent}; border-radius: 10px; padding: 10px 22px;
    font-family: "JetBrains Mono", monospace; font-size: 26px; font-weight: 700;
    background: rgba(14,19,24,0.88);
  }}
  .src-pill {{
    border: 1.5px solid #2A343E; border-radius: 999px; padding: 10px 20px;
    font-family: "JetBrains Mono", monospace; font-size: 21px; color: #9BA6B2;
    background: rgba(14,19,24,0.88);
  }}
  .hero {{ text-align: center; margin-top: 20px; }}
  .logo-row {{
    display: inline-flex; align-items: center; gap: 20px;
    font-size: 30px; font-weight: 800; letter-spacing: 0.05em; color: #D7DEE6; margin-bottom: 30px;
  }}
  .title {{ font-size: 90px; font-weight: 900; line-height: 1.02; letter-spacing: -0.03em; }}
  .subtitle {{ font-size: 36px; color: #9BA6B2; margin-top: 18px; font-weight: 500; }}
  .card {{
    background: #10161B; border: 3px solid {accent}; border-radius: 26px;
    padding: 58px 48px; text-align: center;
    box-shadow: 0 24px 70px rgba(0,0,0,0.45);
  }}
  .card-kicker {{
    font-family: "JetBrains Mono", monospace; font-size: 30px; font-weight: 800;
    letter-spacing: 0.08em; margin-bottom: 24px;
  }}
  .card-body {{ font-size: 42px; font-weight: 700; line-height: 1.32; color: #F4F6F8; }}
  .cta-pill {{
    position: absolute; bottom: 64px; left: 64px; right: 64px;
    color: #090D10; font-size: 32px; font-weight: 900;
    text-align: center; padding: 20px 28px; border-radius: 16px;
  }}
  @keyframes kf-bounce {{
    0% {{ opacity: 0; transform: translateY(24px) scale(0.95); }}
    60% {{ opacity: 1; transform: translateY(-8px) scale(1.02); }}
    100% {{ opacity: 1; transform: translateY(0) scale(1); }}
  }}
  @keyframes kf-shake {{
    0% {{ opacity: 0; transform: translateX(0); }}
    25% {{ opacity: 1; transform: translateX(-10px); }}
    50% {{ transform: translateX(8px); }}
    75% {{ transform: translateX(-5px); }}
    100% {{ opacity: 1; transform: translateX(0); }}
  }}
  @keyframes kf-slide {{
    0% {{ opacity: 0; transform: translateY(16px); }}
    100% {{ opacity: 1; transform: translateY(0); }}
  }}
  .anim-bounce {{ animation: kf-bounce 0.46s cubic-bezier(0.22,1,0.36,1) both; }}
  .anim-shake {{ animation: kf-shake 0.42s ease-out both; }}
  .anim-slide, .anim-type {{ animation: kf-slide 0.34s ease-out both; }}
</style>
</head>
<body>
<div data-hf-root data-composition-id="{sh['slug']}" data-width="1080" data-height="1920" data-fps="30" data-duration="{total_dur:.2f}">
  <div class="bg-grid"></div>
  <div class="progress-wrap"><div class="progress-bar" id="pbar"></div></div>
  <audio id="audio" src="assets/short-audio.wav" data-start="0" data-duration="{total_dur:.2f}"></audio>
  {''.join(sections)}
</div>
<script>
const TOTAL = {total_dur:.2f};
function applyTime(t) {{
  const bar = document.getElementById('pbar');
  if (bar) bar.style.width = Math.min(100, Math.max(0, (t / TOTAL) * 100)).toFixed(2) + '%';
}}
window.__hfSetTime = applyTime;
window.addEventListener('hf-seek', (e) => applyTime((e.detail && e.detail.time) || 0));
applyTime(0);
</script>
</body>
</html>
"""
    comp_dir = EP / "shorts" / sh["id"] / "composition"
    (comp_dir / "index.html").write_text(doc)
    return comp_dir

def main():
    for sh in SHORTS:
        dur, meta = build_audio(sh)
        assert dur <= 90.0, f"{sh['id']} exceeds 90s: {dur}s"
        comp_dir = build_html(sh, dur, meta)
        print(f"BUILT {sh['slug']}: {dur:.2f}s -> {comp_dir / 'index.html'}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build 9:16 vertical compositions for Bathory Shorts (HyperFrames 1080x1920).
"""
import json
import shutil
import subprocess
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
BATH = HERE.parent
ROOT = next(p for p in (BATH, *BATH.parents) if (p / "AGENTS.md").is_file())
GSAP_SRC = ROOT / "tests" / "e2e" / "narrator-intent-mini" / "composition" / "gsap.min.js"

manifest = json.load(open(BATH / 'fragments' / 'manifest.json'))['fragments']
lines_all = yaml.safe_load(open(BATH / 'segmented-capitulo.yaml'))['lines']

SHORTS = [
    {
        "num": 1,
        "first_line": 8,
        "last_line": 14,
        "title": "La vampiresa de Csejte",
        "hook_title": "LA VAMPIRESA DE CSEJTE",
        "hook_sub": "¿Leyenda o realidad documental?",
        "pointer_title": "🎬 HISTORIA COMPLETA EN EL CANAL",
        "pointer_sub": "Toca abajo en el video relacionado ↓",
        "mix_file": HERE / "audio" / "short-1-mix.wav",
    },
    {
        "num": 2,
        "first_line": 150,
        "last_line": 155,
        "title": "El juicio sin la acusada",
        "hook_title": "EL JUICIO SIN LA ACUSADA",
        "hook_sub": "Enero de 1611: Bytča y la sentencia secreta",
        "pointer_title": "🎬 EXPEDIENTE REAL EN EL CANAL",
        "pointer_sub": "Toca abajo en el video relacionado ↓",
        "mix_file": HERE / "audio" / "short-2-mix.wav",
    },
    {
        "num": 3,
        "first_line": 172,
        "last_line": 177,
        "title": "El baño de sangre no existe",
        "hook_title": "EL BAÑO DE SANGRE NO EXISTE",
        "hook_sub": "La mayor mentira sobre Isabel Báthory",
        "pointer_title": "🎬 LO QUE DICE EL ARCHIVO EN EL CANAL",
        "pointer_sub": "Toca abajo en el video relacionado ↓",
        "mix_file": HERE / "audio" / "short-3-mix.wav",
    },
]

def probe_duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return round(float(r.stdout.strip()), 3)

def build_short(cfg):
    num = cfg["num"]
    a = cfg["first_line"]
    b = cfg["last_line"]
    out_dir = HERE / f"composition-short-{num}"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy assets
    shutil.copy2(cfg["mix_file"], out_dir / "mix.wav")
    shutil.copy2(GSAP_SRC, out_dir / "gsap.min.js")
    
    audio_dur = probe_duration(out_dir / "mix.wav")
    
    # Calculate per-line relative timing
    lines_slice = lines_all[a:b+1]
    frags_slice = manifest[a:b+1]
    
    t = 0.0
    spans = []
    for i, frag in enumerate(frags_slice):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        # If last line of short 3, cap pause to 900ms
        if num == 3 and i == len(frags_slice) - 1:
            dur = frag["duration_s"] + 0.900
        spans.append((t, dur, frag))
        t += dur
    
    total_dur = round(t, 3)
    
    clips = []
    tweens = []
    
    # Copy stills & prepare image clips
    # Layers:
    # 1. Background blurred still (fills 1080x1920)
    # 2. Foreground still (1080x608 centered at top 656)
    # 3. Subtitles per line
    
    for i, (start, dur, frag) in enumerate(spans):
        line_num = a + i + 1
        img_name = f"line-{line_num:03d}.png"
        src_img = BATH / "images" / img_name
        dest_img = out_dir / img_name
        shutil.copy2(src_img, dest_img)
        
        fade = 0.5
        ext = dur + (fade if i < len(spans) - 1 else 0.0)
        
        # Background blur clip
        clips.append(
            f'      <img id="bg_{i}" class="clip bg-still" src="{img_name}" '
            f'data-start="{start:.3f}" data-duration="{ext:.3f}" data-track-index="{10 + i}" />'
        )
        # Foreground still clip
        clips.append(
            f'      <img id="fg_{i}" class="clip fg-still" src="{img_name}" '
            f'data-start="{start:.3f}" data-duration="{ext:.3f}" data-track-index="{50 + i}" />'
        )
        
        # Subtitle text
        sub_text = frag["text"].replace('"', '&quot;')
        clips.append(
            f'      <div id="sub_{i}" class="clip sub-box" '
            f'data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{100 + i}">'
            f'        <p>{sub_text}</p>'
            f'      </div>'
        )
        
        # Tweens
        # Fade in
        fade_in = 0.6 if i == 0 else fade
        tweens.append(f'      tl.fromTo("#bg_{i}", {{opacity:0}}, {{opacity:0.35, duration:{fade_in:.3f}, ease:"none"}}, {start:.3f});')
        tweens.append(f'      tl.fromTo("#fg_{i}", {{opacity:0, scale:1.02}}, {{opacity:1, scale:1.08, duration:{ext:.3f}, ease:"none"}}, {start:.3f});')
        tweens.append(f'      tl.fromTo("#sub_{i}", {{opacity:0, y:15}}, {{opacity:1, y:0, duration:0.3, ease:"power2.out"}}, {start:.3f});')
        
        # Fade out
        if i < len(spans) - 1:
            tweens.append(f'      tl.to("#bg_{i}", {{opacity:0, duration:{fade:.3f}, ease:"none"}}, {start + dur:.3f});')
            tweens.append(f'      tl.to("#fg_{i}", {{opacity:0, duration:{fade:.3f}, ease:"none"}}, {start + dur:.3f});')
        tweens.append(f'      tl.to("#sub_{i}", {{opacity:0, y:-10, duration:0.25, ease:"power2.in"}}, {start + dur - 0.25:.3f});')

    # Static / overlay elements
    # Hook header at top: visible from 0 to total_dur - 4.5
    hook_out = max(0.0, total_dur - 5.0)
    hook_html = f"""
      <div id="hook-card" class="clip hook-container" data-start="0" data-duration="{total_dur}" data-track-index="200">
        <div class="channel-tag">PASADO OSCURO</div>
        <div class="hook-title">{cfg['hook_title']}</div>
        <div class="hook-sub">{cfg['hook_sub']}</div>
      </div>
    """
    clips.append(hook_html)
    
    # CTA Pointer card: visible in last 6 seconds
    pointer_start = max(0.0, total_dur - 6.0)
    pointer_dur = total_dur - pointer_start
    pointer_html = f"""
      <div id="pointer-card" class="clip pointer-container" data-start="{pointer_start:.3f}" data-duration="{pointer_dur:.3f}" data-track-index="250">
        <div class="pointer-badge">{cfg['pointer_title']}</div>
        <div class="pointer-sub">{cfg['pointer_sub']}</div>
      </div>
    """
    clips.append(pointer_html)
    tweens.append(f'      tl.fromTo("#pointer-card", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.6, ease:"back.out(1.5)"}}, {pointer_start:.3f});')
    
    html_content = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #060504;
        font-family: Georgia, serif;
      }}
      #root {{
        width: 1080px;
        height: 1920px;
        position: relative;
        overflow: hidden;
      }}
      .bg-still {{
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        object-fit: cover;
        filter: blur(28px) brightness(0.28);
        transform: scale(1.15);
      }}
      .fg-frame {{
        position: absolute;
        top: 480px;
        left: 0;
        width: 1080px;
        height: 608px;
        box-shadow: 0 25px 60px rgba(0,0,0,0.92);
        border-top: 2px solid rgba(200, 168, 106, 0.45);
        border-bottom: 2px solid rgba(200, 168, 106, 0.45);
        overflow: hidden;
      }}
      .fg-still {{
        position: absolute;
        top: 480px;
        left: 0;
        width: 1080px;
        height: 608px;
        object-fit: cover;
        box-shadow: 0 25px 60px rgba(0,0,0,0.95);
        border-top: 2px solid rgba(200, 168, 106, 0.5);
        border-bottom: 2px solid rgba(200, 168, 106, 0.5);
      }}
      .hook-container {{
        position: absolute;
        top: 140px;
        left: 54px;
        width: 972px;
        text-align: center;
        background: rgba(14, 11, 8, 0.88);
        border: 2px solid #c8a86a;
        padding: 32px 24px;
        border-radius: 16px;
        box-shadow: 0 15px 35px rgba(0,0,0,0.8);
      }}
      .channel-tag {{
        font-size: 20px;
        letter-spacing: 4px;
        text-transform: uppercase;
        color: #c8a86a;
        margin-bottom: 8px;
      }}
      .hook-title {{
        font-size: 44px;
        font-weight: bold;
        letter-spacing: 2px;
        color: #f7ede0;
        line-height: 1.2;
      }}
      .hook-sub {{
        font-size: 26px;
        color: #cbbba4;
        font-style: italic;
        margin-top: 10px;
      }}
      .sub-box {{
        position: absolute;
        top: 1140px;
        left: 60px;
        width: 960px;
        background: rgba(12, 10, 8, 0.90);
        border-left: 6px solid #c8a86a;
        border-radius: 8px;
        padding: 28px 36px;
        box-shadow: 0 12px 30px rgba(0,0,0,0.85);
      }}
      .sub-box p {{
        font-size: 38px;
        line-height: 1.35;
        color: #ffffff;
        font-weight: normal;
      }}
      .pointer-container {{
        position: absolute;
        bottom: 180px;
        left: 60px;
        width: 960px;
        background: rgba(200, 168, 106, 0.18);
        border: 2px solid #c8a86a;
        border-radius: 16px;
        padding: 28px 20px;
        text-align: center;
        box-shadow: 0 10px 30px rgba(0,0,0,0.9);
      }}
      .pointer-badge {{
        font-size: 32px;
        font-weight: bold;
        color: #fcefdc;
        letter-spacing: 1px;
      }}
      .pointer-sub {{
        font-size: 24px;
        color: #edd7ba;
        margin-top: 8px;
      }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total_dur}" data-width="1080" data-height="1920">
{chr(10).join(clips)}
      <audio id="a-roll-audio" src="mix.wav" data-start="0" data-duration="{audio_dur}" data-track-index="300" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
    (out_dir / "index.html").write_text(html_content, encoding="utf-8")
    (out_dir / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2) + "\n", encoding="utf-8")
    (out_dir / "package.json").write_text(json.dumps({
        "name": f"bathory-short-{num}", "private": True, "type": "module",
        "scripts": {
            "check": "npx --yes hyperframes@0.9.104 check",
            "render": f"npx --yes hyperframes@0.9.104 render -o ../renders/short-{num}.mp4"
        }}, indent=2) + "\n", encoding="utf-8")
        
    print(f"Short {num} built: duration={total_dur}s (audio={audio_dur}s) lines={len(lines_slice)} -> {out_dir}")

def main():
    (HERE / "renders").mkdir(exist_ok=True)
    for cfg in SHORTS:
        build_short(cfg)
    print("ALL 3 SHORTS COMPOSITIONS BUILT.")

if __name__ == "__main__":
    main()

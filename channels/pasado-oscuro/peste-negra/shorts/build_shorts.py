#!/usr/bin/env python3
"""Build La Peste Negra shorts (cut plan + audio + 9:16 compositions).

Deterministic, no re-synthesis: narration = concat of fragment wavs with their
declared pauses; mix = time-window cut from the master mixed audio
(peste-musica.wav = narration+music bed, same timeline). Compositions follow
the Bathory shorts pattern (blurred bg + foreground still + subs + hook/pointer).
"""
from __future__ import annotations
import json, shutil, subprocess, wave, struct
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
EP = HERE.parent
ROOT = next(p for p in (EP, *EP.parents) if (p / "AGENTS.md").is_file())
GSAP_SRC = ROOT / "tests" / "e2e" / "narrator-intent-mini" / "composition" / "gsap.min.js"

manifest = json.load(open(EP / "fragments" / "manifest.json"))["fragments"]
chapter = yaml.safe_load(open(EP / "segmented-capitulo.yaml"))
lines_all = chapter["lines"]
MASTER_MIX = EP / "peste-musica.wav"
FRAG_DIR = EP / "fragments"

SHORTS = [
    {
        "num": 1,
        "slug": "el-barco-que-trajo-la-muerte",
        "first_line": 1,   # 1-based
        "last_line": 6,
        "title": "El barco que trajo la muerte",
        "hook_title": "EL BARCO QUE TRAJO LA MUERTE",
        "hook_sub": "Mesina, 1347: tres galeras entran al puerto",
        "pointer_title": "🎬 LA HISTORIA COMPLETA EN EL CANAL",
        "pointer_sub": "Mira el video completo en el canal ↓",
    },
    {
        "num": 2,
        "slug": "cuando-genova-cerro-las-puertas",
        "first_line": 71,
        "last_line": 76,
        "title": "Cuando Génova cerró las puertas",
        "hook_title": "GENOVA CERRÓ LAS PUERTAS",
        "hook_sub": "Y la peste encontró otro camino hacia Europa",
        "pointer_title": "🎬 LA HISTORIA COMPLETA EN EL CANAL",
        "pointer_sub": "Mira el video completo en el canal ↓",
    },
    {
        "num": 3,
        "slug": "la-gente-abandono-a-los-suyos",
        "first_line": 95,
        "last_line": 100,
        "title": "La gente abandonó a los suyos",
        "hook_title": "ABANDONARON A LOS SUYOS",
        "hook_sub": "Lo que Boccaccio vio en Florencia",
        "pointer_title": "🎬 LA HISTORIA COMPLETA EN EL CANAL",
        "pointer_sub": "Mira el video completo en el canal ↓",
    },
]


def spans():
    t = 0.0
    out = []
    for i, l in enumerate(lines_all):
        dur = manifest[i]["duration_s"] + manifest[i]["pause_after_ms"] / 1000.0
        out.append((i, t, dur, t + dur))
        t += dur
    return out


SPANS = spans()


def probe_duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return round(float(r.stdout.strip()), 3)


def concat_narration(cfg):
    """Concatenate fragment wavs + declared pauses into a narration-only wav."""
    a, b = cfg["first_line"] - 1, cfg["last_line"] - 1
    frags = manifest[a:b + 1]
    # read first to get params
    with wave.open(str(FRAG_DIR / frags[0]["file"]), "rb") as wf:
        params = wf.getparams()
    out_path = HERE / "audio" / f"short-{cfg['num']}-narration.wav"
    with wave.open(str(out_path), "wb") as out:
        out.setparams(params)
        nchan, swidth, frate = params.nchannels, params.sampwidth, params.framerate
        silence_frame = (b"\x00" * swidth) * nchan
        for i, frag in enumerate(frags):
            with wave.open(str(FRAG_DIR / frag["file"]), "rb") as wf:
                out.writeframes(wf.readframes(wf.getnframes()))
            pause_ms = frag["pause_after_ms"]
            if i == len(frags) - 1:
                # keep declared pause (no act-boundary trim needed for these picks)
                pass
            n_silence = int(frate * pause_ms / 1000.0)
            out.writeframes(silence_frame * n_silence)
    return out_path


def cut_mix(cfg):
    """Cut the master mixed audio (narration+music) for the short's time window."""
    a, b = cfg["first_line"] - 1, cfg["last_line"] - 1
    start = SPANS[a][1]
    end = SPANS[b][3]
    dur = end - start
    out_path = HERE / "audio" / f"short-{cfg['num']}-mix.wav"
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-i", str(MASTER_MIX),
           "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
           "-c", "copy", str(out_path)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        # fallback: re-encode
        cmd = ["ffmpeg", "-y", "-v", "error",
               "-i", str(MASTER_MIX),
               "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
               "-ar", "48000", "-ac", "2", str(out_path)]
        r2 = subprocess.run(cmd, capture_output=True, text=True)
        if r2.returncode != 0:
            raise SystemExit(f"ffmpeg cut failed: {r2.stderr}")
    return out_path, start, dur


def build_composition(cfg):
    num = cfg["num"]
    a = cfg["first_line"] - 1
    b = cfg["last_line"] - 1
    out_dir = HERE / f"composition-short-{num}"
    out_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(HERE / "audio" / f"short-{num}-mix.wav", out_dir / "mix.wav")
    shutil.copy2(GSAP_SRC, out_dir / "gsap.min.js")
    audio_dur = probe_duration(out_dir / "mix.wav")

    frags_slice = manifest[a:b + 1]
    # relative spans
    t = 0.0
    spans_rel = []
    for i, frag in enumerate(frags_slice):
        dur = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans_rel.append((t, dur, frag))
        t += dur
    total_dur = round(t, 3)

    clips = []
    tweens = []
    for i, (start, dur, frag) in enumerate(spans_rel):
        line_num = a + i + 1  # 1-based
        img_name = f"line-{line_num:03d}.png"
        src_img = EP / "images" / img_name
        shutil.copy2(src_img, out_dir / img_name)
        fade = 0.5
        ext = dur + (fade if i < len(spans_rel) - 1 else 0.0)
        clips.append(
            f'      <img id="bg_{i}" class="clip bg-still" src="{img_name}" '
            f'data-start="{start:.3f}" data-duration="{ext:.3f}" data-track-index="{10 + i}" />'
        )
        clips.append(
            f'      <img id="fg_{i}" class="clip fg-still" src="{img_name}" '
            f'data-start="{start:.3f}" data-duration="{ext:.3f}" data-track-index="{50 + i}" />'
        )
        sub_text = frag["text"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', '&quot;')
        clips.append(
            f'      <div id="sub_{i}" class="clip sub-box" '
            f'data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="{100 + i}">'
            f'        <p>{sub_text}</p>'
            f'      </div>'
        )
        fade_in = 0.6 if i == 0 else fade
        tweens.append(f'      tl.fromTo("#bg_{i}", {{opacity:0}}, {{opacity:0.35, duration:{fade_in:.3f}, ease:"none"}}, {start:.3f});')
        tweens.append(f'      tl.fromTo("#fg_{i}", {{opacity:0, scale:1.02}}, {{opacity:1, scale:1.08, duration:{ext:.3f}, ease:"none"}}, {start:.3f});')
        tweens.append(f'      tl.fromTo("#sub_{i}", {{opacity:0, y:15}}, {{opacity:1, y:0, duration:0.3, ease:"power2.out"}}, {start:.3f});')
        if i < len(spans_rel) - 1:
            tweens.append(f'      tl.to("#bg_{i}", {{opacity:0, duration:{fade:.3f}, ease:"none"}}, {start + dur:.3f});')
            tweens.append(f'      tl.to("#fg_{i}", {{opacity:0, duration:{fade:.3f}, ease:"none"}}, {start + dur:.3f});')
        tweens.append(f'      tl.to("#sub_{i}", {{opacity:0, y:-10, duration:0.25, ease:"power2.in"}}, {start + dur - 0.25:.3f});')

    hook_html = f"""
      <div id="hook-card" class="clip hook-container" data-start="0" data-duration="{total_dur}" data-track-index="200">
        <div class="channel-tag">PASADO OSCURO</div>
        <div class="hook-title">{cfg['hook_title']}</div>
        <div class="hook-sub">{cfg['hook_sub']}</div>
      </div>
    """
    clips.append(hook_html)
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
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #060504; font-family: Georgia, serif; }}
      #root {{ width: 1080px; height: 1920px; position: relative; overflow: hidden; }}
      .bg-still {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; filter: blur(28px) brightness(0.28); transform: scale(1.15); }}
      .fg-still {{ position: absolute; top: 480px; left: 0; width: 1080px; height: 608px; object-fit: cover; box-shadow: 0 25px 60px rgba(0,0,0,0.95); border-top: 2px solid rgba(200, 168, 106, 0.5); border-bottom: 2px solid rgba(200, 168, 106, 0.5); }}
      .hook-container {{ position: absolute; top: 140px; left: 54px; width: 972px; text-align: center; background: rgba(14, 11, 8, 0.88); border: 2px solid #c8a86a; padding: 32px 24px; border-radius: 16px; box-shadow: 0 15px 35px rgba(0,0,0,0.8); }}
      .channel-tag {{ font-size: 20px; letter-spacing: 4px; text-transform: uppercase; color: #c8a86a; margin-bottom: 8px; }}
      .hook-title {{ font-size: 44px; font-weight: bold; letter-spacing: 2px; color: #f7ede0; line-height: 1.2; }}
      .hook-sub {{ font-size: 26px; color: #cbbba4; font-style: italic; margin-top: 10px; }}
      .sub-box {{ position: absolute; top: 1140px; left: 60px; width: 960px; background: rgba(12, 10, 8, 0.90); border-left: 6px solid #c8a86a; border-radius: 8px; padding: 28px 36px; box-shadow: 0 12px 30px rgba(0,0,0,0.85); }}
      .sub-box p {{ font-size: 38px; line-height: 1.35; color: #ffffff; font-weight: normal; }}
      .pointer-container {{ position: absolute; bottom: 180px; left: 60px; width: 960px; background: rgba(200, 168, 106, 0.18); border: 2px solid #c8a86a; border-radius: 16px; padding: 28px 20px; text-align: center; box-shadow: 0 10px 30px rgba(0,0,0,0.9); }}
      .pointer-badge {{ font-size: 32px; font-weight: bold; color: #fcefdc; letter-spacing: 1px; }}
      .pointer-sub {{ font-size: 24px; color: #edd7ba; margin-top: 8px; }}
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
        "name": f"peste-negra-short-{num}", "private": True, "type": "module",
        "scripts": {
            "check": "npx --yes hyperframes@0.9.104 check",
            "render": f"npx --yes hyperframes@0.9.104 render -o ../renders/short-{num}.mp4"
        }}, indent=2) + "\n", encoding="utf-8")
    return total_dur, audio_dur


def write_cut_plan(results):
    lines = []
    lines.append("# La Peste Negra — shorts cut plan\n")
    lines.append("**Feature:** `production-bathory-peste` P7 · **Date:** 2026-12-18")
    lines.append("**Source:** `segmented-capitulo.yaml` (228 lines) ↔ `fragments/manifest.json` (228 fragments, 1:1).")
    lines.append("**Master:** `peste-negra.mp4` (1956.8 s, 32.6 min). Long form goes first; shorts stagger after publish.")
    lines.append("**Method:** narration = concat of fragment wavs + declared pauses (no re-synthesis, no mid-line slice); mix = time-window cut from master `peste-musica.wav` (narration+music, same timeline). Boundaries land on line edges.\n")
    lines.append("## Shorts\n")
    for cfg, (start, dur, narr_dur, mix_dur) in zip(SHORTS, results):
        a, b = cfg['first_line'], cfg['last_line']
        lines.append(f"### Short {cfg['num']} — «{cfg['title']}»")
        lines.append(f"- **Lines:** {a:03d}–{b:03d} ({b-a+1} lines)")
        lines.append(f"- **Span:** {start:.2f}s → {start+dur:.2f}s (master timeline) · **Duration:** {dur:.2f}s")
        lines.append(f"- **Hook (first 1-2 s):** on-screen `\"{cfg['hook_title']}\"` / `{cfg['hook_sub']}` over line {a:03d} opening.")
        lines.append(f"- **Pointer (last ~5-6 s):** on-screen `\"{cfg['pointer_title']}\"` + `{cfg['pointer_sub']}` + Related video link to the long-form (Studio step at publish). No spoken CTA inside the moment (no TTS in this batch).")
        lines.append(f"- **Audio:** `shorts/audio/short-{cfg['num']}-narration.wav` ({narr_dur:.2f}s) + `shorts/audio/short-{cfg['num']}-mix.wav` ({mix_dur:.2f}s).")
        lines.append(f"- **Arc:**")
        for i in range(a-1, b):
            txt = lines_all[i]['text'].replace(chr(10),' ')
            lines.append(f"  - L{i+1}: {txt[:160]}")
        lines.append("")
    lines.append("## Publish plan (proposal, needs operator explicit OK before any remote action)")
    lines.append("- Long-form: Sun 2026-12-27 19:00:00 America/Bogota (2026-12-28T00:00:00Z).")
    lines.append("- Shorts (stagger ~1/1-2 days, 19:00 -05:00): Short 1 Mon 2026-12-28, Short 2 Wed 2026-12-30, Short 3 Fri 2027-01-01.")
    lines.append("- Each short: Related video -> long-form URL once published; on-screen pointer; AI disclosure `uses_ai: true` + description declaration + platform synthetic-content toggle (manual until API wired).")
    lines.append("- Do NOT upload/publish without explicit operator authorization per action.")
    (HERE / "cut-plan.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    results = []
    for cfg in SHORTS:
        narr = concat_narration(cfg)
        mix, start, dur = cut_mix(cfg)
        narr_dur = probe_duration(narr)
        mix_dur = probe_duration(mix)
        total_dur, audio_dur = build_composition(cfg)
        results.append((start, dur, narr_dur, mix_dur))
        print(f"short {cfg['num']}: lines {cfg['first_line']}-{cfg['last_line']} start={start:.2f}s dur={dur:.2f}s narr={narr_dur:.2f}s mix={mix_dur:.2f}s comp={total_dur:.2f}s")
    write_cut_plan(results)
    print("cut-plan + audio + compositions ready")

if __name__ == "__main__":
    main()

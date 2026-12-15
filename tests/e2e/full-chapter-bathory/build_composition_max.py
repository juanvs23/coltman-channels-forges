#!/usr/bin/env python3
"""MAX HyperFrames composition for the Báthory chapter (render R5).

Built on the v2 builder pattern (tests/e2e/full-episode-pasado-oscuro/
build_composition.py) with every layer present, per operator requirement
(texts always, permanent marquee, maximum interactivity):

- one still per shot-group scene (consecutive identical visual.shot),
  crossfade ~0.6 s + Ken Burns per still (v2 mechanics);
- PERMANENT top marquee for the whole duration: collected dated facts
  (all visual.ticker items, first-appearance order, deduped) x3 copies,
  GSAP-seeked loop tweens (90 s per copy-width), always visible;
- per-scene lower-third banner from visual.banner (title/date/key_point)
  with SVG date medallion, GSAP in/out on the scene span — every scene
  carries banner data in this script; a scene without it would get a
  title-only banner derived from its scene function (never empty);
- kinetic STATEMENT text per scene (short phrase, big type, fade/slide in,
  holds, fades) — phrases keyed below, fallback to the banner title;
- SVG timeline bottom: narration-time axis with dated-scene markers
  (1610 hook/investigation, 1611 Bytča, 1614 closure, 1729 print note)
  positioned by narration time, plus an animated progress fill;
- thin progress bar under the marquee (GSAP scaleX 0->1 over total);
- number-gap graphic at the reveal scene (scene 8): three bars
  36-51 / 80 / 650 with animated widths and labels;
- end card over the final CTA line span: closure line + next-chapter hook.

Inputs (defaults): segmented.yaml, evidence/render/fragments/manifest.json,
evidence/render/mezcla.wav, evidence/render/images/scene-%02d.png.
Output: evidence/render/composition/ (+ inline gsap, copied stills/mix).
"""
import argparse
import html
import json
import shutil
from pathlib import Path

import yaml

FADE_S = 0.6
KEN_BURNS = [
    (1.05, 1.16, 0, 0, 0, 0),
    (1.16, 1.05, 0, 0, 0, 0),
    (1.12, 1.12, -22, 22, 0, 0),
    (1.12, 1.12, 0, 0, -14, 14),
]
# Kinetic statement per shot-group scene (index 1-based), from the script's
# own hook/key points — short, grave, big type.
STATEMENTS = {
    1: "SEISCIENTAS CINCUENTA — SIN REGISTRO",
    2: "UNA FRONTERA EN GUERRA",
    3: "VIUDA AL FRENTE DE TODO",
    4: "LAS QUE LLEGABAN A SERVIR",
    5: "1610 · THURZÓ ABRE LA INVESTIGACIÓN",
    6: "29 DE DICIEMBRE · LA REDADA",
    7: "2 Y 7 DE ENERO · BYTČA",
    8: "OCHENTA CARGADAS · ELLA AUSENTE",
    9: "DE OÍDAS · ÉL NUNCA DECLARÓ",
    10: "EL NÚMERO SALE DEL EXPEDIENTE",
    11: "1729 · LA LEYENDA SE IMPRIME",
    12: "1614 · MUERE SIN JUICIO",
}
REVEAL_SCENE = 8  # shot-group index carrying the number-gap graphic
MARQUEE_LOOP_S = 90.0


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("episode_dir")
    parser.add_argument("--segmented", help="default: <episode-dir>/segmented.yaml")
    parser.add_argument("--manifest", help="default: <episode-dir>/evidence/render/fragments/manifest.json")
    parser.add_argument("--mix", help="default: <episode-dir>/evidence/render/mezcla.wav")
    parser.add_argument("--images-dir", help="default: <episode-dir>/evidence/render/images")
    parser.add_argument("--out-dir", help="default: <episode-dir>/evidence/render/composition")
    parser.add_argument("--gsap", help="default: v2 composition's inlined gsap")
    args = parser.parse_args()

    ep = Path(args.episode_dir).resolve()
    render = ep / "evidence" / "render"
    comp = Path(args.out_dir).resolve() if args.out_dir else render / "composition"
    comp.mkdir(parents=True, exist_ok=True)
    segmented_path = Path(args.segmented) if args.segmented else ep / "segmented.yaml"
    manifest_path = Path(args.manifest) if args.manifest else render / "fragments" / "manifest.json"
    mix_path = Path(args.mix) if args.mix else render / "mezcla.wav"
    images_dir = Path(args.images_dir) if args.images_dir else render / "images"
    gsap_path = Path(args.gsap) if args.gsap else (
        ep.parents[0] / "full-episode-pasado-oscuro" / "composition-v2" / "gsap.min.js")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    lines = yaml.safe_load(segmented_path.read_text(encoding="utf-8"))["lines"]
    assert len(manifest["fragments"]) == len(lines), "manifest/segmented line count mismatch"

    spans, t = [], 0.0
    for frag, line in zip(manifest["fragments"], lines):
        d = frag["duration_s"] + frag["pause_after_ms"] / 1000.0
        spans.append((t, d, line))
        t += d
    total = round(t, 3)
    last_line_start = round(t - (manifest["fragments"][-1]["duration_s"]
                                 + manifest["fragments"][-1]["pause_after_ms"] / 1000.0), 3)
    last_line_dur = round(manifest["fragments"][-1]["duration_s"]
                          + manifest["fragments"][-1]["pause_after_ms"] / 1000.0, 3)

    # Shot-group scenes: consecutive identical visual.shot.
    scenes: list[dict] = []
    for start, dur, line in spans:
        shot = (line.get("visual") or {}).get("shot", "")
        if scenes and scenes[-1]["shot"] == shot:
            scenes[-1]["duration"] += dur
        else:
            scenes.append({"shot": shot, "scene": line["scene"], "start": start,
                           "duration": dur, "banner": None, "ticker": []})
        visual = line.get("visual") or {}
        if scenes[-1]["banner"] is None and visual.get("banner"):
            scenes[-1]["banner"] = visual["banner"]
        for item in visual.get("ticker") or []:
            scenes[-1]["ticker"].append(item)
    # Collected ticker: deduped, first-appearance order.
    seen, collected = set(), []
    for s in scenes:
        for item in s["ticker"]:
            key = (item["date"], item["text"])
            if key not in seen:
                seen.add(key)
                collected.append(item)
    # Title-only fallback banner (never an empty lower-third).
    for s in scenes:
        if not s["banner"]:
            s["banner"] = {"title": s["scene"].capitalize(), "date": "", "key_point": ""}

    clips: list[str] = []
    tweens: list[str] = []

    # --- permanent marquee (whole duration, 3 copies, looped tweens) ---
    one_set = "".join(f'<span class="tick"><b>{esc(it["date"])}</b> {esc(it["text"])}</span>'
                      for it in collected)
    clips.append(
        '      <div id="marquee" class="clip marquee" data-start="0" '
        f'data-duration="{total}" data-track-index="60">'
        f'<div class="marquee-track" id="marquee-track">{one_set}{one_set}{one_set}</div></div>')
    n_loops = int(total // MARQUEE_LOOP_S) + 1
    for k in range(n_loops):
        tweens.append(
            f'      tl.fromTo("#marquee-track", {{xPercent:0}}, '
            f'{{xPercent:-33.3333, duration:{MARQUEE_LOOP_S}, ease:"none"}}, {k * MARQUEE_LOOP_S:.3f});')
    # thin progress bar under the marquee
    clips.append(
        '      <div id="progress" class="clip progressbar" data-start="0" '
        f'data-duration="{total}" data-track-index="61"><div id="progress-fill"></div></div>')
    tweens.append(
        f'      tl.fromTo("#progress-fill", {{scaleX:0}}, '
        f'{{scaleX:1, duration:{total}, ease:"none"}}, 0);')

    for i, s in enumerate(scenes, 1):
        src = images_dir / f"scene-{i:02d}.png"
        if not src.is_file():
            raise SystemExit(f"missing still for scene {i}: {src}")
        shutil.copy2(src, comp / src.name)
        extended = s["duration"] + (FADE_S if i < len(scenes) else 0.0)
        clips.append(
            f'      <img id="esc{i}" class="clip escena" src="{src.name}" '
            f'data-start="{s["start"]:.3f}" data-duration="{extended:.3f}" data-track-index="{i - 1}" />')
        s0, s1, x0, x1, y0, y1 = KEN_BURNS[(i - 1) % len(KEN_BURNS)]
        tweens.append(
            f'      tl.fromTo("#esc{i}", {{scale:{s0}, x:{x0}, y:{y0}}}, '
            f'{{scale:{s1}, x:{x1}, y:{y1}, duration:{extended:.3f}, ease:"none"}}, {s["start"]:.3f});')
        fade_in_dur = 0.8 if i == 1 else FADE_S
        tweens.append(
            f'      tl.fromTo("#esc{i}", {{opacity:0}}, '
            f'{{opacity:1, duration:{fade_in_dur}, ease:"none"}}, {s["start"]:.3f});')
        if i < len(scenes):
            tweens.append(
                f'      tl.to("#esc{i}", {{opacity:0, duration:{FADE_S}, ease:"none"}}, '
                f'{s["start"] + s["duration"]:.3f});')

        # lower-third banner (every scene)
        b = s["banner"]
        clips.append(
            f'      <div id="banner{i}" class="clip banner" data-start="{s["start"]:.3f}" '
            f'data-duration="{s["duration"]:.3f}" data-track-index="{20 + i}">\n'
            f'        <svg class="medallion" viewBox="0 0 128 64" width="128" height="64">'
            f'<ellipse cx="64" cy="32" rx="62" ry="29" fill="rgba(200,168,106,0.08)" stroke="#c8a86a" stroke-width="1.5"/>'
            f'<ellipse cx="64" cy="32" rx="54" ry="23" fill="none" stroke="#c8a86a" stroke-width="0.75" opacity="0.7"/>'
            f'<text x="64" y="37" text-anchor="middle" font-size="10" fill="#e8ddc9">{esc(b["date"])}</text></svg>\n'
            f'        <div class="banner-body"><div class="banner-date">{esc(b["date"])}</div>'
            f'<div class="banner-title">{esc(b["title"])}</div>'
            f'<div class="banner-key">{esc(b["key_point"])}</div></div>\n'
            f'      </div>')
        tweens.append(
            f'      tl.fromTo("#banner{i}", {{opacity:0, y:16}}, '
            f'{{opacity:1, y:0, duration:0.6, ease:"power2.out"}}, {s["start"] + 0.3:.3f});')
        out_at = s["start"] + s["duration"] - 0.9
        if i == len(scenes):
            out_at = last_line_start - 1.2  # clear the end card on the final line
        if out_at > s["start"] + 0.9:
            tweens.append(
                f'      tl.to("#banner{i}", {{opacity:0, y:12, duration:0.6, ease:"power2.in"}}, {out_at:.3f});')

        # kinetic statement (every scene, big type, upper-middle area)
        statement = STATEMENTS.get(i, b["title"].upper())
        clips.append(
            f'      <div id="stmt{i}" class="clip stmt" data-start="{s["start"]:.3f}" '
            f'data-duration="{s["duration"]:.3f}" data-track-index="{40 + i}">'
            f'<div class="stmt-text">{esc(statement)}</div></div>')
        tweens.append(
            f'      tl.fromTo("#stmt{i}", {{opacity:0, y:34, scale:0.96}}, '
            f'{{opacity:1, y:0, scale:1, duration:1.1, ease:"power3.out"}}, {s["start"] + 0.8:.3f});')
        hold_end = min(s["start"] + s["duration"] - 1.6, s["start"] + 22.0)
        if hold_end > s["start"] + 2.2:
            tweens.append(
                f'      tl.to("#stmt{i}", {{opacity:0, y:-18, duration:0.9, ease:"power2.in"}}, {hold_end:.3f});')

    # --- number-gap graphic at the reveal scene ---
    rs = scenes[REVEAL_SCENE - 1]
    clips.append(
        f'      <div id="numgap" class="clip numgap" data-start="{rs["start"]:.3f}" '
        f'data-duration="{rs["duration"]:.3f}" data-track-index="70">'
        f'<div class="numgap-title">LA BRECHA DE LOS NÚMEROS</div>'
        f'<div class="numgap-row"><div class="numgap-barwrap"><div class="numgap-bar" id="bar1"></div></div>'
        f'<div class="numgap-lab"><b>36–51</b> confesado bajo tortura</div></div>'
        f'<div class="numgap-row"><div class="numgap-barwrap"><div class="numgap-bar" id="bar2"></div></div>'
        f'<div class="numgap-lab"><b>80</b> cargado en el acta</div></div>'
        f'<div class="numgap-row"><div class="numgap-barwrap"><div class="numgap-bar numgap-hatch" id="bar3"></div></div>'
        f'<div class="numgap-lab"><b>650</b> de oídas · registro nunca producido</div></div>'
        f'</div>')
    tweens.append(
        f'      tl.fromTo("#numgap", {{opacity:0, y:20}}, '
        f'{{opacity:1, y:0, duration:0.8, ease:"power2.out"}}, {rs["start"] + 2.0:.3f});')
    for j, w in enumerate([16, 26, 100], 1):
        tweens.append(
            f'      tl.fromTo("#bar{j}", {{scaleX:0}}, '
            f'{{scaleX:1, duration:1.4, ease:"power3.out"}}, {rs["start"] + 2.6 + 0.7 * (j - 1):.3f});')
        # bar widths are set in CSS as % of wrap; scaleX animates the reveal
    numgap_out = rs["start"] + rs["duration"] - 1.2
    if numgap_out > rs["start"] + 3.0:
        tweens.append(
            f'      tl.to("#numgap", {{opacity:0, duration:0.8, ease:"power2.in"}}, {numgap_out:.3f});')

    # --- SVG timeline bottom (narration-time axis, dated markers, progress fill) ---
    def rule_x(at: float) -> float:
        return 80 + 1120 * (at / total if total else 0.0)

    dated = []
    seen_years = set()
    for s in scenes:
        date = (s["banner"] or {}).get("date", "")
        year_label = date if date in ("1610", "1611", "1614", "1729") else None
        if year_label and year_label not in seen_years:
            seen_years.add(year_label)
            dated.append((s["start"], year_label))
    ticks = []
    for start, label in dated:
        x = rule_x(start)
        ticks.append(
            f'<line x1="{x:.1f}" y1="672" x2="{x:.1f}" y2="688" stroke="#c8a86a" stroke-width="1.5"/>'
            f'<circle cx="{x:.1f}" cy="680" r="3.5" fill="#c8a86a"/>'
            f'<text x="{x:.1f}" y="666" text-anchor="middle" font-size="11" fill="#e8ddc9">{esc(label)}</text>')
    clips.append(
        f'      <div id="svg-overlay" class="clip" data-start="0" data-duration="{total}" data-track-index="80">'
        f'<svg viewBox="0 0 1280 720" width="1280" height="720">'
        f'<rect x="0" y="648" width="1280" height="72" fill="rgba(8,6,5,0.82)"/>'
        f'<g fill="none" stroke="#c8a86a" stroke-width="2" opacity="0.85">'
        f'<path d="M28 68 V28 H68"/><path d="M1212 28 H1252 V68"/>'
        f'<path d="M28 652 V692 H68"/><path d="M1212 692 H1252 V652"/></g>'
        f'<line x1="80" y1="680" x2="1200" y2="680" stroke="#c8a86a" stroke-width="1" opacity="0.45"/>'
        f'<rect id="tl-progress" x="80" y="678" width="1120" height="4" fill="#c8a86a" opacity="0.9"/>'
        f'<text x="80" y="706" font-size="12" fill="#c8a86a">1610</text>'
        f'<text x="1200" y="706" text-anchor="end" font-size="12" fill="#c8a86a">1614</text>'
        f'{"".join(ticks)}</svg></div>')
    # progress fill: tween scaleX needs transform-origin left; use attr width via gsap on rect
    tweens.append(
        f'      tl.fromTo("#tl-progress", {{scaleX:0, transformOrigin:"80px 680px"}}, '
        f'{{scaleX:1, duration:{total}, ease:"none"}}, 0);')

    # --- end card over the final CTA line span ---
    clips.append(
        f'      <div id="endcard" class="clip endcard" data-start="{last_line_start:.3f}" '
        f'data-duration="{last_line_dur:.3f}" data-track-index="90">'
        f'<div class="endcard-line">La silla seguía vacía. Y sigue vacía cada vez que alguien repite la cifra mayor.</div>'
        f'<div class="endcard-sub">El expediente de Elisabeth Báthory tiene más páginas. Las seguiremos contando.</div>'
        f'<div class="endcard-cta">PASADO OSCURO · SUSCRÍBETE</div></div>')
    tweens.append(
        f'      tl.fromTo("#endcard", {{opacity:0, y:24}}, '
        f'{{opacity:1, y:0, duration:0.9, ease:"power2.out"}}, {last_line_start + 0.3:.3f});')

    shutil.copy2(mix_path, comp / "mix.wav")
    shutil.copy2(gsap_path, comp / "gsap.min.js")

    html_doc = f"""<!doctype html>
<html lang="es" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1280, height=720" />
    <script src="gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1280px; height:720px; overflow:hidden; background:#0b0a09; }}
      #root {{ width:100%; height:100%; position:relative; }}
      .escena {{ position:absolute; inset:0; width:1280px; height:720px; object-fit:cover; }}
      .marquee {{ position:absolute; top:0; left:0; width:1280px; height:40px; overflow:hidden;
                 background:rgba(10,8,6,0.90); border-bottom:1px solid rgba(200,168,106,0.55);
                 display:flex; align-items:center; z-index:60; }}
      .marquee-track {{ width:max-content; display:flex; white-space:nowrap; }}
      .tick {{ margin-right:56px; font-family:Georgia, serif; font-size:17px; color:#ddd0b8; }}
      .tick b {{ color:#c8a86a; font-weight:normal; letter-spacing:1px; margin-right:10px; }}
      .progressbar {{ position:absolute; top:40px; left:0; width:1280px; height:3px; background:rgba(200,168,106,0.18); z-index:60; }}
      #progress-fill {{ width:100%; height:100%; background:#c8a86a; transform-origin:left center; }}
      .banner {{ position:absolute; left:64px; bottom:92px; width:800px; display:flex; gap:18px;
                 align-items:center; padding:18px 22px; background:rgba(12,10,8,0.86);
                 border-left:3px solid #c8a86a; z-index:20; }}
      .banner-date {{ font-family:Georgia, serif; font-size:14px; letter-spacing:3px;
                      text-transform:uppercase; color:#c8a86a; }}
      .banner-title {{ font-family:Georgia, serif; font-size:31px; line-height:1.15; color:#f0e6d2; margin-top:2px; }}
      .banner-key {{ font-family:Georgia, serif; font-style:italic; font-size:19px; color:#cdbfa4; margin-top:4px; }}
      .stmt {{ position:absolute; top:104px; left:0; width:1280px; text-align:center; z-index:15;
               padding:22px 120px; background:linear-gradient(to bottom, rgba(8,6,5,0) 0%, rgba(8,6,5,0.62) 38%, rgba(8,6,5,0.62) 62%, rgba(8,6,5,0) 100%); }}
      .stmt-text {{ font-family:Georgia, serif; font-size:44px; letter-spacing:2px; color:#f0e6d2;
                    text-shadow:0 2px 18px rgba(0,0,0,0.9), 0 0 3px rgba(0,0,0,0.9); line-height:1.2; }}
      .numgap {{ position:absolute; right:64px; bottom:210px; width:560px; padding:20px 24px;
                 background:rgba(12,10,8,0.88); border:1px solid rgba(200,168,106,0.6); z-index:25; }}
      .numgap-title {{ font-family:Georgia, serif; font-size:15px; letter-spacing:4px; color:#c8a86a; margin-bottom:14px; }}
      .numgap-row {{ display:flex; align-items:center; gap:14px; margin-bottom:12px; }}
      .numgap-barwrap {{ width:230px; height:20px; background:rgba(200,168,106,0.14); flex:none; }}
      .numgap-bar {{ height:20px; background:#c8a86a; transform-origin:left center; }}
      #bar1 {{ width:16%; }} #bar2 {{ width:26%; }} #bar3 {{ width:100%; background:rgba(200,168,106,0.45); }}
      .numgap-hatch {{ background:repeating-linear-gradient(45deg, rgba(200,168,106,0.55) 0 6px, rgba(200,168,106,0.2) 6px 12px); }}
      .numgap-lab {{ font-family:Georgia, serif; font-size:16px; color:#ddd0b8; }}
      .numgap-lab b {{ color:#f0e6d2; margin-right:6px; }}
      #svg-overlay {{ position:absolute; inset:0; pointer-events:none; z-index:30; }}
      .endcard {{ position:absolute; left:190px; right:190px; bottom:120px; text-align:center;
                  padding:34px 40px; background:rgba(10,8,6,0.90); border-top:2px solid #c8a86a; z-index:90; }}
      .endcard-line {{ font-family:Georgia, serif; font-size:34px; line-height:1.3; color:#f0e6d2; }}
      .endcard-sub {{ font-family:Georgia, serif; font-style:italic; font-size:21px; color:#cdbfa4; margin-top:12px; }}
      .endcard-cta {{ font-family:Georgia, serif; font-size:16px; letter-spacing:5px; color:#c8a86a; margin-top:18px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1280" data-height="720">
{chr(10).join(clips)}
      <audio id="a-roll-audio" src="mix.wav" data-start="0" data-duration="{total}" data-track-index="100" data-volume="1"></audio>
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
    (comp / "index.html").write_text(html_doc, encoding="utf-8")
    (comp / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True}}, indent=2) + "\n", encoding="utf-8")
    (comp / "package.json").write_text(json.dumps({
        "name": ep.name, "private": True, "type": "module",
        "scripts": {"check": "npx --yes hyperframes@0.9.104 check",
                    "render": "npx --yes hyperframes@0.9.104 render"}}, indent=2) + "\n", encoding="utf-8")
    print(f"MAX composition: total={total}s scenes={len(scenes)} "
          f"[{[(s['scene'], round(s['start'], 1), round(s['duration'], 1)) for s in scenes]}] "
          f"ticker_items={len(collected)} marquee_loops={n_loops} dated_markers={dated} "
          f"last_line_start={last_line_start} dur={last_line_dur} out={comp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

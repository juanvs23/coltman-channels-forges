#!/usr/bin/env python3
"""MAX HyperFrames composition for the sell-first short (myth-sell-first-v7).

Adapted copy of the settled chapter-v5 builder
(tests/e2e/full-chapter-bathory/build_composition_max.py, snapshot fa1ec06):
same transient-overlay law, takeovers and progress windows, generalized to
this episode: the reveal (numbers takeover) scene is the first shot-group
whose writer scene function is `reveal` (not a hardcoded index), statements
are per short-scene, and inputs default to the short-test evidence layout.
Stills map: short scene 01-08 <- original Bathory scenes 01,02,03,04,05,06,
08,12 (01/05 regenerated era offenders; see README).


Built on the v2 builder pattern (tests/e2e/full-episode-pasado-oscuro/
build_composition.py). v5 polish (operator verdict 2026-12-15): every HTML
text layer is TRANSIENT — entrance, readable dwell, exit; nothing textual
dwells a whole scene (stills spans are 20-324 s here):

- one still per shot-group scene (consecutive identical visual.shot),
  crossfade ~0.6 s + Ken Burns per still (v2 mechanics, unchanged);
- top marquee in BURSTS only: opening 20 s, 16 s at each act transition
  (first scene of a new writer scene function), 20 s at the reveal scene;
  collected dated facts (all visual.ticker items, first-appearance order,
  deduped) x3 copies inside each burst clip, GSAP-seeked at the v1 reading
  speed (90 s per copy-width) — the marquee clip simply does not exist
  outside its windows;
- per-scene lower-third banner from visual.banner (title/date/key_point)
  with SVG date medallion: in at scene start +0.5 s, exit at +7.0 s,
  gone by +7.6 s (every scene; a scene without banner data would get a
  title-only banner derived from its scene function, never empty);
- kinetic STATEMENT text per scene (short phrase, big type): in at
  +0.8 s, exit at +6.0 s, gone by +6.7 s — front-loaded, never full-scene;
- SVG timeline bottom: the LABELLED timeline (dated markers 1610/1611/
  1614/1729 positioned by narration time, on its dark band) is visible
  only in windows at the intro and dated scenes (and the closure scene,
  which is dated); the thin progress rule + fill share those windows;
- thin progress bar under the marquee position: TRANSIENT too (operator
  addendum 2026-12-15) —opening seconds, act transitions and closure
  only; its fill value still tweens 0->1 over the total underneath, so
  the bar is correct whenever a window shows it. No element is always
  on: between windows the frame is still + narration only;
- full-screen TIMELINE TAKEOVER early (24-44 s): the still yields
  (crossfade out/in) to a centered 1610->1614 overview whose markers sit
  at their narration-time fractions and pop in as the rule draws;
- full-screen NUMBERS TAKEOVER at the reveal (scene 8, +20 s for 20 s):
  the still yields to centered 36-51 / 80 / 650 bars with count-up
  numbers (textContent tweens, verified under seek-capture), then the
  still resumes;
- end card over the final CTA line span only: closure line + hook.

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
    1: "LA VAMPIRESA DE ČACHTICE",
    2: "EL CASTILLO DE NOCHE",
    3: "LAS QUE LLEGABAN",
    4: "EL NÚMERO QUE CRECE",
    5: "EL BAÑO DE LA LEYENDA",
    6: "LOS DOCUMENTOS",
    7: "LA REDADA · 29 DE DICIEMBRE",
    8: "BYTČA · ENERO DE 1611",
    9: "EL BAÑO AUSENTE",
    10: "LA HIPÓTESIS",
    11: "¿UNA VAMPIRESA… O NO?",
}
# REVEAL_SCENE is computed per episode below (first shot-group with scene function "reveal").
MARQUEE_LOOP_S = 90.0
# v5 transient windows (seconds from the owning scene's start).
BANNER_IN_S = 0.5        # entrance starts
BANNER_EXIT_S = 7.0      # exit tween starts
BANNER_FADE_S = 0.6      # entrance/exit duration -> gone at +7.6
STMT_IN_S = 0.8
STMT_EXIT_S = 6.0
STMT_EXIT_FADE_S = 0.7   # -> gone at +6.7
TICKER_OPENING_S = 20.0
TICKER_TRANSITION_S = 16.0
TICKER_REVEAL_S = 20.0
TIMELINE_IN_S = 0.3      # labelled-timeline windows at intro/dated scenes
TIMELINE_EXIT_S = 7.5
TIMELINE_FADE_S = 0.6    # -> gone at +8.1
DATED_YEARS = ("1610", "1611", "1614", "1729", "HOY")
# Progress bars are transient too: top bar in the opening seconds, at act
# transitions and at closure; the bottom rule shares the labelled windows.
PROGRESS_OPENING_S = 12.0
PROGRESS_BURST_S = 8.0
# Full-screen takeovers (still yields, crossfade in/out, 1 s fades).
TL_TAKEOVER_AT_S = 24.0    # early timeline overview (scene 1 must exceed it)
TL_TAKEOVER_LEN_S = 20.0
NUM_TAKEOVER_OFFSET_S = 0.0  # takeover starts at the register-beat line (first c-650 line)
NUM_TAKEOVER_LEN_S = 20.0
TAKEOVER_FADE_S = 1.0


def esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("episode_dir")
    parser.add_argument("--segmented", help="default: <episode-dir>/segmented-short.yaml")
    parser.add_argument("--manifest", help="default: <episode-dir>/evidence/fragments/manifest.json")
    parser.add_argument("--mix", help="default: <episode-dir>/evidence/mezcla-corto.wav")
    parser.add_argument("--images-dir", help="default: <episode-dir>/images")
    parser.add_argument("--out-dir", help="default: <episode-dir>/composition")
    parser.add_argument("--gsap", help="default: v2 composition's inlined gsap")
    parser.add_argument("--audit-out", help="write the overlay dwell audit JSON here")
    args = parser.parse_args()

    ep = Path(args.episode_dir).resolve()
    render = ep / "evidence"  # short-test evidence layout (no render/ subdir)
    comp = Path(args.out_dir).resolve() if args.out_dir else ep / "composition"
    comp.mkdir(parents=True, exist_ok=True)
    segmented_path = Path(args.segmented) if args.segmented else ep / "segmented-short.yaml"
    manifest_path = Path(args.manifest) if args.manifest else render / "fragments" / "manifest.json"
    mix_path = Path(args.mix) if args.mix else render / "mezcla-corto.wav"
    images_dir = Path(args.images_dir) if args.images_dir else ep / "images"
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
    reveal_scene = next((i for i, s in enumerate(scenes, 1) if s["scene"] == "reveal"), None)
    if reveal_scene is None:
        raise SystemExit("no reveal shot-group scene in this episode (numbers takeover needs one)")

    # Title-only fallback banner (never an empty lower-third).
    for s in scenes:
        if not s["banner"]:
            s["banner"] = {"title": s["scene"].capitalize(), "date": "", "key_point": ""}

    clips: list[str] = []
    tweens: list[str] = []
    audit: list[dict] = []

    def add_audit(cls, element, scene_idx, start, end, win_start, win_end, note=""):
        audit.append({
            "class": cls, "element": element, "scene": scene_idx,
            "scene_span": [round(start, 3), round(end, 3)],
            "window": [round(win_start, 3), round(win_end, 3)],
            "dwell_s": round(win_end - win_start, 3), "note": note})

    # --- marquee bursts: opening 20 s, act transitions, reveal ---
    # An act transition is the first shot-group scene of a new writer scene
    # function (hook -> context -> escalation -> ... -> closure).
    ticker_windows: list[tuple] = [(0.0, TICKER_OPENING_S, "opening", 1)]
    transitions: list[tuple] = []  # (scene idx, start) of each act transition
    for idx, s in enumerate(scenes, 1):
        if idx == 1:
            continue
        if s["scene"] != scenes[idx - 2]["scene"]:
            transitions.append((idx, s["start"]))
            length = TICKER_REVEAL_S if idx == reveal_scene else TICKER_TRANSITION_S
            length = min(length, s["duration"])
            ticker_windows.append((s["start"], length,
                                   "reveal" if idx == reveal_scene else "act-transition", idx))
    one_set = "".join(f'<span class="tick"><b>{esc(it["date"])}</b> {esc(it["text"])}</span>'
                      for it in collected)
    for k, (win_start, win_len, kind, owner) in enumerate(ticker_windows):
        clips.append(
            f'      <div id="marquee{k}" class="clip marquee" data-start="{win_start:.3f}" '
            f'data-duration="{win_len:.3f}" data-track-index="60">'
            f'<div class="marquee-track" id="marquee-track{k}">{one_set}{one_set}{one_set}</div></div>')
        # v1 reading speed preserved: one copy-width per MARQUEE_LOOP_S.
        pct = -(win_len / MARQUEE_LOOP_S) * 33.3333
        tweens.append(
            f'      tl.fromTo("#marquee-track{k}", {{xPercent:0}}, '
            f'{{xPercent:{pct:.4f}, duration:{win_len:.3f}, ease:"none"}}, {win_start:.3f});')
        os_ = scenes[owner - 1]
        add_audit("ticker", f"marquee{k}", owner, os_["start"],
                  os_["start"] + os_["duration"], win_start, win_start + win_len, kind)
    # thin progress bar under the marquee position — TRANSIENT (addendum):
    # visible only in the opening seconds, at act transitions, and over the
    # final CTA line (closure). The fill's full-length tween runs underneath
    # regardless, so the value is exact in every window.
    clips.append(
        '      <div id="progress" class="clip progressbar" data-start="0" '
        f'data-duration="{total}" data-track-index="61"><div id="progress-fill"></div></div>')
    tweens.append(
        f'      tl.fromTo("#progress-fill", {{scaleX:0}}, '
        f'{{scaleX:1, duration:{total}, ease:"none"}}, 0);')
    progress_windows: list[tuple] = [(0.0, min(PROGRESS_OPENING_S, total), 1, "opening")]
    for idx, t_start in transitions:
        progress_windows.append((t_start, min(t_start + PROGRESS_BURST_S, total), idx,
                                 "act-transition"))
    progress_windows.append((last_line_start, total, len(scenes), "closure"))
    # merge overlaps (a transition window may touch the closure window)
    merged_progress: list[tuple] = []
    for w in sorted(progress_windows):
        if merged_progress and w[0] < merged_progress[-1][1]:
            prev = merged_progress[-1]
            merged_progress[-1] = (prev[0], max(prev[1], w[1]), prev[2], prev[3])
        else:
            merged_progress.append(w)
    for w_in, w_out, owner, kind in merged_progress:
        fade_in_end = min(w_in + 0.5, w_out)
        tweens.append(
            f'      tl.fromTo("#progress", {{opacity:0}}, '
            f'{{opacity:1, duration:0.5, ease:"none"}}, {w_in:.3f});')
        tweens.append(
            f'      tl.to("#progress", {{opacity:0, duration:0.5, ease:"none"}}, '
            f'{max(w_out - 0.5, fade_in_end):.3f});')
        os_ = scenes[owner - 1]
        add_audit("progress-bar", "progress(top)", owner, os_["start"],
                  os_["start"] + os_["duration"], w_in, w_out, kind)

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

        # lower-third banner (every scene, TRANSIENT: in +0.5, out +7.0,
        # gone +7.6; the clip itself ends with the window). A short scene
        # caps the exit so the card still shows, dwells and leaves inside it.
        b = s["banner"]
        b_exit = min(BANNER_EXIT_S, max(s["duration"] - BANNER_FADE_S - 0.4, 1.2))
        b_gone = b_exit + BANNER_FADE_S
        b_clip_dur = min(s["duration"], b_gone + 0.2)
        clips.append(
            f'      <div id="banner{i}" class="clip banner" data-start="{s["start"]:.3f}" '
            f'data-duration="{b_clip_dur:.3f}" data-track-index="{20 + i}">\n'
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
            f'{{opacity:1, y:0, duration:{BANNER_FADE_S}, ease:"power2.out"}}, {s["start"] + BANNER_IN_S:.3f});')
        tweens.append(
            f'      tl.to("#banner{i}", {{opacity:0, y:12, duration:{BANNER_FADE_S}, ease:"power2.in"}}, '
            f'{s["start"] + b_exit:.3f});')
        add_audit("banner", f"banner{i}", i, s["start"], s["start"] + s["duration"],
                  s["start"] + BANNER_IN_S, s["start"] + b_gone)

        # kinetic statement (every scene, big type, TRANSIENT: in +0.8,
        # exit +6.0, gone +6.7 — front-loaded, never the whole scene)
        statement = STATEMENTS.get(i, b["title"].upper())
        st_exit = min(STMT_EXIT_S, max(s["duration"] - STMT_EXIT_FADE_S - 0.4, 1.6))
        st_gone = st_exit + STMT_EXIT_FADE_S
        st_clip_dur = min(s["duration"], st_gone + 0.2)
        clips.append(
            f'      <div id="stmt{i}" class="clip stmt" data-start="{s["start"]:.3f}" '
            f'data-duration="{st_clip_dur:.3f}" data-track-index="{40 + i}">'
            f'<div class="stmt-text">{esc(statement)}</div></div>')
        tweens.append(
            f'      tl.fromTo("#stmt{i}", {{opacity:0, y:34, scale:0.96}}, '
            f'{{opacity:1, y:0, scale:1, duration:1.1, ease:"power3.out"}}, {s["start"] + STMT_IN_S:.3f});')
        tweens.append(
            f'      tl.to("#stmt{i}", {{opacity:0, y:-18, duration:{STMT_EXIT_FADE_S}, ease:"power2.in"}}, '
            f'{s["start"] + st_exit:.3f});')
        add_audit("statement", f"stmt{i}", i, s["start"], s["start"] + s["duration"],
                  s["start"] + STMT_IN_S, s["start"] + st_gone)

    takeovers: list[dict] = []

    # --- FULL-SCREEN NUMBERS TAKEOVER at the reveal scene (addendum):
    # starts NUM_TAKEOVER_OFFSET_S into the scene (after banner/statement/
    # ticker/timeline intro windows are gone), the still crossfades out,
    # centered count-up bars play, then the still crossfades back. ---
    reg_idx = next((k for k, (_st, _du, _ln) in enumerate(spans) if "c-650" in (_ln.get("claims") or [])), None)
    if reg_idx is None:
        raise SystemExit("no c-650 register-beat line (numbers takeover needs one)")
    num_scene = next(i for i, sc in enumerate(scenes, 1)
                     if sc["start"] <= spans[reg_idx][0] < sc["start"] + sc["duration"])
    rs = scenes[num_scene - 1]
    num0 = spans[reg_idx][0] + NUM_TAKEOVER_OFFSET_S
    if num0 + NUM_TAKEOVER_LEN_S > rs["start"] + rs["duration"]:
        raise SystemExit(f"numbers scene too short after register beat: {rs['duration']:.1f}s")
    num1 = num0 + NUM_TAKEOVER_LEN_S
    clips.append(
        f'      <div id="numtake" class="clip takeover" data-start="{num0:.3f}" '
        f'data-duration="{NUM_TAKEOVER_LEN_S:.3f}" data-track-index="85">'
        f'<div class="take-stage">'
        f'<div class="numtake-title" id="numtake-title" style="opacity:0">LA BRECHA DE LOS NÚMEROS</div>'
        f'<div class="numrow" id="numrow1" style="opacity:0"><div class="numnum" id="cnt1">51</div>'
        f'<div class="numbarwrap"><div class="numbar" id="nbar1"></div></div>'
        f'<div class="numlab"><b>36–51</b> confesado bajo tortura</div></div>'
        f'<div class="numrow" id="numrow2" style="opacity:0"><div class="numnum" id="cnt2">80</div>'
        f'<div class="numbarwrap"><div class="numbar" id="nbar2"></div></div>'
        f'<div class="numlab"><b>80</b> cargado en el acta</div></div>'
        f'<div class="numrow" id="numrow3" style="opacity:0"><div class="numnum" id="cnt3">650</div>'
        f'<div class="numbarwrap"><div class="numbar numbar-hatch" id="nbar3"></div></div>'
        f'<div class="numlab"><b>650</b> de oídas · registro nunca producido</div></div>'
        f'</div></div>')
    tweens.append(
        f'      tl.fromTo("#numtake", {{opacity:0}}, '
        f'{{opacity:1, duration:{TAKEOVER_FADE_S}, ease:"none"}}, {num0:.3f});')
    tweens.append(
        f'      tl.to("#numtake", {{opacity:0, duration:{TAKEOVER_FADE_S}, ease:"none"}}, '
        f'{num1 - TAKEOVER_FADE_S:.3f});')
    tweens.append(
        f'      tl.to("#esc{num_scene}", {{opacity:0, duration:{TAKEOVER_FADE_S}, ease:"none"}}, {num0:.3f});')
    tweens.append(
        f'      tl.to("#esc{num_scene}", {{opacity:1, duration:{TAKEOVER_FADE_S}, ease:"none"}}, '
        f'{num1 - TAKEOVER_FADE_S:.3f});')
    tweens.append(
        f'      tl.fromTo("#numtake-title", {{opacity:0, y:16}}, '
        f'{{opacity:1, y:0, duration:0.8, ease:"power2.out"}}, {num0 + 0.3:.3f});')
    # count-ups: textContent tweens (verified seek-safe in evidence/v5/minitest)
    for j, (final, delay, cdur) in enumerate([(51, 1.4, 2.2), (80, 4.4, 2.2), (650, 7.4, 2.6)], 1):
        tweens.append(
            f'      tl.fromTo("#numrow{j}", {{opacity:0, y:14}}, '
            f'{{opacity:1, y:0, duration:0.7, ease:"power2.out"}}, {num0 + delay - 0.2:.3f});')
        tweens.append(
            f'      tl.fromTo("#cnt{j}", {{textContent:"0"}}, '
            f'{{textContent:"{final}", duration:{cdur}, ease:"none", snap:{{textContent:1}}}}, '
            f'{num0 + delay:.3f});')
        tweens.append(
            f'      tl.fromTo("#nbar{j}", {{scaleX:0}}, '
            f'{{scaleX:1, duration:{cdur}, ease:"power3.out"}}, {num0 + delay:.3f});')
    takeovers.append({"kind": "numbers", "element": "numtake", "scene": num_scene,
                      "window": [round(num0, 3), round(num1, 3)],
                      "still": f"esc{num_scene} yields (fades out/in)"})
    add_audit("takeover-numbers", "numtake", num_scene, rs["start"],
              rs["start"] + rs["duration"], num0, num1, "full-screen takeover")

    # --- SVG timeline bottom (narration-time axis, dated markers, progress fill) ---
    def rule_x(at: float) -> float:
        return 80 + 1120 * (at / total if total else 0.0)

    dated = []
    seen_years = set()
    for s in scenes:
        date = (s["banner"] or {}).get("date", "")
        year_label = date if date in DATED_YEARS else None
        if year_label and year_label not in seen_years:
            seen_years.add(year_label)
            dated.append((s["start"], year_label))
    # Labelled-timeline windows: intro + every dated scene (the closure
    # scene is dated 1614, so it is covered) — merged if they ever overlap.
    tl_starts = [(scenes[0]["start"], 1)] + [
        (s["start"], j) for j, s in enumerate(scenes, 1)
        if (s["banner"] or {}).get("date", "") in DATED_YEARS]
    tl_windows: list[tuple] = []
    for w_start, owner in sorted(set(tl_starts)):
        w_in, w_gone = w_start + TIMELINE_IN_S, w_start + TIMELINE_EXIT_S + TIMELINE_FADE_S
        if tl_windows and w_in < tl_windows[-1][1]:
            tl_windows[-1] = (tl_windows[-1][0], max(tl_windows[-1][1], w_gone), tl_windows[-1][2])
        else:
            tl_windows.append((w_in, w_gone, owner))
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
        f'<g id="tl-rule" opacity="0">'
        f'<line x1="80" y1="680" x2="1200" y2="680" stroke="#c8a86a" stroke-width="1" opacity="0.45"/>'
        f'<rect id="tl-progress" x="80" y="678" width="1120" height="4" fill="#c8a86a" opacity="0.9"/></g>'
        f'<g id="tl-labels" opacity="0">'
        f'<g fill="none" stroke="#c8a86a" stroke-width="2" opacity="0.85">'
        f'<path d="M28 68 V28 H68"/><path d="M1212 28 H1252 V68"/>'
        f'<path d="M28 652 V692 H68"/><path d="M1212 692 H1252 V652"/></g>'
        f'<rect x="0" y="648" width="1280" height="72" fill="rgba(8,6,5,0.82)"/>'
        f'<text x="80" y="706" font-size="12" fill="#c8a86a">1610</text>'
        f'<text x="1200" y="706" text-anchor="end" font-size="12" fill="#c8a86a">1614</text>'
        f'{"".join(ticks)}</g></svg></div>')
    # progress fill: tween scaleX needs transform-origin left; use attr width via gsap on rect
    tweens.append(
        f'      tl.fromTo("#tl-progress", {{scaleX:0, transformOrigin:"80px 680px"}}, '
        f'{{scaleX:1, duration:{total}, ease:"none"}}, 0);')
    # labelled timeline: on only inside its windows (intro/dated scenes);
    # the thin progress rule above persists untouched between windows.
    for w_in, w_gone, owner in tl_windows:
        exit_at = w_gone - TIMELINE_FADE_S
        tweens.append(
            f'      tl.fromTo("#tl-labels", {{opacity:0}}, '
            f'{{opacity:1, duration:{TIMELINE_FADE_S}, ease:"none"}}, {w_in:.3f});')
        tweens.append(
            f'      tl.to("#tl-labels", {{opacity:0, duration:{TIMELINE_FADE_S}, ease:"none"}}, {exit_at:.3f});')
        tweens.append(
            f'      tl.fromTo("#tl-rule", {{opacity:0}}, '
            f'{{opacity:1, duration:{TIMELINE_FADE_S}, ease:"none"}}, {w_in:.3f});')
        tweens.append(
            f'      tl.to("#tl-rule", {{opacity:0, duration:{TIMELINE_FADE_S}, ease:"none"}}, {exit_at:.3f});')
        os_ = scenes[owner - 1]
        add_audit("timeline-labels", "tl-labels", owner, os_["start"],
                  os_["start"] + os_["duration"], w_in, w_gone, "intro/dated")
        add_audit("progress-bar", "tl-rule(bottom)", owner, os_["start"],
                  os_["start"] + os_["duration"], w_in, w_gone, "intro/dated")

    # --- FULL-SCREEN TIMELINE TAKEOVER early (addendum): after the opening
    # bursts (ticker ends 20 s), the still crossfades out for a centered
    # 1610->1614 overview; markers sit at narration-time fractions and pop
    # in as the rule draws left->right; then the still crossfades back. ---
    if scenes[0]["duration"] > TL_TAKEOVER_AT_S + TL_TAKEOVER_LEN_S:
        tk0 = TL_TAKEOVER_AT_S
        tk1 = tk0 + TL_TAKEOVER_LEN_S
        marker_caps: dict[str, str] = {}
        for s in scenes:
            d = (s["banner"] or {}).get("date", "")
            if d in DATED_YEARS and d not in marker_caps:
                marker_caps[d] = (s["banner"] or {}).get("title", "")
        markers_html = ""
        for k, (at, year) in enumerate(dated):
            frac = at / total if total else 0.0
            # clamp the end markers so their captions never clip the frame
            left_pct = min(max(frac * 100.0, 4.0), 96.0)
            markers_html += (
                f'<div class="take-marker" id="tltake-m{k}" style="left:{left_pct:.2f}%;opacity:0">'
                f'<div class="take-dot"></div><div class="take-year">{esc(year)}</div>'
                f'<div class="take-cap">{esc(marker_caps.get(year, ""))}</div></div>')
        clips.append(
            f'      <div id="tltake" class="clip takeover" data-start="{tk0:.3f}" '
            f'data-duration="{TL_TAKEOVER_LEN_S:.3f}" data-track-index="85">'
            f'<div class="take-stage">'
            f'<div class="take-kicker" id="tltake-kicker" style="opacity:0">1610 → 1611 → 1729 → HOY</div>'
            f'<div class="take-rulewrap"><div id="tltake-rule"></div>{markers_html}</div>'
            f'</div></div>')
        tweens.append(
            f'      tl.fromTo("#tltake", {{opacity:0}}, '
            f'{{opacity:1, duration:{TAKEOVER_FADE_S}, ease:"none"}}, {tk0:.3f});')
        tweens.append(
            f'      tl.to("#tltake", {{opacity:0, duration:{TAKEOVER_FADE_S}, ease:"none"}}, '
            f'{tk1 - TAKEOVER_FADE_S:.3f});')
        tweens.append(
            f'      tl.to("#esc1", {{opacity:0, duration:{TAKEOVER_FADE_S}, ease:"none"}}, {tk0:.3f});')
        tweens.append(
            f'      tl.to("#esc1", {{opacity:1, duration:{TAKEOVER_FADE_S}, ease:"none"}}, '
            f'{tk1 - TAKEOVER_FADE_S:.3f});')
        tweens.append(
            f'      tl.fromTo("#tltake-kicker", {{opacity:0, y:16}}, '
            f'{{opacity:1, y:0, duration:0.8, ease:"power2.out"}}, {tk0 + 0.3:.3f});')
        draw_dur = TL_TAKEOVER_LEN_S - 5.0
        tweens.append(
            f'      tl.fromTo("#tltake-rule", {{scaleX:0}}, '
            f'{{scaleX:1, duration:{draw_dur}, ease:"none"}}, {tk0 + 1.0:.3f});')
        for k, (at, _year) in enumerate(dated):
            frac = at / total if total else 0.0
            tweens.append(
                f'      tl.fromTo("#tltake-m{k}", {{opacity:0, y:12}}, '
                f'{{opacity:1, y:0, duration:0.6, ease:"power2.out"}}, '
                f'{tk0 + 1.0 + frac * draw_dur:.3f});')
        takeovers.append({"kind": "timeline", "element": "tltake", "scene": 1,
                          "window": [round(tk0, 3), round(tk1, 3)],
                          "still": "esc1 yields (fades out/in)"})
        add_audit("takeover-timeline", "tltake", 1, scenes[0]["start"],
                  scenes[0]["start"] + scenes[0]["duration"], tk0, tk1,
                  "full-screen takeover; markers by narration time")

    # --- closing QUESTION CARD (invitational turn): over the open-question
    # line ("¿una vampiresa… o no?"), held ~6 s; three honest options left
    # standing for the viewer to pick — invitation, never mockery/shrug. ---
    q_idx = next((k for k, (_st, _du, _ln) in enumerate(spans) if "¿una vampiresa" in _ln["text"]), len(spans) - 2)
    q_start, q_dur_line = spans[q_idx][0], spans[q_idx][1]
    q_card_s = 6.0
    q_scene = next(i for i, sc in enumerate(scenes, 1)
                   if sc["start"] <= q_start < sc["start"] + sc["duration"])
    clips.append(
        f'      <div id="endcard" class="clip endcard" data-start="{q_start + 0.3:.3f}" '
        f'data-duration="{q_card_s:.3f}" data-track-index="90">'
        f'<div class="endcard-line">¿Una vampiresa… o no?</div>'
        f'<div class="endcard-sub">El monstruo de los cuentos · Un producto de su mundo · Algo en medio — ustedes deciden.</div>'
        f'<div class="endcard-cta">PASADO OSCURO · PRÓXIMO EXPEDIENTE</div></div>')
    tweens.append(
        f'      tl.fromTo("#endcard", {{opacity:0, y:24}}, '
        f'{{opacity:1, y:0, duration:0.9, ease:"power2.out"}}, {q_start + 0.6:.3f});')
    add_audit("question-card", "endcard", q_scene, scenes[q_scene - 1]["start"],
              scenes[q_scene - 1]["start"] + scenes[q_scene - 1]["duration"],
              q_start + 0.3, q_start + 0.3 + q_card_s, "closing question held ~6s over open-question line")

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
      .progressbar {{ position:absolute; top:40px; left:0; width:1280px; height:3px; background:rgba(200,168,106,0.18); z-index:60; opacity:0; }}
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
      .takeover {{ position:absolute; inset:0; background:#0b0908; z-index:85; opacity:0;
                   display:flex; align-items:center; justify-content:center; }}
      .take-stage {{ width:1120px; text-align:center; }}
      .take-kicker {{ font-family:Georgia, serif; font-size:56px; letter-spacing:6px; color:#f0e6d2; }}
      .take-rulewrap {{ position:relative; height:210px; margin-top:56px; }}
      #tltake-rule {{ position:absolute; left:0; right:0; top:62px; height:3px; background:#c8a86a; transform-origin:left center; }}
      .take-marker {{ position:absolute; top:0; width:220px; margin-left:-110px; text-align:center; }}
      .take-dot {{ width:16px; height:16px; border-radius:50%; background:#c8a86a; margin:54px auto 16px; }}
      .take-year {{ font-family:Georgia, serif; font-size:32px; letter-spacing:2px; color:#e8ddc9; }}
      .take-cap {{ font-family:Georgia, serif; font-style:italic; font-size:18px; color:#cdbfa4; margin-top:8px; line-height:1.35; }}
      .numtake-title {{ font-family:Georgia, serif; font-size:34px; letter-spacing:6px; color:#c8a86a; margin-bottom:44px; }}
      .numrow {{ display:flex; align-items:center; gap:26px; margin-bottom:34px; text-align:left; }}
      .numnum {{ font-family:Georgia, serif; font-size:64px; color:#f0e6d2; width:190px; text-align:right; flex:none; }}
      .numbarwrap {{ width:500px; height:26px; background:rgba(200,168,106,0.14); flex:none; }}
      .numbar {{ height:26px; background:#c8a86a; transform-origin:left center; }}
      #nbar1 {{ width:16%; }} #nbar2 {{ width:26%; }} #nbar3 {{ width:100%; background:rgba(200,168,106,0.45); }}
      .numbar-hatch {{ background:repeating-linear-gradient(45deg, rgba(200,168,106,0.55) 0 8px, rgba(200,168,106,0.2) 8px 16px); }}
      .numlab {{ font-family:Georgia, serif; font-size:21px; color:#ddd0b8; }}
      .numlab b {{ color:#f0e6d2; margin-right:8px; }}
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
    max_dwell: dict[str, float] = {}
    for row in audit:
        max_dwell[row["class"]] = max(max_dwell.get(row["class"], 0.0), row["dwell_s"])
    if args.audit_out:
        audit_path = Path(args.audit_out)
        audit_path.parent.mkdir(parents=True, exist_ok=True)
        audit_path.write_text(json.dumps({
            "total_s": total, "scenes": [
                {"scene": i, "function": s["scene"], "span": [round(s["start"], 3),
                 round(s["start"] + s["duration"], 3)]} for i, s in enumerate(scenes, 1)],
            "ticker_windows": [{"start": round(w[0], 3), "duration_s": round(w[1], 3),
                                "kind": w[2]} for w in ticker_windows],
            "timeline_label_windows": [{"in": round(w[0], 3), "gone": round(w[1], 3)}
                                       for w in tl_windows],
            "progress_top_windows": [{"start": round(w[0], 3), "end": round(w[1], 3),
                                      "kind": w[3]} for w in merged_progress],
            "takeovers": takeovers,
            "rows": audit, "max_dwell_by_class_s": max_dwell}, indent=2) + "\n",
            encoding="utf-8")
    print(f"MAX composition v5 transient: total={total}s scenes={len(scenes)} "
          f"[{[(s['scene'], round(s['start'], 1), round(s['duration'], 1)) for s in scenes]}] "
          f"ticker_items={len(collected)} ticker_windows={len(ticker_windows)} "
          f"timeline_windows={len(tl_windows)} takeovers={takeovers} max_dwell={max_dwell} dated_markers={dated} "
          f"last_line_start={last_line_start} dur={last_line_dur} out={comp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

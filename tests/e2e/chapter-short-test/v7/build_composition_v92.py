#!/usr/bin/env python3
"""MAX HyperFrames composition for the sell-first short v9.2 (text-exclusivity + restored/airier cut).

Adapted copy of the settled chapter-v5 builder
(tests/e2e/full-chapter-bathory/build_composition_max.py, snapshot fa1ec06):
same transient-overlay law and takeovers as v8, generalized to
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
- TEXT EXCLUSIVITY (operator verdict on v9, 2026-12-15): at most ONE text
  element on screen at a time among {statement, banner, date-highlight,
  question-card, takeover-numbers/endcard} — show, read, disappear, next.
  Per scene the scheduler sequences: kinetic STATEMENT first (in +0.8 s,
  gone +6.7 s, front-loaded as in v9), THEN the lower-third banner (in the
  instant the statement is gone, exit +6.5 s later, gone +7.1 s from its
  entrance; a scene without banner data gets a title-only banner derived
  from its scene function, never empty). DATE HIGHLIGHT and QUESTION cards
  sit at their narration beat only if the slot is free then; otherwise the
  scheduler defers them to the next free slot within the same scene
  (shift recorded in the audit), and a date card with no in-scene slot is
  dropped (card only — the date remains in banner/ticker data). The
  numbers takeover and closing endcard are fixed windows, registered with
  the scheduler before deferrable cards are placed. The builder asserts
  pairwise overlaps == 0 over every scene's text windows and fails the
  build otherwise. The ticker top strip is a SEPARATE ZONE (sole element
  there, as in v9) and is exempt from this rule.
- NO timeline anywhere (operator v8 spec): no intro takeover, no labelled
  timeline layer/windows, no bottom rule. Dates appear instead as DATE
  HIGHLIGHT cards (below);
- NO top indicator element at all (operator verdict on v8, 2026-12-15):
  the marquee ticker is the ONLY element ever shown at the top of the
  frame, and only inside its bursts — ticker text and a top indicator
  with background never coexist because the indicator does not exist.
  Between bursts the frame is still + narration only at the top;
- DATE HIGHLIGHT cards: big centered date numerals at their narration
  beats (1610 order, 29 DIC 1610 raid, 1611 Bytca, 1729 print, 1614 death)
  plus a ~300 declarations numeric card, ~3.5 s holds, transient;
- KEY QUESTION cards: centered question text (prologue open, bridge and
  hypothesis turns, closing villana question held ~5.5 s before the end
  card), transient entrance/dwell/exit;
- full-screen NUMBERS INFOGRAPHIC at the register beat (first c-650 line, 20 s):
  the still yields to centered 36-51 / 80 / 650 bars with count-up
  numbers (textContent tweens, verified under seek-capture), then the
  still resumes;
- end card over the closing open-question line: "¿Se bañaba en sangre
o  no?" + three invitational options, held ~6 s.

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
BANNER_FADE_S = 0.6      # entrance/exit duration
BANNER_HOLD_S = 6.5      # exit tween starts this long after banner entrance -> gone at +7.1 (v9.1 scheduler: entrance is chained to the statement's exit, not the scene start)
STMT_IN_S = 0.8
STMT_EXIT_S = 6.0
STMT_EXIT_FADE_S = 0.7   # -> gone at +6.7
TICKER_OPENING_S = 20.0
TICKER_TRANSITION_S = 16.0
TICKER_REVEAL_S = 20.0
DATED_YEARS = ("1610", "1611", "1614", "1729", "HOY")  # date-card labels only (no timeline layer)
# Full-screen takeovers (still yields, crossfade in/out, 1 s fades).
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
    # --- TEXT EXCLUSIVITY SCHEDULER (v9.1): per-scene registry of visible
    # text windows (audit convention: entrance tween start -> gone). Fixed
    # windows (statement, banner, numbers takeover, closing endcard) are
    # registered as they are built; deferrable cards (date/question) are
    # placed by place_card around everything already registered.
    text_windows: dict[int, list[dict]] = {i: [] for i in range(1, len(scenes) + 1)}
    card_shifts: list[dict] = []
    dropped_cards: list[dict] = []

    def register_text(scene_idx, cls, element, start, end):
        text_windows[scene_idx].append({"class": cls, "element": element,
                                        "start": round(start, 3), "end": round(end, 3)})

    def place_card(scene_idx, desired, length, cls, element, note):
        scene = scenes[scene_idx - 1]
        scene_end = scene["start"] + scene["duration"]
        candidate = desired
        while True:
            clash = next((w for w in text_windows[scene_idx]
                          if candidate < w["end"] - 1e-6 and candidate + length > w["start"] + 1e-6), None)
            if clash is None:
                break
            candidate = clash["end"]
        if candidate + length > scene_end + 1e-6:
            dropped_cards.append({"class": cls, "element": element, "scene": scene_idx,
                                  "note": note, "desired_start": round(desired, 3),
                                  "reason": "no free slot within the scene; card dropped (date remains in banner/ticker data)" if cls == "date-highlight" else "no free slot within the scene; card dropped"})
            return None
        if candidate > desired + 1e-6:
            card_shifts.append({"class": cls, "element": element, "scene": scene_idx,
                                "note": note, "desired_start": round(desired, 3),
                                "placed_start": round(candidate, 3), "shift_s": round(candidate - desired, 3)})
        register_text(scene_idx, cls, element, candidate, candidate + length)
        return candidate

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

        # lower-third banner (every scene, TRANSIENT and EXCLUSIVE: it
        # enters the instant the statement is gone — statement timing is
        # computed here first so the banner chains onto it — exit
        # BANNER_HOLD_S after its entrance, gone +0.6 s; the clip itself
        # starts/ends with its window). A short scene caps the exit so
        # the card still shows, dwells and leaves inside it.
        b = s["banner"]
        st_exit = min(STMT_EXIT_S, max(s["duration"] - STMT_EXIT_FADE_S - 0.4, 1.6))
        st_gone = st_exit + STMT_EXIT_FADE_S
        b_in = st_gone
        b_exit = min(b_in + BANNER_HOLD_S, max(s["duration"] - BANNER_FADE_S - 0.4, b_in + 1.2))
        b_gone = b_exit + BANNER_FADE_S
        b_clip_dur = min(s["duration"] - b_in, b_gone - b_in + 0.2)
        clips.append(
            f'      <div id="banner{i}" class="clip banner" data-start="{s["start"] + b_in:.3f}" '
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
            f'{{opacity:1, y:0, duration:{BANNER_FADE_S}, ease:"power2.out"}}, {s["start"] + b_in:.3f});')
        tweens.append(
            f'      tl.to("#banner{i}", {{opacity:0, y:12, duration:{BANNER_FADE_S}, ease:"power2.in"}}, '
            f'{s["start"] + b_exit:.3f});')
        add_audit("banner", f"banner{i}", i, s["start"], s["start"] + s["duration"],
                  s["start"] + b_in, s["start"] + b_gone)
        register_text(i, "banner", f"banner{i}", s["start"] + b_in, s["start"] + b_gone)

        # kinetic statement (every scene, big type, TRANSIENT: in +0.8,
        # exit +6.0, gone +6.7 — front-loaded, never the whole scene)
        statement = STATEMENTS.get(i, b["title"].upper())
        # st_exit/st_gone computed above (the banner chains onto them).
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
        register_text(i, "statement", f"stmt{i}", s["start"] + STMT_IN_S, s["start"] + st_gone)

    takeovers: list[dict] = []

    # --- FULL-SCREEN NUMBERS TAKEOVER at the reveal scene (addendum):
    # starts NUM_TAKEOVER_OFFSET_S into the scene (after banner/statement/
    # the still crossfades out,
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
    register_text(num_scene, "takeover-numbers", "numtake", num0, num1)

    # --- closing endcard FIXED window (registered before the deferrable
    # date/question cards so place_card routes around it): over the
    # open-question line ("¿una vampiresa… o no?"), held ~6 s. ---
    q_idx = next((k for k, (_st, _du, _ln) in enumerate(spans) if "¿una vampiresa" in _ln["text"]), len(spans) - 2)
    q_start, q_dur_line = spans[q_idx][0], spans[q_idx][1]
    q_card_s = 6.0
    q_scene = next(i for i, sc in enumerate(scenes, 1)
                   if sc["start"] <= q_start < sc["start"] + sc["duration"])
    register_text(q_scene, "question-card", "endcard", q_start + 0.3, q_start + 0.3 + q_card_s)

    # --- DATE HIGHLIGHT + KEY QUESTION cards (v8 infographic system):
    # big centered date numerals and question text anchored to their
    # narration lines, transient entrance/dwell/exit over the still.
    # (line_no 1-based, main, sub, offset_s into the line, hold_s)
    # Line numbers are v9.2 indices (orig v7 anchors 1/38/40/45/53/60/74).
    DATE_CARDS = [
        (1, "1610", "ČACHTICE", 9.0, 3.5),
        (35, "1610", "LA ORDEN DEL PALATINO", 0.5, 3.5),
        (37, "300", "DECLARACIONES RECOGIDAS · CASI TODAS DE OÍDAS", 0.5, 3.5),
        (42, "1610", "29 DE DICIEMBRE · LA REDADA", 9.0, 3.5),
        (50, "1611", "BYTČA · 2 Y 7 DE ENERO", 9.0, 3.5),
        (57, "1729", "UN SIGLO DESPUÉS · EL BAÑO ENTRA EN LETRA IMPRESA", 0.5, 3.5),
        (69, "1614", "MUERE ENCERRADA, SIN JUICIO", 0.5, 3.5),
    ]
    for ci, (lno, main, sub, off, hold) in enumerate(DATE_CARDS):
        desired = spans[lno - 1][0] + off
        sc_i = next(i for i, sc in enumerate(scenes, 1)
                    if sc["start"] - 1e-6 <= spans[lno - 1][0] < sc["start"] + sc["duration"] - 1e-6)
        # EXCLUSIVE placement: at the beat only if free, else next free slot
        # in the same scene, else dropped (recorded; date stays in banner/ticker data).
        st0 = place_card(sc_i, desired, hold + 1.3, "date-highlight", f"datecard{ci}", f"line {lno}: {main}")
        if st0 is None:
            continue
        clips.append(
            f'      <div id="datecard{ci}" class="clip datecard" data-start="{st0:.3f}" '
            f'data-duration="{hold + 1.4:.3f}" data-track-index="{93 + ci}">'
            f'<div class="date-main">{esc(main)}</div>'
            f'<div class="date-sub">{esc(sub)}</div></div>')
        tweens.append(
            f'      tl.fromTo("#datecard{ci}", {{opacity:0, scale:1.08}}, '
            f'{{opacity:1, scale:1, duration:0.6, ease:"power2.out"}}, {st0:.3f});')
        tweens.append(
            f'      tl.to("#datecard{ci}", {{opacity:0, duration:0.7, ease:"power2.in"}}, '
            f'{st0 + hold:.3f});')
        note = f"line {lno}: {main}"
        if st0 > desired + 1e-6:
            note += f" (deferred +{st0 - desired:.2f}s by text-exclusivity scheduler)"
        add_audit("date-highlight", f"datecard{ci}", sc_i, scenes[sc_i - 1]["start"],
                  scenes[sc_i - 1]["start"] + scenes[sc_i - 1]["duration"],
                  st0, st0 + hold + 1.3, note)
    # v9.2 indices (orig v7 anchors 3/35/62/77).
    QUESTION_CARDS = [
        (3, "¿QUIÉN ERA ELLA DE VERDAD?", 7.0, 5.0),
        (33, "¿QUÉ DICEN LOS PAPELES?", 8.0, 5.0),
        (58, "¿QUIÉN MOVÍA LA MANO DEL PALATINO?", 8.0, 5.0),
        (72, "¿ERA O NO UNA VILLANA?", 0.5, 5.5),
    ]
    for ci, (lno, qtext, off, hold) in enumerate(QUESTION_CARDS):
        desired = spans[lno - 1][0] + off
        sc_i = next(i for i, sc in enumerate(scenes, 1)
                    if sc["start"] - 1e-6 <= spans[lno - 1][0] < sc["start"] + sc["duration"] - 1e-6)
        # EXCLUSIVE placement as for dates: beat if free, else next free
        # slot in the same scene (shift recorded), else dropped+recorded.
        st0 = place_card(sc_i, desired, hold + 1.5, "question-card", f"qcard{ci}", f"line {lno}")
        if st0 is None:
            continue
        clips.append(
            f'      <div id="qcard{ci}" class="clip qcard" data-start="{st0:.3f}" '
            f'data-duration="{hold + 1.4:.3f}" data-track-index="{110 + ci}">'
            f'<div class="qcard-panel"><div class="qcard-text">{esc(qtext)}</div></div></div>')
        tweens.append(
            f'      tl.fromTo("#qcard{ci}", {{opacity:0, y:26}}, '
            f'{{opacity:1, y:0, duration:0.8, ease:"power3.out"}}, {st0:.3f});')
        tweens.append(
            f'      tl.to("#qcard{ci}", {{opacity:0, duration:0.7, ease:"power2.in"}}, '
            f'{st0 + hold:.3f});')
        note = f"line {lno}"
        if st0 > desired + 1e-6:
            note += f" (deferred +{st0 - desired:.2f}s by text-exclusivity scheduler)"
        add_audit("question-card", f"qcard{ci}", sc_i, scenes[sc_i - 1]["start"],
                  scenes[sc_i - 1]["start"] + scenes[sc_i - 1]["duration"],
                  st0, st0 + hold + 1.5, note)

    # --- closing QUESTION CARD (invitational turn): over the open-question
    # line ("¿una vampiresa… o no?"), held ~6 s; three honest options left
    # standing for the viewer to pick — invitation, never mockery/shrug. ---
    # (q_idx/q_start/q_scene/q_card_s computed and registered above.)
    clips.append(
        f'      <div id="endcard" class="clip endcard" data-start="{q_start + 0.3:.3f}" '
        f'data-duration="{q_card_s:.3f}" data-track-index="90">'
        f'<div class="endcard-line">¿Se bañaba en sangre o no?</div>'
        f'<div class="endcard-sub">El monstruo de los cuentos · Un producto de su mundo · Algo en medio — ustedes deciden.</div>'
        f'<div class="endcard-cta">PASADO OSCURO · PRÓXIMO EXPEDIENTE</div></div>')
    tweens.append(
        f'      tl.fromTo("#endcard", {{opacity:0, y:24}}, '
        f'{{opacity:1, y:0, duration:0.9, ease:"power2.out"}}, {q_start + 0.6:.3f});')
    add_audit("question-card", "endcard", q_scene, scenes[q_scene - 1]["start"],
              scenes[q_scene - 1]["start"] + scenes[q_scene - 1]["duration"],
              q_start + 0.3, q_start + 0.3 + q_card_s, "closing question held ~6s over open-question line")

    # --- TEXT-EXCLUSIVITY ASSERTION (v9.1): pairwise overlaps == 0 among
    # {statement, banner, date-highlight, question-card, takeover-numbers}
    # within every scene (touching endpoints allowed). Sorted-adjacent
    # check suffices: any overlap implies an adjacent overlap. The ticker
    # top strip is a separate zone (sole element there) and exempt. ---
    exclusivity_overlaps = []
    for sc_idx in sorted(text_windows):
        ordered = sorted(text_windows[sc_idx], key=lambda w: w["start"])
        for wa, wb in zip(ordered, ordered[1:]):
            if wb["start"] < wa["end"] - 1e-6:
                exclusivity_overlaps.append({"scene": sc_idx, "a": wa, "b": wb})
    if exclusivity_overlaps:
        raise SystemExit(f"text-exclusivity violated (overlaps must be 0): {exclusivity_overlaps}")
    exclusivity_report = {
        "asserted_pairwise_overlaps": 0,
        "classes": ["statement", "banner", "date-highlight", "question-card", "takeover-numbers"],
        "ticker_zone": "separate top strip, sole element there — exempt from text exclusivity",
        "windows_per_scene": {str(k): sorted(v, key=lambda w: w["start"]) for k, v in sorted(text_windows.items())},
        "card_shifts": card_shifts,
        "dropped_cards": dropped_cards,
    }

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
      .datecard {{ position:absolute; inset:0; display:flex; flex-direction:column;
                   align-items:center; justify-content:center; z-index:93; pointer-events:none; }}
      .date-main {{ font-family:Georgia, serif; font-size:150px; letter-spacing:8px; color:#f0e6d2;
                    text-shadow:0 4px 34px rgba(0,0,0,0.95), 0 0 6px rgba(0,0,0,0.95); line-height:1; }}
      .date-sub {{ font-family:Georgia, serif; font-size:26px; letter-spacing:5px; color:#c8a86a;
                   margin-top:14px; text-shadow:0 2px 14px rgba(0,0,0,0.95), 0 0 4px rgba(0,0,0,0.95); }}
      .qcard {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
                z-index:110; pointer-events:none; }}
      .qcard-panel {{ padding:34px 54px; background:rgba(10,8,6,0.88); border-top:2px solid #c8a86a;
                      border-bottom:2px solid #c8a86a; text-align:center; }}
      .qcard-text {{ font-family:Georgia, serif; font-size:52px; letter-spacing:2px; color:#f0e6d2; line-height:1.25; }}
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
            "text_exclusivity": exclusivity_report,
            "takeovers": takeovers,
            "rows": audit, "max_dwell_by_class_s": max_dwell}, indent=2) + "\n",
            encoding="utf-8")
    print(f"MAX composition v9.2 transient-exclusive: total={total}s scenes={len(scenes)} "
          f"[{[(s['scene'], round(s['start'], 1), round(s['duration'], 1)) for s in scenes]}] "
          f"ticker_items={len(collected)} ticker_windows={len(ticker_windows)} "
          f"takeovers={takeovers} max_dwell={max_dwell} out={comp}")
    print(f"text-exclusivity ASSERTED: pairwise overlaps=0 across {len(text_windows)} scenes; "
          f"card shifts={len(card_shifts)} dropped={len(dropped_cards)} (ticker top strip exempt, separate zone)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

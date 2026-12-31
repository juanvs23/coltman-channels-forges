#!/usr/bin/env python3
"""Reusable HTTP Range-capable audio review player for any channel-studio episode.

Standard `python3 -m http.server` omits `Accept-Ranges: bytes` and HTTP 206
Partial Content, which makes browsers reset `<audio>` seeks to 0:00 on large
WAV files. This server supports proper byte-range seeking, dynamically renders
an interactive review page from `audio/timings.json` (and optional
`segmented.yaml`), and persists per-line review flags/notes to
`audio/review-flags.json` with a one-click "finish review" summary that flags
recurring systemic patterns (>= 2 hits in the same category).

Usage:
    python3 tools/audio_review.py <episode-dir> [--port 8766] [--host 127.0.0.1] [--open]
"""

from __future__ import annotations

import argparse
import html
import json
import mimetypes
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

import yaml

CHUNK_BYTES = 64 * 1024
MAX_JSON_BODY = 256 * 1024
RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$")
TERM_RE = re.compile(r"\b(?:[A-Z]{2,}|[A-Z][a-z]+[A-Z][A-Za-z]*)\b")
STOP_TERMS = {"VO", "CT", "CTA", "OK", "ES", "NO", "SI", "EL", "LA", "DE", "EN", "UN"}
CATEGORIES = (
    ("diccion", "Dicción"),
    ("corte_pop", "Corte / pop"),
    ("silencio", "Silencio"),
    ("ritmo", "Ritmo"),
    ("volumen_sfx", "Volumen / SFX"),
    ("texto_guion", "Texto / guion"),
    ("otro", "Otro"),
)
CATEGORY_KEYS = {k for k, _ in CATEGORIES}
TRACK_CANDIDATES = (
    ("master", "episode-master.wav", "Master completo (voces + música + SFX)"),
    ("voice_music", "voice-music-mix.wav", "Voces + música"),
    ("voices", "voices-master.wav", "Solo voces (dicción)"),
)


def parse_range_header(header: str | None, total_size: int) -> tuple[int, int] | None | str:
    """Parse an HTTP Range header.

    Returns:
        None if no Range header was supplied,
        (start, end) inclusive tuple when valid,
        "invalid" when the requested range is unsatisfiable.
    """
    if not header:
        return None
    match = RANGE_RE.match(header.strip())
    if not match or total_size <= 0:
        return "invalid"
    start_s, end_s = match.group(1), match.group(2)
    if not start_s and not end_s:
        return "invalid"
    if not start_s:
        suffix = int(end_s)
        if suffix <= 0:
            return "invalid"
        return max(0, total_size - suffix), total_size - 1
    start = int(start_s)
    end = int(end_s) if end_s else total_size - 1
    if start >= total_size or start > end:
        return "invalid"
    return start, min(end, total_size - 1)


def _flags_path(episode_dir: Path) -> Path:
    return episode_dir / "audio" / "review-flags.json"


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _summarize_flags(flags: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(str(f.get("category") or "otro") for f in flags)
    repeated = {k: v for k, v in counts.items() if v >= 2}
    return {
        "total_flags": len(flags),
        "by_category": dict(sorted(counts.items())),
        "repeated_patterns": dict(sorted(repeated.items(), key=lambda kv: (-kv[1], kv[0]))),
    }


def _load_flags(episode_dir: Path) -> dict[str, Any]:
    path = _flags_path(episode_dir)
    if not path.is_file():
        return {"status": "in_progress", "updated_at": None, "finished_at": None, "flags": [], "summary": _summarize_flags([])}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("flags file must be a JSON object")
        flags = data.get("flags") if isinstance(data.get("flags"), list) else []
        data["flags"] = flags
        data["summary"] = _summarize_flags(flags)
        return data
    except (OSError, ValueError):
        return {"status": "in_progress", "updated_at": None, "finished_at": None, "flags": [], "summary": _summarize_flags([])}


def _save_flags(episode_dir: Path, state: dict[str, Any]) -> dict[str, Any]:
    path = _flags_path(episode_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    flags = state.get("flags") if isinstance(state.get("flags"), list) else []
    state["flags"] = sorted(flags, key=lambda f: int(f.get("n", 0)))
    state["summary"] = _summarize_flags(state["flags"])
    state["updated_at"] = _utc_now()
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)
    return state


def _validate_flag_payload(raw_flags: Any, valid_rows: dict[int, dict[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(raw_flags, list):
        raise ValueError("flags must be a list")
    cleaned: list[dict[str, Any]] = []
    seen: set[int] = set()
    for item in raw_flags:
        if not isinstance(item, dict):
            raise ValueError("each flag must be an object")
        try:
            num = int(item["n"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("flag requires integer 'n'") from exc
        if num not in valid_rows or num in seen:
            continue
        seen.add(num)
        cat = str(item.get("category") or "otro")
        if cat not in CATEGORY_KEYS:
            cat = "otro"
        note = str(item.get("note") or "").strip()[:500]
        row = valid_rows[num]
        cleaned.append({
            "n": num,
            "scene": row["scene"],
            "speaker": row["speaker"],
            "start_s": row["start"],
            "end_s": row["end"],
            "text": row["text"],
            "category": cat,
            "note": note,
        })
    return cleaned


def _load_episode_data(episode_dir: Path, extra_terms: list[str] | None = None) -> dict[str, Any]:
    audio_dir = episode_dir / "audio"
    timings_path = audio_dir / "timings.json"
    if not timings_path.is_file():
        raise FileNotFoundError(f"Missing {timings_path}")
    timings = json.loads(timings_path.read_text(encoding="utf-8"))
    items = timings.get("items") or timings.get("lines") or []

    seg_lines: list[dict[str, Any]] = []
    title = episode_dir.name
    seg_path = episode_dir / "segmented.yaml"
    if seg_path.is_file():
        seg = yaml.safe_load(seg_path.read_text(encoding="utf-8")) or {}
        title = str(seg.get("title") or seg.get("episode") or title)
        seg_lines = seg.get("lines") or []

    tracks = [
        {"id": tid, "file": fname, "label": label}
        for tid, fname, label in TRACK_CANDIDATES
        if (audio_dir / fname).is_file()
    ]
    if not tracks:
        raise FileNotFoundError(f"No playable WAV tracks found under {audio_dir}")

    rows: list[dict[str, Any]] = []
    scenes: list[dict[str, Any]] = []
    seen_scenes: set[str] = set()
    for i, tm in enumerate(items):
        seg_ln = seg_lines[i] if i < len(seg_lines) else {}
        scene = str(seg_ln.get("scene") or "ep")
        voice = str(seg_ln.get("voice") or tm.get("voice") or "narration")
        speaker = str(seg_ln.get("speaker") or tm.get("voice") or ("DATO" if voice == "narration" else "VOZ"))
        num = int(seg_ln.get("n") or tm.get("index") or (i + 1))
        text = str(tm.get("text") or seg_ln.get("text") or "")
        start = round(float(tm["start_s"]), 3)
        end = round(float(tm["end_s"]), 3)
        rows.append({
            "n": num,
            "scene": scene,
            "voice": voice,
            "speaker": speaker,
            "text": text,
            "start": start,
            "end": end,
        })
        if scene not in seen_scenes:
            seen_scenes.add(scene)
            scenes.append({"label": scene, "t": start})

    term_jumps: list[dict[str, Any]] = []
    custom = [t.strip() for t in (extra_terms or []) if t.strip()]
    for r in rows:
        matched: str | None = None
        for t in custom:
            if t.lower() in r["text"].lower():
                matched = t
                break
        if matched is None:
            found = [tok for tok in TERM_RE.findall(r["text"]) if tok not in STOP_TERMS]
            if found:
                matched = found[0]
        if matched:
            term_jumps.append({"label": f"{matched} (#{r['n']})", "t": r["start"]})

    total_s = float(timings.get("total_s") or (rows[-1]["end"] if rows else 0.0))
    return {
        "title": title,
        "episode": episode_dir.name,
        "total_s": round(total_s, 2),
        "tracks": tracks,
        "scenes": scenes,
        "terms": term_jumps[:18],
        "categories": [{"key": k, "label": lbl} for k, lbl in CATEGORIES],
        "rows": rows,
        "review": _load_flags(episode_dir),
    }


def render_html(data: dict[str, Any]) -> bytes:
    title_esc = html.escape(data["title"])
    total_s = data["total_s"]
    mm = int(total_s // 60)
    ss = int(total_s % 60)
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{title_esc} — Revisión de audio</title>
<style>
  :root {{ --bg:#15171A; --panel:#222326; --cyan:#03F7FD; --orange:#FD8B03; --green:#18A87A; --amber:#F5A623; --red:#E05252; --fg:#F2F6F7; --muted:#9BB0B7; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family:Inter,system-ui,sans-serif; background:var(--bg); color:var(--fg); padding:20px; max-width:1080px; margin-inline:auto; }}
  h1 {{ margin:0 0 4px; font-size:20px; }}
  .sub {{ color:var(--muted); font-size:13px; margin-bottom:14px; }}
  .bar {{ background:var(--panel); border:1px solid rgba(255,255,255,.1); border-radius:10px; padding:12px 14px; position:sticky; top:8px; z-index:20; }}
  .modes, .jumps, .reviewBar {{ display:flex; gap:6px; flex-wrap:wrap; align-items:center; }}
  .jumps, .reviewBar {{ margin-top:8px; }}
  .jumps span {{ color:var(--muted); font-size:12px; margin-right:2px; }}
  .reviewBar {{ padding-top:8px; border-top:1px solid rgba(255,255,255,.08); justify-content:space-between; }}
  button, select, input {{ background:#2d3138; color:var(--fg); border:1px solid rgba(255,255,255,.14); border-radius:6px; padding:5px 10px; font-size:12px; }}
  button {{ cursor:pointer; }}
  button.active {{ border-color:var(--cyan); color:var(--cyan); background:rgba(3,247,253,.10); }}
  button.finish {{ border-color:var(--green); color:#0b1a14; background:var(--green); font-weight:700; }}
  button.finish:hover {{ filter:brightness(1.08); }}
  button:hover {{ border-color:var(--fg); }}
  audio {{ width:100%; height:38px; margin-top:8px; }}
  #doneBanner {{ display:none; margin-top:10px; padding:10px 12px; border-radius:8px; background:rgba(24,168,122,.14); border:1px solid rgba(24,168,122,.5); font-size:13px; }}
  #doneBanner b {{ color:var(--green); }}
  #doneBanner .rep {{ color:var(--red); font-weight:700; }}
  .list {{ margin-top:14px; display:flex; flex-direction:column; gap:5px; }}
  .rowWrap {{ border-radius:6px; background:rgba(255,255,255,.025); border-left:3px solid rgba(3,247,253,.3); }}
  .rowWrap.dialogue {{ border-left-color:rgba(253,139,3,.55); }}
  .rowWrap.now {{ background:rgba(3,247,253,.13); border-left-color:var(--cyan); }}
  .rowWrap.now.dialogue {{ background:rgba(253,139,3,.15); border-left-color:var(--orange); }}
  .rowWrap.flagged {{ outline:1px solid rgba(245,166,35,.65); }}
  .row {{ display:grid; grid-template-columns:58px 46px 110px 1fr auto; gap:8px; align-items:baseline; padding:7px 10px; cursor:pointer; font-size:14px; }}
  .ts, .sc {{ font-family:ui-monospace,monospace; font-size:12px; color:var(--muted); }}
  .sp {{ font-family:ui-monospace,monospace; font-size:11px; font-weight:700; color:var(--cyan); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
  .dialogue .sp {{ color:var(--orange); }}
  .flagBtn {{ padding:2px 8px; font-size:11px; opacity:.8; }}
  .rowWrap.flagged .flagBtn {{ opacity:1; border-color:var(--amber); color:var(--amber); background:rgba(245,166,35,.12); }}
  .noteEditor {{ display:none; gap:6px; padding:0 10px 8px 10px; align-items:center; flex-wrap:wrap; }}
  .rowWrap.flagged .noteEditor {{ display:flex; }}
  .noteEditor input {{ flex:1; min-width:220px; background:#15181c; }}
  .statusText {{ font-family:ui-monospace,monospace; font-size:12px; color:var(--muted); }}
  .statusText.ok {{ color:var(--green); }}
  .statusText.err {{ color:var(--red); }}
  .statusText.warn {{ color:var(--amber); }}
</style>
</head>
<body>
  <h1>{title_esc}</h1>
  <div class="sub">{html.escape(data["episode"])} · {len(data["rows"])} líneas · {mm}:{ss:02d} · HTTP 206 Range · <kbd>Espacio</kbd> play/pausa · Guardado en <code>audio/review-flags.json</code></div>
  <div class="bar">
    <div class="modes" id="modes">
      <span id="cur" style="margin-left:auto;order:99;font-family:ui-monospace,monospace;font-size:12px;color:var(--green)">0:00.0</span>
    </div>
    <audio id="aud" controls preload="metadata"></audio>
    <div class="jumps" id="sceneJumps"><span>Escenas:</span></div>
    <div class="jumps" id="termJumps" style="display:none"><span>Acrónimos/términos:</span></div>
    <div class="reviewBar">
      <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
        <span id="countText" class="statusText">0 líneas marcadas</span>
        <span id="saveState" class="statusText">Sin cambios</span>
      </div>
      <div style="display:flex;gap:6px;align-items:center">
        <button id="clearBtn">Limpiar todo</button>
        <button id="finishBtn" class="finish">Finalizar revisión</button>
      </div>
    </div>
    <div id="doneBanner"></div>
  </div>
  <div class="list" id="list"></div>
<script>
const DATA = {payload};
const aud = document.getElementById("aud");
const cur = document.getElementById("cur");
const countText = document.getElementById("countText");
const saveState = document.getElementById("saveState");
const doneBanner = document.getElementById("doneBanner");
const catLabel = Object.fromEntries(DATA.categories.map(c => [c.key, c.label]));
const fmt = s => `${{Math.floor(s/60)}}:${{String(Math.floor(s%60)).padStart(2,"0")}}.${{Math.floor((s%1)*10)}}`;
let pendingSeek = null;

function applySeek(t, autoplay) {{
  const target = Math.max(0, Math.min(t, isFinite(aud.duration) ? aud.duration : t));
  if (aud.readyState >= 1) {{
    aud.currentTime = target;
    if (autoplay) aud.play().catch(() => {{}});
  }} else {{
    pendingSeek = {{ t: target, autoplay }};
    aud.load();
  }}
}}
aud.addEventListener("loadedmetadata", () => {{
  if (pendingSeek) {{
    const p = pendingSeek;
    pendingSeek = null;
    aud.currentTime = Math.max(0, Math.min(p.t, aud.duration || p.t));
    if (p.autoplay) aud.play().catch(() => {{}});
  }}
}});

const modes = document.getElementById("modes");
const trackBtns = [];
function selectTrack(track, keepTime) {{
  const t = keepTime ? aud.currentTime : 0;
  const play = keepTime && !aud.paused;
  aud.src = "/audio/" + encodeURIComponent(track.file);
  trackBtns.forEach(x => x.b.classList.toggle("active", x.id === track.id));
  if (keepTime && t > 0) applySeek(t, play);
}}
DATA.tracks.forEach(tr => {{
  const b = document.createElement("button");
  b.textContent = tr.label;
  b.onclick = () => selectTrack(tr, true);
  modes.appendChild(b);
  trackBtns.push({{ id: tr.id, b }});
}});
selectTrack(DATA.tracks[0], false);

const sceneJumps = document.getElementById("sceneJumps");
DATA.scenes.forEach(sc => {{
  const b = document.createElement("button");
  b.textContent = sc.label;
  b.onclick = () => applySeek(Math.max(0, sc.t - 0.1), true);
  sceneJumps.appendChild(b);
}});

if (DATA.terms.length) {{
  const termJumps = document.getElementById("termJumps");
  termJumps.style.display = "flex";
  DATA.terms.forEach(j => {{
    const b = document.createElement("button");
    b.textContent = j.label;
    b.onclick = () => applySeek(Math.max(0, j.t - 0.15), true);
    termJumps.appendChild(b);
  }});
}}

const flagged = new Map();
(DATA.review.flags || []).forEach(f => flagged.set(f.n, {{ n: f.n, category: f.category || "otro", note: f.note || "" }}));

function renderSummary(review) {{
  const sum = review.summary || {{ total_flags: 0, by_category: {{}}, repeated_patterns: {{}} }};
  const reps = Object.entries(sum.repeated_patterns || {{}});
  countText.textContent = `${{sum.total_flags}} línea(s) marcada(s)` + (reps.length ? ` · ${{"⚠"}} ${{reps.map(([k,v]) => `${{catLabel[k]||k}} ×${{v}}`).join(", ")}}` : "");
  countText.className = "statusText" + (reps.length ? " warn" : "");
  if (review.status === "completed") {{
    doneBanner.style.display = "block";
    const repHtml = reps.length
      ? `<span class="rep">Patrones recurrentes (graves): ${{reps.map(([k,v]) => `${{catLabel[k]||k}} ×${{v}}`).join(", ")}}.</span>`
      : "Sin patrones repetidos.";
    doneBanner.innerHTML = `<b>Revisión finalizada</b> (${{sum.total_flags}} nota(s) guardadas en <code>audio/review-flags.json</code>). ${{repHtml}} Avísame en el chat: <i>"revisa las notas"</i>.`;
  }} else {{
    doneBanner.style.display = "none";
  }}
}}

let saveTimer = null;
async function pushFlags() {{
  saveState.textContent = "Guardando…";
  saveState.className = "statusText";
  try {{
    const res = await fetch("/api/flags", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ flags: [...flagged.values()] }}),
    }});
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    saveState.textContent = "Guardado ✓";
    saveState.className = "statusText ok";
    renderSummary(data);
  }} catch (e) {{
    saveState.textContent = "Error al guardar";
    saveState.className = "statusText err";
  }}
}}
function scheduleSave() {{
  clearTimeout(saveTimer);
  saveTimer = setTimeout(pushFlags, 220);
}}

document.getElementById("finishBtn").onclick = async () => {{
  clearTimeout(saveTimer);
  saveState.textContent = "Cerrando revisión…";
  try {{
    const res = await fetch("/api/finish", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{ flags: [...flagged.values()] }}),
    }});
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    saveState.textContent = "Revisión enviada ✓";
    saveState.className = "statusText ok";
    renderSummary(data);
  }} catch (e) {{
    saveState.textContent = "Error al finalizar";
    saveState.className = "statusText err";
  }}
}};

document.getElementById("clearBtn").onclick = () => {{
  if (!flagged.size) return;
  flagged.clear();
  els.forEach(x => x.wrap.classList.remove("flagged"));
  pushFlags();
}};

const list = document.getElementById("list");
const els = DATA.rows.map(r => {{
  const wrap = document.createElement("div");
  wrap.className = "rowWrap" + (r.voice === "dialogue" ? " dialogue" : "");
  const d = document.createElement("div");
  d.className = "row";

  const editor = document.createElement("div");
  editor.className = "noteEditor";
  const sel = document.createElement("select");
  DATA.categories.forEach(c => {{
    const opt = document.createElement("option");
    opt.value = c.key; opt.textContent = c.label;
    sel.appendChild(opt);
  }});
  const inp = document.createElement("input");
  inp.type = "text";
  inp.placeholder = "Qué escuchaste (ej: corte seco, mala dicción, silencio largo)…";

  const existing = flagged.get(r.n);
  if (existing) {{
    wrap.classList.add("flagged");
    sel.value = existing.category;
    inp.value = existing.note;
  }}

  sel.onchange = () => {{
    const curFlag = flagged.get(r.n) || {{ n: r.n, category: "otro", note: "" }};
    curFlag.category = sel.value;
    flagged.set(r.n, curFlag);
    scheduleSave();
  }};
  inp.oninput = () => {{
    const curFlag = flagged.get(r.n) || {{ n: r.n, category: sel.value, note: "" }};
    curFlag.note = inp.value;
    flagged.set(r.n, curFlag);
    scheduleSave();
  }};
  editor.append(sel, inp);

  const fBtn = document.createElement("button");
  fBtn.className = "flagBtn";
  fBtn.textContent = "⚑";
  fBtn.title = "Marcar línea para corregir";
  fBtn.onclick = ev => {{
    ev.stopPropagation();
    if (flagged.has(r.n)) {{
      flagged.delete(r.n);
      wrap.classList.remove("flagged");
    }} else {{
      flagged.set(r.n, {{ n: r.n, category: sel.value || "diccion", note: inp.value || "" }});
      wrap.classList.add("flagged");
      setTimeout(() => inp.focus(), 20);
    }}
    scheduleSave();
  }};
  const sTs = document.createElement("span"); sTs.className = "ts"; sTs.textContent = fmt(r.start);
  const sSc = document.createElement("span"); sSc.className = "sc"; sSc.textContent = r.scene;
  const sSp = document.createElement("span"); sSp.className = "sp"; sSp.textContent = r.speaker;
  const sTx = document.createElement("span"); sTx.textContent = r.text;
  d.append(sTs, sSc, sSp, sTx, fBtn);
  d.onclick = () => applySeek(Math.max(0, r.start - 0.1), true);
  wrap.append(d, editor);
  list.appendChild(wrap);
  return {{ r, wrap }};
}});

renderSummary(DATA.review);

let activeWrap = null;
aud.addEventListener("timeupdate", () => {{
  const t = aud.currentTime;
  cur.textContent = fmt(t);
  const hit = els.find(x => t >= x.r.start && t <= x.r.end + 0.65);
  if (hit && hit.wrap !== activeWrap) {{
    if (activeWrap) activeWrap.classList.remove("now");
    hit.wrap.classList.add("now");
    activeWrap = hit.wrap;
  }}
}});

document.addEventListener("keydown", ev => {{
  if (ev.code === "Space" && ev.target.tagName !== "TEXTAREA" && ev.target.tagName !== "INPUT" && ev.target.tagName !== "SELECT") {{
    ev.preventDefault();
    if (aud.paused) aud.play().catch(() => {{}});
    else aud.pause();
  }}
}});
</script>
</body>
</html>
"""
    return page.encode("utf-8")


def make_handler(episode_dir: Path, extra_terms: list[str] | None = None):
    audio_dir = (episode_dir / "audio").resolve()

    class AudioReviewHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> dict[str, Any]:
            raw_len = self.headers.get("Content-Length") or "0"
            length = int(raw_len)
            if length < 0 or length > MAX_JSON_BODY:
                raise ValueError("body too large")
            raw = self.rfile.read(length) if length else b"{}"
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("JSON body must be an object")
            return data

        def do_HEAD(self) -> None:  # noqa: N802
            self._serve_get(send_body=False)

        def do_GET(self) -> None:  # noqa: N802
            self._serve_get(send_body=True)

        def do_POST(self) -> None:  # noqa: N802
            path = unquote(urlparse(self.path).path)
            if path not in ("/api/flags", "/api/finish"):
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            try:
                body = self._read_json()
                ep_data = _load_episode_data(episode_dir, extra_terms)
                valid_rows = {r["n"]: r for r in ep_data["rows"]}
                flags = _validate_flag_payload(body.get("flags", []), valid_rows)
                prev = _load_flags(episode_dir)
                state = {
                    "episode": episode_dir.name,
                    "status": "completed" if path == "/api/finish" else "in_progress",
                    "updated_at": prev.get("updated_at"),
                    "finished_at": _utc_now() if path == "/api/finish" else None,
                    "flags": flags,
                }
                saved = _save_flags(episode_dir, state)
                self._send_json(HTTPStatus.OK, saved)
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

        def _serve_get(self, send_body: bool) -> None:
            path = unquote(urlparse(self.path).path)
            if path == "/api/flags":
                self._send_json(HTTPStatus.OK, _load_flags(episode_dir))
                return

            if path in ("/", "/index.html", "/listen.html"):
                body = render_html(_load_episode_data(episode_dir, extra_terms))
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                if send_body:
                    self.wfile.write(body)
                return

            if not path.startswith("/audio/"):
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            rel = path.removeprefix("/audio/")
            target = (audio_dir / rel).resolve()
            if not target.is_file() or audio_dir not in target.parents:
                self.send_error(HTTPStatus.NOT_FOUND)
                return

            total = target.stat().st_size
            parsed = parse_range_header(self.headers.get("Range"), total)
            if parsed == "invalid":
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{total}")
                self.end_headers()
                return

            mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if parsed is None:
                start, end = 0, total - 1
                self.send_response(HTTPStatus.OK)
            else:
                start, end = parsed
                self.send_response(HTTPStatus.PARTIAL_CONTENT)
                self.send_header("Content-Range", f"bytes {start}-{end}/{total}")

            length = end - start + 1
            self.send_header("Content-Type", mime)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(length))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if not send_body:
                return

            try:
                with target.open("rb") as fh:
                    fh.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = fh.read(min(CHUNK_BYTES, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                return

    return AudioReviewHandler


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Serve a Range-capable audio review player for an episode.")
    parser.add_argument("episode_dir", help="Path to episode folder containing audio/timings.json")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--terms", nargs="*", default=[], help="Extra terms to highlight in jump buttons")
    parser.add_argument("--open", action="store_true", help="Open in default browser via xdg-open")
    args = parser.parse_args(argv)

    ep = Path(args.episode_dir).resolve()
    _load_episode_data(ep, args.terms)  # fail fast on missing audio/timings
    server = ThreadingHTTPServer((args.host, args.port), make_handler(ep, args.terms))
    url = f"http://{args.host}:{args.port}/"
    print(f"audio_review serving {ep.name} at {url} (HTTP 206 Range + flags persistence)", flush=True)
    if args.open:
        subprocess.Popen(["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

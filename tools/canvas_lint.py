#!/usr/bin/env python3
"""Deterministic pre-render gate for persistent-canvas episodes.

Checks:
  1. Animation density & pacing  (min_beats_long, min_animations_per_minute, max_seconds_per_beat)
  2. Narration coordination      (line_id exists in --segmented YAML when provided, monotonic at_s,
                                  bounds within duration_s, no dead gaps > max_seconds_per_beat)
  3. Anti-calco guard            (on_screen_text must complement narration, not parrot it:
                                  normalized non-stopword lexical overlap <= max_narration_overlap)
  4. Animation <-> SFX sync      (every sfx_required motion has a matching cue in sfx-cues YAML,
                                  valid in assets/sfx/manifest.json, allowed by animation-map.yaml,
                                  and aligned within sfx_sync_tolerance_s)

Usage:
  python3 tools/canvas_lint.py <channel_id> <canvas_timeline.yaml>
      [--sfx-cues <sfx-cues.yaml>] [--segmented <segmented.yaml>]
      [--duration-s <float>] [--experiment "<reason>"]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ANIM_MAP = ROOT / "assets" / "sfx" / "animation-map.yaml"
DEFAULT_SFX_CATALOG = ROOT / "assets" / "sfx" / "manifest.json"

STOPWORDS = {
    # Spanish
    "de", "la", "el", "en", "y", "a", "los", "las", "un", "una", "unos", "unas",
    "por", "para", "con", "sin", "sobre", "entre", "del", "al", "se", "su", "sus",
    "es", "son", "fue", "eran", "que", "como", "mas", "pero", "si", "no", "lo",
    "le", "les", "me", "te", "nos", "ya", "muy", "este", "esta", "estos", "estas",
    "ese", "esa", "eso", "aqui", "alli", "esto", "cuando", "donde", "porque", "hay",
    "ser", "estar", "esta", "todo", "toda", "todos", "todas", "solo", "cada", "o",
    # English
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "have", "has", "not", "but", "you", "your", "our", "their", "into", "over",
}

# Internal production/scheduling labels that must NEVER appear on viewer-facing canvas text.
FORBIDDEN_INTERNAL_LABELS = re.compile(
    r"\b("
    r"evergreen|pizarra\s+editorial|registro\s+verificado|placeholder|"
    r"tbd|todo|draft|borrador|piloto|pilot|slot"
    r")\b",
    re.IGNORECASE,
)


def _load_yaml(p: Path) -> dict:
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _tokenize(text: str) -> set[str]:
    norm = unicodedata.normalize("NFKD", text.lower())
    ascii_txt = "".join(ch for ch in norm if not unicodedata.combining(ch))
    words = re.findall(r"[a-z0-9]{2,}", ascii_txt)
    return {w for w in words if w not in STOPWORDS}


def _extract_segmented_lines(seg_data: dict | list) -> dict[str, str]:
    """Return {line_id: text} from common segmented YAML shapes."""
    out: dict[str, str] = {}
    items = []
    if isinstance(seg_data, dict):
        items = seg_data.get("lines") or seg_data.get("segments") or []
    elif isinstance(seg_data, list):
        items = seg_data
    for idx, item in enumerate(items, 1):
        if not isinstance(item, dict):
            continue
        lid = str(item.get("id") or item.get("line_id") or f"l{idx:03d}")
        txt = str(item.get("text") or item.get("narration") or "")
        out[lid] = txt
    return out


def lint_canvas(
    channel_id: str,
    timeline_path: Path,
    sfx_cues_path: Path | None = None,
    segmented_path: Path | None = None,
    duration_s: float = 0.0,
    anim_map_path: Path = DEFAULT_ANIM_MAP,
    sfx_catalog_path: Path = DEFAULT_SFX_CATALOG,
) -> tuple[list[str], dict]:
    contract_path = ROOT / "channels" / channel_id / "layout-contract.yaml"
    if not contract_path.exists():
        return [f"missing layout-contract.yaml for channel '{channel_id}'"], {}
    if not timeline_path.exists():
        return [f"missing canvas timeline: {timeline_path}"], {}

    contract = _load_yaml(contract_path)
    crules = contract.get("canvas_rules") or {}
    min_beats = int(crules.get("min_beats_long", 0))
    min_anim_per_min = float(crules.get("min_animations_per_minute", 0.0))
    max_spb = float(crules.get("max_seconds_per_beat", 0.0))
    max_overlap = float(crules.get("max_narration_overlap", 0.55))

    anim_map_data = _load_yaml(anim_map_path) if anim_map_path.exists() else {}
    motions_spec = anim_map_data.get("motions") or {}
    sync_tol = float(crules.get("sfx_sync_tolerance_s", anim_map_data.get("default_sync_tolerance_s", 0.25)))

    sfx_catalog = json.loads(sfx_catalog_path.read_text(encoding="utf-8")) if sfx_catalog_path.exists() else {}

    data = _load_yaml(timeline_path)
    beats = data.get("beats") or []
    eff_duration = float(duration_s or data.get("duration_s") or 0.0)
    violations: list[str] = []

    if not beats:
        return [f"no beats found in {timeline_path}"], {}

    seg_lines: dict[str, str] = {}
    if segmented_path is not None:
        if not segmented_path.exists():
            violations.append(f"segmented file missing: {segmented_path}")
        else:
            seg_lines = _extract_segmented_lines(_load_yaml(segmented_path))

    # Resolve SFX cues (external file preferred; inline `sfx_cues` allowed)
    cues: list[dict] = []
    if sfx_cues_path is not None:
        if not sfx_cues_path.exists():
            violations.append(f"sfx-cues file missing: {sfx_cues_path}")
        else:
            raw_cues = _load_yaml(sfx_cues_path)
            cues = raw_cues.get("cues", []) if isinstance(raw_cues, dict) else (raw_cues or [])
    elif isinstance(data.get("sfx_cues"), list):
        cues = data["sfx_cues"]

    # Validate SFX cue names against manifest
    for idx, cue in enumerate(cues, 1):
        if not isinstance(cue, dict):
            violations.append(f"sfx cue #{idx} must be a mapping")
            continue
        name = cue.get("name")
        if name not in sfx_catalog:
            violations.append(f"sfx cue #{idx}: unknown SFX '{name}' (not in assets/sfx/manifest.json)")

    # Beat pacing, narration coordination, anti-calco, and animation collection
    prev_at = -1.0
    all_anims: list[tuple[str, dict]] = []

    for i, beat in enumerate(beats, 1):
        bid = str(beat.get("id") or f"b{i:02d}")
        at_s = beat.get("at_s")
        if not isinstance(at_s, (int, float)) or isinstance(at_s, bool) or at_s < 0:
            violations.append(f"beat '{bid}': invalid or missing 'at_s' ({at_s!r})")
            continue
        at_s = float(at_s)
        if at_s < prev_at:
            violations.append(f"beat '{bid}': at_s={at_s:.2f}s goes backwards (< previous {prev_at:.2f}s)")
        if eff_duration > 0 and at_s > eff_duration:
            violations.append(f"beat '{bid}': at_s={at_s:.2f}s exceeds episode duration_s={eff_duration:.2f}s")
        if max_spb > 0 and prev_at >= 0 and (at_s - prev_at) > max_spb:
            violations.append(
                f"beat '{bid}': gap {at_s - prev_at:.1f}s from previous beat > max_seconds_per_beat ({max_spb:.1f}s)"
            )
        prev_at = at_s

        # Narration anchor check
        line_id = beat.get("line_id")
        narr_text = str(beat.get("narration_text") or "")
        if seg_lines:
            if not line_id:
                violations.append(f"beat '{bid}': missing 'line_id' (required when --segmented is provided)")
            elif str(line_id) not in seg_lines:
                violations.append(f"beat '{bid}': line_id '{line_id}' not found in segmented script")
            elif not narr_text:
                narr_text = seg_lines[str(line_id)]

        # Anti-slop: block internal production/scheduling labels on viewer-facing text
        screen_text = str(beat.get("on_screen_text") or "").strip()
        if screen_text:
            m_internal = FORBIDDEN_INTERNAL_LABELS.search(screen_text)
            if m_internal:
                violations.append(
                    f"beat '{bid}': on_screen_text leaks internal label '{m_internal.group(0)}' "
                    f"(viewer-facing canvas text must be editorial copy, never production metadata)"
                )

        # Anti-calco: screen text must not parrot narration
        if screen_text and narr_text:
            s_toks = _tokenize(screen_text)
            n_toks = _tokenize(narr_text)
            if len(s_toks) >= 3 and n_toks:
                overlap = len(s_toks & n_toks) / len(s_toks)
                if overlap > max_overlap:
                    violations.append(
                        f"beat '{bid}': on_screen_text parrots narration "
                        f"(lexical overlap {overlap:.2f} > max {max_overlap:.2f}; "
                        f"show labels/metrics/diagrams instead of repeating the voice)"
                    )

        # Collect animations on this beat
        for anim in (beat.get("animations") or []):
            if not isinstance(anim, dict):
                violations.append(f"beat '{bid}': animation entry must be a mapping")
                continue
            all_anims.append((bid, anim))

    # Tail gap check against duration_s
    if max_spb > 0 and eff_duration > 0 and prev_at >= 0 and (eff_duration - prev_at) > max_spb:
        violations.append(
            f"tail gap {eff_duration - prev_at:.1f}s after last beat > max_seconds_per_beat ({max_spb:.1f}s)"
        )

    # Minimum beat count
    if min_beats > 0 and len(beats) < min_beats:
        violations.append(f"beat count {len(beats)} < min_beats_long ({min_beats})")

    # Minimum animations per minute
    if min_anim_per_min > 0 and eff_duration > 0:
        apm = len(all_anims) / (eff_duration / 60.0)
        if apm < min_anim_per_min:
            violations.append(
                f"animation density {apm:.2f}/min ({len(all_anims)} anims in {eff_duration:.0f}s) "
                f"< min_animations_per_minute ({min_anim_per_min:.2f}/min)"
            )

    # Animation <-> SFX compatibility & frame sync
    synced_sfx = 0
    for idx, (bid, anim) in enumerate(all_anims, 1):
        motion = str(anim.get("motion") or "").strip()
        a_at = anim.get("at_s")
        if motion not in motions_spec:
            violations.append(f"beat '{bid}' anim #{idx}: unknown motion '{motion}' (not in animation-map.yaml)")
            continue
        if not isinstance(a_at, (int, float)) or isinstance(a_at, bool) or a_at < 0:
            violations.append(f"beat '{bid}' anim #{idx} ({motion}): invalid 'at_s' ({a_at!r})")
            continue
        a_at = float(a_at)
        spec = motions_spec[motion]
        sfx_req = bool(anim.get("sfx_required", spec.get("sfx_required", False)))
        allowed = set(spec.get("allowed_sfx") or [])
        anchor_mode = spec.get("anchor_mode", "effective_start")

        if not sfx_req:
            continue

        # Find closest matching cue within tolerance
        best_match = None
        wrong_name_near = None
        for cue in cues:
            if not isinstance(cue, dict):
                continue
            c_name = cue.get("name")
            c_at = cue.get("at_s")
            if not isinstance(c_at, (int, float)) or isinstance(c_at, bool):
                continue
            c_off = float(cue.get("offset_s", 0.0) or 0.0)
            c_anchor = float(c_at) if anchor_mode == "cue_at_s" else (float(c_at) + c_off)
            delta = abs(c_anchor - a_at)
            if delta <= sync_tol:
                if c_name in allowed:
                    best_match = (c_name, delta)
                    break
                wrong_name_near = (c_name, delta)

        if best_match is not None:
            synced_sfx += 1
        elif wrong_name_near is not None:
            violations.append(
                f"beat '{bid}' anim #{idx} ({motion} @ {a_at:.2f}s): nearby SFX '{wrong_name_near[0]}' "
                f"is incompatible (allowed: {sorted(allowed)})"
            )
        else:
            violations.append(
                f"beat '{bid}' anim #{idx} ({motion} @ {a_at:.2f}s): missing synced SFX cue "
                f"within ±{sync_tol:.2f}s (allowed: {sorted(allowed)})"
            )

    stats = {
        "beats": len(beats),
        "animations": len(all_anims),
        "sfx_cues": len(cues),
        "synced_sfx": synced_sfx,
        "duration_s": eff_duration,
    }
    return violations, stats


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic persistent-canvas lint gate.")
    ap.add_argument("channel_id")
    ap.add_argument("canvas_timeline_yaml")
    ap.add_argument("--sfx-cues", default="", help="Optional external sfx-cues YAML path")
    ap.add_argument("--segmented", default="", help="Optional segmented script YAML for line_id/narration checks")
    ap.add_argument("--duration-s", type=float, default=0.0, help="Target episode duration in seconds")
    ap.add_argument("--experiment", default="", help="Explicit override reason (still logs violations)")
    args = ap.parse_args()

    violations, stats = lint_canvas(
        channel_id=args.channel_id,
        timeline_path=Path(args.canvas_timeline_yaml).resolve(),
        sfx_cues_path=Path(args.sfx_cues).resolve() if args.sfx_cues else None,
        segmented_path=Path(args.segmented).resolve() if args.segmented else None,
        duration_s=args.duration_s,
    )

    if violations and not args.experiment.strip():
        print(f"FAIL canvas_lint ({args.channel_id}): {len(violations)} violation(s)")
        for v in violations:
            print(f"  - {v}")
        return 1

    if violations and args.experiment.strip():
        print(f"WARN canvas_lint ({args.channel_id}): OVERRIDDEN (--experiment: {args.experiment.strip()})")
        for v in violations:
            print(f"  - {v}")
        return 0

    print(
        f"OK canvas_lint ({args.channel_id}): "
        f"{stats['beats']} beats, {stats['animations']} anims, "
        f"{stats['synced_sfx']} synced SFX / {stats['sfx_cues']} cues"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

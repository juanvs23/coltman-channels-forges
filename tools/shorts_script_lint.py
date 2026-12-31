#!/usr/bin/env python3
"""Deterministic linter for derived episode Short scripts (`shorts-scripts.yaml`).

Validates:
  - Exactly `expected` (default 3) self-contained micro-arc Shorts derived from the long script
  - Each Short declares `id`, `source_act`, `title`, `duration_target_s`,
    `hook_0_2s`, `body_2_80s`, `payoff_80_84s`, `pointer_84_88s`, and `visual_profile`
  - Uniqueness of titles and hooks across Shorts
  - Universal duration window derived dynamically from `workers/platforms.yaml`
    for all target platforms (so adding new platforms never requires editing this linter)
  - Vertical `9:16` visual profile + `endcard_last_s` check

Usage:
  python3 tools/shorts_script_lint.py <shorts-scripts.yaml> [--expected 3]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS_YAML = ROOT / "workers" / "platforms.yaml"

REQUIRED_SHORT_KEYS = (
    "id",
    "source_act",
    "title",
    "duration_target_s",
    "hook_0_2s",
    "body_2_80s",
    "payoff_80_84s",
    "pointer_84_88s",
    "visual_profile",
)


def load_platform_bounds(target_platforms: list[str]) -> tuple[float, float, list[str]]:
    if not PLATFORMS_YAML.exists():
        return 60.0, 90.0, []
    data = yaml.safe_load(PLATFORMS_YAML.read_text(encoding="utf-8")) or {}
    registry = data.get("platforms") or {}
    lo = 0.0
    hi = 9999.0
    unknown: list[str] = []
    for pid in target_platforms:
        meta = registry.get(pid)
        if not meta:
            unknown.append(pid)
            continue
        if meta.get("min_short_s"):
            lo = max(lo, float(meta["min_short_s"]) + 0.1)
        if meta.get("max_short_s"):
            hi = min(hi, float(meta["max_short_s"]))
    return lo, hi, unknown


def main() -> int:
    ap = argparse.ArgumentParser(description="Lint derived Short scripts against platform registry.")
    ap.add_argument("shorts_yaml")
    ap.add_argument("--expected", type=int, default=3)
    args = ap.parse_args()

    path = Path(args.shorts_yaml).resolve()
    if not path.exists():
        raise SystemExit(f"FAIL: missing {path}")

    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    errors: list[str] = []

    target_platforms = list(doc.get("target_platforms") or [])
    if not target_platforms:
        errors.append("missing non-empty 'target_platforms' list")
    lo_s, hi_s, unknown = load_platform_bounds(target_platforms)
    for pid in unknown:
        errors.append(f"unknown platform '{pid}' (not declared in workers/platforms.yaml)")

    shorts = doc.get("shorts") or []
    if len(shorts) < args.expected:
        errors.append(f"shorts count {len(shorts)} < expected {args.expected}")

    seen_ids: set[str] = set()
    seen_titles: set[str] = set()
    seen_hooks: set[str] = set()

    for idx, s in enumerate(shorts, 1):
        label = s.get("id") or f"short[{idx}]"
        for k in REQUIRED_SHORT_KEYS:
            val = s.get(k)
            if val is None or (isinstance(val, str) and not val.strip()):
                errors.append(f"{label}: missing/empty '{k}'")

        sid = str(s.get("id") or "").strip()
        if sid:
            if sid in seen_ids:
                errors.append(f"{label}: duplicate id '{sid}'")
            seen_ids.add(sid)

        title = str(s.get("title") or "").strip().lower()
        if title:
            if title in seen_titles:
                errors.append(f"{label}: duplicate title")
            seen_titles.add(title)

        hook = str(s.get("hook_0_2s") or "").strip().lower()
        if hook:
            if hook in seen_hooks:
                errors.append(f"{label}: duplicate hook_0_2s")
            seen_hooks.add(hook)

        dur = s.get("duration_target_s")
        if dur is not None:
            try:
                dur_f = float(dur)
            except Exception:
                errors.append(f"{label}: invalid duration_target_s={dur}")
                dur_f = -1.0
            if dur_f >= 0 and (dur_f < lo_s or dur_f > hi_s):
                errors.append(
                    f"{label}: duration_target_s={dur_f} outside active platform window [{lo_s:.1f}, {hi_s:.1f}]s"
                )

        vp = s.get("visual_profile") or {}
        if isinstance(vp, dict):
            if str(vp.get("aspect") or "") != "9:16":
                errors.append(f"{label}: visual_profile.aspect must be '9:16'")
            if float(vp.get("endcard_last_s") or 0) <= 0:
                errors.append(f"{label}: visual_profile.endcard_last_s must be > 0")
        else:
            errors.append(f"{label}: visual_profile must be a mapping")

    if errors:
        print(f"FAIL shorts_script_lint ({path.name}): {len(errors)} error(s)")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(
        f"PASS shorts_script_lint ({path.name}): {len(shorts)} Shorts valid "
        f"| platforms={target_platforms} | window=[{lo_s:.1f}, {hi_s:.1f}]s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

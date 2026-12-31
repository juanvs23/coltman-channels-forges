#!/usr/bin/env python3
"""Deterministic channel foundation checklist & next-step reporter.

Answers: "What is done, what is missing, and what is the exact next step?"
Reads real files on disk — never guesses, never modifies anything.
Respects `status: inactive` in profile.yaml (hidden by default; pass --all to inspect).

Usage:
  python3 tools/channel_status.py                  # summary of ACTIVE channels only
  python3 tools/channel_status.py --all            # summary including inactive channels
  python3 tools/channel_status.py <channel_id>     # full checklist for one channel
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def check_item(label: str, ok: bool, detail: str = "", kind: str = "MISSING") -> tuple[str, str, str]:
    return ("OK" if ok else kind), label, detail


def _load_yaml(p: Path) -> dict:
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def _is_inactive(prof: dict) -> bool:
    return str(prof.get("status", "active")).strip().lower() in {"inactive", "paused", "archived"}


def evaluate_channel(cid: str) -> tuple[bool, list[tuple[str, str, str]]]:
    ch = ROOT / "channels" / cid
    prof = _load_yaml(ch / "profile.yaml")
    contract = _load_yaml(ch / "layout-contract.yaml")
    inactive = _is_inactive(prof)
    items: list[tuple[str, str, str]] = []

    items.append(check_item(
        "profile.yaml", (ch / "profile.yaml").exists(),
        f"style={(prof.get('image') or {}).get('default_style', '?')}, dur={((prof.get('format') or {}).get('duration_range_min') or ['?'])[0]} min",
    ))
    items.append(check_item("voice-register.md (Layer 3 oral)", (ch / "voice-register.md").exists(),
                            "create from channel identity + post-prologue intro rule"))
    items.append(check_item("visual-register.md (Layer 3 visual)", (ch / "visual-register.md").exists(),
                            "define palette, mood, host traits & engine rules"))
    items.append(check_item("layout-contract.yaml (hard gates)", (ch / "layout-contract.yaml").exists(),
                            "define min_plates_long, max_seconds_per_plate, host_assets, shorts"))

    brand_yaml = ch / "branding" / "brand.yaml"
    fonts_dir = ch / "branding" / "fonts"
    logos_dir = ch / "branding" / "logos"
    alt_brand_dir = ch / "assets" / "branding"
    items.append(check_item("branding/brand.yaml", brand_yaml.exists()))
    woff_count = len(list(fonts_dir.glob("*.woff2"))) if fonts_dir.exists() else 0
    items.append(check_item("branding/fonts/*.woff2", woff_count > 0, f"{woff_count} font(s)"))
    logo_count = (len(list(logos_dir.glob("*.*"))) if logos_dir.exists() else 0) + (
        len(list(alt_brand_dir.glob("*.*"))) if alt_brand_dir.exists() else 0
    )
    items.append(check_item("branding/logos/ (or assets/branding/)", logo_count > 0, f"{logo_count} asset(s)"))

    yt_files = []
    for base_d in (ch / "branding", alt_brand_dir):
        if base_d.exists():
            yt_files += list(base_d.rglob("*avatar*.*")) + list(base_d.rglob("*banner*.*"))
    items.append(check_item("branding avatar/banner assets", len(yt_files) > 0,
                            f"{len(yt_files)} file(s) — manual Studio upload for avatar/watermark", kind="WAIT-USER"))

    tdir = ch / "templates" / "components"
    items.append(check_item("templates/components/tokens.css", (tdir / "tokens.css").exists()))
    items.append(check_item("templates/components/components.css", (tdir / "components.css").exists()))
    has_preview = (tdir / "kit-preview.html").exists() or (tdir / "preview.html").exists()
    items.append(check_item("templates/components/kit-preview.html (or preview.html)", has_preview,
                            "floating play/pause kit preview for operator approval"))

    # Fixed slot #15 across every channel (OK if no host required, or OK if all host assets exist)
    host_assets = contract.get("host_assets", [])
    if contract.get("rules", {}).get("require_host_in_episode"):
        missing_h = [h for h in host_assets if not (ROOT / h).exists()]
        items.append(check_item("host_assets (declared in contract)", bool(host_assets) and not missing_h,
                                f"{len(host_assets)} asset(s)" if not missing_h else f"missing: {missing_h}"))
    else:
        items.append(check_item("host_assets (optional)", True, "N/A — no recurring host required"))

    # Staging contract keys (nullable/false explicitly allowed — must be declared at foundation)
    has_ht = "host_traits" in contract
    ht_val = contract.get("host_traits")
    items.append(check_item(
        "layout-contract host_traits (str|null)", has_ht,
        "locked" if ht_val else ("null (explicit)" if has_ht else "declare host_traits: <str|null>"),
    ))
    rules = contract.get("rules") or {}
    has_rf = "require_faction" in rules and isinstance(rules.get("require_faction"), bool)
    items.append(check_item(
        "layout-contract rules.require_faction (bool)", has_rf,
        f"{rules.get('require_faction')}" if has_rf else "declare rules.require_faction: true|false",
    ))

    voice_name = (prof.get("narrator") or {}).get("voice", "")
    slugs_yaml = _load_yaml(ROOT / "workers" / "voice-slugs.yaml")
    slug_map = slugs_yaml.get("slugs", slugs_yaml) if isinstance(slugs_yaml, dict) else {}
    voice_ok = bool(voice_name) and any(voice_name in str(k) for k in slug_map.keys())
    items.append(check_item(f"voice slug '{voice_name}' in workers/voice-slugs.yaml", voice_ok,
                            "run voice-screen + human audition before registering", kind="WAIT-USER"))

    acc_path = ROOT / "tools" / "youtube-multi" / "config" / "accounts.json"
    acc_ok = False
    if acc_path.exists():
        acc_data = json.loads(acc_path.read_text(encoding="utf-8"))
        accs = acc_data.get("accounts", acc_data)
        acc_ok = cid in accs if isinstance(accs, dict) else any(a.get("name") == cid for a in accs)
    tok_dir = ROOT / "tools" / "youtube-multi" / "config" / "tokens"
    tok_ok = (tok_dir / f"{cid}_upload.json").exists() or (tok_dir / f"{cid}.json").exists()
    items.append(check_item("YouTube account in accounts.json", acc_ok, kind="WAIT-USER"))
    items.append(check_item(f"YouTube OAuth token ({cid}_upload.json)", tok_ok, kind="WAIT-USER"))

    # 7. Publication schedule & episode backlog (part of channel foundation)
    sched = ((prof.get("publication") or {}).get("schedule")) or {}
    sched_ok = bool(sched.get("days")) and bool(sched.get("slots")) and bool(sched.get("timezone"))
    items.append(check_item(
        "publication.schedule (days/slots/tz)", sched_ok,
        f"days={sched.get('days')} slots={sched.get('slots')} tz={sched.get('timezone')}" if sched_ok else "declare in profile.yaml",
    ))
    backlog_path = ch / "backlog.yaml"
    b_count = len((_load_yaml(backlog_path).get("items") or [])) if backlog_path.exists() else 0
    items.append(check_item("backlog.yaml (future episode queue)", backlog_path.exists(), f"{b_count} idea(s)"))

    return inactive, items


def main() -> int:
    args = sys.argv[1:]
    if not args or args == ["--active"] or args == ["--all"]:
        show_all = "--all" in args
        cids = sorted(
            d.name for d in (ROOT / "channels").iterdir()
            if d.is_dir() and (d / "profile.yaml").exists()
        )
        hidden = []
        print(f"{'CHANNEL':22s} {'STATUS':10s} {'SCORE':8s} NEXT STEP")
        print("-" * 80)
        for cid in cids:
            inactive, items = evaluate_channel(cid)
            if inactive and not show_all:
                hidden.append(cid)
                continue
            done = sum(1 for s, _, _ in items if s == "OK")
            nxt = next((lbl for s, lbl, _ in items if s != "OK"), "READY")
            st = "INACTIVE" if inactive else "ACTIVE"
            print(f"{cid:22s} {st:10s} {done:2d}/{len(items):<5d} {nxt}")
        if hidden:
            print("-" * 80)
            print(f"Inactive (hidden): {', '.join(hidden)}  (--all to inspect)")
        return 0

    cid = args[0]
    ch = ROOT / "channels" / cid
    if not ch.exists():
        print(f"MISSING channel folder: {ch}")
        print(f"NEXT: create channels/{cid}/profile.yaml from channels/profile.guide.yaml")
        return 1

    inactive, items = evaluate_channel(cid)
    done = sum(1 for s, _, _ in items if s == "OK")
    tag = " [INACTIVE]" if inactive else ""
    print(f"CHANNEL FOUNDATION STATUS: {cid}{tag} ({done}/{len(items)} OK)")
    print("-" * 68)
    first_missing = None
    for s, label, detail in items:
        extra = f" — {detail}" if detail else ""
        print(f"  [{s:9s}] {label}{extra}")
        if s != "OK" and first_missing is None:
            first_missing = (s, label, detail)
    print("-" * 68)
    if inactive:
        print("INACTIVE: channel is paused in profile.yaml (`status: inactive`). Do not produce until reactivated.")
        return 0
    if first_missing:
        s, label, detail = first_missing
        print(f"NEXT STEP ({s}): {label}" + (f" ({detail})" if detail else ""))
        return 1
    print("READY: channel foundation is complete. Proceed to episode gate (topic -> publish_at -> FableCut).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

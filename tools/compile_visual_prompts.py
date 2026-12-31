#!/usr/bin/env python3
"""4-layer visual prompt compiler with Staging Layer support (engine-agnostic).

Layers (highest to lowest authority):
  1. Channel contract  (channels/<id>/layout-contract.yaml)  — prohibitions, min plates, host requirement
  2. Style catalog     (catalogs/styles/<style>.yaml)        — immutable prompt + anchor unless --experiment
  3. Visual register   (channels/<id>/visual-register.md)    — channel palette, mood, recurring host traits
  4. Staging & shots   (<breakdown.yaml> or <shots.yaml>)    — cast/locations/props or presenters/boards + shots

Staging models (derived from profile.yaml `image.visual_model`):
  - persistent-scene  -> dramatic-stage    (cast, locations, props, scenes with on_stage & voice_mode)
  - persistent-canvas -> persistent-canvas (presenters, boards/canvases, beats with presenter_on_screen)

Hard anti-leak rule:
  `host_assets` are NEVER attached to a shot unless the host is explicitly on screen
  (`host: true`, a host ID inside `on_stage`, or `presenter_on_screen` truthy/matching).
  Non-host shots without their own character `ref` emit `reference_image: null` and
  `generation_mode: "t2i"`.

Usage:
  python3 tools/compile_visual_prompts.py <channel_id> <episode_dir> <shots_or_breakdown.yaml> \
      [--duration-s <float>] [--style <catalog_style> --experiment "<reason>"]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

HARD_NEGATIVES = (
    "no text, no captions, no letters, no watermark, no corner signatures, "
    "no logos, no UI chrome"
)


def load_style(style_name: str) -> dict:
    p = ROOT / "catalogs" / "styles" / f"{style_name}.yaml"
    if not p.exists():
        raise SystemExit(f"REFUSE: unknown catalog style '{style_name}' ({p} missing)")
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    if not data.get("prompt"):
        raise SystemExit(f"REFUSE: style '{style_name}' has empty prompt")
    return data


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile 4-layer visual prompts for an episode.")
    ap.add_argument("channel_id")
    ap.add_argument("episode_dir")
    ap.add_argument("shots_yaml")
    ap.add_argument("--duration-s", type=float, default=0.0,
                    help="Target episode duration in seconds (for max_seconds_per_plate check)")
    ap.add_argument("--style", default="",
                    help="Experimental style override (requires --experiment)")
    ap.add_argument("--experiment", default="",
                    help="Mandatory reason when overriding default style or contract gates")
    args = ap.parse_args()

    ch_dir = ROOT / "channels" / args.channel_id
    ep_dir = Path(args.episode_dir).resolve()
    shots_path = Path(args.shots_yaml).resolve()

    contract_path = ch_dir / "layout-contract.yaml"
    profile_path = ch_dir / "profile.yaml"
    if not contract_path.exists():
        raise SystemExit(f"FAIL: missing {contract_path}")
    if not profile_path.exists():
        raise SystemExit(f"FAIL: missing {profile_path}")
    if not shots_path.exists():
        raise SystemExit(f"FAIL: missing {shots_path}")

    contract = yaml.safe_load(contract_path.read_text(encoding="utf-8")) or {}
    profile = yaml.safe_load(profile_path.read_text(encoding="utf-8")) or {}
    rules = contract.get("rules", {})

    base_style = (
        contract.get("default_style")
        or (profile.get("image") or {}).get("default_style")
        or ""
    )
    if not base_style:
        raise SystemExit("FAIL: no default_style declared in layout-contract.yaml or profile.yaml")

    experiment = None
    active_style = base_style
    if args.style and args.style != base_style:
        if not args.experiment.strip():
            raise SystemExit(
                f"REFUSE: overriding default_style '{base_style}' -> '{args.style}' requires --experiment \"<reason>\""
            )
        active_style = args.style
        experiment = {
            "overridden_layer": "style_catalog",
            "default_value": base_style,
            "value": active_style,
            "reason": args.experiment.strip(),
            "date": dt.date.today().isoformat(),
        }
    elif args.experiment.strip():
        experiment = {
            "overridden_layer": "contract_gate",
            "reason": args.experiment.strip(),
            "date": dt.date.today().isoformat(),
        }

    style_data = load_style(active_style)
    palette = contract.get("palette", {})
    palette_str = ", ".join(f"{k} {v}" for k, v in palette.items()) if palette else ""
    host_assets = contract.get("host_assets", [])
    host_asset_set = {str(h).strip() for h in host_assets if str(h).strip()}
    contract_host_traits = contract.get("host_traits")
    if isinstance(contract_host_traits, str):
        contract_host_traits = " ".join(contract_host_traits.split()) or None
    else:
        contract_host_traits = None
    require_faction = bool(rules.get("require_faction", False))
    style_ref = contract.get("style_ref") or None
    if style_ref and str(style_ref).strip() in host_asset_set:
        raise SystemExit(
            f"REFUSE: layout-contract style_ref '{style_ref}' cannot be a host portrait from host_assets"
        )

    visual_model = (profile.get("image") or {}).get("visual_model") or "persistent-scene"
    staging_model = "persistent-canvas" if visual_model == "persistent-canvas" else "dramatic-stage"

    raw_data = yaml.safe_load(shots_path.read_text(encoding="utf-8"))
    if isinstance(raw_data, dict):
        shots = raw_data.get("shots") or raw_data.get("beats") or []
        cast = raw_data.get("cast") or raw_data.get("presenters") or {}
        locations = raw_data.get("locations") or raw_data.get("boards") or {}
        props = raw_data.get("props") or {}
        scenes_list = raw_data.get("scenes") or []
    else:
        shots = raw_data or []
        cast, locations, props, scenes_list = {}, {}, {}, []

    scenes_by_id = {
        str(sc["id"]): sc for sc in scenes_list if isinstance(sc, dict) and sc.get("id")
    }
    host_ids = {
        str(cid) for cid, meta in cast.items()
        if isinstance(meta, dict) and meta.get("kind") in {"host", "presenter"}
    }

    if not shots:
        raise SystemExit(f"FAIL: no shots/beats found in {shots_path}")

    def _shot_is_host(s: dict) -> tuple[bool, str | None]:
        if s.get("host") is True:
            return True, None
        pres = s.get("presenter_on_screen")
        if pres is True:
            return True, None
        if isinstance(pres, str) and pres.strip():
            return True, pres.strip()
        sc = scenes_by_id.get(str(s.get("scene", "")), {})
        on_stage = s.get("on_stage")
        if on_stage is None:
            on_stage = sc.get("on_stage") or []
        if isinstance(on_stage, str):
            on_stage = [on_stage]
        for cid in on_stage:
            if str(cid) in host_ids:
                return True, str(cid)
        return False, None

    # Gate 1: Minimum plate budget (count + max seconds per plate)
    violations: list[str] = []
    min_plates = int(rules.get("min_plates_long", 0))
    max_spp = float(rules.get("max_seconds_per_plate", 0.0))
    required_by_dur = math.ceil(args.duration_s / max_spp) if (args.duration_s > 0 and max_spp > 0) else 0
    effective_min = max(min_plates, required_by_dur)
    if effective_min and len(shots) < effective_min:
        violations.append(
            f"plate count {len(shots)} < required minimum {effective_min} "
            f"(min_plates_long={min_plates}, duration_gate={required_by_dur})"
        )

    # Gate 2: Recurring host presence (supports require_all_hosts for multi-host channels)
    host_shots = [s for s in shots if _shot_is_host(s)[0]]
    if rules.get("require_host_in_episode") and not host_shots:
        violations.append(
            "require_host_in_episode=true, but zero shots/beats put the host on screen "
            "(set host: true, presenter_on_screen: true/<id>, or include host ID in on_stage)"
        )
    if rules.get("require_all_hosts", False) and host_assets:
        used_host_basenames: set[str] = set()
        for s in host_shots:
            _, exp_hid = _shot_is_host(s)
            if exp_hid and exp_hid in cast and isinstance(cast[exp_hid], dict) and cast[exp_hid].get("ref"):
                used_host_basenames.add(Path(str(cast[exp_hid]["ref"])).name)
            if s.get("reference_image"):
                used_host_basenames.add(Path(str(s["reference_image"])).name)
        expected_basenames = [Path(str(h)).name for h in host_assets]
        missing_hosts = [bn for bn in expected_basenames if bn not in used_host_basenames]
        if missing_hosts:
            violations.append(
                f"require_all_hosts=true, missing presenter(s) in breakdown: {missing_hosts}"
            )

    if violations and not experiment:
        print(f"FAIL compile_visual_prompts ({args.channel_id} / {ep_dir.name}):")
        for v in violations:
            print(f"  - {v}")
        print("Fix the shot list, or pass --experiment \"<reason>\" for an explicit logged override.")
        return 1

    style_prompt = " ".join(str(style_data.get("prompt", "")).split())
    anchor = " ".join(str(style_data.get("anchor", "")).split())
    neg = " ".join(str(style_data.get("negative_prompt", "")).split())
    full_neg = f"{neg}, {HARD_NEGATIVES}" if neg else HARD_NEGATIVES

    compiled = []
    for i, s in enumerate(shots, 1):
        sid = s.get("id") or f"g{i:02d}"
        scene = str(s.get("scene", ""))
        sc_meta = scenes_by_id.get(scene, {})
        shot_desc = " ".join(str(s.get("shot") or s.get("visual_action") or "").split())
        if not shot_desc:
            raise SystemExit(f"FAIL: shot '{sid}' has empty 'shot'/'visual_action' description")

        is_host, explicit_host_id = _shot_is_host(s)
        on_stage = s.get("on_stage")
        if on_stage is None:
            on_stage = sc_meta.get("on_stage") or []
        if isinstance(on_stage, str):
            on_stage = [on_stage]
        on_stage = [str(cid) for cid in on_stage]

        voice_mode = str(s.get("voice_mode") or sc_meta.get("voice_mode") or ("on_camera" if is_host else "vo"))

        # Resolve character traits & reference image STRICTLY from staging
        ref_image: str | None = None
        char_traits: list[str] = []
        if is_host:
            if explicit_host_id and explicit_host_id in cast:
                meta = cast[explicit_host_id] or {}
                ref_image = meta.get("ref") or (host_assets[0] if host_assets else None)
                traits_val = contract_host_traits or meta.get("traits")
                if traits_val:
                    char_traits.append(f"{explicit_host_id}: {traits_val}")
            else:
                if host_assets:
                    ref_image = host_assets[0]
                if contract_host_traits:
                    char_traits.append(f"host: {contract_host_traits}")
        else:
            # Non-host shot: only attach an explicit character ref (never host_assets!)
            char_ids = list(on_stage)
            if s.get("character"):
                cid = str(s["character"])
                if cid not in char_ids:
                    char_ids.append(cid)
            for cid in char_ids:
                meta = cast.get(cid)
                if not isinstance(meta, dict):
                    continue
                if require_faction and meta.get("kind") == "character" and "faction" not in meta:
                    raise SystemExit(
                        f"REFUSE: character '{cid}' in cast is missing 'faction' key "
                        f"(layout-contract require_faction=true). Set faction name or explicit 'faction: null'."
                    )
                fidelity = meta.get("fidelity")
                era_context = str(meta.get("era_context") or "").strip()
                if fidelity is not None:
                    if str(fidelity) not in {"canon", "partial", "era_social"}:
                        raise SystemExit(
                            f"REFUSE: character '{cid}' has invalid fidelity='{fidelity}' "
                            "(allowed: canon, partial, era_social)"
                        )
                    if str(fidelity) in {"partial", "era_social"} and not era_context:
                        raise SystemExit(
                            f"REFUSE: character '{cid}' has fidelity='{fidelity}' without 'era_context' "
                            "(specify region, era, social role/rank, or faction aesthetic)"
                        )
                bits: list[str] = []
                if fidelity:
                    bits.append(f"visual fidelity: {fidelity}")
                if meta.get("faction"):
                    bits.append(f"faction: {meta['faction']}")
                if era_context:
                    bits.append(f"era/social context: {era_context}")
                if meta.get("traits"):
                    bits.append(str(meta["traits"]))
                if bits:
                    char_traits.append(f"{cid}: " + ", ".join(bits))
                if not ref_image and meta.get("ref"):
                    ref_image = str(meta["ref"])

        # Explicit per-shot ref override (still checked by anti-leak guard)
        if s.get("reference_image"):
            ref_image = str(s["reference_image"])

        # HARD ANTI-LEAK GUARD: host_assets must NEVER leak into non-host shots
        if not is_host and ref_image and str(ref_image).strip() in host_asset_set:
            raise SystemExit(
                f"REFUSE: shot '{sid}' is non-host (on_stage={on_stage}) but resolved "
                f"reference_image='{ref_image}' from host_assets. Remove host portrait "
                "or explicitly place the host on screen."
            )

        # Resolve location/board and props
        loc_id = s.get("location") or s.get("board") or sc_meta.get("location") or sc_meta.get("board")
        loc_desc = locations.get(loc_id, "") if loc_id else ""
        prop_ids = s.get("props") or sc_meta.get("props") or []
        if isinstance(prop_ids, str):
            prop_ids = [prop_ids]
        prop_descs = [str(props[pid]) for pid in prop_ids if pid in props]

        # Build prompt
        parts = [shot_desc]
        if char_traits:
            parts.append("characters: " + "; ".join(char_traits))
        if loc_desc:
            parts.append(f"setting: {loc_desc}")
        if prop_descs:
            parts.append("props: " + ", ".join(prop_descs))
        parts.append(style_prompt)
        if palette_str:
            parts.append(f"brand palette: {palette_str}")
        if is_host and ref_image:
            parts.append(f"recurring host reference: {ref_image}")
        elif ref_image:
            parts.append(f"character reference: {ref_image}")
        if anchor:
            parts.append(anchor)
        parts.append(HARD_NEGATIVES)

        gen_mode = "i2i" if ref_image else "t2i"
        compiled.append({
            "id": sid,
            "scene": scene,
            "host": is_host,
            "on_stage": on_stage,
            "voice_mode": voice_mode,
            "reference_image": ref_image,
            "generation_mode": gen_mode,
            "prompt": ". ".join(parts),
            "negative_prompt": full_neg,
        })

    out_dir = ep_dir / "assets" / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "compiled-prompts.json"
    payload = {
        "channel": args.channel_id,
        "episode": ep_dir.name,
        "staging_model": staging_model,
        "default_style": base_style,
        "style": active_style,
        "style_ref": style_ref,
        "visual_register": contract.get("visual_register"),
        "host_assets": host_assets,
        "plate_count": len(compiled),
        "host_shot_count": len(host_shots),
        "effective_min_plates": effective_min,
        "experiment": experiment,
        "violations_overridden": violations if experiment else [],
        "prompts": compiled,
    }
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Ready-to-paste Markdown sheet for Google Flow
    out_md = out_dir / "compiled-prompts.md"
    lines = [
        f"# Compiled Visual Prompts — {ep_dir.name} (`{args.channel_id}`)",
        "",
        f"- **Staging model:** `{staging_model}`",
        f"- **Style:** `{active_style}` (default: `{base_style}`)",
        f"- **Plates:** `{len(compiled)}` (min required: `{effective_min}`)",
        f"- **Host shots:** `{len(host_shots)}`",
        f"- **Host assets:** {', '.join(f'`{h}`' for h in host_assets) if host_assets else 'none'}",
        f"- **Style ref (non-character):** `{style_ref or 'none (use t2i)'}`",
    ]
    if experiment:
        lines.append(f"- **EXPERIMENT OVERRIDE:** `{experiment}`")
    lines.append("")
    for item in compiled:
        badge = " · **[HOST · i2i]**" if item["host"] else f" · **[{item['generation_mode']}]**"
        stage_info = f" · on_stage={item['on_stage']}" if item["on_stage"] else ""
        lines += [
            f"## {item['id']} ({item['scene']}){badge}{stage_info}",
            f"```text\n{item['prompt']}\n```",
            "",
        ]
    out_md.write_text("\n".join(lines), encoding="utf-8")

    t2i_count = sum(1 for c in compiled if c["generation_mode"] == "t2i")
    i2i_count = sum(1 for c in compiled if c["generation_mode"] == "i2i")
    print(f"OK compile_visual_prompts [{staging_model}]: {len(compiled)} plates ({len(host_shots)} host, {i2i_count} i2i / {t2i_count} t2i) -> {out_json}")
    if experiment:
        print(f"WARN experiment override recorded: {experiment}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Mix synced reusable SFX cues under a base audio track (narration or voice+music).

Usage:
    python3 tools/sfx_mix.py --base <wav> --cues <yaml|json> --out <wav>
                             [--catalog <assets/sfx/manifest.json>]
                             [--ceiling-db -1.0] [--sample-rate 48000]

Cues file shape (YAML or JSON):
    cues:
      - name: pop          # manifest key in assets/sfx/manifest.json
        at_s: 0.05         # anchor time on the base timeline (>= 0)
        volume: 0.22       # optional linear gain (0 < volume <= 0.6; default 0.22)
        offset_s: 0.0      # optional shift relative to at_s (e.g. -10.03 for riser)

A plain list of cue objects is also accepted. Unknown SFX names, missing files,
out-of-range volumes, negative final start times (after clamping? refused when
< -0.5 s? No — clamped to 0.0 only when requested? Better: refuse negative
`at_s`, clamp shifted `at_s + offset_s` >= 0.0 with a stderr note), and output
paths that would overwrite an input all exit nonzero and write nothing.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "assets" / "sfx" / "manifest.json"
MAX_VOLUME = 0.6
DEFAULT_VOLUME = 0.22


class Refused(Exception):
    pass


def _load_data(path: Path, label: str):
    if not path.is_file():
        raise Refused(f"{label} not found: {path}")
    text = path.read_text(encoding="utf-8")
    try:
        if path.suffix.lower() == ".json":
            return json.loads(text)
        return yaml.safe_load(text)
    except Exception as error:
        raise Refused(f"cannot parse {label} {path}: {error}") from error


def _load_cues(path: Path) -> list[dict]:
    raw = _load_data(path, "cues file")
    if isinstance(raw, dict):
        cues = raw.get("cues")
    elif isinstance(raw, list):
        cues = raw
    else:
        cues = None
    if not isinstance(cues, list) or not cues:
        raise Refused(f"cues file {path} must contain a non-empty list of cues")
    return cues


def _load_catalog(path: Path) -> tuple[dict, Path]:
    data = _load_data(path, "SFX catalog manifest")
    if not isinstance(data, dict) or not data:
        raise Refused(f"SFX catalog {path} is empty or not a mapping")
    return data, path.parent


def _resolve_cues(cues: list[dict], catalog: dict, sfx_dir: Path) -> list[dict]:
    resolved: list[dict] = []
    for idx, cue in enumerate(cues, 1):
        if not isinstance(cue, dict):
            raise Refused(f"cue #{idx} must be a mapping, got {cue!r}")
        name = cue.get("name")
        if not isinstance(name, str) or name not in catalog:
            raise Refused(f"cue #{idx}: unknown SFX name {name!r} (not in {sfx_dir / 'manifest.json'})")
        at_s = cue.get("at_s")
        if not isinstance(at_s, (int, float)) or isinstance(at_s, bool) or at_s < 0:
            raise Refused(f"cue #{idx} ({name}): `at_s` must be a number >= 0, got {at_s!r}")
        offset_s = cue.get("offset_s", 0.0)
        if not isinstance(offset_s, (int, float)) or isinstance(offset_s, bool):
            raise Refused(f"cue #{idx} ({name}): `offset_s` must be a number, got {offset_s!r}")
        volume = cue.get("volume", DEFAULT_VOLUME)
        if (not isinstance(volume, (int, float)) or isinstance(volume, bool)
                or not 0.0 < float(volume) <= MAX_VOLUME):
            raise Refused(f"cue #{idx} ({name}): `volume` must be within (0, {MAX_VOLUME}], got {volume!r}")
        filename = catalog[name].get("file")
        wav_path = sfx_dir / str(filename)
        if not wav_path.is_file():
            raise Refused(f"cue #{idx} ({name}): asset file missing: {wav_path}")
        start_s = float(at_s) + float(offset_s)
        if start_s < 0.0:
            print(f"sfx_mix: cue #{idx} ({name}) shifted before 0.0s ({start_s:.2f}s); clamped to 0.0s", file=sys.stderr)
            start_s = 0.0
        resolved.append({
            "name": name,
            "path": wav_path,
            "delay_ms": round(start_s * 1000),
            "volume": float(volume),
        })
    return resolved


def mix_sfx(
    base: Path,
    cues_path: Path,
    out: Path,
    catalog_path: Path = DEFAULT_CATALOG,
    ceiling_db: float = -1.0,
    sample_rate: int = 48000,
) -> dict:
    if not base.is_file():
        raise Refused(f"base audio not found: {base}")
    if ceiling_db > 0.0:
        raise Refused(f"--ceiling-db must be <= 0.0, got {ceiling_db}")
    catalog, sfx_dir = _load_catalog(catalog_path)
    resolved = _resolve_cues(_load_cues(cues_path), catalog, sfx_dir)

    out_abs = out.resolve()
    inputs = [base.resolve(), *(r["path"].resolve() for r in resolved)]
    if out_abs in inputs:
        raise Refused(f"output path would overwrite an input file: {out}")

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(base)]
    filters: list[str] = []
    mix_labels = ["[0:a]"]
    for i, item in enumerate(resolved, 1):
        cmd.extend(["-i", str(item["path"])])
        d = item["delay_ms"]
        label = f"s{i}"
        filters.append(
            f"[{i}:a]aresample={sample_rate},aformat=channel_layouts=stereo,"
            f"volume={item['volume']:.4f},adelay={d}|{d}[{label}]"
        )
        mix_labels.append(f"[{label}]")

    n_inputs = 1 + len(resolved)
    filters.append(
        "".join(mix_labels)
        + f"amix=inputs={n_inputs}:duration=first:normalize=0,"
        + f"alimiter=limit={ceiling_db:.2f}dB:level=false[out]"
    )

    out.parent.mkdir(parents=True, exist_ok=True)
    cmd.extend([
        "-filter_complex", ";".join(filters),
        "-map", "[out]",
        "-ar", str(sample_rate),
        "-ac", "2",
        str(out),
    ])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        if out.exists():
            out.unlink(missing_ok=True)
        raise Refused(f"ffmpeg failed ({proc.returncode}): {proc.stderr.strip()}")

    print(
        f"sfx_mix: mixed {len(resolved)} cues onto {base.name}; "
        f"ceiling {ceiling_db:.1f} dB; wrote {out} (stereo, {sample_rate} Hz)",
        file=sys.stderr,
    )
    return {"cues": len(resolved), "out": str(out), "sample_rate": sample_rate}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mix synced reusable SFX cues under a base audio track.")
    ap.add_argument("--base", type=Path, required=True, help="base narration or voice+music wav")
    ap.add_argument("--cues", type=Path, required=True, help="YAML or JSON file listing cues")
    ap.add_argument("--out", type=Path, required=True, help="output wav (must not overwrite an input)")
    ap.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG, help="path to assets/sfx/manifest.json")
    ap.add_argument("--ceiling-db", type=float, default=-1.0, help="limiter ceiling in dB (default -1.0)")
    ap.add_argument("--sample-rate", type=int, default=48000, help="output sample rate (default 48000)")
    args = ap.parse_args(argv)
    try:
        mix_sfx(args.base, args.cues, args.out, args.catalog, args.ceiling_db, args.sample_rate)
    except Refused as error:
        print(f"REFUSED: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

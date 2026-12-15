#!/usr/bin/env python3
"""Merge per-act fragment manifests (R2 batches) into one combined
manifest at evidence/render/fragments/manifest.json with global indices,
symlinked line-%04d.wav files, and each line's authored pause_after_ms —
the exact input `voice-forge join` consumes (v4 contract). Also emits
evidence/render/fragments-manifest.json copy for span math."""
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV = HERE / "evidence" / "render"
ACTS = [f"{i:02d}" for i in range(1, 12)]
out_dir = EV / "fragments"
out_dir.mkdir(parents=True, exist_ok=True)
combined = []
for act in ACTS:
    mpath = EV / f"fragments-act{act}" / "manifest.json"
    data = json.loads(mpath.read_text(encoding="utf-8"))
    for frag in data["fragments"]:
        idx = len(combined)
        src = (EV / f"fragments-act{act}" / frag["file"]).resolve()
        dst_name = f"line-{idx:04d}.wav"
        dst = out_dir / dst_name
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        os.symlink(src, dst)
        combined.append({
            "index": idx,
            "voice": frag["voice"],
            "text": frag["text"],
            "file": dst_name,
            "duration_s": frag["duration_s"],
            "pause_after_ms": frag["pause_after_ms"],
            "act": act,
        })
    print(f"act{act}: {len(data['fragments'])} fragments (total {len(combined)})")
manifest = {"title": "pasado-oscuro/full-chapter-bathory", "fragments": combined}
(out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
total = sum(f["duration_s"] + f["pause_after_ms"] / 1000.0 for f in combined)
print(f"combined: {len(combined)} fragments, span total {total:.3f}s")

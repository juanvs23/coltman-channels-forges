#!/usr/bin/env python3
"""Assemble the v9.2 fragments manifest from reused + restored fragments.

Kept lines (in v9) REUSE their v9 IndexTTS fragments read-only
(evidence/prologo-v9/fragments/, mapped by orig_line via segmented-v9.yaml);
only the 17 restored lines were rendered fresh (fragments-restored/, mapped
by orig_line via segmented-restored.yaml). Fragments are copied into
evidence/prologo-v92/fragments/ under v9.2 indices with the NEW pause_after_ms
values from segmented-v92.yaml (the join inserts pauses between fragments;
speech durations are the source manifests', never re-estimated). Texts are
asserted equal across segmented-v92 and both source manifests.
"""
import json
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EV9 = ROOT / "evidence" / "prologo-v9"
EV = ROOT / "evidence" / "prologo-v92"
OUT = EV / "fragments"
OUT.mkdir(parents=True, exist_ok=True)


def by_orig(segmented_path, manifest_path, frags_dir):
    lines = yaml.safe_load(Path(segmented_path).read_text(encoding="utf-8"))["lines"]
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    assert len(manifest["fragments"]) == len(lines), (manifest_path, len(lines))
    out = {}
    for line, frag in zip(lines, manifest["fragments"]):
        assert frag["text"] == line["text"], (line.get("orig_line"), frag["text"][:60], line["text"][:60])
        out[line["orig_line"]] = (frags_dir / frag["file"], frag)
    return out


def main() -> int:
    seg = yaml.safe_load((ROOT / "segmented-v92.yaml").read_text(encoding="utf-8"))
    lines = seg["lines"]
    reused = by_orig(ROOT / "segmented-v9.yaml", EV9 / "fragments" / "manifest.json", EV9 / "fragments")
    restored = by_orig(EV / "segmented-restored.yaml", EV / "fragments-restored" / "manifest.json", EV / "fragments-restored")

    fragments = []
    n_reused = n_restored = 0
    for idx, line in enumerate(lines):
        orig = line["orig_line"]
        if orig in reused:
            src, frag = reused[orig]
            n_reused += 1
        elif orig in restored:
            src, frag = restored[orig]
            n_restored += 1
        else:
            raise SystemExit(f"orig line {orig} in neither v9 fragments nor restored fragments")
        if not src.is_file():
            raise SystemExit(f"missing fragment wav: {src}")
        name = f"line-{idx:04d}.wav"
        shutil.copy2(src, OUT / name)
        fragments.append({
            "index": idx,
            "voice": frag.get("voice", "storyteller-grave"),
            "text": line["text"],
            "file": name,
            "duration_s": frag["duration_s"],
            "pause_after_ms": line["pause_after_ms"],
            "trimmed_ms": frag.get("trimmed_ms"),
            "orig_line": orig,
            "source": "v9-reused" if orig in reused else "v92-restored-render",
        })
    manifest = {"title": seg["episode"], "fragments": fragments}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    speech = sum(f["duration_s"] for f in fragments)
    pauses = sum(f["pause_after_ms"] for f in fragments) / 1000.0
    print(f"assembled {len(fragments)} fragments: reused={n_reused} restored={n_restored} "
          f"speech={speech:.1f}s pauses={pauses:.1f}s span={speech + pauses:.1f}s -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

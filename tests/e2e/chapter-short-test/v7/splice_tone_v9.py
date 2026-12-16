#!/usr/bin/env python3
"""Splice the 8 re-rendered v9 tone lines into a copy of the v7 fragments,
update manifest text/duration/trimmed for those lines, write v9 manifest.
Other 72 fragments are byte-copies of the v7 render (read-only source).
Then: uv run voice-forge join <v9 manifest> --no-master --out narration-v9.wav
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV7 = HERE.parent / "evidence" / "prologo-v7"
EV9 = HERE.parent / "evidence" / "prologo-v9"
AFFECTED = [24, 27, 29, 34, 55, 64, 73, 79]  # 1-based

dst_frags = EV9 / "fragments"
if dst_frags.exists():
    shutil.rmtree(dst_frags)
shutil.copytree(EV7 / "fragments", dst_frags)

man = json.loads((dst_frags / "manifest.json").read_text(encoding="utf-8"))
new_man = json.loads((EV9 / "fragments-affected" / "manifest.json").read_text(encoding="utf-8"))
for slot, lno in enumerate(AFFECTED):
    src = EV9 / "fragments-affected" / f"line-{slot:04d}.wav"
    dst = dst_frags / f"line-{lno - 1:04d}.wav"
    shutil.copy2(src, dst)
    nf = new_man["fragments"][slot]
    old = man["fragments"][lno - 1]
    print(f"L{lno}: dur {old['duration_s']} -> {nf['duration_s']}s  text={nf['text'][:50]}...")
    old["text"] = nf["text"]
    old["duration_s"] = nf["duration_s"]
    old["trimmed_ms"] = nf.get("trimmed_ms", old.get("trimmed_ms"))
(dst_frags / "manifest.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
total = sum(f["duration_s"] + f["pause_after_ms"] / 1000 for f in man["fragments"])
print(f"v9 manifest total span {total:.3f}s over {len(man['fragments'])} fragments")

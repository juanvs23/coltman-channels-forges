#!/usr/bin/env python3
"""Assemble v8 narration fragments: reuse v7 fragments where text identical
(41 lines), v9 tone fragments where text matches the tone splice (2 lines:
immurement + pity stroke), freshly rendered fragments for the other 32.
Writes evidence/prologo-v8test/fragments/ + manifest.json, then the caller
runs: voice-forge join manifest --no-master --out evidence/guion-v8.wav
"""
import json
import shutil
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EP = HERE.parent
EV = EP / "evidence" / "prologo-v8test"
lines = yaml.safe_load((EP / "segmented-v8.yaml").read_text(encoding="utf-8"))["lines"]

def load_man(path):
    m = json.loads(path.read_text(encoding="utf-8"))
    return {f["text"]: (path.parent / f["file"], f) for f in m["fragments"]}

v7 = load_man(EP / "evidence" / "prologo-v7" / "fragments" / "manifest.json")
v9 = load_man(EP / "evidence" / "prologo-v9" / "fragments" / "manifest.json")
new = json.loads((EV / "fragments-new" / "manifest.json").read_text(encoding="utf-8"))["fragments"]
new_by_text = {f["text"]: (EV / "fragments-new" / f["file"], f) for f in new}

out = EV / "fragments"
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
frags, counts = [], {"v7": 0, "v9": 0, "new": 0}
for i, l in enumerate(lines):
    text = l["text"]
    if text in v7:
        src, f = v7[text]; counts["v7"] += 1
    elif text in v9:
        src, f = v9[text]; counts["v9"] += 1
    else:
        src, f = new_by_text[text]; counts["new"] += 1
    dst = out / f"line-{i:04d}.wav"
    shutil.copy2(src, dst)
    frags.append({
        "index": i, "voice": "storyteller-grave", "text": text,
        "file": dst.name, "duration_s": f["duration_s"],
        "pause_after_ms": l["pause_after_ms"],
        "trimmed_ms": f.get("trimmed_ms"),
    })
man = {"title": "pasado-oscuro/bathory-narration-test-v8", "fragments": frags}
(out / "manifest.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
total = sum(f["duration_s"] + f["pause_after_ms"] / 1000 for f in frags)
speech = sum(f["duration_s"] for f in frags)
print(f"counts={counts} speech={speech:.1f}s pauses={total-speech:.1f}s span={total:.1f}s")

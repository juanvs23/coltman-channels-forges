#!/usr/bin/env python3
"""Merge the five acts of La Peste Negra into the master chapter script.
"""
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in (HERE, *HERE.parents) if (p / "AGENTS.md").is_file())

SOURCES = [
    ("prologue", ROOT / "tests" / "e2e" / "prueba-prologo" / "hechos" / "a-peste-negra" / "segmented.yaml"),
    ("act 1 (context)", HERE / "segmented-acto1.yaml"),
    ("act 2 (runway)", HERE / "segmented-acto2.yaml"),
    ("act 3 (conflict/payoff)", HERE / "segmented-acto3.yaml"),
    ("epilogue (consequences)", HERE / "segmented-epilogo.yaml"),
]

HEADER = """\
# =============================================================================
# Master chapter — LA PESTE NEGRA (1347): the five acts merged into ONE chapter.
# Structural merge only — v3 direct-staccato register, breath-marked, 0 digits.
#
# Order: prologue -> act 1 (context) -> act 2 (runway) -> act 3
# (conflict/payoff) -> epilogue (consequences).
# Sources:
#   tests/e2e/prueba-prologo/hechos/a-peste-negra/segmented.yaml (approved v3 prologue)
#   channels/pasado-oscuro/peste-negra/segmented-acto1.yaml      (v3 production)
#   channels/pasado-oscuro/peste-negra/segmented-acto2.yaml      (v3 production)
#   channels/pasado-oscuro/peste-negra/segmented-acto3.yaml      (v3 production)
#   channels/pasado-oscuro/peste-negra/segmented-epilogo.yaml    (v3 production)
#
# Boundary pauses at act transitions are set to 2000 ms; ordinary pauses intact.
# Regenerate with: python3 channels/pasado-oscuro/peste-negra/merge_chapter.py
# Source of truth for narration; lines-capitulo.yaml is the review index.
# =============================================================================
"""

def main():
    merged_lines = []
    lines_review = []
    
    for act_idx, (act_name, path) in enumerate(SOURCES):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        act_lines = doc["lines"]
        n_lines = len(act_lines)
        print(f"Loading {act_name}: {n_lines} lines from {path.name}")
        
        for i, line in enumerate(act_lines):
            # If last line of an act (except epilogue), set boundary pause = 2000 ms
            if i == n_lines - 1 and act_idx < len(SOURCES) - 1:
                line["pause_after_ms"] = 2000
            
            merged_lines.append(line)
            lines_review.append({
                "n": len(merged_lines),
                "act": act_name,
                "scene": line.get("scene"),
                "text": line.get("text"),
                "claims": line.get("claims", [])
            })

    out_doc = {
        "episode": "pasado-oscuro/production-peste-negra",
        "lines": merged_lines
    }
    
    out_yaml = HERE / "segmented-capitulo.yaml"
    out_yaml.write_text(HEADER + yaml.dump(out_doc, allow_unicode=True, sort_keys=False), encoding="utf-8")
    
    review_yaml = HERE / "lines-capitulo.yaml"
    review_yaml.write_text(yaml.dump(lines_review, allow_unicode=True, sort_keys=False), encoding="utf-8")
    
    print(f"MERGE COMPLETE: {len(merged_lines)} lines written to {out_yaml.name}")

if __name__ == "__main__":
    main()

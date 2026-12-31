#!/usr/bin/env python3
"""Semantic text->SFX search over precomputed AST + CLAP index (zero duplicate MP3s)."""

from __future__ import annotations

import argparse
import html
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE / "models"
os.environ.setdefault("HF_HOME", str(MODELS_DIR))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from transformers import ClapModel, ClapProcessor  # noqa: E402

CLAP_MODEL = "laion/clap-htsat-unfused"


def main() -> int:
    parser = argparse.ArgumentParser(description="Search indexed SFX library by text query.")
    parser.add_argument("queries", nargs="+", help="One or more English/descriptive SFX queries")
    parser.add_argument(
        "--index",
        default=str(HERE.parents[1] / "catalogs" / "sfx" / "sfx-library-index.json"),
    )
    parser.add_argument("--embeds", default=str(HERE / "cache" / "clap-embeds.npz"))
    parser.add_argument("--top", type=int, default=6)
    parser.add_argument("--max-dur", type=float, default=None)
    parser.add_argument("--tag", default=None, help="Optional substring filter on AST top-5 labels")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--html", default=None, help="Optional path to write a local audition HTML page")
    args = parser.parse_args()

    idx_data = json.loads(Path(args.index).read_text(encoding="utf-8"))
    by_key = {e["key"]: e for e in idx_data["entries"]}
    npz = np.load(args.embeds, allow_pickle=False)
    keys = [str(k) for k in npz["keys"]]
    emb = npz["embeddings"].astype(np.float32)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    proc = ClapProcessor.from_pretrained(CLAP_MODEL)
    mod = ClapModel.from_pretrained(CLAP_MODEL).to(device).eval()

    with torch.no_grad():
        tin = proc(text=args.queries, return_tensors="pt", padding=True)
        q_emb = mod.get_text_features(**{k: v.to(device) for k, v in tin.items()})
        if not isinstance(q_emb, torch.Tensor):
            q_emb = q_emb.pooler_output
        q_emb = torch.nn.functional.normalize(q_emb.float(), dim=-1).cpu().numpy()

    results: dict[str, list[dict]] = {}
    for qi, query in enumerate(args.queries):
        sims = emb @ q_emb[qi]
        order = np.argsort(sims)[::-1]
        hits = []
        for idx in order:
            entry = by_key[keys[int(idx)]]
            if args.max_dur is not None and entry["duration_s"] > args.max_dur:
                continue
            if args.tag:
                labels = " ".join(t["label"].lower() for t in entry["ast_top5"])
                if args.tag.lower() not in labels:
                    continue
            hits.append(
                {
                    "score": round(float(sims[idx]), 4),
                    "key": entry["key"],
                    "file": entry["file"],
                    "path": entry["path"],
                    "duration_s": entry["duration_s"],
                    "low_mid_high": [entry["low_pct"], entry["mid_pct"], entry["high_pct"]],
                    "ast_top3": entry["ast_top5"][:3],
                }
            )
            if len(hits) >= args.top:
                break
        results[query] = hits

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for q, hits in results.items():
            print(f"\n=== QUERY: {q!r} ===")
            for h in hits:
                tags = ", ".join(f"{t['label']}({t['score']:.2f})" for t in h["ast_top3"])
                print(
                    f"  {h['score']:.3f}  {h['duration_s']:5.1f}s  "
                    f"LMH={h['low_mid_high'][0]:4.0f}/{h['low_mid_high'][1]:4.0f}/{h['low_mid_high'][2]:4.0f}%  "
                    f"{h['key']:<32}  {tags}"
                )

    if args.html:
        sections = []
        for q, hits in results.items():
            cards = []
            for h in hits:
                tags = ", ".join(f"{t['label']} ({t['score']:.2f})" for t in h["ast_top3"])
                cards.append(
                    f"<div class='card'><div class='hdr'><b>{html.escape(h['key'])}</b>"
                    f"<span class='mono'>score {h['score']:.3f} · {h['duration_s']:.1f}s</span></div>"
                    f"<div class='desc'>AST: {html.escape(tags)} · L/M/H {h['low_mid_high']}</div>"
                    f"<audio controls preload='none' src='file://{html.escape(h['path'])}'></audio></div>"
                )
            sections.append(f"<h2>{html.escape(q)}</h2>" + "\n".join(cards))
        page = (
            "<!doctype html><html lang='es'><head><meta charset='utf-8'>"
            "<title>SFX Search (AST + CLAP)</title>"
            "<style>body{background:#12151A;color:#EEF2F4;font-family:system-ui;max-width:860px;margin:24px auto;padding:0 16px}"
            "h2{margin:20px 0 8px;color:#03F7FD;font-size:16px}.card{background:#1C2026;border:1px solid rgba(255,255,255,.12);border-radius:9px;padding:10px 14px;margin-bottom:8px}"
            ".hdr{display:flex;justify-content:space-between;font-family:ui-monospace,monospace;font-size:12.5px}"
            ".mono{color:#7ED6DF}.desc{color:#B3C0C9;font-size:12px;margin:4px 0 6px}audio{width:100%;height:32px}</style></head><body>"
            + "\n".join(sections)
            + "</body></html>"
        )
        Path(args.html).write_text(page, encoding="utf-8")
        print(f"WROTE HTML: {args.html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

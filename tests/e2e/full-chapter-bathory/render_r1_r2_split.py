#!/usr/bin/env python3
"""R2 prep: split evidence/render/guion.yaml into 11 act-batch guion files
under evidence/render/parts/ (brief.md act map). Each part keeps title+lines
slice so voice-forge renders fragments per batch; host stays up across batches.
Join later concatenates per-batch fragment wavs in order with authored pauses,
then one combined manifest for music/composition span math."""
import yaml
from pathlib import Path
HERE=Path(__file__).resolve().parent
guion=yaml.safe_load((HERE/"evidence/render/guion.yaml").read_text(encoding="utf-8"))
lines=guion["lines"]
ACTS=[(1,10),(11,34),(35,55),(56,83),(84,102),(103,126),(127,145),(146,163),(164,187),(188,202),(203,203)]
out=HERE/"evidence/render/parts"; out.mkdir(parents=True,exist_ok=True)
for i,(a,b) in enumerate(ACTS,1):
    part={"title":f"{guion.get('title','bathory')}-act{i:02d}","lines":lines[a-1:b]}
    p=out/f"act{i:02d}-guion.yaml"
    p.write_text(yaml.safe_dump(part,allow_unicode=True,sort_keys=False),encoding="utf-8")
    print(p, b-a+1)

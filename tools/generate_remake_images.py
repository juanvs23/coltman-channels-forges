#!/usr/bin/env python3
import json, subprocess, sys, pathlib, time
# Usage: generate_remake_images.py <prompts.json> <outdir> [model]
# prompts.json: [{"name":"r1-01","prompt":"..."}, ...]
prompts_path=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
model=sys.argv[3] if len(sys.argv)>3 else 'nano2-lite'
items=json.loads(prompts_path.read_text())
for it in items:
    name=it['name']
    # skip if already exists
    existing=list(out.glob(name+'*'))
    if existing:
        print('SKIP',name)
        continue
    prompt=it['prompt']
    cmd=['tools/gflow/run.sh','image','t2i',prompt,'--model',model,'--aspect','16:9','-n','1','--out',str(out)]
    print('GEN',name)
    r=subprocess.run(cmd,cwd='/mnt/1TB/IA/video-channels/channel-studio')
    if r.returncode!=0:
        print('FAIL',name,'rc',r.returncode)
        time.sleep(2)
    else:
        # rename newest file to name prefix if possible
        files=sorted(out.glob('*.jpg'), key=lambda p:p.stat().st_mtime, reverse=True)
        if files:
            newest=files[0]
            target=out/(name+'.jpg')
            if not target.exists():
                newest.rename(target)
                print('OK',target)
    time.sleep(1)

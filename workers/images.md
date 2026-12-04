# images — the stills

**Tool:** `/mnt/1TB/IA/coltman-images-service` · `bin/coltman-images generate`

**The cycle:** exclusive with music; shares with voice. Measured peaks: 4,8 GB
at 8 steps for the draft entry, 6,2 GB for production. ~26 s per still at
1536×864 with 8 steps.

**The style is a name.** `catalogs/styles/<name>.yaml` carries the prompt, the
anchor, the levels and the palette variants. **The adapter reads all of it; the
brief carries only the anchor**, because the anchor is a law —era fidelity— and
the prompt is a technique.

**Steps:** 8, not 4. Four steps produce a measured occlusion defect.

**Auth:** none — the service runs on this machine, at its own path; no key, and
no endpoint outside it.

**Retire when:** a still that meets the anchor's era fidelity stops arriving
at 8 steps, or a cheaper model answers the same call. Retiring is deleting
this entry: nothing under `catalogs/` or `agents/` names the tool, so nothing
else moves.

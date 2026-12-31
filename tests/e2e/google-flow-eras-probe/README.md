# google-flow-eras-probe

Exploratory probe (2026-12-19): 20 image generations via gflow (Google Flow / nano2) across different eras (including Warhammer 40k) with randomly assigned catalog styles. Measures time and visual/style fit.

- Tool: `tools/gflow/run.sh` (gflow-cli 0.120.0)
- Model: nano2, aspect 16:9, count 1
- Eras: 20 (ancient to WH40k)
- Styles: random pick from 16 catalog styles (seed=40, recorded in plan.json)
- Evidence: `evidence/` (gitignored outputs + run log + plan/timings)

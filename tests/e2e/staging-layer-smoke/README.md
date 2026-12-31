# E2E Test: `staging-layer-smoke`

- **Date:** `2026-12-30`
- **Channel tested:** `desde-el-inmaterium` (`visual_model: persistent-scene` → `staging_model: dramatic-stage`)
- **Purpose:** Verify the new **Staging Layer** end-to-end:
  1. Author creates a short prose script (`script.md`).
  2. Junior (`opencode` `nvidia/nvidia/nemotron-3-ultra-550b-a55b`) converts it into a structured `breakdown.yaml` (`cast`, `locations`, `props`, `scenes`, `shots`) and a mode-aware `run_gflow.py` runner (no hardcoded `STYLE_REF`).
  3. `tools/compile_visual_prompts.py` compiles prompts strictly separating `host_assets` (`i2i`) from non-host characters/scenes (`t2i`).
  4. `tools/gflow/run.sh` (`nano21`) renders all 5 plates into `evidence/`.
  5. Visual inspection confirms `t03_kaelen` and `t04_lyra` do **NOT** inherit El Bibliotecario's face, monocle, beard, or crimson hood, while `t01` and `t05` keep the canonical host identity.

## Evidence Location
All generated artifacts (`compiled-prompts.json`, `compiled-prompts.md`, `t01..t05.jpg`, `gflow-manifest.json`, logs) live in `tests/e2e/staging-layer-smoke/evidence/`.

## Result (`2026-12-30` — PASS)
- Junior (`opencode` `nvidia/nvidia/nemotron-3-ultra-550b-a55b`) built `breakdown.yaml` + `run_gflow.py` in `29 s`.
- Audit caught 2 small fixes before running: `run_gflow.py` `ROOT` depth (`parents[3]`) and flattening `locations:`/`props:` to plain strings in `breakdown.yaml`.
- `compile_visual_prompts.py` compiled `5` plates (`2 i2i` / `3 t2i`) with zero host leakage.
- `run_gflow.py` generated `5/5` plates on `nano21` in `4m26s`:
  - `t01_host_open.jpg` (`i2i`, `273 KB`) — PASS: canonical Bibliotecario opening the folio.
  - `t02_observatory_wide.jpg` (`t2i`, `235 KB`) — PASS: empty gothic observatory over clouds/nebula, zero people.
  - `t03_kaelen_astrolabe.jpg` (`t2i`, `164 KB`) — PASS: clean-shaven 20yo apprentice in olive wool tunic holding fractured brass astrolabe; zero host leakage.
  - `t04_lyra_arrival.jpg` (`t2i`, `194 KB`) — PASS: 30s female captain with braided black hair in slate-gray lamellar armor under observatory arch; zero host leakage (minor note: cheek scar is subtle at medium-wide framing).
  - `t05_host_close.jpg` (`i2i`, `258 KB`) — PASS: canonical Bibliotecario closing the folio, strong continuity with `t01`.
- Conclusion: **`t2i` preserves the `dark-fantasy-animated` style purely from `catalogs/styles/` + palette + anchor — no host portrait needed for non-host shots.**

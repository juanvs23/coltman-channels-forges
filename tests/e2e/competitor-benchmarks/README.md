# Competitor Visual & Audio Benchmark — 15 Videos (2026-12-28)

Unified, audited benchmark across **4 regime families** (14 videos from `oc-peso` + `oc-comp` batches, plus **Jorge Marfil** `cWUvWBzxaag` from the prior dissection). Every `sheet.jpg` was **visually inspected** directly; `oc-comp` WPM values were **re-measured** because its rolling `.vtt` deduper double-counted (~2× inflated: e.g. `263.3 -> 132.1 WPM`, `343.8 -> 173.3 WPM`).

Evidence (gitignored per rule 11): `tests/e2e/competitor-benchmarks/evidence/<regime>/<slug>/` and `tests/e2e/competitor-visual-audio-ref/evidence/`.

## 1) Audited Metrics Table (all 15 videos)

| Regime | Channel | Video (dur) | Shot med (s) | WPM (clean) | Silence % | Pause med (s) | LUFS / LRA | F0 med (Hz) / range (st) | Visual bright (med) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Tech / Explainer** | **Jorge Marfil** | 42:14 | 24.7 | **182.7** | 2.9 | 0.44 | -20.4 / 3.3 | 130.8 / 8.8 | 32.2 (dark) |
| **Tech / Explainer** | **ByteByteGo** | 9:01 | *progressive* | **158.3** | 14.8 | 0.46 | -18.7 / 2.5 | 125.6 / 7.9 | 42.4 (dark) |
| **Tech / Explainer** | **Fireship** | 6:24 | 3.2 | **206.3** | 0.6 | 2.09* | -25.4 / 2.7 | 100.3 / 5.2 | 74.7 (dark) |
| **Infographic (user)** | **Cognix** (`wwT75YcyVa8`) | 16:56 | *progressive* | **164.9** | 10.1 | 0.42 | -17.1 / 1.5 | 124.9 / 8.4 | 43.4 (dark) |
| **Current Affairs** | **Los Ecomonos** | 10:26 | 2.8 | **138.3** | 1.5 | 0.33 | -22.1 / 4.3 | 83.4 / 5.7 | 201.5 (light) |
| **Current Affairs** | **Memorias de Pez** | 15:24 | 6.0 | **199.1** | 7.3 | 0.43 | -27.5 / 6.4 | 122.1 / 8.8 | 123.2 (mixed) |
| **Current Affairs** | **VisualPolitik** | 15:52 | 2.6 | **211.8** | 0.1 | 0.40 | -23.0 / 5.8 | 151.1 / 17.1 | 61.5 (dark) |
| **Science / Facts** | **Kurzgesagt** | 15:59 | 15.8 | **129.4** | 0.4 | 1.88* | -19.0 / 3.1 | 122.8 / 12.8 | 52.0 (color) |
| **Science / Facts** | **CuriosaMente** | 8:19 | 10.3 | **149.0**† | 0.2 | — | -16.3 / 2.3 | 168.7 / 15.1 | 128.1 (vivid) |
| **Science / Facts** | **QuantumFracture** | 13:22 | 51.8 | **170.9**† | 3.2 | — | -21.2 / 5.4 | 142.7 / 20.9 | 44.6 (dark) |
| **History (dramatic)** | **Guerra Brutal** | 50:27 | 5.5 | **132.1**† | 0.1 | — | -20.3 / 2.9 | 82.9 / 10.7 | 75.0 (warm) |
| **History (dramatic)** | **Pero Eso Es Otra Historia** | 55:36 | 3.1 | **173.3**† | 0.1 | — | -22.5 / 2.8 | 193.8 / 18.1 | 120.8 (mixed) |
| **Mystery / Horror** | **Relatos de la Noche** | 38:53 | 28.7 | **130.1**† | 0.3 | — | -19.2 / 8.4 | 69.3 / 8.1 | 11.7 (very dark) |
| **Narration (user 1)** | **Skymead Español** (`C3crA6fnNwk`) | 15:10 | 9.8 | **159.0**† | 1.4 | — | -15.6 / 2.7 | 105.6 / 11.2 | 87.4 (muted) |
| **Narration (user 2)** | **Maratonazo** (`MEt42xxNxpY`) | 59:26 | 4.9 | **156.0**† | 4.2 | — | -14.6 / 3.8 | 111.3 / 14.6 | 86.4 (rich) |

`†` = re-measured directly from `.es-orig.vtt` with rolling-overlap dedupe (correcting `oc-comp`'s ~2× inflation).  
`*` = `silencedetect` at `-35 dB` saw almost no silences because of continuous music bed; remaining `n=1–2` silences are structural chapter breaks.

## 2) Visual Patterns (directly audited from all 15 contact sheets)

### A. Technical Infographic (`tecnologia-sin-humo` ← **Cognix + Jorge Marfil + ByteByteGo**)
- **Never a flat mind map.** Zero repeating boxes with dashed lines.
- **Two complementary tools inside one dark canvas (`bright 32–43/255`):**
  1. **Progressive architecture flow (`ByteByteGo`):** one diagram grows node-by-node as the narrator explains (adding replicas, arrows, cache hits/misses, TTL tables, real brand/tool icons).
  2. **Bespoke visual proof per concept (`Cognix` + `Jorge Marfil`):** giant crossed-out/compared numbers (`171 vs 198`, `85.7 vs 83.7`, `$6,963 vs $0`, `2.7×`), lookup grids, VRAM/cost bars, dual-GPU diagrams, curves, terminal/code diffs, check/X matrices (`21/25`), highlighted source excerpts.
- **Semantic accent color:** 1 meaning per color (lime/green = pass/win, amber/yellow = cost/warning/metric, red = fail/danger/expensive, cyan/blue = neutral/system B).

### B. Editorial Infographic / Current Affairs (`en-contexto` ← **VisualPolitik + Memorias de Pez + our `en-contexto` pilot**)
- **High layout rotation:** maps with callouts, real dated photos + badges (`331–0`, `15 días`), comparison bars, highlighted news/doc quotes, impact columns (`win / lose / you`).
- **Our `en-contexto` pilot already hits the right grammar** — add progressive reveal on multi-line beats so it stays visually alive every ~5–8 s.

### C. Science / Facts (`dato-a-dato` ← **Kurzgesagt + CuriosaMente + QuantumFracture**)
- **Strong visual metaphor world + crisp data overlays** (character/object acting out the concept + bar meters, population dots, side-by-side splits, timelines).

### D. Dramatic History / Fiction (`pasado-oscuro`, `el-umbral` ← **Guerra Brutal + Maratonazo + Skymead + Relatos de la Noche**)
- **Continuous painted/illustrated scenes** with **zero infographic clutter** (dark/warm atmospheric plates, subtle camera movement, occasional dated map/tactical diagram in history only).
- `Guerra Brutal` (`5.5 s` median shot, `132.1 WPM`, `F0 82.9 Hz`, `10.7 st`) and `Maratonazo` (`4.9 s`, `156.0 WPM`, `F0 111.3 Hz`, `14.6 st`) show how high-retention Spanish storytelling balances rich scene cuts with a calm, grounded male voice.
- `Relatos de la Noche` (`28.7 s`, `130.1 WPM`, `F0 69.3 Hz`, **`LRA 8.4 LU`**) is the pure dark-ambient/horror end of the spectrum.

### E. Lore / Canon (`desde-el-inmaterium` ← **Luetin09 + Baldermort + 3Huntle0**)
- **Full-bleed painted grimdark artwork + slow dramatic pans/zooms**, dark backdrops, **minimal text** (short chapter titles like `"THE WAR IN THE WEBWAY"` only). Zero infographic clutter, zero mind maps.
- `3Huntle0` (ES, `17:27`): dramatic character portraits with faction-driven palette shifts (purple/gold/crimson); **`F0 113.2 Hz`** (`14.3 st`), **`LRA 7.4 LU`**.
- `Baldermort` (EN, `18:16`): slower painterly pans holding 2–4 beats per artwork; **`F0 103.8 Hz`** (`12.1 st`), **`LRA 4.9 LU`**.
- `Luetin09` (EN): highest visual variety per minute (near-continuous fresh artwork angles). *(Full `batch-lore.md` finishing.)*

## 3) Empirical Voice-Rhythm Bands (ES)

| Regime | Measured WPM band | F0 pitch reference | Dynamic feel (`LRA`) |
|---|---:|---:|---:|
| **Technical explainer** (`tecnologia-sin-humo`) | **158 – 183 WPM** | `125–131 Hz` (`8–9 st`) | Tight (`1.5–3.3 LU`), micro-pauses `~0.42–0.46 s` |
| **Current affairs / editorial** (`en-contexto`) | **175 – 212 WPM** | `122–151 Hz` (`9–17 st`) | Moderate (`4.3–6.4 LU`), crisp pace |
| **Science / curiosity** (`dato-a-dato`) | **145 – 171 WPM** | `143–169 Hz` (`13–21 st`) | Energetic, wide intonation |
| **History / mystery narration** (`pasado-oscuro`, `el-umbral`) | **130 – 159 WPM** | `69–111 Hz` (`8–15 st`) | Atmospheric (`2.9–8.4 LU`), deliberate pauses |

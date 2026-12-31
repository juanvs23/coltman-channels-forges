# Research — Suspense & Climax Music References + ACE-Step 1.5 SFT Benchmark

Date: `2026-12-29`

## 1. Safe Royalty-Free Climax & Suspense Tracks (YouTube-Ready)

All tracks below are by **Kevin MacLeod (Incompetech)**, available under Creative Commons (CC BY, attribution required in video description) and searchable on `incompetech.com` or inside the YouTube Audio Library.

| Track | Profile | Best Use |
| --- | --- | --- |
| Distant Tension | Eerie symphonic; tremolo basses, strings, glockenspiel | Sustained psychological unease before peak |
| Interloper | Strings, percussion, choir crescendo | Slow mystery that erupts into climax |
| Rising | Electronic-cinematic pulse, layered choir | Gradual build to revelation or danger |
| Controlled Chaos | Frantic, unpredictable orchestral cues | Panic, chase, chaotic climax |
| Classic Horror 1 / 2 / 3 | Sharp classic cinematic hits | Sudden twists and punctuation stabs |
| Aftermath / Anxiety | Heartbeat-like tense pulses | Steady pressure under narration |

## 2. Orchestral Suspense-to-Climax Prompt Vocabulary

Translate creative references into concrete musical mechanics rather than copyrighted titles:

| Technique / Reference | Concrete Prompt Terms | Effect |
| --- | --- | --- |
| Microtonal clusters & glissando (Penderecki) | `microtonal string cluster`, `asynchronous glissando`, `col legno battuto`, `sul ponticello`, `flautando` | Physical friction, paranoia, wall of unease |
| Polychord & piercing stabs (Herrmann) | `minor-major seventh chord`, `piercing violin sfzp stabs`, `obsessive pulsing viola ostinato` | Claustrophobia, sharp psychological shock |
| Rhythmic accel/crescendo wedge (Williams) | `low contrabass two-note minor-second ostinato`, `accelerando`, `pp to fff crescendo`, `distant muted timpani hits` | Relentless approaching predator |

Blueprint for a 2-minute climax cue:
1. `0:00–0:30` — Sub-audio pedal point, low drone, sparse *col legno* / *sul ponticello* whispers.
2. `0:30–1:00` — Uneven pulsing viola ostinato, dissonant polychord shifts (`pp -> mp`).
3. `1:00–1:45` — Asynchronous rising string clusters, sustained microtonal brass swells.
4. `1:45–2:00` — Drop to near silence or sharp `sfzp` high string stab + sudden cut / hanging resonance.

## 3. Local Hardware Benchmark: `acestep-v15-turbo` vs `acestep-v15-sft`

Measured `2026-12-29` on **RTX 4060 Laptop GPU (8 GB)** with `offload_to_cpu=True`, `offload_dit_to_cpu=True`, `30 s` instrumental cues at `48 kHz`.

Evidence folder: `channels/pasado-oscuro/paso-dyatlov/music/ab-sft-vs-turbo/`

| Model | Steps / CFG | Track | Elapsed | Peak VRAM (alloc / reserved) |
| --- | --- | --- | --- | --- |
| `acestep-v15-turbo` | `8` / `1.0` | `cold-archive` (`seed=42`) | `18.29 s` | `4,640 MB` / `4,702 MB` |
| `acestep-v15-turbo` | `8` / `1.0` | `tension-urals` (`seed=42`) | `8.02 s` | `4,804 MB` / `4,870 MB` |
| `acestep-v15-sft` | `50` / `7.0` | `cold-archive` (`seed=42`) | `27.60 s` | `4,660 MB` / `4,716 MB` |
| `acestep-v15-sft` | `50` / `7.0` | `tension-urals` (`seed=42`) | `17.16 s` | `4,823 MB` / `4,884 MB` |
| `acestep-v15-turbo` | `8` / `1.0` | `jaws-low-bass` (`seed=77`) | `68.39 s` | `4,641 MB` / `4,714 MB` |
| `acestep-v15-sft` | `50` / `7.0` | `jaws-low-bass` (`seed=77`) | `74.72 s` | `4,681 MB` / `4,734 MB` |

Spectral distribution on `jaws-low-bass` (prompt requested `40–110 Hz` contrabass/cello minor-second ostinato, rolled-off highs above `5 kHz`):

| Model | Sub+Bass (`20–250 Hz`) | Mids (`250–2 kHz`) | Highs (`>2 kHz`) |
| --- | --- | --- | --- |
| `acestep-v15-turbo` | `75.3%` | `24.5%` | `0.07%` |
| `acestep-v15-sft` | **`91.1%`** | **`8.8%`** | **`0.04%`** |

Takeaway: `acestep-v15-sft` costs ~`+20 MB` VRAM and ~`+6–9 s` per `30 s` cue, while obeying strict low-end/register constraints substantially better than `turbo`.

## 4. Installed Local Checkpoints & LoRAs

- Checkpoints: `/mnt/1TB/IA/ACE-Step-1.5/checkpoints/` (`acestep-v15-turbo`, `acestep-v15-sft`, `acestep-5Hz-lm-0.6B`, `acestep-5Hz-lm-1.7B`, `Qwen3-Embedding-0.6B`, `vae`).
- Installed LoRAs (`~88 MB` each, `base_model: acestep-v15-turbo`): `rock`, `techno`, `acoustic`, `ambient`.
- Catalog paths fixed on `2026-12-29` in `/mnt/1TB/IA/ACE-Step-1.5/checkpoints/loras/catalog.json` (previously pointed to stale `/mnt/1TB/ace-step-loras`).
- Rejected on 8 GB VRAM: `Notid/acestep-cinematic-soundtrack` (`1.3 GB` adapter, CUDA OOM alongside 2B base).

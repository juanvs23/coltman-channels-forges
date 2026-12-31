# inmaterium-style-25d

E2E visual/motion probe verifying the 4-layer compiled visual prompt system (`tools/compile_visual_prompts.py`) + 2.5D motion stack for `desde-el-inmaterium` (`dark-fantasy-animated` + recurring host *El Bibliotecario*).

- **Date:** 2026-12-30
- **Style tested:** `dark-fantasy-animated` (`catalogs/styles/dark-fantasy-animated.yaml`)
- **Host reference:** `channels/desde-el-inmaterium/branding/inquisidor-biblioteca-v1.jpg`
- **Engine:** `image-generator` (`gemini-nano-banana-3`) for 2 test plates + FFmpeg 4K-supersampled `zoompan` + deterministic particle layers (`dust.mov`, `ash.mov`) + Brand v1 PNG overlays + CC BY 4.0 bed + synced SFX (`whoosh-short`, `impact-bass-1`).
- **Evidence (gitignored):** `evidence/`
  - `test01_host_bibliotecario.jpg` (`883 KB`) — recurring host matched to `inquisidor-biblioteca-v1.jpg`
  - `test02_necrontyr_necropolis.jpg` (`700 KB`) — matching inked gothic 2D animated style
  - `demo-25d-inmaterium.mp4` (`15.17 MB`, `19.0 s`, `1080p @ 30 fps`)
  - `qa-d1.jpg`, `qa-d2.jpg`, `qa-d3.jpg`
- **Result:** PASS — crisp ink & palette consistency, zero corner signatures, zero shimmer, clean 1.2s crossfade.

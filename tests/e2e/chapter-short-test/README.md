# E2E · Báthory short test — ~10-min functional cut with v5 fixes (`chapter-short-test`)

Operator pivot deliverable (2026-12-15): after the full-chapter v5 scope was
**stopped** (snapshot in `odd/tasks/chapter-v5-polish.md`), this short test
proves the v5 fixes end-to-end in ~10 minutes instead of 37.6. Full-chapter
and v5 evidence untouched; this is a sibling directory with its own inputs.

**Final file:** `evidence/episodio-corto-v5.mp4` — **186,894,213 bytes,
h264 1280×720 + AAC 48 kHz stereo, 631.978 s (10.53 min)**, sha256
`ed897ce2…ecd5`. Verdict: **PENDING OPERATOR**.

## Selection map (verbatim lines from `full-chapter-bathory/segmented.yaml`)

Texts and every intent field (`emotion` ramp values, `music`, `visual`
shot/banner/ticker) are **unchanged**; `segmented-short.yaml` records
`orig_line` per line and `lines-short.yaml` the ordered texts. Narrative
seams between blocks are functional-test joints (documented, accepted).

| Block | Original lines | Scene arc role |
| --- | --- | --- |
| A | 1–10 | hook: the 650 without its object, the house, the queue, the open question |
| B | 12, 14–17 | world: war 1593–1606, castle service, the price of protection |
| C | 39–43 | her road: administers, Čachtice, husband dies 1604, widow holds the house |
| D | 56–61 | escalation: girls arrive under promises; some never return |
| E | 84–93 (84–88, 92–93) | the 1610 order: notaries, 52 declarations, no prior complaint |
| F | 103–110 | raid of 29 Dec 1610, arrest, the house entered by day |
| G | 119–122 | confessions clash: **36–51** span stated and weighed |
| H | 131–136 | reveal: Bytča 2 & 7 Jan 1611 — **80** charged, ≤51 confessed, she absent |
| I | 188–192 | closure: dies untried Aug 1614; archive keeps numbers, not names |
| J | 202–203 | empty chair + CTA |

58 lines, 1,508 words. Ramp across the seams verified clean (max adjacent
Δ ≤ 0.25 at every joint; the angry→sad switch lands on the sad 0.10 entry).
Estimated 10.34 min at the v1 measured pace; rendered **10.53 min**.

## Chain

1. **Guion** exit 0 (`evidence/guion.yaml`): 58 lines, `storyteller-grave`,
   music/visual on all 58, 30 directed emotions — ramp values verbatim.
2. **Narration** (wired IndexTTS, `VOICEFORGE_ADAPTER=indextts
   VOICEFORGE_SPEECH_ENGINE=indextts`): up → warm → `render --fragments
   --trim` → `join --no-master` → down. GPU: 323 → 5584 → **323 MiB**;
   nothing killed. 585.1 s speech + 46.8 s authored pauses = **631.947 s**.
3. **Music** (`mix_short.py`): per-group `tools/music_mix.py` (duck 12 dB,
   15/600 ms), 1 s acrossfade seams, tail padded to narration total.
   Opening groups reuse the **v5-regenerated medieval-intrigue cues**
   (already loudness-matched to −18 LUFS pre-duck in the v5 pass —no new
   ACE generation this test); reveal reuses v1 matched suspense-dark.
   Final mix **−18.04 LUFS, −1.0 dBTP**, 631.946 s.

   | Group | Span (s) | Type | Cue (read-only reuse) |
   | --- | --- | --- | --- |
   | 0 hook | 0.0–108.3 | neutral-bed→medieval | v5 `cue0-medieval-intrigue` |
   | 1 world | 108.3–162.7 | neutral-bed→medieval | v5 `cue1-medieval-intrigue` |
   | 2 her road | 162.7–216.1 | neutral-bed→medieval | v5 `cue2-medieval-intrigue` |
   | 3 girls | 216.1–286.0 | tension | v1 matched `cue3-tension` |
   | 4 investigation | 286.0–364.4 | neutral-bed | v1 matched `cue4-neutral-bed` |
   | 5 raid+confessions | 364.4–496.4 | tension | v1 matched `cue5-tension` |
   | 6 reveal trial | 496.4–554.1 | suspense-dark | v1 matched `cue7-suspense-dark` |
   | 7 closure+CTA | 554.1–631.9 | calm-resolve | v1 matched `cue11-calm-resolve` |

4. **Images** (by scene match from the chapter stills): short scenes 1–8 ←
   original 01, 02, 03, 04, 05, 06, 08, 12. Era offenders in the selected
   set —**01** (plaque, mirrored framed picture, bowler/fedora queue) and
   **05** (1900s suits/ties/peaked caps) —were regenerated in the v5 still
   pass with tightened era prompts (wool/fur period dress, stone/timber,
   candle/oil light, no modern clothing/text) and are reused here from
   `full-chapter-bathory/evidence/v5/images/` (visually verified). All
   other selected stills reused unchanged; originals untouched. (Scene 03's
   romantic-engraving castle has no modern objects and was kept.)
5. **Composition v5** (`build_composition_short.py`, adapted from the
   settled v5 builder): crossfades + Ken Burns; **all text transient** —
   banner in +0.5 s / gone +7.6 s per scene, statement front-loaded gone
   +6.7 s, ticker bursts only (opening 20 s, act transitions 16 s, reveal
   20 s), labelled timeline only at intro/dated scenes, progress bar only
   in opening/transition/closure windows; **full-screen timeline takeover**
   at 24–44 s (1610→1614 overview, markers at narration-time fractions,
   still yields); **full-screen numbers takeover** at the reveal
   (516.4–536.4 s: centered 36–51 / 80 / 650 count-ups, no still); end card
   over the final CTA line only. HyperFrames check: **0 errors**.
6. **Render + upload encode**: HyperFrames master (490,467,930 B, 6.21 Mbps,
   rendered 4m15s) → ffmpeg libx264 **CRF 21, VBV maxrate 2500k/bufsize
   5000k, preset slow, AAC 160k** → upload 186,894,213 B, **2.37 Mbps**
   (38% of master). **Only the upload encode is kept**: the master was an
   intermediate (reproducible in ~4 min from `composition/` + mix) and the
   review copy is the upload file; deleting it keeps evidence lean. Master
   sha256 at deletion: `0209418f…db`.

## Overlay dwell audit (from `evidence/overlay-audit.json`)

Max dwell per class: banner **7.1 s**, statement 5.9 s, ticker **20 s**
(bursts), timeline-labels 7.8 s, progress-bar 12 s, takeovers 20 s each,
endcard 8.5 s. Ticker windows: 0–20 (opening), 108.3/216.1/286.0/364.4
(act transitions, 16 s), 496.4 (reveal, 20 s), 554.1 (closure transition,
16 s). Progress-bar windows: 0–12 (opening), 8 s at each act transition
(108.3, 216.1, 286.0, 364.4, 496.4, 554.1), 623.1–631.9 (closure/CTA);
labelled timeline + bottom rule share the intro/dated windows
(0.3–8.1, 286.3–294.1, 364.7–372.5, 496.7–504.5, 554.4–562.2). Between
windows the frame is still + narration only —no permanent text.

## Measurements (`measure_short.py`, index venv)

- Duration: narration/mix/composition **631.95 s**, upload ffprobe
  **631.978 s** (9–11 min target met, mid-range).
- ASR (faster-whisper `small`, es, whole-file mapped per line): whole
  coverage **0.9158**, per-line mean **0.9211**, min 0.633. Lowest lines
  are the number-heavy confessions (orig 119: 0.682, 120: 0.633 —spelled
  confession figures ASR hears as digits) and orig 188 (0.704); the ear's
  call, same class as the full chapter's notes.
- Speech pace per group: 143–166 wpm (reveal group fastest at 166.1).
- Mix: −18.04 LUFS integrated, −1.0 dBTP, LRA 3.6.

## Thumbnails (gitignored `evidence/frame-short-*.png`, from the upload file)

Visually confirmed: `ticker-on` (t=5, opening burst scrolling),
`ticker-off` (t=60, clean still), `banner-dwelling` (t=112: statement +
banner + transition ticker + progress sliver), `banner-gone` (t=128: still
only, banner/statement/ticker all exited), `timeline-takeover` (t=36:
1610→1614 rule drawn, 1610 marker popped), `numbers-takeover` (t=530:
centered 51/80/650 final count-ups, still fully yielded),
`crossfade` (t=108.65: notary still ghosting into castle still).

## Evidence and risks

Committed: this README, `segmented-short.yaml`, `lines-short.yaml`,
`build_composition_short.py`, `mix_short.py`, `measure_short.py`,
`composition/{index.html, hyperframes.json, package.json, gsap.min.js}`.
Gitignored: `evidence/` (guion, fragments, narration, stems, mix, audit,
measurements, thumbnails, upload mp4) and `composition/` asset copies,
`images/` still copies.

Residual risks: narrative seams at block joints (by design, documented
above); the timeline takeover's 1610 marker sits at 0% (hook banner date)
so the overview reads 1610-at-start → 1611 → 1614 rather than an even
1610→1614 span; ticker burst speed is one translation per window (slowest
reading on the long hook before its 20 s burst ends); music seams are
1 s acrossfades between groups whose cues were matched in earlier passes;
opening-music intrigue and overlay transience at full size remain the
**operator's ear/eyes — verdict PENDING OPERATOR** at encode time.
**Operator verdict 2026-12-15 on the short test: v5 improves; background
music still too soft — must be more intense. Prologue direction: it must
speak of the legends and show the vampiresa — the story woven about her —
then dismantle it fragment by fragment, ending on the open question:
was she or was she not a villain; did she bathe in blood or not.
Follow-up: `feat/myth-first-v6`.**

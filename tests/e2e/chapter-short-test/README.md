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

---

# Addendum 2026-12-15 · Prologue-only short test v6 (`myth-first-v6`, narrowed scope)

Operator narrowed the full v6 scope mid-pass: deliver **only Act 1 — the
legend prologue** — as a ~10-minute review episode. The dismantle and
open-question parts are **NOT included** (they are part 2, a later pass).
Layout: script and stage scripts in `prologo/` (`segmented-prologo-v6.yaml`,
`lines-prologo-v6.yaml`, `write_prologo_v6.py`, `gen_cues_prologo.py`,
`mix_prologo.py`, `gen_images_prologo.sh`, `build_composition_prologo.py`,
`measure_prologo.py`, `composition/`); run evidence in
`evidence/prologo-v6/` (gitignored); final file `evidence/prologo-v6.mp4`.

**Final file:** `evidence/prologo-v6.mp4` — **217,922,519 bytes, h264
1280×720 + AAC, 752.640 s (12.54 min delivered)**, sha256
`d20381725fa126ba43af86da377f3891c9645c7873c82fb0dfcf7751e03ac7e0`.
Master kept alongside: `evidence/prologo-v6/prologo-v6-master.mp4`,
591,328,825 B, 6.29 Mbps, sha256 `2eeee4c0…8fea7`. **Verdict: PENDING
OPERATOR.**

## Script (original prologue-only writing — no selection from the chapter)

80 lines, **1,701 words**, no digits in any narration text (figures spelled;
digits only in banner/ticker metadata). Segmenter-formula estimate
(`narration_lint`, articulation 198 wpm): 1,701/198×60 = **515.5 s speech +
78.3 s authored pauses = 593.8 s = 9.90 min** (target 9.5–10.5 met).
Delivered narration is longer — 674.3 s speech (**~151 wpm** measured
articulation) + 78.3 s pauses = **752.6 s** — the same delivery-pace gap
the full chapter showed (30.55 min estimate → 37.6 min rendered). Both
numbers stated; the operator may trim for part 2 if 12.5 min delivered is
too long for the "short".

Every myth item is framed explicitly as cuento/leyenda («la historia que
se tejió»), never asserted as record; record claims appear only where the
full-chapter `source_index` carries a locator (1729 first print, the
absence of the bath in 1610–11 documents, the 650, the confessions) and
are copied into this file's `source_index`. `tools/guion.py` exit 0
(80 lines, `storyteller-grave`); `narration_lint`: ceiling 0, breath 0
(hook/floor violations are test-scale artifacts of a chapter-scale lint).

| Lines | Scene function | Content (all AS legend) |
| --- | --- | --- |
| 1–8 | hook (neutral) | "la historia que se tejió" framing; castle/vampiresa introduced as cuento |
| 9–16 | context (happy 0.10–0.24) | the ever-young countess, moonlit castle, red/black silhouette |
| 17–23 | context (happy →0.14, null bridge) | names multiply; image hardens; bridge: arrivals needed |
| 24–33 | escalation (angry 0.12–0.30) | girls arrive in the tale; some never return; fear vs need |
| 34–45 | escalation (angry →0.40→0.34) | the swelling number; "primera asesina serial" as record-book title born of the tale |
| 46–52 | escalation peak (angry 0.36→0.21) | the blood-bath tale told AS late print legend (manuscript still; no bath depiction) |
| 53–67 | turn (null → happy 0.10–0.27→0.10 → null) | 1729 print → centuries of retelling → pop-culture icon |
| 68–79 | closure (sad 0.08–0.24→0.10) | question tease: «¿Era o no una villana? ¿Se bañaba en sangre o no?» left open for part 2 |
| 80 | cta (null) | subscribe invite; next part opens the era's papers |

Emotion ramp (68 of 80 lines directed): max adjacent intent Δ **0.21**
(angry 0.21 → null bridge at line 53) ≤ 0.25; every axis switch passes a
null/low bridge; caps held (angry ≤0.40, happy ≤0.27, sad ≤0.24).

## Chain

1. **Guion** exit 0 → `evidence/prologo-v6/guion.yaml` (80 lines, music +
   visual on all 80).
2. **Narration** (wired IndexTTS): up → warm → `render --fragments --trim`
   → `join --no-master` → down. GPU 323 → 5,584 (warm/render) → 323 MiB;
   nothing killed. 80 fragments, 674.3 s speech + 78.3 s pauses.
3. **Music — all cues fresh intense** (`gen_cues_prologo.py`, ACE pt
   backend, duration = ceil(span)+2): captions carry frame drums/taiko
   low hits, hurdy-gurdy edge, dissonant low strings, male-choir drone,
   ominous pulse, strong from the first second — zero calm/soft/resolve
   language; the closing cue stays tense-unresolved. Each cue
   loudness-matched pre-duck to −18 LUFS; mixed (duck-db **8**, attack
   15 / release 600) with 1 s acrossfade seams → final mix **−18.09 LUFS,
   −1.0 dBTP**, 752.613 s.

   | Group | Type (lines) | Seed/BPM | LUFS raw→matched | RMS raw→matched (first-5s raw) |
   | --- | --- | --- | --- | --- |
   | 0 | suspense-dark (1–8) | 8601/88 | −17.4→−18.1 | −17.3→−18.0 (−25.5) |
   | 1 | suspense-dark (9–16) | 8602/92 | −14.0→−18.0 | −15.1→−19.1 (−17.9) |
   | 2 | suspense-dark (17–23) | 8603/96 | −14.7→−18.0 | −17.2→−20.5 (−20.7) |
   | 3 | tension (24–33) | 8604/100 | −15.5→−18.0 | −16.8→−19.3 (−25.1) |
   | 4 | tension (34–45) | 8605/104 | −17.6→−18.1 | −17.8→−18.3 (−32.0) |
   | 5 | suspense-dark (46–52) | 8606/98 | −18.4→−18.4 | −19.9→−19.9 (−22.0) |
   | 6 | neutral-bed (53–67) | 8607/92 | −14.1→−18.0 | −15.2→−19.1 (−24.4) |
   | 7 | suspense-dark (68–80) | 8608/84 | −15.5→−18.0 | −17.8→−20.3 (−26.0) |

   Full captions in `evidence/prologo-v6/cues-prologo.json`.
4. **Images** (flux2-klein, serial, server down after): 7 new stills —
   01 vampiresa silhouette in castle window (red drape, moon), 02 moonlit
   Čachtice, 03 candlelit hall with servants from behind, 04 arriving
   girls from behind (bottom caption strip cropped 7%), 05 hearth
   storytelling kitchen, 06 old manuscript by candlelight, 07 library of
   old books — plus **08 reused** era-clean v5 still (silent castle at
   dusk). Visually verified contact sheet: no gore, no bathing/torture
   depiction, no readable text (illegible ink texture only), no modern
   objects; aftermath/atmosphere only.
5. **Composition** (`build_composition_prologo.py`, v5 transient rules):
   crossfades + Ken Burns; banner gone +7.6 s, statement +6.7 s; ticker
   bursts at opening (20 s), four act transitions (16 s) and the peak
   baño scene (20 s, explicit — that scene shares its scene function with
   its predecessor, so the v5 transition rule alone would miss it);
   labelled timeline at intro/dated scenes; progress bar transient
   windows only; **full-screen legend-spread timeline takeover 24–44 s**
   (1610 → 1729 → HOY markers by narration time); closing question card
   over the final line. No numbers takeover (part 2 material). HyperFrames
   check: **0 errors**. Dwell audit max: banner 7.1 s, statement 5.9 s,
   ticker 20 s, timeline takeover 20 s, endcard 9.1 s.
6. **Render + encode**: HyperFrames master (591,328,825 B, 6.29 Mbps,
   rendered ~6 min) → ffmpeg libx264 **CRF 21, VBV maxrate 2500k/bufsize
   5000k, preset slow, AAC 160k** → upload 217,922,519 B, **2.32 Mbps**.

## Measurements (`measure_prologo.py`, IndexTTS venv)

- Duration: narration/mix/composition **752.61 s**, upload ffprobe
  **752.640 s**. Segmenter estimate 9.90 min vs delivered 12.54 min —
  see pace note above.
- ASR (faster-whisper `small`, es, CPU int8, whole narration file):
  whole coverage **0.9771**, per-line mean **0.9761**, min 0.842 — at
  duck-db 8 the narration remains fully intelligible to ASR (v5 short at
  duck 12 measured 0.9158 whole-file).
- Per-group speech pace: 146–160 wpm.
- F0 spot (librosa pyin, per-fragment median): max adjacent |ΔF0|
  **11.03 Hz** overall and across emotional pairs — same smoothness
  class as the v2 ramp benchmark (11.23 Hz).
- Cue energy vs the exact v5-short cue set: after −18 LUFS matching,
  mean RMS new **−19.33 dB** vs v5 **−19.23 dB** (Δ −0.10 dB; parity is
  by design of the match) and first-5s −26.38 vs −25.46 dB. The raw
  intense generations averaged **−17.14 dB RMS** before matching, and
  the bed now sits 4 dB closer under the voice (duck 8 vs 12): the
  intensity claim is timbral density + shallower duck, scored by the
  operator's ear, not a post-match loudness trick.
- Mix: −18.09 LUFS integrated, −1.0 dBTP.

## Thumbnails (gitignored `evidence/prologo-v6/frame-prologo-*.png`)

Visually confirmed: `opening` (t=5: ticker burst + statement + banner +
timeline labels over the vampiresa still), `vampiresa-clean` (t=55: still
+ narration, transient layers exited), `timeline-takeover` (t=34:
1610 → 1729 → HOY rule drawn, markers popping), `peak-ticker` (t=419:
peak ticker scrolling over the manuscript banner "El baño del cuento"),
`scene2-clean` (t=125: moonlit castle, no text layer),
`closing-question` (t=748: «¿Era o no una villana? ¿Se bañaba en sangre
o no?» card over the dark castle still).

## Evidence and risks

Committed: this README addendum, `prologo/segmented-prologo-v6.yaml`,
`lines-prologo-v6.yaml`, the stage scripts and
`prologo/composition/{index.html, hyperframes.json, package.json,
gsap.min.js}`. Gitignored: `evidence/prologo-v6/` (guion, fragments,
narration, cues raw/matched, mix stems, audit, measurements, thumbnails,
master + upload mp4) and still/composition asset copies.

Risks: (1) **legend framing clarity** — every myth item carries an
explicit cuento/leyenda frame in narration, banner or ticker; the blood
bath is narrated only as the late printed tale, never as record — but
listener-side bleed between "vivid tale" and "fact" is the operator's
call at full size. (2) **Delivered length** — 12.54 min against a 9.90
min segmenter estimate (delivery pace, documented precedent); a 10-min
delivered cut would need ~1,380 words at this pace. (3) **Music
intensity vs intelligibility at duck 8** — ASR coverage improved over v5,
but masking is an ear judgment; cue ceilings were gain-matched, so the
operator scores density/timbre, not raw level. (4) Inherited v5-builder
behavior: faint timeline corner labels can ghost at scene starts between
windows. **Verdict PENDING OPERATOR** (prologue structure + music
intensity); the dismantle/question completion remains part 2.
**Operator verdict 2026-12-15 on the prologue v6: narration good. Music
still does not fit — ask the music model for a high-suspense TERROR song.
Narrative correction: repeatedly saying "it's a tale/story/myth" kills the
tension — you pay off what you are selling before selling it. Prologue
scenes must be terror: a seductive, deadly murderess; treat her as a
monster through the whole chapter while the truth comes out (`the
palatine, the conspiracy, the false data` paid at the end), finishing by
leaving open whether she was a vampire or not — the viewer decides.
Images still too soft. Follow-up: `feat/myth-sell-first-v7`.**

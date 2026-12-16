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

---

# Addendum 2026-12-15 · Sell-first short v7 (`myth-sell-first-v7`)

Operator verdict on v6 prologue (narration good; music still soft; saying
«it's a tale/myth» on every line kills tension —paying off before selling)
plus the mid-run refinement (invitational turn, settled-vs-open
discipline). New structure: prologue sells the seductive deadly vampiresa
straight, monster framing held through the chapter, payoff at the end,
final question left to the viewer. Script/stage scripts in `v7/`
(`segmented-v7.yaml`/`lines-v7.yaml` at this directory's top level; v6
`prologo/` files untouched); evidence in `evidence/prologo-v7/`
(gitignored); final file `evidence/prologo-v7.mp4`.

**Final file:** `evidence/prologo-v7.mp4` — **130,682,698 bytes, h264
1280×720 + AAC 48 kHz stereo, 821.205 s (13.69 min delivered)**, sha256
`3b4bb09f…c866563`. Master alongside:
`evidence/prologo-v7/prologo-v7-master.mp4`, 278,282,591 B, sha256
`40415d4d…231b22a`. **Verdict: PENDING OPERATOR.**

## Script (80 lines, 1,905 words, no digits in texts)

Segmenter-formula estimate: 1,905/198×60 = 577.3 s speech + 67.6 s
authored pauses = **644.9 s = 10.75 min** (target 9.5–11 met). Delivered:
753.6 s speech (~152 wpm measured articulation) + 67.6 s pauses =
**821.2 s** — the same delivery-pace gap as v6 (estimate 9.90 → delivered
12.54). Both numbers stated.

| Lines | Section (banner) | Scene function | Content |
| --- | --- | --- | --- |
| 1–6 | **LA LEYENDA** (line 1) | hook | vampiresa sold straight: castle, burning window, beauty that does not age |
| 7–14 | | context (happy 0.10→0.24) | castle nights, red/black silhouette, servants' fear |
| 15–22 | | escalation (angry 0.12→0.26) | girls arrive in the legend version; some never return |
| 23–28 | | escalation (angry →0.40) | swelling numbers as the legend grows them; «primera asesina serial» |
| 29–34 | | escalation peak | bath tale as legend climax; immurement as the legend tells it |
| 35–37 | **LOS DOCUMENTOS** (line 35) | turn (null bridge) | first document crack: «pero en los papeles…» |
| 38–44 | | context | Thurzó order (spring 1610), notaries, ~300 declarations, mostly hearsay, no prior complaint |
| 45–52 | | escalation (angry 0.12→0.24) | raid 29 Dec 1610, house arrest, living girl account, four to Bytča, confessions 36–51 as testimony contents under torture |
| 53–57 | | reveal (sad 0.10→0.22) | Bytča 2 & 7 Jan 1611: 80 charged, three executed, Katarína imprisoned, she absent/untried |
| 58–61 | | reveal (sad →0.30) | bath absent from all 1610–11 papers; first print 1729 — stated straight as settled |
| 62–74 | **LA HIPÓTESIS** (line 62) | turn (sad descending) | payoff: palatine (husband's trustee becomes investigator), conspiracy attributed + disputed both ways, 650 second-hand register named false (Szilvásy never summoned, register never produced), records trope, bath motif from 1729 print, documented residue |
| 75–79 | | closure (sad 0.16→0.11) | invitational turn: «esto es lo que creían… ¿no es cierto? o tal vez sí… ¿seguro que era así?» — three options standing (monster of the tales / product of her world / something in between); viewer decides |
| 80 | | cta | subscribe; next chapter opens another expediente, at night |

Document/Hypothesis lines adapt `full-chapter-bathory/segmented.yaml`
(claims resolve to its `source_index`, copied into `segmented-v7.yaml`);
prologue lines are new straight-legend writing with no record claim.
«Cuento» appears only in the closing invitational lines (77–78) — the
prologue carries zero per-line hedges; framing is the section banners
plus payoff placement. Ramp verified max Δ ≤ 0.25 with null/low bridges
at every axis switch; angry ≤ 0.40, sad ≤ 0.30. `guion.py` exit 0.

## Chain

1. **Guion** exit 0 → `evidence/prologo-v7/guion.yaml` (80 lines,
   `storyteller-grave`, music/visual on all 80, section banners verified).
2. **Narration** (wired IndexTTS): up → warm → `render --fragments --trim`
   → `join --no-master` → down. GPU 323 → 5,584 (warm/render; 6,982 in
   render) → 323 MiB; nothing killed. 80 fragments, 753.6 s speech +
   67.6 s pauses = 821.2 s.
3. **Music — fresh HORROR cues** (`gen_cues_v7.py`, ACE pt backend +
   offload, checkpoints env set, duration ceil(span)+2 cap 180, seeds
   8701–8712 recorded in `evidence/prologo-v7/cues-v7.json`): captions
   demand dissonant string-cluster glissandi, frame drums/taiko low
   hits, detuned music-box figure, male-choir drone, sub-bass pulse,
   strong from the first second — zero soft/calm language; the final
   question cue ends tense with the ending held open. Loudness-matched
   pre-duck to −18 LUFS; mixed (duck-db **8**, attack 15 / release 600,
   1 s acrossfade seams) → **−18.10 LUFS, −1.0 dBTP**, 821.191 s.

   | Group | Type (lines) | Seed/BPM | LUFS raw→matched | RMS before→after (first-5s before) |
   | --- | --- | --- | --- | --- |
   | 0 | suspense-dark (1–6) | 8701/84 | −16.5→−18.0 | −20.1→−21.6 (−20.1) |
   | 1 | suspense-dark (7–14) | 8702/88 | −16.7→−18.0 | −31.8 (first5 −30.5) |
   | 2 | tension (15–22) | 8703/92 | −17.1→−18.0 | first5 −33.2→−34.2 |
   | 3 | tension (23–28) | 8704/96 | −19.1→−19.1 | first5 −18.4 |
   | 4 | suspense-dark (29–34) | 8705/100 | −15.2→−18.0 | first5 −20.6→−23.5 |
   | 5 | suspense-dark (35–37 bridge) | 8706/90 | −16.4→−18.0 | first5 −34.1→−35.7 |
   | 6 | tension (38–44) | 8707/94 | −18.2→−18.5 | first5 −25.8→−26.0 |
   | 7 | suspense-dark (45–52) | 8708/98 | −14.5→−18.0 | first5 −18.5→−22.0 |
   | 8 | suspense-dark (53–57) | 8709/102 | −15.8→−18.0 | first5 −20.4→−22.6 |
   | 9 | suspense-dark (58–61) | 8710/96 | −17.7→−18.0 | first5 −24.0→−24.2 |
   | 10 | tension (62–74) | 8711/92 | −16.2→−18.0 | first5 −23.9→−25.7 |
   | 11 | suspense-dark (75–80) | 8712/84 | −18.1→−18.5 | first5 −22.7→−23.0 |

   **Intensity delta vs v6 (objective):** after −18 LUFS matching, mean
   RMS new **−18.96 dB** vs v6 cues **−19.33 dB** (**Δ +0.36 dB**);
   first-5s RMS **−25.73 vs −26.38 dB (Δ +0.66 dB)**. Parity is largely
   by design of the loudness match; the step claimed is timbral
   (explicit horror captioning) at the same duck-8 bed — scored by the
   operator's ear. Honest residue: cues 1, 2 and 5 open quiet in their
   first 5 s raw (slow ACE entrances) despite the caption.
4. **Images — production model used.** `workers/images.md` roster:
   `moss-dmd-int8` is production, `flux2-klein-4b-gguf-q4` the test
   model. New stills 01–06 generated on **moss-dmd-int8** (1280×720,
   steps 8, ~41–46 s each, seeds 8711–8716; scene-05 took three takes —
   two rejected for an engraved bath basin the model kept inventing,
   kept in evidence as `scene-05-take{1,2}-rejected-*.png`; take 3 seed
   8735 is a plain sealed book, no bath depiction): 01 vampiresa
   silhouette/portrait in candlelit hall, red drape, moonlit castle at
   the window; 02 moonlit castle courtyard; 03 corridor of empty beds
   with bundles, servants from behind; 04 hearth kitchen rumor; 05
   closed manuscript + red wax seal (bath-legend beat, manuscript only);
   06 notary table + red wax seal (documents beat). **Style era note:**
   these were generated under the gothic-ink-wash prompt register just
   before the operator's mid-run style switch to `dark-fantasy-animated`
   (pasado-oscuro default; commits dc03a1e/a2a0f8b) — kept as instructed;
   scenes 01–06 (and reused 07–11, also ink-wash era) would need regen
   to unify under the new default. Reused era-clean, content-matched:
   07 raid gate ← v5 scene-06; 08 tribunal ← v5 scene-08; 09 library ←
   v6 prologo scene-07; 10 witness/empty chair ← v5 scene-09; 11 silent
   castle ← v6 prologo scene-08. All 11 got the stronger v7 grade (eq
   contrast **1.22** / brightness −0.08 / saturation **1.00**, vignette
   PI/3.9 — up from v5's 1.12/−0.06/0.92, PI/4.2). Visually verified:
   no gore, no bathing depiction, no torture, no minors in danger
   (backs only), no modern objects, manuscript ink is illegible texture.
5. **Composition** (`build_composition_v7.py`, v5-short builder adapted):
   crossfades + Ken Burns; all text transient (banner gone +7.6 s,
   statement +6.7 s; ticker bursts at opening/act transitions/reveal;
   labelled timeline at intro/dated scenes); **section banners as
   structural framing** (LA LEYENDA scene 1, LOS DOCUMENTOS scene 6,
   LA HIPÓTESIS scene 10 — statement + banner both name the section);
   full-screen timeline takeover 24–44 s (1610 → 1611 → 1729 → HOY);
   **numbers takeover at the register beat** (first c-650 line,
   641.9–661.9 s: 36–51 / 80 / 650 count-ups, still yields); **closing
   question card** over the open-question line held ~6 s with the three
   invitational options. HyperFrames check: **0 errors** (6 inherited
   warnings). Dwell audit max: banner 7.1 s, statement 5.9 s, ticker
   20 s, takeovers 20 s, question card 6.0 s.
6. **Render + encode**: HyperFrames master (278,282,591 B, rendered
   4m49s) → ffmpeg libx264 **CRF 21, VBV maxrate 2500k/bufsize 5000k,
   preset slow, AAC 160k** → upload 130,682,698 B, **1.27 Mbps**.

## Measurements (`measure_v7.py`, IndexTTS venv)

- Duration: narration/mix/composition **821.19 s**, upload ffprobe
  **821.205 s**. Estimate 10.75 min vs delivered 13.69 min (pace gap).
- ASR (faster-whisper `small`, es, CPU int8, whole narration): whole
  coverage **0.9349**, per-line mean 0.938, min 0.609 — intelligible at
  duck 8 (v6 measured 0.9771 whole; the denser horror bed costs some
  ASR margin, ear verdict pending).
- Per-group speech pace: 139–165 wpm.
- F0 spot (librosa pyin, per-fragment median): max adjacent |ΔF0|
  **14.58 Hz** overall; prologue peak lines 26–28 median **110.3 Hz**
  vs bridge lines 35–37 median **92.4 Hz** — a clean descent into the
  documents, no spike at the section turn.
- Cue energy: see table above (Δ +0.36 dB RMS / +0.66 dB first-5s vs
  the exact v6 cue set, post-match).
- Mix: −18.10 LUFS integrated, −1.0 dBTP.

## Thumbnails (gitignored `evidence/prologo-v7/frame-v7-*.png`)

Visually confirmed: `banner-leyenda` (t=5: LA LEYENDA banner + vampiresa
statement over the portrait still), `vampiresa-clean` (t=52: profile
silhouette, red drape, moonlit castle at window, no text layer),
`banner-documentos` (t=316: LOS DOCUMENTOS banner + statement over the
seal-wax notary still, ticker burst above), `banner-hipotesis` (t=604:
LA HIPÓTESIS over the witness/empty-chair still), `numbers-takeover`
(t=655: 51/80/650 bars final states, 650 hatched «de oídas»),
`question-card` (t=790: «¿Una vampiresa… o no?» + three options over
the silent castle).

## Evidence and risks

Committed: this README addendum, `segmented-v7.yaml`, `lines-v7.yaml`,
`v7/{write_script_v7.py, run_voice_v7.sh, gen_cues_v7.py, mix_v7.py,
gen_images_v7.sh, assemble_images_v7.py, build_composition_v7.py,
measure_v7.py}`, `v7/composition/{index.html, hyperframes.json,
package.json, gsap.min.js}`, docs (locutor-norms §9 sync, changelog),
craft (`craft/scenes.md` sell-first + screenwriter pointer), test lock
(`tests/test_oficios.py`, contract reason stated). Gitignored:
`evidence/prologo-v7*` (guion, fragments, narration, cues raw/matched,
mix stems, stills raw/graded copies, rejected takes, audit,
measurements, thumbnails, master + upload mp4).

Risks: (1) **Legend bleed** — the prologue now asserts the bath/count
straight as legend voice; record discipline holds inside
DOCUMENTOS/HIPÓTESIS (locators + attribution), but a viewer who skips
the payoff could carry legend as fact — the structural banner framing
is the operator's call at full size. (2) **Intensity vs intelligibility
at duck 8** — ASR whole coverage dropped from v6's 0.9771 to 0.9349;
masking is an ear judgment and several cues open quietly. (3) **α caps
held** (angry ≤0.40 peak lines 27–28, sad ≤0.30) — F0 spot shows no
falsetto-class spike, but the ear scores expressiveness. (4) **Delivered
length** 13.69 min vs 10.75 estimate (pace gap, documented precedent).
(5) **Style era** — all stills are gothic-ink-wash register; unifying
under `dark-fantasy-animated` is a regen pass, not done here.
**Verdict PENDING OPERATOR** (sell-first structure, terror music,
intense images). If approved, the full chapter gets the same
restructure as the following task.

---

# Addendum 2026-12-15 · v8 prologue refresh (`myth-sell-first-v7` follow-up)

Operator specs: remove the timeline entirely; explanatory infographics
(numbers + date highlights) and key questions as text; tension-and-drama
music (not generic horror pad); basin still take 1 as scene-05 final
(operator overruled the no-bathing-depiction limit for the legend
tableau — empty basin as prop allowed). Same v7 script, narration
(reused read-only, no TTS re-render), other stills, transient
banner/ticker law, crossfades/Ken Burns, CRF21 encode.

**Final file:** `evidence/prologo-v8.mp4` — **129,911,482 bytes, h264
1280×720 + AAC 48 kHz stereo, 821.205 s** (matches v7 narration exactly),
sha256 `8e95a3dc…03d07b9b`. Master: `evidence/prologo-v8/prologo-v8-master.mp4`,
sha256 `27b04c32…457d21`. v7 upload untouched (`3b4bb09f…`).
**Verdict: PENDING OPERATOR.** Composition rebuilt in `v7/composition/`
same path; builder `v7/build_composition_v8.py` (v7 builder kept as
history); evidence in `evidence/prologo-v8/` (gitignored).

## Timeline removed (proof)

Operator: no intro timeline takeover, no labelled timeline layer or
windows, no SVG timeline rule anywhere. The builder's timeline takeover
block, the labelled-timeline SVG overlay clip, its windows/tweens and
audit class are deleted. The transient top progress bar remains only in
its v5 short windows (opening 12 s, act transitions 8 s, closure) — it
is not the timeline.

Grep proof on the built composition source (`v7/composition/index.html`):
`grep -ci timeline` = 3 lines, all the GSAP library API
(`const tl = gsap.timeline(...)`, `window.__timelines[...]`) — zero
timeline artefacts: no `tltake`, no `tl-rule`, no `tl-labels` in HTML,
CSS or JS. Audit classes in `evidence/prologo-v8/overlay-audit-v8.json`:
banner, date-highlight, progress-bar, question-card, statement,
takeover-numbers, ticker — **timeline rows: []** (zero).

## Infographic / question system (new text layers, transient law kept)

- **Numbers infographic** at the register beat (first c-650 line,
  641.9–661.9 s): centered animated count/bars 36–51 / 80 / 650, big
  numerals, hatched 650 «de oídas · registro nunca producido», still
  yields — same beat as v7, infographic framing.
- **Date highlight cards** (big centered numerals, ~3.5 s holds,
  entrance/dwell/exit): 1610 «ČACHTICE» (line 1, +9 s), 1610 «LA ORDEN
  DEL PALATINO» (line 38), **300** «DECLARACIONES RECOGIDAS · CASI TODAS
  DE OÍDAS» (line 40 — the other numeric claim, same treatment),
  1610 «29 DE DICIEMBRE · LA REDADA» (line 45), 1611 «BYTČA · 2 Y 7 DE
  ENERO» (line 53), 1729 «UN SIGLO DESPUÉS» (line 60), 1614 «MUERE
  ENCERRADA» (line 74). Audit dwell 4.8 s each incl. fades.
- **Key question cards** (centered, transient): «¿QUIÉN ERA ELLA DE
  VERDAD?» (line 3), «¿QUÉ DICEN LOS PAPELES?» (bridge line 35),
  «¿QUIÉN MOVÍA LA MANO DEL PALATINO?» (hypothesis line 62), «¿ERA O NO
  UNA VILLANA?» (line 77, held ~5.5 s), then the closing end card
  «¿Se bañaba en sangre o no?» with the three invitational options held
  ~6 s. Dwell audit max: banner 7.1 s, statement 5.9 s, ticker 20 s,
  progress-bar 12 s, numbers 20 s, date-highlight 4.8 s, question-card
  7.0 s.

## Basin still (v7.1 correction carried into v8)

Operator overruled the no-bathing-depiction limit for the legend
tableau. Scene-05 regenerated on moss-dmd-int8 (`gen_images_v71.sh`):
final prompt = empty oval stone basin with still dark-red liquid
surface reflecting candlelight, nobody in/touching it, vampiresa
silhouette at the red drape far right, candle + moon window, gothic
engraving treatment, era 1610, no readable text. Three takes
(8741/8742/8743) all compliant; **take 1 (8741) selected** and swapped
into the scene-05 slot with the same v7 grade (1.22/−0.08/1.00,
PI/3.9). Why v7 rejected basins originally: takes 1–2 of v7 invented
engraved bath scenes under the then-standing no-bathing limit; take 3
(8735, plain sealed book) was kept. Under the correction those
depictions are allowed as legend props, but the new take is cleaner
(empty basin prop, presence implied) and was kept. Original v7 takes
preserved in evidence.

## Music — tension mechanics, regenerated per group

Fresh ACE cues per consecutive (type,mood) group (`gen_cues_v8.py`,
pt backend + offload, checkpoints env, duration ceil+2 cap 180, seeds
8801–8812 in `evidence/prologo-v8/cues-v8.json`): captions built on
accelerating heartbeat/ostinato pulse, dissonant string swells,
detuned music-box over low drone, choir hits at peaks — strong from
the first second, final tail tense with the ending held open.
Loudness-matched pre-duck −18 LUFS; mix duck 8 / attack 15 /
release 600, 1 s seams (`mix_v8.py`) → **−18.01 LUFS, −1.79 dBTP**.

Objective energy vs the exact v7 cue set (`measure_v8.py`):

| Measure (12 cues, mean) | v8 tension | v7 horror | Δ |
| --- | --- | --- | --- |
| LUFS raw (pre-match) | −14.45 | −16.79 | **+2.34 dB** |
| RMS raw | −15.61 dB | −17.59 dB | **+1.98 dB** |
| RMS first-5s raw | −20.69 dB | −24.35 dB | **+3.66 dB** |
| RMS after −18 match | −19.21 dB | −18.96 dB | −0.25 dB |
| RMS first-5s after match | −24.29 dB | −25.73 dB | +1.44 dB |

Per-cue (seed, BPM, LUFS raw→matched, first-5s raw→matched):
8801/88 −13.5→−18.0, −19.3→−23.8 · 8802/92 −15.2→−18.0, −20.8→−23.6 ·
8803/96 −13.1→−18.0, −16.6→−21.5 · 8804/100 −13.5→−18.0, −20.9→−25.4 ·
8805/104 −18.4→−18.6, −20.2→−20.4 · 8806/92 −14.9→−18.0, −15.1→−18.2 ·
8807/96 −12.5→−18.0, −27.0→−32.4 · 8808/100 −13.1→−18.0, −18.2→−23.1 ·
8809/104 −16.6→−18.0, −20.1→−21.5 · 8810/98 −14.3→−18.0, −17.7→−21.5 ·
8811/94 −13.2→−18.0, −28.9→−33.7 · 8812/88 −15.1→−18.0, −23.4→−26.3.
Reading: the tension generations arrive objectively hotter and open
much stronger (first-5s raw +3.66 dB mean); after loudness matching
the beds sit at parity RMS with first-5s still +1.44 dB — the step is
in the opening attack/ostinato density, scored by the operator's ear.
Honest residue: groups 6 and 10 still open quiet first-5s.

## Measurements / thumbnails

- Duration upload ffprobe **821.205 s** = v7 narration (821.19 s) ✓
- ASR (narration reused; same file, re-measured): whole coverage
  0.9349 / mean 0.938 — unchanged by construction (new mix is not ASR'd;
  intelligibility under the new bed is the ear's call)
- F0 spot identical narration: max Δ 14.58 Hz (peak 110.3 → bridge 92.4 Hz)
- Mix: −18.01 LUFS, −1.79 dBTP, LRA 3.9
- HyperFrames check: **0 errors** (46 warnings — new card dwell classes)
- Thumbnails (`evidence/prologo-v8/frame-v8-*.png`, viewed):
  `date-highlight` (t=515: huge 1611 over Bytča tribunal table),
  `numbers-infographic` (t=655: 51/80/650 final bars),
  `question-card` (t=30: «¿QUIÉN ERA ELLA DE VERDAD?» over vampiresa
  profile), `basin-scene05` (t=275: empty stone basin centre-frame,
  dark red liquid reflecting candlelight, red drape over rim,
  silhouette at right edge — basin present, no person in it, no text),
  `closing-question` (t=789: «¿Se bañaba en sangre o no?» + three
  options over silent castle)

## Evidence and risks

Committed: this addendum, `v7/{build_composition_v8.py, gen_cues_v8.py,
mix_v8.py, measure_v8.py, gen_images_v71.sh}`, modified
`v7/assemble_images_v7.py` (v7.1 basin source), rebuilt
`v7/composition/{index.html, hyperframes.json, package.json, gsap.min.js}`
(still/mix copies gitignored), odd doc v8 section. Gitignored:
`evidence/prologo-v8*` (cues raw/matched, stems, mezcla, audit,
measurements, thumbnails, masters + upload mp4s).

Risks: (1) **card density** — date+question cards stack near scene
starts (offsets chosen after banner/statement exit, but the opening
second-half is busy); operator eyes at full size. (2) **Music opening
attack vs masking** — tension cues open +3.66 dB hotter first-5s raw;
ASR of the mix not measured (narration ASR unchanged by construction),
ear verdict pending; groups 6/10 still open quiet. (3) **Basin tableau**
now shows the legend prop the payoff debunks — sell-first discipline
holds (biography of the image is the payoff's job), taste call is the
operator's. **Operator verdict 2026-12-15 on v8: duration 13 min on a
summarized version is too long; images came out photorealistic; the top
timeline/progress bar must go — ticker text and the indicator with
background must never show together, one element or the other.
**Style clarification (2026-12-15): the last versions' images are nearly
photorealistic — wrong; the intended look is dark-age ANIMATED illustration
(the inmaterium former default style now on pasado-oscuro's profile), not
photo.**

---

# Addendum 2026-12-15 · Short v9 (`short-v9-style`): true 10 min, dark-age animated stills, top bar gone

Operator verdict on v8 addressed in full (contract `odd/tasks/short-v9-style.md`
T1–T5): (1) the summarized test delivered 13.7 min, not ~10 — estimates used the
stale Chatterbox articulation 198 while IndexTTS-2.5 measures ~152; (2) stills
came out nearly photorealistic — intended look is dark-age ANIMATED
illustration (`dark-fantasy-animated`, now pasado-oscuro's profile default);
(3) the top timeline/progress bar is deleted entirely — ticker text and an
indicator with background never coexist; one element or the other.

**Final file:** `evidence/prologo-v9.mp4` — **90,488,102 bytes, h264 1280×720 +
AAC 48 kHz stereo, 599.317 s (9.99 min delivered — inside the 9.5–10.5 min
target)**, sha256 `9dae6c85…29c4` (full: `9dae6c852efea2cb2ed347283c3b6937193b7df11d7766d9bc579adc4a0029c4`).
Master alongside (gitignored): `evidence/prologo-v9/prologo-v9-master.mp4`,
166 MB, sha256 `fdd2e914…e5c9910a`. **Verdict: PENDING OPERATOR.** Script/stage
scripts in `v7/` (`write_script_v9.py`, `gen_images_v9.sh`,
`assemble_images_v9.py`, `run_voice_v9.sh`, `mix_v9.py`,
`build_composition_v9.py`, `measure_v9.py`); `segmented-v9.yaml` +
`lines-v9.yaml` at this directory's top level; composition rebuilt in
`v7/composition-v9/` (v8 composition in `v7/composition/` preserved as
history); evidence in `evidence/prologo-v9/` (gitignored).

## T1 — Rate recalibration (pasado-oscuro only; inmaterium untouched)

| Rate | Old (Chatterbox-era) | New (measured IndexTTS-2.5) | Measured evidence |
| --- | --- | --- | --- |
| `articulation_wpm` | 198 | **152** | full-chapter groups 149–165 wpm; prologue groups 146–160 wpm |
| `reading_rate_wpm` (global) | 155 | **140** | delivered globals ~132 (chapter) / ~139 (prologue-short); 140 also = original reference-MP3 global |

The stale profile comment ("fixed ~198 wpm … the gap is SPACING (~170 with
1.2 s)") is replaced by dated provenance naming both measurements. Validation:
`python3 tools/validate.py pasado-oscuro` OK. The v9 render itself closes the
loop: 1,394 words delivered in 549.7 s speech = **152.2 wpm**, speech estimate
550.3 s at the declared 152. Test locks updated with the contract reason stated
in-code before the edit (operator verdict + measured pace): the per-channel
rate lock in `tests/test_narration_lint.py` (155/198 → 140/152), plus two
chapter-scale estimate ceilings that were computed at 198 (`test_chapter_script`
32 → 36 min at the script's true 35.04 min estimate; `test_bathory_chapter_script`
34 → 40 min at 38.96 min, delivered chapter measured 37.6 min) — the locked
scripts themselves are unchanged. `docs/locutor-norms.md` §3/§9 synced with the
dated supersession. `desde-el-inmaterium` profile untouched (its IndexTTS
articulation is unmeasured — not invented).

## T2 — True-10-min script (58 lines, 1,394 words)

Source verified: `segmented-v7.yaml` is the v8 source (v8 reused the v7 script
and narration read-only). `write_script_v9.py` cuts **22 whole lines (511
words)** — kept lines verbatim (text, emotion ramp, music, visual, pause,
claims), each recording `orig_line` (its v7 index); no new prose, **no
intensity adjustments needed** (max adjacent seam Δ = 0.25 at the orig 34→35
null bridge, ≤ profile `max_step`; every axis switch keeps its v7 bridge).

Cut map (orig v7 lines): 11–13 redundant castle-fear restatements; 16, 21
arrival-mechanism details; 25–26 rumor-mechanism restatements; 31–32
bath-reception restatements; 36–37 meta bridge lines; 41 hearsay-majority
restatement; 46–47 raid-mechanism details (living-girl account 48 and
torture-routine 50 kept); 57 enclosed-untried restatement; 59, 61 bath-absence
restatements; 65 hypothesis restatement; 71 record-books, 72 bath-motif
repeat, 73 documented-residue restatement; 79 closing-loop restatement.
Arc preserved: hook legend (orig 1–6) → vampiresa peak (23–28) → bath legend
(29–30, basin still) → documents/numbers (38–44, 45–52) → register/numbers
moment (66–70, c-650 + numbers infographic) → open-question close (75–78) + CTA.

Estimate (segmenter formula at the recalibrated 152): 1,394/152×60 = 550.3 s
speech + 49.6 s authored pauses = **599.9 s = 10.00 min**. Delivered narration
598.3 s (549.7 s speech + 48.6 s materialised pauses as joined); upload ffprobe
**599.317 s**. The estimate finally tells the truth (Δ −0.1%). `guion.py` exit 0
(58 lines, `storyteller-grave`, music+visual on all 58, 43 directed emotions);
`narration_lint` shows only the pre-existing test-scale classes (breath/ceiling
lines carried over from v7, hook/floor artifacts of a chapter-scale lint on a
10-min piece — v7 showed the same classes, 14 violations vs v9's 9 after cuts).

## T3 — Stills in dark-age ANIMATED style (diagnosis + fix)

**Why v8 went photoreal:** the generation scripts never passed a style name —
the image service request vocabulary is prompt-only (no style field exists,
`workers/images.md`) — and their prompt suffix was the old ink-wash register
(“dark gothic ink wash illustration”, `gen_images_v7.sh`; “gothic engraving
style illustration”, `gen_images_v71.sh`), written before the operator's switch
to the `dark-fantasy-animated` default, with scenes 07–11 reused from earlier
ink-wash/photo-era passes. Moss at those weak qualifiers rendered near-photo.
**Fix (verified before committing to all 11):** one test still on moss-dmd-int8
with the explicit animated register (2D animated series, painterly cel-shading,
bold angular ink outlines, hand-painted animation still — the profile default
style's register, loaded through the door) came back unmistakably animated
(`evidence/prologo-v9/images-raw-test/scene-01-moss.png`, viewed). Moss honors
the animated look when asked in that register, so production model stays
(flux2-klein fallback not needed). All **11 stills regenerated** on moss
(1280×720, steps 8, seeds 8911–8921), same subjects/compositions as the v8
approved set — vampiresa profile at the window (01), moonlit castle courtyard
(02), corridor of empty beds with bundles (03), hearth kitchen (04), **empty
oval basin with dark-red liquid, red drape, silhouette at the drape** (05, the
v8 basin composition), notary table + red wax seal (06), torchlit raid gate
(07), Bytča tribunal table/sealed act/empty chair (08), library shelves with
scribe (09), witness with hand raised (10), silent castle over the village
(11). Era 1610 + hard limits unchanged in every prompt (no gore, no bathing
act — empty basin prop only, nobody in/touching it; no minors in danger;
manuscript ink is illegible pseudo-script texture only, verified at full size
on scene-06; no modern objects).

**Grade deviation (measured):** the v8 grade (eq 1.22/−0.08/1.00, vignette
PI/3.9) was tuned for photographic stills and crushes cel flats — on the
scene-05 raw it drops mean luma 14.2 → 1.9 (98.0% of pixels < 25) and the
silhouette, red liquid and wall texture vanish (raw vs graded both viewed).
v9 therefore grades eq contrast=1.05 / saturation=1.05 only (scene-05 mean
luma 14.2 → 10.5; every subject verified visible). Deviation documented in
`assemble_images_v9.py`, not silent.

Contact sheet (`evidence/prologo-v9/stills-contact-v9.png`, viewed frame by
frame): 01 vampiresa profile/red drape/moon window; 02 moonlit courtyard,
cobbles, one lit tower window; 03 candlelit corridor, empty beds + bundles,
two distant figures; 04 hearth kitchen, women kneading/listening; 05 basin
centre-frame, dark-red liquid reflecting candlelight, red drape over rim,
silhouette at right drape; 06 parchment/quill/inkwell/red seal/candle;
07 torchlit gate entry, silhouettes from behind; 08 tribunal table, sealed
act, empty chair, tall window; 09 bookshelves + scribe at candlelit desk;
10 witness hand raised at declaration table; 11 silent castle above sleeping
village at dusk. **Every still reads painted/animated; zero photoreal frames.**

## T4 — Top bar gone (ticker is the only top element)

`build_composition_v9.py` (v8 builder lineage) deletes the top indicator
element, its windows, tweens, CSS and audit class completely — the token does
not occur in the builder. Date/question card anchors remapped to v9 line
numbers (orig 1/38/40/45/53/60/74 → v9 1/27/29/33/39/44/53; orig 3/35/62/77 →
v9 3/26/45/56); all 11 shot-group scenes preserved. Grep proof on the built
composition: `grep -ci progress v7/composition-v9/index.html` = **0** (and 0 in
the builder). Audit (`evidence/prologo-v9/overlay-audit-v9.json`): classes
ticker/banner/statement/takeover-numbers/date-highlight/question-card —
**progress-bar rows: []**; ticker windows 0–20 s (opening), 16 s at each act
transition/reveal (57.4, 98.3, 230.7, 307.8, 374.4–394.4 reveal 20 s, 437.9,
540.6) are the only elements occupying the top strip (y < 43 px) at any time —
no frame carries two top elements. HyperFrames check: **0 errors** (7 warnings,
inherited classes: medallion type floor, ticker dwell, dead stretches).

## T5 — Chain, measurements, thumbnails

1. **Guion** exit 0 → `evidence/prologo-v9/guion.yaml` (58 lines verified above).
2. **Narration** (wired IndexTTS, env tokens as v7/v8): up → warm →
   `render --fragments --trim` → `join --no-master` → down. GPU free/used:
   7535/323 → 2274/5584 (warm) → 876/6982 (render peak) → 7535/323 MiB
   (down); nothing killed. 58 fragments, 549.7 s speech + pauses = 598.3 s.
3. **Music — v8 cues reused, no new ACE:** the kept lines preserve all 12 v8
   (type, mood) groups in the same order (asserted in `mix_v9.py` against the
   v8 mix report), so `evidence/prologo-v8/cues-matched/cue0–11-tension.wav`
   are reused read-only by group (cue energy delta 0.0 dB by construction).
   Mixed duck 8 / attack 15 / release 600, 1 s seams (`mix_v9.py`) →
   **−17.99 LUFS, −1.34 dBTP**, 599.280 s. Group spans: 0.0–57.4, 57.4–98.3,
   98.3–153.2, 153.2–190.5, 190.5–230.7, 230.7–241.4 (single bridge line),
   241.4–307.8, 307.8–374.4, 374.4–414.8, 414.8–438.0, 438.0–540.6, 540.6–599.3.
4. **Images:** §T3 above (moss, animated register, seeds 8911–8921).
5. **Composition/render/encode:** §T4 above; HyperFrames master (rendered
   3m25s) → ffmpeg libx264 **CRF 21, VBV maxrate 2500k/bufsize 5000k, preset
   slow, AAC 160k** → upload **90,488,102 B, 1.21 Mbps**.

Measurements (`measure_v9.py`, IndexTTS venv, `evidence/prologo-v9/measurements-v9.json`):

- Duration: narration 598.28 s, mix/composition 599.28 s, upload ffprobe
  **599.317 s (9.99 min)** — estimate 599.9 s, delivered within 0.1%.
- ASR (faster-whisper `small`, es, CPU int8, whole narration): whole coverage
  **0.9168**, per-line mean 0.9204, min 0.609 (lowest: the number-heavy
  confession lines 35/37/33/38 — spelled figures ASR hears as digits, same
  class as v8's notes; v8 whole-file was 0.9349 on its longer line set).
- Per-group speech pace: 144.3–167.1 wpm (overall 152.2 wpm — the declared
  articulation validated on the delivered render).
- F0 spot (librosa pyin, per-fragment median): max adjacent |ΔF0| **16.78 Hz**
  (pair 23→24); prologue peak (orig 27–28) median **112.32 Hz** → bridge
  (orig 35) **92.5 Hz** — clean descent into the documents, no spike.
- Mix: −17.99 LUFS integrated, −1.34 dBTP, LRA 3.6.

Thumbnails (`evidence/prologo-v9/frame-v9-*.png`, from the upload file, viewed):

- `ticker-top` (t=5: ticker strip scrolling at the very top — **no indicator
  element beneath it**, still + statement + banner only below);
- `vampiresa-clean` (t=30: animated vampiresa profile, red drape, moonlit
  castle at the window, question card over the still, no top strip);
- `basin-scene05` (t=205: animated empty stone basin centre-frame, dark-red
  liquid reflecting candlelight, red drape over rim, silhouette at right
  drape, no text layer);
- `castle-clean` (t=75: animated moonlit courtyard, cobbles/mist/one lit
  window, no text layer);
- `numbers-infographic` (t=482: 51/80/650 bars at final count-up states,
  650 hatched «de oídas · registro nunca producido»);
- `closing-question` (t=580: «¿Se bañaba en sangre o no?» + three options
  over the animated silent castle/village).

## Evidence and risks

Committed: this addendum, `segmented-v9.yaml`, `lines-v9.yaml`,
`v7/{write_script_v9.py, gen_images_v9.sh, assemble_images_v9.py,
run_voice_v9.sh, mix_v9.py, build_composition_v9.py, measure_v9.py}`,
`v7/composition-v9/{index.html, hyperframes.json, package.json, gsap.min.js}`
(still/mix copies gitignored), profile + test-lock recalibration, locutor-norms
sync, changelog entry, odd doc. Gitignored: `evidence/prologo-v9*` (guion,
fragments, narration, stems, mezcla, audit, measurements, thumbnails, contact
sheets, test still, masters + upload mp4) and `v7/images-v9/`,
`v7/images-raw-v9/` still copies.

Risks: (1) **Grade deviation** — the v8 eq grade is measurably destructive on
cel stills (§T3 numbers); if the operator wants the darker photographic grade
back over animated raws, that is a one-filter change, but frames will crush
as measured. (2) **Scene-09 subject drift** — the library still centres a
scribe at a desk with bookshelves at the left edge (animated, era-clean) rather
than the v8 shelves-only composition. (3) **Cut seams** — whole-line cuts are
bridged and ramp-valid, but three narrative joints are tighter than v7 (bath
peak → arrest at orig 30→33; declarations → handful-saw at 40→42; 650-haystack
→ death at 70→74); the operator's ear at full size scores them. (4) **ASR
margin** 0.9168 whole-file at duck 8 — intelligible, number lines weakest, as
in every pass. (5) The chapter-scale estimate ceilings in the two chapter
script tests now lock at the recalibrated estimates (36/40 min) as sanity
locks; the SEO target range remains a per-chapter brief decision, not a
forever lock. **Verdict PENDING OPERATOR** at encode time —
**operator verdict 2026-12-15 on v9: visual level fine, story fine, music
fine. One fault: when the flyer/banner indicating the moment shows, BOTH
texts keep showing at once — text elements must be exclusive: one text
on screen at a time (show → read → disappear → next). Follow-up:
`feat/text-exclusivity-v91`.**

---

# Addendum 2026-12-16 · Short v9.2 (`text-exclusivity-v91` branch, amended scope)

Operator amendment folded in before any v9.1 render (the v9.1 composition was
built and audited, never rendered — no `prologo-v9.1.mp4` exists): on v9,
«el tiempo muy corto y el contenido se siente contenido, dale algo más de
espacios entre los segmentos» — the 10-min cut feels cramped. Amended
deliverable is **v9.2**: text exclusivity (the v9 fault) **plus** restored
content and airy pauses. Everything else from v9 stands (animated stills,
ticker sole top element, tension cues, CRF21 encode). `prologo-v9.mp4`
untouched (sha256 `9dae6c85…29c4` re-verified).

**Final file:** `evidence/prologo-v9.2.mp4` — **111,208,208 bytes, h264
1280×720 + AAC 48 kHz stereo, 820.672 s (13.68 min delivered)**,
sha256 `07d55aac6d9426ef478509346c4336a616f47715e7a970034039a8893863c1de`.
Master alongside (gitignored): `evidence/prologo-v92/prologo-v92-master.mp4`,
sha256 `53c5533f…abab`. **Verdict: PENDING OPERATOR.** Scripts in `v7/`
(`write_script_v92.py`, `assemble_fragments_v92.py`, `run_voice_v92.sh`,
`mix_v92.py`, `build_composition_v92.py`, `measure_v92.py`; the v9.1 builder
`build_composition_v91.py` kept as the scheduler's first form);
`segmented-v92.yaml` + `lines-v92.yaml` at top level; composition in
`v7/composition-v92/`; evidence in `evidence/prologo-v92/` (gitignored).

## Restoration map + airy pauses (estimate math)

17 of the 22 lines cut in v9 restored at original positions/intents from
`segmented-v7.yaml`, verbatim except pauses (`orig_line` recorded; verified
programmatically: 0 non-pause mismatches over 75 lines): orig **11, 13, 16,
21, 26, 31, 32, 37, 41, 46, 47, 57, 59, 65, 71, 72, 79**. Five stay cut
{12, 25, 36, 61, 73} — the most redundant restatements. Ramp revalidated:
max adjacent Δ **0.25** (orig 34→35 null bridge), no intensity changes; all
11 shot groups preserved (v9 stills reused by shot, no missing stills).

Pause band **raised for this piece only** (operator-directed exception —
global segmenter craft band and profile policy unchanged): ordinary **1400
ms** (51 lines), beat lines (v7 pause ≥ 1000 ms) **1600 ms** (13),
shot-group boundaries **2000 ms** (11). Mean pause **1523 ms** (manifest).

Estimate at articulation 152: 1,788 words → 705.8 s speech + 114.2 s pauses
= **820.0 s = 13.67 min**. Delivered: narration joined 818.6 s (join drops
only the trailing pause), composition span 820.639 s, upload ffprobe
**820.672 s (13.68 min)** — estimate and delivered agree to 0.1%, inside the
13–15 min target. Audio chain: 58 kept lines **reuse v9 fragments read-only**
(mapped by orig_line); only the 17 restored lines rendered (wired IndexTTS,
GPU free 7535 → 2274 → 876 → 7535 MiB across up/warm/render/join/down,
nothing killed; restored render 156.8 s speech); one manifest assembled with
new pauses (`assemble_fragments_v92.py`) and joined. Music: 12 v8 tension
cues reused by (type,mood) group (sequence asserted in `mix_v92.py`; all
restored lines fall inside existing groups, no new ACE), duck 8, 1 s seams →
**−17.96 LUFS, −2.53 dBTP**, 820.639 s.

## Text-exclusivity scheduler (design + audit proof)

Former fault measured on the v9 audit: banner×statement overlap **5.90 s in
all 11 scenes** + question×date 3.24 s in scene 6. The v9.1/v9.2 scheduler
(`build_composition_v92.py`, from `build_composition_v91.py`) registers every
text window per scene and sequences them with zero overlap among
{statement, banner, date-highlight, question-card, takeover-numbers}:

- **Fixed windows first:** statement (in +0.8 s, gone +6.7 s, unchanged),
  banner chained to the instant the statement is gone (exit +6.5 s, gone
  +7.1 s from entrance — a 7.1 s audit window, inside the 6–8 s dwell band),
  numbers takeover (register beat, 20 s, still yields), closing endcard.
- **Deferrable cards:** date highlights at their line beat only if free,
  else next free slot in the same scene (recorded); a date card with no
  in-scene slot drops (date remains in banner/ticker data). Question cards
  same rule (dates placed before questions). **Result: 5 shifts, 0 dropped**
  — datecard0 (1610 Čachtice) +4.8 s → 13.8; datecard3 (raid) +4.8 → 427.8;
  datecard4 (Bytča) +4.8 → 522.6; qcard1 («¿Qué dicen los papeles?»)
  +16.0 → 338.1 (after banner + the 1610-order date card); qcard2
  («¿Quién movía la mano del palatino?») +5.8 → 612.7. One scene-lookup
  epsilon bug (float boundary at a scene-first line) was caught by the drop
  firing at build time and fixed before render.
- **Ticker = separate zone** (top strip, sole element there) — exempt,
  stated in the audit JSON (`text_exclusivity.ticker_zone`).
- **Assertion:** builder fails the build on any pairwise overlap; output
  `text-exclusivity ASSERTED: pairwise overlaps=0 across 11 scenes`.
  Independent re-check from the audit rows (not the scheduler registry):
  **0 overlaps**.

Text-window table (visible windows, seconds; from
`evidence/prologo-v92/overlay-audit-v92.json`, `text_exclusivity`):

| Scene | Windows in/out |
| --- | --- |
| 1 | statement[0.8–6.7]; banner[6.7–13.8]; date-highlight[13.8–18.6]; question-card[27.9–34.4] |
| 2 | statement[62.2–68.1]; banner[68.1–75.2] |
| 3 | statement[124.8–130.7]; banner[130.7–137.8] |
| 4 | statement[202.8–208.7]; banner[208.7–215.8] |
| 5 | statement[252.7–258.6]; banner[258.6–265.7] |
| 6 | statement[314.9–320.8]; banner[320.8–327.9]; date-highlight[333.3–338.1]; question-card[338.1–344.6]; date-highlight[357.1–361.9] |
| 7 | statement[414.8–420.7]; banner[420.7–427.8]; date-highlight[427.8–432.6] |
| 8 | statement[509.6–515.5]; banner[515.5–522.6]; date-highlight[522.6–527.4] |
| 9 | statement[565.1–571.0]; banner[571.0–578.1]; date-highlight[586.3–591.1] |
| 10 | statement[599.7–605.6]; banner[605.6–612.7]; question-card[612.7–619.2]; takeover[644.0–664.0]; date-highlight[734.3–739.1] |
| 11 | statement[747.4–753.3]; banner[753.3–760.4]; question-card[772.3–779.3]; question-card[784.1–790.1] |

Rule codified in `workers/render.md` (text-exclusivity invariant; ticker
zone separate). HyperFrames check: **0 errors** (44 warnings, inherited
classes). Grep proof: `grep -ci progress` = **0** on built HTML.

## Measurements / thumbnails

- Duration: narration 818.639 s, mix/composition 820.639 s, upload
  **820.672 s** (13.68 min; v9 was 599.317 s). Size 111,208,208 B,
  **1.08 Mbps** (v9: 90,488,102 B, 1.21 Mbps — longer film, calmer encode).
- ASR (whole narration): **0.9329 whole / 0.9369 mean / min 0.609** (restored
  lines included; lowest is a number-heavy confession line, same class).
- Speech pace overall **151.9 wpm** (groups 141.0–165.1) — 152 holds.
- F0 spot: max adjacent Δ **14.58 Hz**; peak (orig 27–28) 112.32 Hz →
  bridge (orig 35) 92.5 Hz. Mix −17.96 LUFS, −2.53 dBTP, LRA 4.3.
- Thumbnails (`evidence/prologo-v92/frame-v92-*.png`, viewed; ticker strip
  at top in the first three is the exempt separate zone):
  `statement-only` (t=3: «LA VAMPIRESA DE ČACHTICE» alone — in v9 the banner
  was already up over it), `banner-only` (t=9.5: LA LEYENDA banner alone,
  statement gone, date card deferred), `date-only` (t=15: big 1610
  ČACHTICE alone, banner gone), `question-only` (t=340: «¿QUÉ DICEN LOS
  PAPELES?» alone over the notary still).

## Evidence and risks

Committed: this addendum, `segmented-v92.yaml`, `lines-v92.yaml`,
`v7/{write_script_v92.py, assemble_fragments_v92.py, run_voice_v92.sh,
mix_v92.py, build_composition_v92.py, measure_v92.py, build_composition_v91.py}`,
`v7/composition-v92/{index.html, hyperframes.json, package.json, gsap.min.js}`
(still/mix copies gitignored; `composition-v91/` built but never rendered —
superseded before render by this amendment), `workers/render.md` invariant,
changelog, odd-doc note. Gitignored: `evidence/prologo-v92*` (restored
guion/fragments, combined manifest, narration, stems, mezcla, audit,
measurements, thumbnails, master + upload mp4).

Risks: (1) **deferred cards land late** — qcard1 shifted +16.0 s (into the
order line's span; still documents-apt), three date cards +4.8 s; none
dropped. Dense scene starts therefore read statement→banner→date in
sequence, which is the operator's rule but stretches the first ~20 s of
dated scenes. (2) **Air vs pace** — 13.68 min at mean pause 1523 ms is the
test-scoped feel the operator asked for; ASR coverage actually rose
(0.9329 vs v9 0.9168) with the restored lines back. (3) The v9.1 composition
exists on disk unrendered; only v9.2 is the deliverable. **Verdict PENDING
OPERATOR** (exclusivity + restored/airier cut). **Operator verdict
2026-12-16 on v9.2: rhythm better; background music acceptable; script
improves but must move faster — bombard the viewer with intrigue, the
prologue has 15 seconds to capture him or he leaves, and this prologue
fails there. Marquee and floating text still appear together: remove the
floating text, keep only the marquee entering from the lower left; the
top cintilla makes no sense — use HTML only when marquees are needed.
Add more images. NO new video until the operator says so.**

---

# Addendum 2026-12-16 · v8 narration test — script + voice ONLY (`myth-sell-first-v7` scope change)

Operator scope change superseding the video deliverable for this pass:
**script + narration test only — no music, no images, no composition,
no video render.** (The v8/v9 music, stills, compositions and videos
already rendered stay on disk untouched in `evidence/prologo-v8*` /
`evidence/prologo-v9*`; they are simply not continued.)

**Script:** `segmented-v8.yaml` / `lines-v8.yaml` (v7 files untouched) —
75 lines, 1,661 words. Base = the v9 tone script trimmed for the
recalibrated articulation: 5 redundant lines deleted (v9 L11/L22/L31/L36/L61),
~31 lines shortened to plain short sentences; every beat, claim and
intent field kept. Estimate by the segmenter formula at 152 wpm:
1,661/152×60 = 655.7 s speech + 63.6 s authored pauses = **719.3 s =
11.99 min**. Music/visual intent fields remain in the segmented file
for continuity but are **not rendered this pass**.

**Structure map:** PROLOGUE (new v8 lines 1–31: legend/monster sold
straight, captures in the first 15 s — L1 castle/window, L2 name) →
BRIDGE (32–34, first document crack) → DOCUMENTOS (35–55: order,
declarations, raid, confessions, Bytča, bath-absent/1729) → PAYOFF
LA HIPÓTESIS (56–68: palatine, conspiracy both ways, 650 false register,
documented residue) → CLOSE (69–75: invitational open question +
CTA; viewer decides).

**Tone applied (before → after):**

| Beat | v7 (informative/flat) | v8 (raw, ironic, epic) |
| --- | --- | --- |
| Irony at the myth | «Ese título recorre Europa con su nombre pegado a la frente.» | «Título de imprenta y de feria, para una condesa sin juicio que la oyera.» (irony targets the myth-makers, never victims) |
| Just punishment plainly | «Tres de los cuatro fueron ejecutados.» | «Tres de los cuatro fueron ejecutados por sentencia del tribunal. Castigo claro, dicho sin vueltas.» |
| Victims, one clean stroke | (numbers only) | «Fueron hijas antes que números: respeto, ni una más de lástima.» — then narrative moves |
| Epic, not tragic (close) | «La leyenda ya dio su respuesta… Y eso, en este caso, es lo honesto.» (laments, informative) | «La leyenda ya cerró su puerta de un portazo. La suya queda abierta, de par en par: crúcenla ustedes, con los papeles en la mano.» |

**Narration:** `evidence/guion-v8.wav` (joined, authored pauses) —
**717.5 s (11.96 min)**, sha256 `04b8f327…df0d9e076`. Wired IndexTTS
(up → warm → render changed lines → down; GPU 323→5,584→323 MiB in
`evidence/prologo-v8test/voice-stage.log`; nothing killed). Fragment
reuse by identical text+emotion: **41 lines reuse v7 fragments, 2 reuse
v9 tone fragments** (immurement irony, pity stroke), **32 lines newly
rendered** (shortened/tone lines). Splice/assemble script:
`v7/assemble_narration_v8.py`; script builder `v7/write_script_v8.py`.

**Measurements** (`v7/measure_narration_v8.py`, IndexTTS venv):
delivered 717.5 s vs estimate 11.99 min (recalibration validated);
speech pace mean **153.5 wpm** (range 113.5–199.2); pauses 63.6 s total
(mean 848 ms); ASR (faster-whisper `small`, es, CPU int8, whole file)
coverage **0.9284** whole / 0.9321 per-line mean / min 0.565; F0 spot
max adjacent Δ **14.15 Hz**, angry-peak lines (24–28) median 115.8 Hz
vs bridge (33–35) 93.7 Hz. `guion.py` exit 0.

Risks: ASR min line (0.565) is number-heavy confession text as before;
the 199 wpm outlier is a short hook line; irony density in the prologue
is the operator's ear call — script+voice only this pass. **Verdict
PENDING OPERATOR (script + voice).**

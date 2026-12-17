# Voz-canal-v2 — channel voice v2 candidates + per-channel music typology

**Feature:** `voice-music-catalog` · **Operator verdict 2026-12-17: voice
candidates REJECTED** — they sound stuck in a funnel / like a damaged
speaker (the −6 st derive resamples formants; that artifact is the cause,
not the design brief). Nothing adopted: `pasado-oscuro` still declares
`narrator.voice: storyteller_grave`. Music concept corrected by the
operator: not a fixed catalog — a FILTER on the generation inspiration
per moment (pause moments keep the channel air but paused; impact
moments — opening, a fight — sound strong and dramatic). See
`workers/music.md` § *Per-channel bed typology*.

Feature record: `odd/tasks/voice-music-catalog.md`. Audio products live in
`evidence/` (gitignored, rule 11); scripts (`analyze.py`, `measure.py`,
`ace_cues.py`) and this README are committed.

## T1 — Reference voice analysis (measured)

Reference: `/home/juanvs23/Documentos/El Ejército Maya que Obedecía a una
Cruz… .mp3` (3351 s). Windows: opening 0–180 s, mid 900–1080 s (~15 min),
late 2010–2190 s (~35 min), outro last 60 s. Current voice:
`tests/e2e/prueba-prologo/evidence/prologo-limpio.wav` (177.7 s,
storyteller_grave clone). Method identical for both files (`analyze.py`):
librosa pyin F0 (50–400 Hz); pace/pauses from faster-whisper `small` (es,
CPU int8, word timestamps; speech_sec = word span minus inter-word gaps
> 0.25 s); loudness by ffmpeg loudnorm; brightness = spectral centroid.
Raw numbers: `evidence/analysis-t1.json`.

| Trait | Reference (open / mid / late) | Current voice | Delta |
|---|---|---|---|
| F0 median | 77.6 / 78.5 / 80.3 Hz (outro 80.8) | 94.4 Hz | current ~+15 Hz (≈+3 st) higher |
| F0 span p10–p90 | 10.6 / 12.1 / 11.1 st | 6.5 st | current contour ~4.6 st narrower («flat») |
| Voiced ratio | 0.75 / 0.78 / 0.75 | 0.64 | — |
| Spectral centroid | 2158 / 2180 / 2289 Hz | 2359 Hz | current brighter |
| Articulation | 168 / 165 / 178 wpm (outro 182) | 173 wpm | ≈ same — pace is not the gap |
| Global pace | 129 / 134 / 139 wpm | 140 wpm | ≈ same |
| Pauses >0.2 s (median / p90) | 0.60–0.62 s / 0.74–0.82 s (53–62 per 180 s) | 0.72 s / 1.12 s (43) | current spaces wider, less often |
| Loudness (LUFS-I, LRA) | −23.5 LUFS, ~3 LU | −18.0 LUFS, 5.2 LU | mastering difference, not a voice trait |
| RMS dynamics (5 s std) | open 2.77 dB; mid/late 0.64–0.66 dB | 1.29 dB | reference body is mastered even |

Caveats, stated: pyin ran on the narration+music mix — the low tail
(p10 ≈57–61 Hz) may include bed/creak, so the span is an upper bound; the
medians are consistent across all four windows. Timbre language beyond the
numbers (deep chest weight, close-mic presence) is an **impression** from
the low zone + dark centroid, labelled as such. Numbers above are measured.

**Design consequence:** target a lower zone, darker timbre, wider-capable
contour. Spacing/contour energy also lives in render direction (emotion
dial, `instruct`); the design brief (`brief.md`) carries zone/darkness/
weight/clarity only — traits, never the reference speaker's identity.

## T2 — Ming candidates (3), IndexTTS renders, measurements

Two design attempts (see `brief.md` for the derive-assist rationale;
attempt 1 archived in `evidence/attempt1/`): Ming's Spanish "grave"
designs measured 160–188 Hz median in this runtime regardless of wording
(attempt 1: 171/179/188; attempt 2 raw: 182/164/160 — the catalog's own
designed graves read 156–195 Hz on their refs). Attempt-2 candidates were
pitch-derived −6 st (the `derive --pitch` bound) before cloning. All
`voice-forge` work ran through its CLI on the shared GPU, serially, with
snapshots; temporary slugs were removed after rendering (catalog verified:
0 `voz-v2*` voices remain; candidates exist only as evidence wavs +
recipes, re-registerable by `add` when picked).

Test lines (identical, emotions from prueba-prologo `guion-v3.yaml`):
L1 hook, L13 escalation (angry 0.3), L20 reveal (angry 0.12) — texts in
`brief.md`. Renders: `evidence/renders/cand-{a,b,c}.wav` (joined) +
per-line fragments. Candidate reference clips: `evidence/candidates/cand-{a,b,c}.wav`.

| Cand | Brief axis | Ref-clip F0 median (raw→derived) | Span | Centroid | Render F0 median / span | Articulation | ASR coverage strict* | Pickable |
|---|---|---|---|---|---|---|---|---|
| A | 65 y/o, rough/heavy | 182.3 → 129.3 Hz | 10.4 st | 1811 Hz | 133.5 Hz / 8.2 st | 172 wpm | 0.878 | no (see *) |
| B | 55 y/o, warm/heavy | 163.9 → 116.9 Hz | 11.9 st | 1818 Hz | 136.6 Hz / 9.0 st | 188 wpm | 0.878 | no (see *) |
| C | 45 y/o, projected | 159.7 → 113.2 Hz | 11.2 st | 1955 Hz | 116.9 Hz / 8.5 st | 182 wpm | 0.857 | no (see *) |

\* Coverage = script tokens matched (faster-whisper small, `measure.py`),
≥0.90 required to be pickable. Every loss on every candidate is the same
ASR artifact: «Csejte» misheard (×2 lines) and the spelled date «mil
seiscientos diez» heard as digits «1610»; no word was dropped and every
line end arrived. Counting the digit-hearing as the date heard, coverage
is A 0.939 / B 0.939 / C 0.918 — reported as a secondary read only; the
strict bar is not met, so **no candidate is pickable this pass**. The
operator's ear decides among the three wavs regardless; adoption (if any)
is a separate follow-up.

Risk, honestly: the −6 st asetrate shift moves formants too (darker,
older) and can sound processed — the ear pass is exactly what judges that.
Even derived, candidate medians (113–137 Hz rendered) sit above both the
reference (~79 Hz) and the current voice (94 Hz); what they offer instead
is darkness (centroids below the reference's), wider contour, and harder
articulation attack. Ming design variance is real: a re-run lands
elsewhere (attempt 1 vs 2 above).

## T3 — Music typology

Reference-bed analysis (same windows; `analyze.py` + 6-segment RMS curve):
the bed is a constant-level underscore — RMS −23.4 dBFS in every 9.3-min
segment after the opening (5 s std 0.66–0.81 dB; segment 1 std 1.76 dB),
−23.5 LUFS-I, LRA ≈3 LU. Tempo by beat-tracking reads 152 BPM on all three
speech windows and 112 in the outro, and chroma key estimates disagree
across windows (D major r=0.71 / G major r=0.56 / D major r=0.48 / F major
r=0.72) — **LOW confidence**: on a mixed narration+music track the tracker
follows the voice's syllable pulse. Neither number defines a typology; the
bed's character (even, present, never competing) does, and it is carried
by instrumentation + tension curve + the profile's relative `bed_db`.

Catalog (`catalogs/music-styles/`, mirroring the image-style pattern;
rules only — captions live in `workers/music.md`):

- `epica-estridente` — **approved** (Pasado Oscuro; operator G direction):
  low-strings ostinato, piercing high-string accents, solo cello/violin
  emotional lead, brass stabs, cinematic percussion; 84–104 BPM (G at 96);
  strong from the first second, swings whisper→fortissimo, soft only
  epilogue; forbidden: medieval folk instruments, soft pads at peaks.
- `grimdark-industrial` — **PROPOSED** (Desde el Inmaterium, pending
  operator): industrial drone, slow synth pulse, distant orchestral brass,
  sub-bass pressure; 54–68 BPM (sample at 60); slow relentless build, soft
  only in brief lulls; forbidden: medieval/folk, bright adventure lift.

Wiring (chosen approach: profile fields): schema `audio.music`
(`default_style`, `styles_available`, `bed_db`, `status`) + guide entries +
`tools/validate.py` name resolution (a style with no catalog file is
refused) + `tools/brief.py` passthrough. Pasado profile carries the approved
entry (`bed_db: -4`); Inmaterium carries the proposed entry marked
`status: proposed` with pending comments. Sample cues (60 s, ACE-Step,
−18.0/−18.0 LUFS-I): `evidence/music/pasado-epica-estridente-60s.wav`
(G caption verbatim, 96 BPM, D minor, seed 8801),
`evidence/music/inmaterium-grimdark-industrial-60s.wav` (proposed caption,
60 BPM, D minor, seed 9901).

## Verification evidence

- `python3 tools/validate.py pasado-oscuro` → OK (exit 0);
  `… desde-el-inmaterium` → OK (exit 0).
- T1 table above from `evidence/analysis-t1.json` (script `analyze.py`).
- Ming: `audition` exits 0 ×6 (two attempts); candidate wavs ffprobe-
  verified (16.0/16.0/16.4 s raw; derived refs copied from catalog).
  GPU snapshots 320 MiB idle ↔ 1779–2193 MiB (Ming) / 5581 MiB (IndexTTS);
  hosts down after every cycle, never killed.
- IndexTTS renders ×9 lines (3 candidates × 3 lines, fragments+join);
  measurements in `evidence/candidates-measured.json` (strict coverage
  <0.90 all — see T2 note).
- ACE: `ace_cues.py` exit 0; both cues 60.000 s, −18.00/−17.99 LUFS-I
  (ffmpeg loudnorm); task ids in `evidence/music/ace-results.json`.
- `python3 -m unittest discover -s tests`: **224 tests OK** (baseline count
  unchanged; profile-shape laws cover the new `audio.music` keys data-driven:
  schema↔guide↔profiles↔validator all exercised). One intermediate failure
  was fixed in the worker doc, not the test: the sockets law reads
  backticked hyphenated names in `workers/` as tool names, so the two style
  slugs are written unbackticked there — they are catalog entries, not tools.
- `tools/brief.py pasado-oscuro` carries `audio.music` (epica-estridente,
  bed_db −4, approved); Inmaterium carries its proposed entry.
- GPU idle at close: 320 MiB / 8188 MiB; voice-forge tracked tree clean,
  temporary candidate registrations removed (catalog grep `voz-v2` = 0).

SHA-256 (evidence products):

```
e7dbdaeb…53d  candidates/cand-a.wav        aa3a0795…ead  renders/cand-a.wav
5c8f8b86…cdb  candidates/cand-b.wav        1f24f226…6e6  renders/cand-b.wav
fe340999…d9f  candidates/cand-c.wav        a38f2b29…7aaad renders/cand-c.wav
50ef746d…d88  music/pasado-epica-estridente-60s.wav
634fb3a5…979  music/inmaterium-grimdark-industrial-60s.wav
ad42c91d…87bd analysis-t1.json             1410f574…9fc  candidates-measured.json
```

(Full hashes in the commit/close-out report; truncated here for legibility —
verify with `sha256sum` against the files.)

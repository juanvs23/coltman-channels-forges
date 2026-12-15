# E2E · end-to-end mini-episode, audio only (P4.1, `full-stack-audio-pipeline`)

## What this proves

The full-stack audio chain, link by link, on real audio: five invented
narration lines → segmentation → `tools/guion.py` (P3 emotion policy) →
voice-forge wired IndexTTS host (`render --fragments` + `join`, P1) →
ACE suspense bed ducked under the voice with `tools/music_mix.py` (P2) →
measured final mix. Audio only: **no HyperFrames video in this point**.
Every link below carries its own evidence; audibility is the operator's
column and stays **PENDING OPERATOR** — nothing here was listened to by
the author of this run.

Date: 2026-12-14. Feature: `odd/tasks/full-stack-audio-pipeline.md` Point 4.
Branch: channel-studio `feat/full-stack-audio` (local commits only).
voice-forge was invoked as a runtime dependency (published master, IndexTTS
host wired) and not edited. Music input read-only:
`/mnt/1TB/IA/ACE-Step-1.5/outputs/background-tests/suspenso-v1.wav`
(60.000 s, 48 kHz stereo, existing P2 smoke input — no fresh ACE cue).

## Final file (the ear-pending deliverable)

**`tests/e2e/end-to-end-mini/evidence/episodio-mini-mezcla.wav` — 67.082 s,
48 kHz stereo** (−17.99 LUFS integrated, −1.30 dBTP true peak; table below).
Voice-only comparison track: `evidence/narration.wav` (67.082 s, 48 kHz mono).

## The chain, link by link

| # | Link | Command (exact) | Evidence | Result |
| --- | --- | --- | --- | --- |
| 1 | Lines + segmentation | hand-written `lines.yaml` / `segmented.yaml` (this dir) | word counts verified by script: 5 × 20 words, no digits, texts identical in both files | arc hook→context→escalation→reveal→closure; pauses 800/600/800/600/0 ms (ordinary 500–800 ms band, last line 0) |
| 2 | `guion.py` | `python3 tools/guion.py tests/e2e/end-to-end-mini/segmented.yaml pasado-oscuro > evidence/guion.out.yaml` — exit 0 | `guion.out.yaml` (committed copy at this dir's root; working copy in `evidence/`) | voice `storyteller-grave` on all lines; `emotion:` present **only** on L3 `{angry: 1.0, intensity: 0.5}`, L4/L5 `{sad: 1.0, intensity: 0.3}`, absent on neutral L1/L2 (grep lines 12/18/24 + parsed assertions PASS) — policy values copied verbatim from `pasado-oscuro` `narrator.emotion_policy` |
| 3a | voice-forge up/warm | `VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts uv run voice-forge up`, then `warm` — both exit 0 | `evidence/up.txt`, `evidence/warm.txt`, `evidence/doctor.txt` (doctor: “would-be narrator: indextts”, `indextts available`) | host `http://127.0.0.1:8710`, pid 613938; warm loaded `speech` (design ignored, speech-only host) |
| 3b | render fragments | `uv run voice-forge render evidence/guion.out.yaml --out evidence/fragments --fragments --trim` — exit 0 | `evidence/render.txt` (“5 fragments, 64.3s of speech”), `evidence/fragments/manifest.json`, 5 wavs 22050 Hz mono | per-line durations 12.284 / 13.347 / 12.976 / 12.270 / 13.405 s (sum 64.282 s); trim removed 991–1575 ms of edge silence per line |
| 3c | join | `uv run voice-forge join evidence/fragments/manifest.json --out evidence/narration.wav --no-master` — exit 0 | `evidence/join.txt` (“67.1s, 5 lines, storyteller-grave”), ffprobe | **67.082 s** = 64.282 s fragments + 2.800 s authored pauses, exact to the millisecond rounding — per-line `pause_after_ms` materialised, nothing stacked on top by this stage; `--no-master` keeps `music_mix` the single loudness owner |
| 3d | voice-forge down | `uv run voice-forge down` — exit 0 | `evidence/down.txt`, VRAM snapshots below | VRAM back to the exact pre-run baseline |
| 4 | music mix | `python3 tools/music_mix.py --music …/suspenso-v1.wav --narration evidence/narration.wav --out evidence/episodio-mini-mezcla.wav --duck-db 12 --duck-attack-ms 15 --duck-release-ms 600` — exit 0 | `evidence/music-mix-log.txt` | threshold 0.024481 derived from narration reference −18.89 LUFS; mix −18.95 LUFS / TP −2.25 dBTP before gain; applied +0.95 dB (ceiling did not bind); attack/release are pasado-oscuro's declared profile envelope. ffprobe: mix 67.082458 s == narration 67.082458 s (diff 0.000 s) |
| 5 | measure | `engines/index-tts/venv/bin/python measure.py` (this dir, adapted from the prototype's — copied, not imported) — exit 0 | `evidence/measure-log.txt`, `evidence/measurements.json` | tables below |

Reproduce the voice-forge cycle from `/mnt/1TB/IA/voice-forge` with
`export VOICEFORGE_ADAPTER=indextts VOICEFORGE_SPEECH_ENGINE=indextts`
(tokens verified in its README: `VOICEFORGE_SPEECH_ENGINE=indextts`, alias
`index-tts`; same selection the P1 smoke used). The Chatterbox fallback was
**not** used: the point is the wired IndexTTS path, and the GPU was free
(7,535 MiB free before `up`), so no polling/blocked path was needed.

## VRAM (RTX 4060 Laptop, 8188 MiB total)

| When | Used / free (MiB) | Note |
| --- | --- | --- |
| before `up` | 323 / 7535 | desktop baseline (`kwin_wayland` 9 MiB, `plasmashell` 274 MiB) |
| after `warm` | 5584 / 2274 | weights resident |
| after `render` | 6982 / 876 | snapshot with model resident after the 5 fragments |
| after `down` | **323 / 7535** | identical to baseline; nothing killed but our own host |

## Per-line measurements (manifest durations; ASR `small` es, index venv)

Method: wpm = words ÷ manifest fragment duration × 60 (post-trim durations).
Coverage/tail: faster-whisper `small`, CPU int8, `language=es`, beam 5, VAD
on — voice-forge `verify-lines` needs whisper.cpp, absent on this box (same
fallback as P1). Coverage counts normalised tokens (accents folded); tail is
the last 5 words. Timeline starts in the joined narration: L1 0.000 s,
L2 13.084 s, L3 27.031 s, L4 40.807 s, L5 53.677 s.

| Line | Scene / emotion | Words | Fragment s | WPM | Peak /32768 | Coverage | Tail | ASR note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | hook / — (neutral) | 20 | 12.284 | 97.7 | 20748 | 1.00 | 1.00 | verbatim (modulo accent folding) |
| L2 | context / — (neutral) | 20 | 13.347 | 89.9 | 22059 | 1.00 | 1.00 | verbatim |
| L3 | escalation / angry 0.5 | 20 | 12.976 | 92.5 | 31589 | 1.00 | 1.00 | verbatim; RMS 0.146 vs ≈0.09–0.10 on the other lines — the angry line is measurably the loudest |
| L4 | reveal / sad 0.3 | 20 | 12.270 | 97.8 | 21956 | 0.90 | 1.00 | ASR heard “una chave antiguo” for “una llave antigua” (2 tokens) — ASR error or mispronunciation: only the ear can separate them |
| L5 | closure / sad 0.3 | 20 | 13.405 | 89.5 | 21992 | 0.95 | 1.00 | ASR dropped the conjunction “y” before “el pueblo” (1 token) |

Every fragment is non-silent (peaks ≥ 20,748) and every line keeps its tail.
Two honest observations the numbers carry: (i) manifest-duration wpm lands at
89.5–97.8 — the wired host's own pace on these lines (post-trim durations
include the engine's internal phrase pauses, closest to a global rate, not
the prototype's speech-span articulation rate); the sad lines are not slower
by this measure in this single take, so whether sad 0.3 / angry 0.5 read at
the ear as directed is exactly the pending question; (ii) L4's “chave” is an
ASR transcript, not proof of a misread — flagged for the listen at
40.807–53.077 s.

## Final mix measurements

| Quantity | Value | Method |
| --- | --- | --- |
| Duration | 67.082 s (= narration ± 0.000 s) | ffprobe / wave frames |
| Sample rate / channels | 48000 Hz / stereo | output at narration rate per P2 contract |
| Integrated loudness | **−17.99 LUFS** (target −18) | ffmpeg loudnorm measure pass |
| True peak | −1.30 dBTP (ceiling −1.0 not binding) | same pass |
| Loudness range | 7.0 LU | same pass |

### Ducking-depth estimate: 7.67 dB window-averaged at nominal 12 dB

Regions (stated exactly, timeline above): during-L1 = 1.000–12.284 s (past
the 0.5 s music fade-in); music-only pause tail = 12.884–13.084 s (last
200 ms of the 800 ms pause after L1, i.e. after the 600 ms release).
Method (`measure.py`): least-squares regression of each mix channel on the
narration over the during-L1 window gives the voice's effective gain inside
the mix, **0.789** on both channels — not the +0.95 dB pass gain (the
amix/limiter path scales the voice; a first energy-subtraction attempt that
assumed the pass gain produced a negative energy difference and was replaced,
not hidden). The residual (mix − 0.789·narration) is the ducked-music
estimate: RMS 0.01126. Rest level: music input RMS over the same during-L1
timeline (0.02441) × the effective rest gain measured in the pause tail
(1.1156 — which agrees with the applied +0.95 dB to the measured precision,
narration RMS there exactly 0.0) = 0.02723. Depth = 7.67 dB. This average
runs over the whole line including its internal speech pauses, where the
sidechain releases (600 ms) and the music comes back up, and over speech
moments below the reference level that set the threshold — so it reads below
the nominal 12 dB, which the P2 synthetic test measured at 12.65 dB under a
sustained reference. The estimate is a measurement of this mix, not a
re-statement of the dial.

## Ear column — PENDING OPERATOR

Listen to **`evidence/episodio-mini-mezcla.wav`** (67.082 s). Judgements owed:

- timbre/artefacts of the wired IndexTTS clone across all five lines
  (voice-only A/B: `evidence/narration.wav`);
- whether L3 sounds angry at 0.5 and L4/L5 sound sad at 0.3 — or neutral
  with different loudness (L3's measured RMS is the outlier);
- L4 at 40.807–53.077 s: “llave antigua” said correctly?
- music-under-voice balance and whether the ducking pumps audibly at the
  15 ms / 600 ms envelope;
- the music loop seam at **60.000 s** (inside L5, 53.677–67.082 s): the cue
  is 60 s and the narration 67.082 s, so `music_mix`'s hard `-stream_loop`
  join lands mid-line under the voice — audible click/jump or masked?
- pause stacking by ear: authored join pauses verified arithmetically
  (2.800 s total), but fragment-internal pauses plus join pauses may still
  feel doubled at some boundaries.

## Residual risks (kept open, not smoothed over)

- **Loop seam is real in this take**: 60 s cue under 67.082 s narration —
  one hard seam at 60.000 s, inside L5. Generating cues ≥ span avoids it
  (workers/music.md limitation); the ear verdict above decides if it matters.
- **Pause stacking**: arithmetic is exact (no stage adds a second silence),
  but perceptual stacking (engine-internal pauses + 600–800 ms joins) is
  unjudged until listened.
- **α extremes untested by design**: the policy caps escalation at angry
  0.5 and reveal/closure at sad 0.3; nothing at 1.0 ran through the wired
  host here (prototype extremes were measured upstream of wiring).
- **Axis-weight convention**: guion emits the directed axis at weight 1.0
  (P3 residual vs the prototype's 0.8 sad vector) — this run proves the
  values arrive, not that 1.0 is the right weight; ear decides.
- **Single take per line**, no seed control in the host: pace/coverage
  figures are one draw, not a distribution.
- **Duck estimate is window-averaged broadband** with a constant-coefficient
  assumption; the pass-2 limiter (near-transparent at these peaks) and
  release behaviour inside the line bound its precision.

## Evidence and cleanup

Committed (this directory): `README.md`, `lines.yaml`, `segmented.yaml`,
`guion.out.yaml`, `measure.py`.
Gitignored under `evidence/` (root `.gitignore` `tests/e2e/*/evidence/`,
verified with `git check-ignore`): all wavs (`narration.wav`,
`episodio-mini-mezcla.wav`, `fragments/`), logs (`up/warm/render/join/down/
music-mix-log/measure-log/doctor`, VRAM snapshots), `measurements.json`,
the working `evidence/guion.out.yaml`. Delete the run with
`rm -rf tests/e2e/end-to-end-mini` — nothing outside this directory and the
voice-forge runtime was written.

## Verdict

**Chain proven link by link, measurably; approval is the operator's listen.**
Segmentation carried the P3 policy verbatim into the guion (emotion on
exactly the three directed lines); the wired IndexTTS host rendered all
five lines non-silent with tails intact (coverage ≥ 0.90, tail 1.00
everywhere) and released the GPU to baseline; join materialised the
authored pauses exactly (67.082 s); `music_mix` ducked the existing ACE
cue under the voice at the profile envelope and normalised the mix to
−17.99 LUFS / −1.30 dBTP at the narration's exact duration, with a measured
window-averaged duck depth of 7.67 dB against the nominal 12. What remains
open is everything only an ear can settle: timbre, whether angry 0.5 and
sad 0.3 sound like their names, the L4 word, pumping, pause feel, and the
60 s loop seam inside L5.

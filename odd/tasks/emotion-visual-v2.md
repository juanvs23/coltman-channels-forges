# Emotion smoothing + visual layer v2 — fix abrupt emotions, rich HTML overlays

**Feature:** `emotion-visual-v2`
**Branch:** `feat/emotion-visual-v2` (channel-studio only, local; from `feat/narrator-intent`)
**Status:** completed (pending operator re-score of v2)
**Route:** delegated direct (one writer: crafts + schema/guion + assembler composition + re-render)
**Delivery strategy:** `ask-on-risk`

## Operator verdict addressed (2026-12-15, recorded in pasado README)

Functional test **7/10**. Emotions **exaggerated and abrupt** — responsible:
the narrator's intent steps (line-to-line jumps neutral→angry 0.5→sad 0.3 with
no ramp). Visual level flat: needs HTML work — marquees/tickers at indicated
spots with dates and key points, banners, fades, SVG — for a more striking
visualisation.

## Tasks

- [x] **T1 — Emotion ramps (writer/segmenter contract).** `craft/scenes.md`:
  emotion intent becomes an ARC — the writer specifies intensity per line as a
  ramp into/out of peaks (transition lines at intermediate intensities), never
  a step switch between distant values on adjacent lines; axis-family switches
  (e.g. angry→sad) pass through neutral/low. Segmenter validates: consecutive
  narration-line intensity delta ≤ `max_step` (profile policy, default 0.25)
  and flags violations back to the writer by name (never clamps silently).
  Profile (`pasado-oscuro`): lower escalation ceiling angry 0.5→0.4, add
  `max_step: 0.25` to emotion_policy (schema extension in
  `schemas/profile.schema.json` with range validation; hand-checker in
  `tools/validate.py` must enforce it like other policy fields). Tests:
  profile-shape (max_step valid/refused), segmenter craft locks.
- [x] **T2 — Visual intent extension.** `scenes.md` visual field grows:
  `visual: {shot, banner?: {title, date, key_point}, ticker?: [{date, text}]}`.
  Writer authors banner/ticker data where the story has dates/places/key
  points (historical episodes especially); absence = no banner/ticker.
  `tools/guion.py`: validate extended visual shape strictly (exact keys,
  non-empty strings; ticker items objects with `date`+`text`), forward
  verbatim. Tests: passthrough + refusals.
- [x] **T3 — Composition v2 (assembler).** Upgrade the episode composition
  builder (locate current pattern from T7/T8 evidence `build_composition.py`
  files; generalize in place where assembler craft owns it): crossfade
  transitions between stills (opacity, ~0.6 s overlap), slow Ken Burns
  zoom/pan per still, lower-third HTML banner per scene (title + date +
  key point, animated in/out synced to scene span from fragments manifest),
  top marquee ticker (CSS animation, items from current scene `ticker`,
  looped), inline SVG accents (simple, grave register: timeline rule,
  corner marks, date medallion — tasteful, no clip-art). `workers/render.md`
  gains the composition-inputs contract for banner/ticker/fades.
  `agents/assembler/SKILL.md` updated to require these layers when intent present.
- [x] **T4 — Pasado-oscuro episode v2 proof.** Same script lines as T8
  (comparable), intents rewritten as ramps (e.g. escalation angry
  0.15→0.3→0.4 across its lines, reveal sad 0.3→0.15, no adjacent delta
  >0.25, family switches via neutral/low lines), visual fields enriched with
  banners (dates/key points from the script's own facts) + ticker items.
  Reuse existing stills + music cues from the T8 evidence dir (read-only inputs).
  Re-render narration (IndexTTS wired path), per-scene mixes, composition v2 →
  `tests/e2e/full-episode-pasado-oscuro/evidence/episodio-completo-v2.mp4`.
  Measure: per-line F0 median + max consecutive-line F0 jump vs v1 table
  (from T8 measurements.json if present, else recompute v1 quickly from its
  narration wav), wpm/coverage, thumbnails at banner/ticker/fade moments.
  Append v2 section to that episode's README (verdict column PENDING OPERATOR,
  target >7/10). GPU serialised; never kill processes.
- [x] **T5 — Docs + close.** `docs/locutor-norms.md` §9 update (ramp rule,
  visual fields, caps rationale), changelog entry, odd doc evidence/hashes.
  Full suite green (`python3 -m unittest discover -s tests`), `validate.py
  pasado-oscuro` OK, git clean, local commits only.

## Verification evidence

Run 2026-12-15 on `feat/emotion-visual-v2` (local commits only, no push):

1. `python3 -m unittest discover -s tests` → **212 tests OK** (207 baseline + 5 new).
2. `python3 tools/validate.py pasado-oscuro` → `OK pasado-oscuro — 7 names declared, all resolve`; max_step enforcement paths covered by tests (valid 0.25, out-of-range 1.5/-0.1/"loud"/bool refused, unknown policy key refused).
3. Segmented→guion proof: `tools/guion.py segmented-v2.yaml pasado-oscuro` → ramp intensities (angry .15/.3/.4, sad .15/.25/.2/.1) and banner+ticker present verbatim on all 11 lines; adjacent deltas all ≤0.25 and the angry→sad switch passes at the sad .15 low bridge (script-verified).
4. GPU snapshots: before 323 MiB used / 7535 free → after warm 5584 / 2274 → after down **323 / 7535** (nothing killed); `ffprobe` v2 mp4: h264 1280×720 + AAC 48 kHz stereo, **121.233 s** vs narration 121.207 s (+0.026 s, within ±0.5 s).
5. F0 jump (librosa pyin, same method v1-recomputed vs v2): max consecutive-line |ΔF0| **53.76 Hz (v1) → 11.23 Hz (v2)**, mean 12.44 → 3.23 Hz. Thumbnails: `evidence/frame-v2-banner-hook.png`, `frame-v2-banner-context.png`, `frame-v2-ticker-escalation.png`, `frame-v2-mid-fade.png` (banner present, ticker visible, mid-fade ghosting —all visually confirmed).
6. HyperFrames check on composition-v2: **0 errors** (12 structural + 1 text-floor warnings). Mix v2: −17.98 LUFS / −1.49 dBTP.

Hashes (proof artifacts; wavs/mp4 gitignored, kept locally):

- `evidence/episodio-completo-v2.mp4` sha256 `89c9b43c640e18ccf8c14cee493397cd447007eaa2e57405b72a9202806728ca`
- `evidence/v2/narration.wav` sha256 `d82c6a090f3d3c55d4f2c6740505aba241c45983f6c6ed5710e3eb421a8829d8`
- `evidence/v2/episodio-mezcla.wav` sha256 `1706fcf0e80641e80a236bc132a4a0de537ba82b88863b0a3b735b9b43256a22`
- `segmented-v2.yaml` sha256 `a84342a468c3e8df284c7ab116547b12c869c31b8ab68a659762da67865efc7d`
- `composition-v2/index.html` sha256 `c77dc149325a1dab8aa73f655d9df8b59eeebe5ad7ade12168563757ada083fc`

Commits: `3a5f1af` feat(emotion-visual) ramp contract + schema/profile; `a1bbb18` feat(guion) banner/ticker; `44e41b9` feat(composition) v2 layers; `970c06a` test(e2e) pasado v2 proof; docs close-out commit on top of these.

## Next step

Operator re-scores v2 (ear + eyes) before any inmaterium v2.

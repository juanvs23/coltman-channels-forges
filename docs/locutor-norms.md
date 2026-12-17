# What a narrator does: articulation, spacing, and why `tempo` is not narration

Research report, 2026-12-08. It grounds how this system should shape the pace of a
voice-over, and what to build in channel-studio and voice-forge. Sources are ranked
**official > secondary > rumor** and every claim carries its tier and what was
actually read.

## 1. The model the operator set, and what the evidence did to it

Three axes, not one:

| Axis | What it is | Use in narration |
| --- | --- | --- |
| **Articulation** | How the sounds are pronounced: clear diction vs rushed | Played with |
| **Spacing** | Silence between phrases and sense groups | Played with |
| **Tempo / speed** | The whole signal slowed or sped, like a record | Not for narration. A theatrical effect only (a character losing strength, a robot out of energy) |

Modes follow from the axes:

- **Paused** (a report, a speaker who wants to be understood): slow, clear articulation
  plus generous spacing.
- **Normal:** natural articulation, medium spacing.
- **Frenetic** (the scene takes over): fast articulation, little spacing, and it may be
  cut dead to leave the listener in suspense. A deliberate technique of oratory and
  theatre, a mode of a scene, not a defect.

Each claim against the evidence:

| Claim | Verdict | Evidence |
| --- | --- | --- |
| Articulation and spacing are separate axes | **Confirmed** | Phonetics separates *articulation rate* (pauses removed) from *speaking rate* (pauses included). Goldman-Eisler (1956): speaking rate correlated with the proportion of pause time (r = -.94) and not with articulation rate (r = -.17, n.s.). Grosjean and Deschamps: French is faster than English mainly through fewer pauses, not faster articulation. Secondary, peer-reviewed, read through summaries |
| Clear, report-style speech is slow and spaced | **Confirmed with a nuance** | Clear speech is slower *and* has reduced articulation rate, longer segments, longer and more frequent pauses (Smiljanic and Bradlow 2009, review). Clear speech at a normal rate gains less intelligibility than at a slow rate (Krause and Braida 2004): both axes contribute. Secondary, through citing papers |
| Frenetic narration is a technique; emotion speeds it; it can cut dead | **Confirmed in rhetoric, qualified empirically** | The cut is *aposiopesis*, a figure of silence: breaking off mid-sentence from strong feeling, distinct from ending early (Quintilian, Institutio Oratoria 9.2.54; primary classical source). Juslin and Laukka (2003) meta-analysis links anger, fear and happiness to fast speech and sadness to slow, but later work finds the link inconsistent and much of the data is acted. Secondary, through summaries, not the full paper |
| Silence leaves the listener on edge | **Qualified downward** | A hesitation directly before a word improves its recall, but briefly, and did not replicate in lectures (Elmers, ICPhS 2023). No study found on narrative suspense. Secondary |
| `tempo` is not for narration | **Confirmed** | Time-stretching introduces phasiness and smears transients (Laroche and Dolson 1997; Roberts and Paliwal, TSM subjective-quality dataset). A human who speaks slower changes mostly the pauses; a stretch scales articulation uniformly, which no speaker does (an inference from Goldman-Eisler, not a tested result). Secondary. **Operator listening test, 2026-12-08:** the rubberband and atempo renders at 0.82 sounded robotic, raw and mastered renders without tempo were the best |
| `tempo` for theatre | **Not refuted, not proved** | No evidence either way; a style decision |

## 2. A named scale for the pace

Wainschenker, Doorn and Castro (MAVEBA 2001; secondary, peer-reviewed, read in full):
40 Rioplatense texts, 31 listeners assigning one of five labels, measured in allophones
per second **with pauses included**, converted at 5.1 allophones per word.

| Label | Mean (words/min) | Upper limit (words/min) |
| --- | --- | --- |
| very slow | 39 | 62 |
| slow | 100 | 126 |
| normal | 152 | 179 |
| fast | 208 | 241 |
| very fast | 287 | - |

Also cited there: Navarro Tomas, Castilian, normal about 205 words/min; Loprete,
Rioplatense, 120-150. Limits: one study, one variety, a global rate (the paper warns
that pauses distort it, mostly in slow speech), and it says how paces are *named*, not
which is *best* for narrating. Rodero (pilot, radio news; secondary) prefers a moderate,
varied pace and dislikes abuse of pauses. Blog and vendor figures (130-160 words/min,
ACX about 155 for English audiobooks) agree with each other and carry no method: rumor,
used only as a sanity check on `narrator.reading_rate_wpm` (150 at the time of writing;
`pasado-oscuro` rebased to 155 on 2026-12-13, then to 140 on 2026-12-15, §3 below) —the GLOBAL pace of the
finished piece, the complete script (all its chapters with their silences), never a
per-chapter quota a chapter must fill.

## 3. What the engine does (measured here, not from literature)

- It articulates at about **193 words/min** whatever it is asked. With the pauses of 14
  real lines the global rate is **178**, at the edge of normal and fast. The operator's
  complaint "it sounds rushed" matches.
- Any punctuation mark gives a pause of 0.2-0.45 s. Repeating marks (`;;;`, `,,,`, `...`)
  adds nothing; marks separated by spaces add a little (five spaced commas: +1.2 s over
  one sign). A line with no sign still gets its own breathing pauses. Punctuation is a
  weak lever for pauses above 0.4 s.
- `pause_after_ms` between lines is exact, and now each line can be its own file
  (`render --fragments`, voice-forge `4af67f2`). The segmenter decides each silence; the
  voice capability's per-line fragment join is the only mechanism that materialises it
  (single pause owner, 2026-12-13), and the montage preserves that materialised gap
  without adding a second empty segment for the same pause.
- `speed` barely moves the pace, an emotion hint lowers it by about 6 %, a text with no
  punctuation runs about 10 % faster. **Articulation is the axis we control worst.**

To reach a normal global rate (150) with the engine's fixed articulation, silence must be
about 22 % of the piece (it is 8 % in the 14-line sample). Put only between lines that is
~2.2 s each, too long, so it has to be spread over sense groups, not only sentences.

**Rebased on the reference MP3 (measured 2026-12-13).** The reference narration
(3351 s) articulates at ~179 wpm (whisper-base word timestamps, four 120 s samples) with a
global pace of ~140 wpm; phrase-break gaps (over 0.25 s) have a median of 0.57 s,
concentrated in 0.5–0.8 s, at roughly 7 words per phrase, and section transitions are
carried by music, not silence. That 179 wpm is **not renderable here**: this engine's
articulation is fixed at ~198 wpm for this voice and there is no articulation lever
(`tempo`/`speed` are measured ineffective or robotic and are never used to pace
narration). The operator chose faithful pauses instead: ordinary `pause_after_ms` in the
500–800 ms band (target ~600 ms) with lines split at sense groups the writer's punctuation
already closed, which at the fixed 198 wpm forecasts a global pace of ~152–160 wpm for
7–9-word groups. `pasado-oscuro` therefore declares `reading_rate_wpm: 155` (was 150) with
`articulation_wpm: 198` kept and explained in the profile; the remaining open item is a
true articulation lever, which belongs to voice-forge upstream (§6). Longer pauses stay
explicit and rare (reveal, question, scene boundary, the CTA's own `gap_ms`); music
carries transitions.

**Recalibrated on the routed engine (2026-12-15, short-v9-style T1).** The paragraph
above is the Chatterbox-era record: its `198` wpm articulation and `155` global rate
are superseded for `pasado-oscuro`. The voice actually routed is IndexTTS-2.5
(`storyteller-grave`), measured on delivered renders: articulation 149–165 wpm across
full-chapter groups and 146–160 wpm across prologue groups (declared `152`), and
delivered globals of ~132 wpm (full chapter) / ~139 wpm (prologue-short) (declared
`reading_rate_wpm: 140`, which also matches the reference MP3's ~140 global above).
The profile was recalibrated 155/198 → 140/152 on the operator's v8 verdict (a
summarized short estimated ~10 min at 198 delivered 13.7 min); `desde-el-inmaterium`
is untouched — its IndexTTS pace is unmeasured and not invented.

## 4. The silence around a CTA

The channel's CTA silence (`retention.cta.gap_ms`) was bracketed from Bailly and
Gouvernayre (2012; secondary, one French audiobook reader: end-of-sentence pause 874 ms,
end-of-paragraph 1426 ms, breath about 355 ms) and EC1583 (CONOCER; official, fixes no
number). The operator's ear: 2.4 s is too much, **0.9-1.5 s** is best. With the montage
placing the silence, `gap_ms` becomes the exact silence between two fragments, and the
operator's range applies directly. Open question: whether 0.9-1.5 s is the total heard or
what is added (each fragment carries a natural tail of about 0.3 s that the montage can
trim).

## 5. How to implement it

**voice-forge (own project; additive, nothing existing breaks):**

1. Done: `render --fragments` (one wav per line plus `manifest.json`).
2. `--trim`: cut each fragment's leading and trailing silence at a threshold and record
   it in the manifest, so the spacing the montage adds is exact.
3. `join <manifest> --out`: assemble the fragments with a gap per line (the script's
   `pause_after_ms` or an override), short crossfades (5-20 ms) and mastering of the
   whole, reusing the existing `AudioAssembler`. Mastering per fragment would make levels
   jump.
4. The manifest also reports each line's words and articulation rate in words/min, so a
   delivery can be checked against the scale above.
5. `tempo` stays, documented as a theatrical effect; the help text says narration does
   not use it.
6. Experiment before any promise: whether a per-line instruction ("calm and clear",
   "urgent") or another voice moves articulation. Today nothing does it well.

**channel-studio:**

1. `catalogs/deliveries` already has `pace: [slow, measured, brisk]` and says its
   calibration is open (`validated_against: null`). Calibrate the tokens against the scale
   above as global words/min bands in code, not in the catalog (the catalog keeps tokens,
   never numbers): slow 62-126, measured 126-179, brisk 179-241. Add `frantic` only as a
   per-scene override, never a channel default.
2. The segmenter already writes `pause_after_ms` per line and decides where a beat ends.
   Teach it the spacing policy of each pace: for a slow delivery, split at sense groups and
   spread the silence; for a frantic scene, short lines with little spacing and a long
   silence after the cut.
3. A check in the style of `narration_lint.py`: given the segmented lines, the engine's
   measured articulation and the delivery, report the global rate and refuse a script
   whose rate falls outside its band.
4. `tools/guion.py` stays without tempo for narration, and refuses it on the narrator's
   voice (it may carry it for a declared theatrical line).
5. A montage tool that reads the manifest and the `gap_ms` of the profile, joins the
   fragments with exact silences, and returns the global timings the video needs.

## 6. Status of the plan (2026-12-08)

| Item of §5 | State |
| --- | --- |
| voice-forge: `render --fragments` | Done (`4af67f2`) |
| voice-forge: `--trim`, `join`, output `--rate` | Done (`de9e08b`, `84368e4`); silences measured within 50 ms |
| voice-forge: manifest with articulation per line | Partly: durations and `pause_after_ms` are there; words/min is not |
| voice-forge: `tempo` documented as theatrical only | Done in `workers/voice.md` and a warning in `guion.py --tempo`; the flag stays in voice-forge |
| voice-forge: an articulation lever | **Not found.** Zonos3's `speaking_rate_bps` moves it (12 bps ~155 wpm) but the engine was rejected; CosyVoice3's `instruct` moves it (143 wpm) but was rejected by ear. The reference MP3's 179 wpm (2026-12-13) is likewise not renderable here; a true lever belongs to voice-forge upstream |
| channel-studio: calibrate `pace` tokens | Open (roadmap) |
| channel-studio: sense-group splitting in the segmenter | Done for ordinary narration (2026-12-13): punctuation-closed sense groups, ordinary pauses 500–800 ms targeting ~600 ms; pace-token calibration remains open (roadmap) |
| channel-studio: a check of a script's global rate | Open (roadmap) |
| channel-studio: `guion.py` refuses `tempo` for the narrator | Warns only |
| channel-studio: an audio montage tool | Open (roadmap) |

Built that this report did not plan: the master (a constant gain and a true-peak limiter, default -18 LUFS,
because `loudnorm` compressed 8 dB of peaks on this voice), `tools/spoken.py` (numbers in words),
Chatterbox as the engine, `verify-lines`, and the voice `storyteller_grave`.

**What the voice work taught about instruments.** Almost every automatic measure disagreed with the operator's ear
(spectral energy for the stretch artefact, NISQA, UTMOSv2, two audio language models, noise between words, pitch
at line ends). The ones that held: transcription coverage (a cut line, a language bug), pitch spread between lines,
bit-exact comparisons of the harness stages, and controlled A/B with the ear. A candidate instrument is judged
against samples with a known defect before it is trusted, and the ear is the judge of voice quality.

## 7. Not verified

The original papers of Goldman-Eisler, Lane and Grosjean, and Juslin and Laukka (summaries
only); a spoken-voice study comparing time-stretch with natural rate change; articulation
figures per mode in Spanish (the scale is a global rate); whether a lighter stretch (0.92,
0.95) is still audible. The operator's ear is the only judge of voice quality here: Claude
has no audio input, and the local audio model (Qwen2.5-Omni-3B) called every sample
"natural", so it is not a valid judge.

## 8. Emotion policy per channel (2026-12-14, full-stack-audio-pipeline Point 3)

`narrator.emotion_policy` (optional in `schemas/profile.schema.json`) declares, per
channel, which emotion narration lines carry:

```yaml
emotion_policy:
  base:    {emotion: <axis>, intensity: <0..1>}        # optional default
  scenes:                                            # optional overrides
    reveal: {emotion: sad, intensity: 0.3}
```

An entry is one axis from the closed eight voice-forge `EmotionAxis` names (`happy,
angry, sad, afraid, disgusted, melancholic, surprised, calm`) at one intensity.
`scenes` keys are the seven existing scene functions of `craft/scenes.md` (`hook,
context, escalation, reveal, turn, closure, cta`) —the values the segmenter already
emits as `scene`; no new scene taxonomy was invented, and a key outside the seven is
refused by `validate.py`. **Absence is neutral**: no policy, no `base`, or no entry
for a scene means no emotion is emitted for that line and none is invented.

**Wiring (verified end to end).** The segmenter reads the policy from the profile
directly —the same channel as `reading_rate_wpm`/`articulation_wpm`, which
`tools/brief.py` likewise excludes from the brief (pinned in
`tests/test_profile_shape.py`)— and, since the intent-chain reconfiguration
(§9 below), validates the *writer's* authored per-scene `emotion` against the
policy bounds (scene entry's axis and intensity ceiling where declared, closed
eight axes, no alpha-extreme class) and transmits it unchanged; the policy entry
(or `base`) is now only the *omission default*, applied when the writer wrote no
`emotion`, and out-of-policy intent is refused back to the writer, never silently
rewritten. Dialogue lines always carry `null`: the policy governs the narrator's
voice. `tools/guion.py`
validates that shorthand strictly (unknown axis, non-numeric or out-of-range
intensity, a missing or extra key all refuse the guion loudly, like a missing
`pause_after_ms`) and converts it to the shape voice-forge's domain accepts
(`domain/script.py` `_emotion`: a mapping of axis -> 0..1 plus `intensity`): the one
axis at full vector weight (1.0), `intensity` carried as given. Downstream
voice-forge maps axes -> `emo_vector` and intensity -> `emo_alpha`, so **intensity
is the only dial**; there is no second, hidden weight. The emitted shape was
verified against voice-forge's own `parse_dialogue` (sad/angry cells parse to the
expected `Emotion`; absent parses neutral). One honest gap: the prototype's measured
cell used a sad vector of 0.8 at alpha 0.3, so 1.0-at-alpha is a convention, not a
measured combination —the ear verdict is operator-pending (Point 4).

**`pasado-oscuro` defaults (conservative, from the measured prototype,
`tests/e2e/index-tts-prototype/README.md`, 2026-12-13):**

| Scene | Emotion | Intensity | Why |
| --- | --- | --- | --- |
| (base: hook, context, turn, cta) | neutral —no entry | — | Base narration carries no forced emotion |
| `reveal` | sad | 0.3 | Revelation at LOW intensity: the measured alpha-0.3 sad cell barely moved F0 (89–90 Hz vs 87–88 neutral) and slowed pace only mildly (110–117 vs 122 wpm at duration 1.0) |
| `closure` | sad | 0.3 | Calm/reset at the same measured low cell |
| `escalation` | angry | 0.5 | Action/pressure peak at MID intensity, capped ≤0.6 (`happy` is available but unassigned: this channel's grave register does not claim it) |

**Alpha-1.0 extremes are avoided as defaults.** Measured sad at alpha 1.0 collapsed
pace to ~75 wpm, tripled pause count and raised voiced-fraction cost (21–22 s speech
for lines that take ~14 s neutral) —the conditioning changes the sampling path, not
just pitch. Angry and happy at alpha 1.0 were recorded at Point-3 intake
(`odd/tasks/full-stack-audio-pipeline.md`) as F0 spikes (angry ~250 Hz, falsetto risk;
happy ~167 Hz): legal schema values, used by no channel default. `desde-el-inmaterium`
declares no policy and is untouched. Ear verdicts on every direction above are the
operator's, pending Point 4's mini-episode.

## 9. The intent chain: the writer decides, downstream translates (2026-12-14)

The narration writer is the single source of per-scene creative intent; every
downstream stage translates and validates, and none decides, invents or silently
rewrites. The fields are defined **once** in `craft/scenes.md` § *Per-scene
creative intent* and referenced by every regime writer (`screenwriter`,
`canon-writer`, `documentary-writer`, `facts-writer`, `storytelling`):

```yaml
emotion: {emotion: <closed-eight axis>, intensity: <0..1>}
music:   {type: <cue-type>, mood: <short phrase>}
visual:  {shot: <one-line shot description>, banner?: {title, date, key_point}, ticker?: [{date, text}]}
```

Writers write **intent only** —no ACE/music prompts, no image prompts, no dB,
BPM or sample numbers, no voice vector beyond axis + intensity—and omission is
neutral/absent everywhere (backward compatible): no emotion directed, the
channel's default bed, no shot declared. Nothing is invented downstream to fill
an absent field.

- **Bounds stay with the channel.** `narrator.emotion_policy` is now guardrail +
  omission default, not an assignment table: where a scene entry is declared
  (`pasado-oscuro`: `escalation` angry ≤ 0.4, `reveal` sad ≤ 0.3, `closure` sad
  ≤ 0.3 —cap lowered by the 2026-12-15 operator verdict below; §8's table
  row for escalation is superseded), its axis is the allowed axis and its
  intensity the ceiling for that scene; intensities above 0.6 remain the
  excluded alpha-extreme class. The segmenter validates authored intent
  against those bounds **and** the consecutive-line ramp (next subsection)
  and **flags/refuses out-of-policy intent back to the writer by name** —never
  clamping or substituting. Policy defaults (scene entry, else `base`, else
  neutral `null`) apply only when the writer omitted `emotion`. Dialogue lines
  carry no narration `music`/`visual` intent.
- **`tools/guion.py` forwards verbatim.** Optional per-line `music: {type, mood}`
  and `visual: {shot, banner?, ticker?}` join the deliberate output key set beside `emotion`;
  shape is validated strictly (exact keys, non-empty strings) and malformed
  intent refuses the guion loudly, mirroring emotion. Absent ⇒ keys absent.
  Cue-type *meaning* stays downstream: `workers/music.md` owns the type →
  generation translation table (`suspense-dark`, `tension`, `calm-resolve`,
  `neutral-bed` → caption style/BPM/key/duration defaults; only
  `suspense-dark` is a measured cell so far, the rest provisional until
  listened to).
- **The assembler translates per scene.** Consecutive lines are grouped by
  `music.type`; one cue per (type, channel) is obtained through the music
  socket and cached by type; each group is mixed under its narration span by
  `tools/music_mix.py` —still the single ducking owner, no hand gain ride in
  the timeline—and the mixes are placed in order. One bed for the whole piece
  only when the cues say so. Images: one still per `visual` intent through the
  image socket (`workers/images.md` owns the shot → service-call translation),
  naming the brief's style so the style's **anchor travels and its prompt text
  stays in the catalog**. Absent visual intent = no still requested.

### Emotion ramps and visual overlays (2026-12-15, `emotion-visual-v2`)

The operator scored the first full pasado-oscuro episode **7/10 functional —
emotions exaggerated and abrupt, visual level flat**. The responsible
mechanism was not only the peak values: the writer's intent **stepped**
between distant values on adjacent lines (neutral → angry 0.5 → angry 0.4 →
angry 0.5 → sad 0.3), and the frame cut hard from still to still with nothing
on it. The fixes, wired end to end:

- **Emotion intent is an arc.** The writer specifies intensity per line as a
  ramp into and out of peaks (`craft/scenes.md`); a step switch between
  distant values on adjacent lines is refused. The mechanical bound is
  `narrator.emotion_policy.max_step` (new optional schema field, 0..1,
  enforced by `tools/validate.py`'s hand-checker like every other policy
  field; segmenter default 0.25 when a profile declares none): consecutive
  narration lines —effective intensity, omitted/null counting 0, dialogue
  skipped— differ by at most `max_step`. **Axis-family switches pass through
  neutral/low**: where the axis changes, at least one side must be ≤0.15
  (a null side counts 0), so e.g. angry → sad descends through a low bridge
  line and enters the new family low. The segmenter validates both checks
  and flags violations back to the writer **by name** (line pair, axes,
  intensities, bound) —it never clamps an intensity silently into compliance.
  `pasado-oscuro`'s caps follow the verdict: escalation ceiling angry
  0.5 → **0.4**, `max_step: 0.25` declared; reveal/closure sad ≤0.3 unchanged.
  The §8 defaults table is superseded on the escalation row only.
- **Visual intent grows banner/ticker.** `visual` now reads
  `{shot, banner?: {title, date, key_point}, ticker?: [{date, text}]}`:
  the banner is the scene's lower-third card (from the script's own dated
  facts), the ticker items are dated episode facts for the top marquee.
  Absence = no layer, never invented downstream. `tools/guion.py`
  strict-validates the extended shape at every level (exact keys, non-empty
  strings, ticker a non-empty list of exact `{date, text}` objects) and
  forwards it verbatim, refusing malformed intent loudly like emotion.
- **The composition gains layers.** The assembler's worked builder pattern
  (`tests/e2e/full-episode-*/build_composition.py`; contract in
  `agents/assembler/SKILL.md`, inputs in `workers/render.md`) now renders,
  when intent declares them: ~0.6 s crossfades between stills, slow Ken
  Burns zoom/pan per still, the HTML banner animated in/out on the scene's
  fragments-manifest span (SVG date medallion), the top ticker translated
  deterministically by timeline time (scene items, else the episode-level
  collected ticker, else none), and inline SVG accents (corner marks,
  timeline rule with a tick per scene boundary). Stills stay timed by
  manifest spans, never guessed. **2026-12-15 (v5 polish): every HTML text
  layer is transient** —entrance, readable dwell, exit; nothing textual
  dwells a whole scene (banner gone within ~8 s of its scene start, ticker
  in bursts at the opening/act transitions/reveal moments, labelled
  timeline only at intro/dated scenes/closure; progress bars transient
  too —brief windows only, no always-on element; full-screen timeline and
  reveal-numbers takeovers replace the still for their spans in the
  worked chapter builder). Contract: `workers/render.md` *Transient
  overlay rule*; craft: assembler *Every HTML text layer is transient*.
- **Measured on the re-rendered episode** (same 11 texts; `measure_v2.py`,
  librosa pyin, same method on v1 and v2 fragments): escalation F0 peak
  ~144 Hz → ~103 Hz against a ~90 Hz neutral base; **max consecutive-line
  |ΔF0| 53.76 Hz → 11.23 Hz**, mean 12.44 → 3.23 Hz; mix −17.98 LUFS /
  −1.49 dBTP; wpm/coverage essentially unchanged. The ramp thresholds
  (`max_step` 0.25, bridge ≤0.15) are craft defaults awaiting the operator's
  ear —F0 is a proxy, and only listening scores "exaggerated/abrupt".

### Sell-first legend structure (2026-12-15, `myth-sell-first-v7`)

Operator verdict on the prologue-only v6 (`tests/e2e/chapter-short-test/`):
narration good; music still soft; and a structural correction —repeatedly
saying «it's a tale/story/myth» kills the tension, because it pays off
what should be sold first and paid later. The normative rule lives once
in `craft/scenes.md` § *Sell first, pay off later* (referenced by the
screenwriter's inherited-law list); this report does not carry a divergent
copy, because this file owns pace, spacing and emotion policy (§§1–9),
not narrative framing. The contract, in one line each: the prologue
(LA LEYENDA banner) narrates the legend straight with no per-line
«es un cuento» hedges; framing is carried by the section banners
LA LEYENDA → LOS DOCUMENTOS → LA HIPÓTESIS and by payoff placement;
the monster framing is held in the narration voice through the chapter
while the truth emerges; the payoff (palatine, conspiracy attributed and
disputed both ways, false data named as false) is paid in LA HIPÓTESIS,
which does the debunking the prologue does not; the episode ends on the
open question («¿una vampira o no?» —viewer decides) with the record
residue stated plainly. The turn back on the viewer is invitational,
never contemptuous —a grave question («¿seguro que era así?») that
respects the audience, with two-three honest options left standing for
the viewer to pick from, never mockery and never a shrug. Settled facts
(the bath first printed 1729, absent from the 1610–11 papers) are stated
straight at the payoff with no fake ambiguity; only genuinely open
territory (guilt/motive, the supernatural possibility, what she «really
was») is left open. Record discipline is unchanged: legend claims
are never asserted as documented fact inside LOS DOCUMENTOS/HIPÓTESIS,
and every record claim there still resolves to a locator. The emotion
ramp (§9 above: Δ ≤ 0.25, axis switches through a neutral/low bridge,
angry ≤ 0.4, sad ≤ 0.3) is unchanged by the restructure.

## 10. Prose register: plain platform language (2026-12-15, `prose-register-v3`)

The operator scored v2 **improved without doubt** (emotion ramps and visual
layers accepted) and named the remaining gap: the **prose** is still too
contrived/formal for platform/social video —rare words («badajo»), language
that does not call the viewer's imagination or expectation.

The normative register text lives **once**, in `craft/prose.md` §
*Platform-native register* (referenced by every writer's SKILL.md, mirrored
compactly in `craft/prose-prompt.md` § *Write for the ear*); this report
does not carry a divergent copy, because this file owns pace, spacing and
emotion policy (§§1–9), not vocabulary. The contract, in one line each:
common-frequency vocabulary (no archaic/rare words; unavoidable historical
terms glossed in-line in plain words at first use —«badajo» is the
canonical bad example); short spoken sentences under the existing 22-word
ceiling; a hook fact in the first line; open loops at escalation/reveal
boundaries that the story's own facts pay off; direct address and concrete
sensory detail in moderation; recognizable everyday references anchored to
the dated facts already carried on the banner/ticker; the read-aloud test
(if you stumble saying it, rewrite it); formal-clear without obscenity or
perishable slang. The oral laws (subordination, connectors, say-it-once,
kitchen test) are unchanged —platform plainness governs vocabulary and
expectation within them. Proven on the pasado-oscuro rewrite
(`segmented-v3.yaml`, verdict **PENDING OPERATOR**, target > v2); the
inmaterium episode is not rewritten until the operator scores v3.

**Direct register (2026-12-16, `prose-register-v4`).** The operator heard
the v3 prose against a real YouTube historical-narration reference
(Guerra Brutal channel, transcribed and analyzed) and named the remaining
gap: still too "culta" —too literary— for YouTube narration. The register
is now direct in syntax as well as vocabulary: short subject-verb-complement
sentences with staccato for emphasis, chronological telling, concrete
nouns, plain signposting, spoken connectors, at most one instant metaphor,
and no chiasmus, inversion, aphorism or literary recap. The test is
«¿lo diría Guerra Brutal o suena escrito?»; direct is not bland —the
reference is direct and dramatic at once. The canonical text remains once,
in `craft/prose.md` § *Platform-native register*; this file still carries
no divergent copy. Proven on the prueba-prologo direct-register rewrite
(`tests/e2e/prueba-prologo/`, verdict **PENDING OPERATOR**).

## 11. Joins, segmentation and music per moment (2026-12-15, `music-voice-fixes-v4`)

The operator liked v3 (time, images, rhythm well) and named two defects:
the music did not fit the moments, and the voice sometimes sounded cut,
leaving incomplete phrases. Diagnosed before fixing
(`tests/e2e/full-episode-pasado-oscuro/diagnose_v4.py`, same-line
before/after gate):

- **The cuts were upstream low-VRAM segmentation, not the trimmer and
  not a take.** On cards with <10 GB VRAM the IndexTTS host's engine
  splits every line >40 chars at punctuation into ≤40-char chunks,
  renders each independently, and joins them with an inserted 200 ms
  silence. Measured on the v3 takes: 21 predicted joins, 18 unmerged
  exact-200 ms inserted silences, and 33.0 s of interior near-silence
  gaps (chunk tail pad +200 ms + next head) — mid-sentence commas
  landing as 0.4–1.9 s holes with a prosody reset read as "cut
  phrases". Waveform steps at the joins were ~0 (segments decay before
  the insert), so there was nothing to crossfade; the fix had to remove
  the segmentation. The voice-forge trimmer was exonerated (head onsets
  23–30 ms match its 30 ms margin + 10 ms fade; no loud-clipped ends)
  and fragment joins were covered by the authored pauses.
- **Fix at the owner (voice-forge host):** full-line inference of the
  longest episode line (146 chars) peaked at 6982 MiB sampled total on
  this 8 GB card, so `engines/index_tts_host.py` now renders lines up
  to `FULL_LINE_MAX_CHARS` (240) in one inference — `low_vram` is
  cleared for the call and restored after; longer texts keep upstream
  segmentation, and `/health` reports `full_line_max_chars` so the
  behaviour stays observable. Re-rendered same-line results (v4):
  exact-200 runs 18→**0**, join-signature runs 32→**0**, interior
  near-silence gaps 39 (33.0 s)→21 (13.8 s, the model's own sentence
  pauses), speech 129.6→94.5 s, ASR coverage mean .979→.980 with every
  line tail intact; the previously strained L7 take also normalised
  (79.8→128.4 wpm). Standing rule for episode work: never render
  narration lines through the low-VRAM chunk path when the line fits
  the full-line budget — if a future line exceeds it, segmentation is
  a known defect to flag, not a silent default.
- **Music per moment, never per type cache.** V3 reused one cached cue
  per music *type* across different scene groups; v4 generates a fresh
  ACE cue **per scene group** (consecutive lines sharing a writer
  `music.type`), captioned from that group's scene content + writer
  mood via the `workers/music.md` translation table, at a duration
  covering the group span (ceil + 2 s, so no in-group loop seam), with
  a stable recorded seed per group. Cues are loudness-matched to a
  common integrated target (constant gain; −1 dBTP limiter guard)
  **before** ducking, so no group sits relatively louder under the
  voice merely because its cue happened to be mastered hotter.
  Group mixes are joined with 1 s `acrossfade` crossfades (each group
  rendered one crossfade long into the next span over the same
  narration, so the total still equals the narration exactly) —
  the episode pattern's old hard concat is retired
  (`mix_groups.py --crossfade-ms`, default 1000; 0 reproduces it).
  The type cache stays available for minis, but a full episode's cues
  are generated per moment and saved with the episode evidence.

## 12. Chapter length: the SEO decision comes before drafting (2026-12-15, `chapter-scale-seo`)

Operator rule (2026-12-15, v4 addendum): test pieces of a minute or two
were proofs, not chapters. **A chapter runs 27 minutes and up, governed
by the SEO analysis at the moment — that analysis sets the size of the
videos, and scripts are written to that target.** Wired as contract,
not as a hope:

- **SEO proposes, the operator decides, before drafting.** Oficio `seo`'s
  chapter-length analysis (`topic_options`: live top-video lengths in the
  niche/topic, platform long-form retention norms, channel analytics when
  available — each checked at production time, each unknown named) emits a
  range and a recommended `target_duration_min` with rationale as feedback
  into `topic_options`; the operator decides at `human_choice`
  (accept/custom — `docs/contracts.md` decision flow), and only the
  confirmed target enters the chapter brief as the writer's required input. The tail flow's late
  `seo` stage (`seo_package`) only carries and confirms the recorded
  target against the finished script; setting it there would be the
  afterthought this rule exists to prevent.
- **The profile carries the floor, not the target.**
  `seo.chapter_floor_min` (`pasado-oscuro`: 27, provenance dated in the
  profile; optional everywhere, integer minutes) is a hard lower bound
  the per-chapter choice must respect —read by `tools/brief.py` (it
  travels as a rule) and enforced by the lint below. It is not the dead
  per-script `target_duration_min` read removed 2026-12-12: that figure
  made one chapter inherit a whole script's minutes; this floor bounds
  each chapter's own operator-confirmed target (seo-proposed).
- **The estimate that is judged is the segmenter's formula.**
  `speech_s = speech_words / articulation_wpm × 60 + Σ pause_after_ms`
  (§3), with the writer's reading-rate back-fill (`words /
  reading_rate_wpm`) shown alongside. The two diverge whenever authored
  spacing does not fully close the articulation→global gap (the first
  full chapter: 27.44 min binding vs 32.09 min reading-rate, global
  achieved 181.3 wpm against the declared 155) —so both are shown in the
  chapter brief and the floor is judged on the binding, lower figure.
  A corollary for planning sizes: at 198 wpm articulation with in-band
  pauses, a 27-minute chapter needs ~4,970 words, not the ~4,300 the
  reading-rate approximation sketches; the precise formula governs.
  (Recalibrated 2026-12-15, §3: at the measured IndexTTS articulation
  152 the same 4,974-word script estimates 35.0 min — planning sizes
  must use 152, and a 27-minute chapter needs roughly 3,800 words
  at this profile's pause density.)
- **The lint refuses under-floor chapters, with the estimate shown.**
  `tools/narration_lint.py <segmented> --channel <id>` extends the
  existing estimate path: under the declared floor it exits 1 naming
  the estimate and its basis (the approved 1:43 v3 proof piece measures
  1.4 min against pasado-oscuro's 27 floor —by design, it is not a
  chapter). A channel declaring no floor is not checked.
- **Length is bought with story mass.** Chapter-scale structure (act
  map, open-loop chains, recap beats, sustained plain register) is
  `craft/scenes.md` § *Chapter scale*; padding, slower words and rarer
  vocabulary to reach a number are defects in the same breath. A target
  the material cannot honestly fill goes back to `seo`, not into the
  prose.
- **Act architecture (operator rule, 2026-12-16).** Every chapter opens
  strong, without apologies: the **prologue sells the myth undiluted**
  (the monster shown at full strength in the first ~15 seconds; roughly
  the first tenth of the chapter, never near half of it, and never paying
  the core mystery — it sells the fish without giving it: no local payoff
  either, only deeper mystery until the acts deliver), **Act 1** gives the characters' prior history and
  historical context, **Act 2** runs the prior events toward the
  conflict, **Act 3** pays everything before it (the acts themselves,
  with their trauma and their real why), and the **epilogue** settles
  the results (death, lands, expropriation become vampire hunt) leaving
  only the genuinely unresolved open for the viewer to decide. Same
  treatment for any subject — a person, a war, an epoch like the Black
  Death: raw hook prologue, Act 1 context, Act 2 the road into the
  conflict, Act 3 the conflict, epilogue consequences (the Báthory
  bullets in `craft/scenes.md` are the worked example, not the template).
  Mechanics (operator, 2026-12-16): every act sells its promise and pays
  its own part; the central debt travels unpaid until Act 3, where
  everything explodes, closes if payable, and every path arrives; the
  epilogue collects what broke and what stayed intact, and carries the
  farewell.
  Hedging every line («es un cuento») is forbidden: it pays the sale
  before selling it. Full text in `craft/scenes.md` § *Chapter scale*.
- **Superseded proof (2026-12-16).** The first full-chapter script proof
  (`tests/e2e/full-chapter-pasado-oscuro/`, 27.44 min estimate) was deleted
  by the operator as a failed long proof, along with its locks; the live
  proof chain is the short-test series under `tests/e2e/chapter-short-test/`.
  The estimate-vs-delivered pace gap above remains the known risk: scripts
  are now sized at the recalibrated measured rates (see §3).
- **Tone: raw, ironic, epic — never soft, never tragic** (operator rule,
  2026-12-16). This is drama, not an informative channel: irony stays on
  the surface throughout (aimed at the powerful, the liars and the myth —
  never at victims, who are owed pity and respect in one clean stroke);
  when someone receives their just punishment, the narration says so
  plainly. Music is strong and intense with soft moments reserved for the
  epilogue; at the peaks it drives constantly toward the energetic, and a
  character's marked word or phrase may return as a motif. Tragic
  lamentation is a defect here; epic is the register.

## 10. Addendum 2026-12-17 — voice v2 candidates pending pick; per-channel bed typology (voice-music-catalog)

Operator verdict on the current Pasado Oscuro voice: too calm — "se nota que
está hecho con IA". Measured against the reference narrator (T1,
`tests/e2e/voz-canal-v2/`): articulation pace is NOT the difference (~173
vs ~165–178 wpm, same method). The measurable differences are a higher pitch
zone (median 94 vs ≈79 Hz), a narrower pitch contour (6.5 vs ≈11 semitones
p90–p10 — pitch flatness is the numeric form of "flat"), a brighter timbre
(centroid 2359 vs ≈2158–2289 Hz) and longer pauses (median 0.72 vs
0.60–0.62 s). Contour width and spacing are performance axes (§1): they live
in the emotion dial and the channel `instruct`, not in tempo-stretching and
not in the voice's timbre. What a new voice can carry is zone, darkness and
weight.

Three Ming-designed candidates (A older/rough, B warm/heavy, C projected,
each pitch-derived −6 st because raw Ming Spanish "grave" designs measured
160–188 Hz in this runtime) stand rendered on the same three prologue lines
at `tests/e2e/voz-canal-v2/evidence/renders/cand-{a,b,c}.wav`: derived
medians 113–130 Hz, contours 8–12 semitones, articulation 172–188 wpm,
centroids 1811–1955 Hz (darker than the reference). Strict faster-whisper
coverage is 0.86–0.88 on every candidate — every loss is the same ASR
proper-noun/date artifact («Csejte», «mil seiscientos diez» heard as digits),
no dropped words; none clears the 0.90 pickability bar as scored. **The
pick is the operator's, by ear; nothing is adopted** —
`pasado-oscuro` still declares `storyteller_grave`, and adoption is a
separate follow-up once a candidate is chosen (re-register the evidence wav,
flip the slug).

Music is now a per-channel typology, declared in each profile's
`audio.music` and resolved in `catalogs/music-styles/`: Pasado Oscuro =
`epica-estridente`, approved, bed −4 dB under the voice (the G direction);
Desde el Inmaterium = `grimdark-industrial`, **proposed** pending operator
confirmation. Caption templates and 60 s sample cues:
`workers/music.md` § Per-channel bed typology and
`tests/e2e/voz-canal-v2/evidence/music/`.

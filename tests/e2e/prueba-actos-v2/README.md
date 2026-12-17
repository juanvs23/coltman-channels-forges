# prueba-actos-v2 — fresh-subject act test: La peste negra (1347), narrated

**Verdict: PENDING OPERATOR.** A complete mini-episode on a new epoch/event
subject, written from zero and narrated end to end this pass to validate the
universal 5-segment act mechanics (`craft/scenes.md` § Chapter scale) outside
the Báthory material. No music, images, composition or render this pass —
`music`/`visual` in `segmented.yaml` are continuity intent only.

| Artifact | Where |
|---|---|
| Segmented script (82 lines, source of truth) | `segmented.yaml` |
| Plain line index | `lines.yaml` |
| Brief (act map, locator index, sell/pay audit, estimate) | `brief.md` |
| Delivered narration (evidence, gitignored) | `evidence/mini-episodio.wav` |
| Per-line fragments + manifest (evidence) | `evidence/fragments/` |
| Guion fed to the voice socket (evidence) | `evidence/guion.yaml` |
| ASR transcript + coverage (evidence) | `evidence/asr.txt` |
| Manifest shares + F0 spots (evidence) | `evidence/measure.txt` |

Branch `feat/agente-prueba-actos`, local commits only, no push.

## Structure map (delivered timing from the fragments manifest)

Joined-timeline allocation = fragment speech plus the authored pauses that
follow each line inside the segment (last line carries no trailing pause).

| Segment | Lines | Scene(s) | Delivered (joined) | Share | Emotion arc (intent) |
|---|---|---|---|---|---|
| PROLOGUE | 1–8 | `hook` | 67.6 s | **9.8%** | neutral → `afraid` 0.10→0.30 (L5 peak) → 0.15 → neutral bridge L8 |
| ACT 1 — CONTEXT | 9–26 | `context` | 150.4 s | 21.8% | neutral throughout |
| ACT 2 — RUNWAY | 27–44 | `escalation` | 148.7 s | 21.6% | `angry` 0.10→0.40 (L39–40) → neutral bridge L44 |
| ACT 3 — CONFLICT (reveal) | 45–54 | `reveal` | 86.6 s | 12.6% | `sad` 0.15→0.30 (L48–49) → 0.25 → neutral bridge L54 |
| ACT 3 — CONFLICT (turn) | 55–66 | `turn` | 106.9 s | 15.5% | `angry` 0.15→0.40 (L62) → neutral bridge L66 |
| EPILOGUE — CONSEQUENCES | 67–76 | `closure` | 84.9 s | 12.3% | `sad` 0.15→0.30 (L71–72) → 0.10 |
| EPILOGUE — CTA/farewell | 77–82 | `cta` | 43.4 s | 6.3% | neutral |

Prologue anatomy (delivered, joined timeline): L1 anchor fact 0.0–8.6 s;
L2 monster lock 9.3–17.0 s — the words "era un monstruo sin cara" land
mid-line, roughly the 13–15 s mark, inside the ~15 s capture window;
sell-only escalation L3–L6 17.7–50.1 s; central question L7 50.8–57.9 s;
unresolved exit L8 58.6–66.6 s. No local payoff, no explanation, no debunk
in the prologue.

## Sell / pay audit

| Act boundary | Sells (opens) | Pays (closes) | Central debt `gap-llegada` |
|---|---|---|---|
| Prologue exit (L8) | Arrival terror, faceless monster, L7 question | Nothing local | Fully open |
| Act 1 exit (L26) | Fragility of a ship-connected world | World/principals: ports, hierarchy, guilds, faith, medicine, daily life | Fully open |
| Act 2 exit (L44) | Next port's turn; can any door hold? | Runway facts: Messina landing, rumor vs response tension, port-to-port start | Open and priced |
| Act 3 exit (L66) | — | Spread path paid (routes/ports/roads); symptoms/beliefs weighed as contemporary observation/belief; late gates; labour breaking. Transmission mechanism **declared open** (L61–62), never asserted | Closed as far as the record allows |
| Epilogue exit (L82) | Viewer's own answer (final line) | Residue collected: hands, land, houses, wages in many places, lords, church, trade, medicine | Declared; question handed to viewer |

Tone: raw/strong/epic, ironic at power and at confident certainty (doctors'
certainties, late gates, lords' old dues on empty land), never at victims —
one explicit respect stroke at L53. Direct register throughout (short SVO,
chronological, concrete nouns, spoken connectors, ≤1 instant metaphor per
movement, in-line glosses for *cronistas*/*gremios*/*bubones*, no digits in
narration text, ≤22 words per sentence).

## Measurements

- **Estimate vs delivered.** Segmenter formula at articulation 152: 1576
  words → 622.1 s speech + 58.1 s authored pauses = **680.2 s (11.34 min)**,
  inside the 10–12 min target. Delivered joined narration **688.6 s
  (11.48 min)**: fragments sum 630.5 s of speech = **150.0 wpm** delivered
  articulation (vs 152 assumed, −1.3%), + 58.1 s pauses between lines.
- **ffprobe** (`evidence/mini-episodio.wav`): `pcm_s16le`, 48000 Hz,
  1 channel, duration 688.596604 s, size 66,105,352 bytes.
  sha256 `ab7130dac8f5b16f2761e716f4713454607aa8481de8b7526188b1141f716bd6`.
- **Prologue share from manifest: 9.8%** of speech (61.7/630.5 s) and 9.8% of
  the joined file (67.6/688.6 s) — the ~10% prologue rule holds delivered.
- **ASR whole-file coverage: 1532/1576 = 97.2%** (≥ 0.90 required).
  faster-whisper `small`, `es`, **CPU int8** via the IndexTTS venv (CUDA
  attempted first, failed on missing `libcublas.so.12`; stated honestly).
  The 44 misses are ASR artefacts, not dropped speech: spelled dates heard
  as digits ("1347"/"1348" for *mil trescientos…*), proper names
  (*Mesina*→"Messina", *Génova*→"Genoa") and a few word-boundary errors
  (*sopa*→"supa", *rezos*→"resos"). Full transcript in `evidence/asr.txt`;
  every line is heard, including the final question.
- **Emotion ramp validation (script):** max adjacent |Δintensity| = **0.25**
  (≤ 0.25), violations `[]`; angry max 0.40 (≤ 0.4); sad max 0.30 (≤ 0.3);
  every axis switch passes through a neutral (null) bridge line.
- **F0 spots** (librosa pyin, median voiced F0 per fragment): neutral
  context L15 = 93.8 Hz; prologue peak L5 (`afraid` 0.30) = 102.9 Hz;
  Act 2 peak L39 (`angry` 0.40) = 118.2 Hz; **Act 3 peak L62 (`angry` 0.40)
  = 109.7 Hz**; Act 3 sad peak L48 (`sad` 0.30) = 90.1 Hz; epilogue sad
  peak L71 (`sad` 0.30) = 89.1 Hz; epilogue end L76 (`sad` 0.10) = 90.1 Hz.
  Direction reads as intended (angry highest, afraid intermediate, sad at or
  just below neutral), with line-level variance: Act 2's angry peak exceeds
  Act 3's at the same commanded intensity.
- **Lint/guion:** `narration_lint.py` 0 violations (ceiling 0, breath 0,
  hook 0, repetition 0); `guion.py` (`pasado-oscuro`) exit 0, storyteller-grave
  on all 82 lines, emotion/music/visual intent forwarded. One repetition-guard
  lesson recorded: *barco/puerto/ciudad/casa* co-occurrence tripped the
  lexical repetition guard at this scale; diversifying to nave/muelle/
  pueblo/hogar synonyms brought it to 0 without changing facts.
- **GPU (voice-forge, IndexTTS:** `VOICEFORGE_ADAPTER=indextts` +
  `VOICEFORGE_SPEECH_ENGINE=indextts`, doctor-verified `indextts available`):
  before `up` 7519 MiB free → after `up` 7426 → after `warm` 2258 free
  (host pid 305203, ~5258 MiB) → after render 860 free → after `down` 7523
  free (back to the pre-run baseline). No unrelated process killed or touched
  (kwin/plasmashell/Chrome unchanged throughout). Snapshots in `evidence/`.
- **Full suite:** `python3 -m unittest discover -s tests` → **224 tests OK**
  (same baseline as the previous e2e records).

Hashes (sha256): `segmented.yaml`
`f9f6b5a5ae597740f0652fa959e16368f91b06e322de626bfe15dd2e4f09f3ce`;
`lines.yaml` `42891315f07f22c46cd14c1a83e1fed2183a92356135e53b8f25ac850b1c2f1a`;
`brief.md` `e3242e81f082f3ba1b00427d1285390677eefb67e4dcfad4408498d7b25e4920`.

## Risks / simplification points (for the operator's listen)

- **Naming:** "la peste negra" is a later label used as the episode
  title/monster framing, not asserted as the contemporary term.
- **Origins compressed:** the Black Sea/Caffa background is folded into
  "mares lejanos" and the documented Messina Oct 1347 Genoese-ship anchor;
  Genoa/Venice/Marseille succession is generalised ("poco después", 1348 on
  banners) rather than dated city by city.
- **Symptoms/burials:** buboes, fever and mass pits follow chronicle
  descriptions at general level; individual city detail is scene colour,
  attributed where it matters (L57–58).
- **Aftermath is general-level:** wage pressure is qualified ("en muchos
  lugares"); lords' attempts to restore old dues are stated as attempts
  (L71), since outcomes varied by region and legal status. No death toll is
  asserted as a single number anywhere.
- **Mechanism honesty:** rat/flea certainty is deliberately **not** asserted
  (L61–62); the narration closes only what the record shows — movement along
  ports, roads and houses (L55–56, L66) — and declares the exact route open.
- **Pace variance:** delivered articulation 150.0 wpm vs 152 assumed
  (episode estimate within ~1%); individual line F0/pace varies (Act 2 angry
  peak F0 above Act 3's at equal intent).
- **Prologue emotion choice:** the prologue carries an `afraid` ramp
  (0.10→0.30) instead of the neutral hook of the earlier Bathory test; F0
  confirms a moderate lift, but the ear verdict is the operator's.
- No operator listen this pass; no music/images/composition by design, so
  `music`/`visual` intent quality is untested here.

**Verdict: PENDING OPERATOR** at encode time — **operator verdict
2026-12-17: sounds very good (the AI voice is noticeable); the SCRIPT is
loved — it tells as a story, attractive, and pays complete; weak point:
it lacks dates and solid historical references, though the points it
makes are true.**

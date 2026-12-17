# Prueba-prologo — hechos distintos (A/B/C)

**Verdict: PENDING OPERATOR — pick a subject / judge the technique, not a
production decision.** Three fresh prologues on three different historical
subjects (not three angles on one story), each with script + narration audio
to listen to and compare by ear. No music generation, no images, no
composition/render in this pass — `music`/`visual` fields are intent only.
All prose was written from zero for this pass; no prior prologue sentences
were copy-edited. Facts are the conservative established anchors listed in
each brief; record claims carry claim ids, legend material carries legend
language or `claims: []`. The core mystery is paid in **no** variant — each
exit button hands an unresolved question into Act 1. Same narrator for all
three (`storyteller-grave`, channel `pasado-oscuro`) so the comparison is
about the agent-written text, not the voice.

| Variant | Subject | Hook (L1) | Question lock (L2) | Exit button (last line) | Estimate | Delivered |
|---|---|---|---|---|---|---|
| A — `a-peste-negra/` | La Peste Negra, 1347 (event/epoch) | «Mesina recibe tres galeras de Génova, en mil trescientos cuarenta y siete. La mitad de la tripulación viene muerta o agonizando.» | «¿Cómo derriba un barco sin soldados a un mundo entero?» | «¿Qué mataba de verdad a esa gente, y por qué avanzaba más rápido que cualquier ejército?» | 183.0 s (3.05 min) | **195.4 s (3.26 min)** |
| B — `b-juana-de-arco/` | Juana de Arco, 1429–1431 (biography) | «Orleans, mil cuatrocientos veintinueve. Una muchacha de campo entra con armadura y estandarte, y los soldados la siguen.» | «¿Una muchacha de campo o una salvadora enviada por el cielo?» | «Voces, juicio y fuego: ¿santa o bruja? ¿Quién tuvo la última palabra sobre Juana, el tribunal que la quemó o el tribunal que la absolvió?» | 186.2 s (3.10 min) | **197.6 s (3.29 min)** |
| C — `c-vlad-iii/` | Vlad III, el Empalador, 1462 (biography) | «Mil cuatrocientos sesenta y dos, Valaquia. Vlad ataca de noche un campamento otomano. Atrás, estacas de madera con niebla.» | «¿El monstruo de los cuentos o un príncipe que defiende una frontera?» | «¿Fue Vlad un príncipe que defendió su frontera, o el monstruo que cuentan los cuentos? ¿Cómo nace Drácula de un hombre real?» | 186.0 s (3.10 min) | **192.2 s (3.20 min)** |

Delivered durations ran **over** the 2.7–3.2 min ceiling in A and B and on
the boundary in C (192.2 s vs the 192.0 s ceiling) although every segmenter
estimate at articulation 152 landed inside the window. This cycle the voice
spoke slower than the 152 wpm assumption (fragment speech: A 176.4 s for
414 words ≈ 141 wpm; B 176.6 s / 417 ≈ 142 wpm; C 174.6 s / 425 ≈ 146 wpm).
Delivered times are reported as measured; no prose was trimmed or padded
after rendering to chase the window (see Risks).

## Anatomy map (same skeleton, three subjects)

All three share the verified anatomy: 0–5 s in-scene image + anchor fact →
5–15 s question lock → 15–30 s promise + loop opened → 30–60 s first LOCAL
payoff + escalation → exit sell-straight on an unresolved button into Act 1.
Per-variant line-range maps with estimated spans live in each `brief.md`;
the landing points are:

- **A (event):** image L1 (Messina galleys, 1347) → lock ends ≈12.8 s →
  promise L3–L4 (follow the ship; it arrives before anyone understands) →
  local payoff L6–L7 ports closing doors / houses emptying (37.8–54.1 s) →
  chronicles guard the road, not a full explanation → exit on the killing
  mechanism and the speed-vs-armies question. Transmission mechanism is
  never asserted (no rat/flea certainty); spread, routes and a broad
  chronicle symptom are the record claims.
- **B (biography):** image L1 (girl in armor under her banner before
  Orleans, 1429) → lock ends ≈12.0 s → promise L3–L4 (Domrémy; France
  losing) → local payoff L8 Orleans relieved (48.8–57.1 s) + L9 Charles
  crowned at Reims → capture/trial/fire told plainly, voices reported only
  as her trial testimony → rehabilitation 1456 / canonization 1920 →
  exit on saint-or-witch, who decides.
- **C (biography/legend):** image L1 (night attack 1462; stakes-in-mist
  as verbal/visual suggestion only, every visual explicitly body-free) →
  lock ends ≈12.8 s → promise L3–L4 (frontier between two powers) →
  local payoff L5–L7 the documented 1462 campaign and the period-source
  impalement reputation (32.6–59.1 s) → signed flashback (son of Dracul,
  Ottoman hostage, prince from 1456) → unknown-scale honesty line →
  1897 novel as documented fact, Vlad→Dracula link as later tradition →
  exit on prince-or-monster / how Dracula is born from a real man.

## Files

| Artifact | A | B | C |
|---|---|---|---|
| Segmented script | `a-peste-negra/segmented.yaml` | `b-juana-de-arco/segmented.yaml` | `c-vlad-iii/segmented.yaml` |
| Plain line index | `a-peste-negra/lines.yaml` | `b-juana-de-arco/lines.yaml` | `c-vlad-iii/lines.yaml` |
| Brief (anatomy, locators, ramp) | `a-peste-negra/brief.md` | `b-juana-de-arco/brief.md` | `c-vlad-iii/brief.md` |
| Guion fed to the voice socket (evidence, gitignored) | `evidence/hechos/guion-a-peste-negra.yaml` | `evidence/hechos/guion-b-juana-de-arco.yaml` | `evidence/hechos/guion-c-vlad-iii.yaml` |
| Narration wav (evidence, gitignored) | `evidence/hechos/a-peste-negra.wav` | `evidence/hechos/b-juana-de-arco.wav` | `evidence/hechos/c-vlad-iii.wav` |
| Per-line fragments + manifest (evidence) | `evidence/hechos/fragments-a/` | `evidence/hechos/fragments-b/` | `evidence/hechos/fragments-c/` |
| ASR transcript (evidence) | `evidence/hechos/asr-a-a-peste-negra.txt` | `evidence/hechos/asr-b-b-juana-de-arco.txt` | `evidence/hechos/asr-c-c-vlad-iii.txt` |

## Measurements

Narration cycle (wired IndexTTS, `VOICEFORGE_ADAPTER=indextts
VOICEFORGE_SPEECH_ENGINE=indextts`, doctor-verified before `up`: indextts
`available`, would-be narrator indextts): `up` → `warm` → `render
--fragments --trim` per variant (serial) → `join` per variant → `down`.
GPU snapshots in `evidence/hechos/narration-cycle.log`: before `up`
7539 MiB free / 320 MiB used → after `warm` 2277 MiB free (host pid 80324,
5258 MiB) → during renders 879 MiB free → after `down` back to 7539 MiB
free / 320 MiB used. No unrelated process was touched (kwin/plasmashell
unchanged in every snapshot; nothing was killed).

| Variant | Lines | Words | Estimate (152 wpm + pauses) | Delivered (ffprobe) | ASR coverage | Ramp max Δ / angry max / sad max |
|---|---|---|---|---|---|---|
| A peste negra | 23 | 414 | 163.4 s speech + 19.6 s pauses = **183.0 s (3.05 min)** | **195.445 s (3.26 min)**, pcm_s16le 48 kHz mono, 18,762,832 B | 402/408 = **98.5%** | 0.22 / 0.38 / 0.24 |
| B Juana de Arco | 24 | 417 | 164.6 s speech + 21.6 s pauses = **186.2 s (3.10 min)** | **197.581 s (3.29 min)**, pcm_s16le 48 kHz mono, 18,967,810 B | 391/400 = **97.8%** | 0.14 / 0.38 / 0.24 |
| C Vlad III | 24 | 425 | 167.8 s speech + 18.2 s pauses = **186.0 s (3.10 min)** | **192.244 s (3.20 min)**, pcm_s16le 48 kHz mono, 18,455,492 B | 395/402 = **98.3%** | 0.20 / 0.38 / 0.24 |

ASR: faster-whisper `small`, language `es`, run with
`/mnt/1TB/IA/voice-forge/engines/index-tts/venv/bin/python`, **CPU int8**
(device stated; the GPU host was already down and no GPU ASR was attempted
this pass). Coverage is accent-folded token recall of the script, numeral
words and ASR digit tokens excluded on both sides (the ASR renders spelled
years as digits, e.g. «mil cuatrocientos veintinueve» → «1429»); denominators
are therefore 408/400/402 against 414/417/425 script words. Every exit line
is heard in full in all three transcripts. Misses are ASR-side artefacts
(spelled dates normalised to digits, plus proper names below), not dropped
speech.

Hashes (sha256):

- `evidence/hechos/a-peste-negra.wav` — `3977e7527ae52fe3f87a0d22869631d70c73f4ed879f20275f6f72cbb37886f5`
- `evidence/hechos/b-juana-de-arco.wav` — `a180015d75f87d11e260652f40b86c083b293d5f62593fd94a667147771b67d0`
- `evidence/hechos/c-vlad-iii.wav` — `6457ddee741c58e8ef1e0663bbbc20e4fe802f33ad2a2a59d46bde382abc6635`
- `a-peste-negra/segmented.yaml` — `728d29531f3b365b2ac7fd70e795dcfdd31a8157c7aca8775c680e21c1bd1ff7`
- `b-juana-de-arco/segmented.yaml` — `88c521ff797764567157842c5cf0a63580807ee5dfdda1522755615e3386b6f8`
- `c-vlad-iii/segmented.yaml` — `664e9f5d6708d37ebe7b16c05d4cbff44cefc1f8b0407c843d39a57a962db6ad`

Suite: `python3 -m unittest discover -s tests` → **Ran 224 tests, OK**
(unchanged baseline; this pass adds no code). `narration_lint` → 0
violations on all three (ceiling 0, breath 0, hook 0, repetition 0; floor
0 because no `--channel` floor check is run at test scale). `guion.py` →
exit 0 on all three, `storyteller-grave` on every line, emotion forwarded
on every line (23/23, 24/24, 24/24), music and visual forwarded on every
line. No digits in any narration text (verified programmatically; digits
appear only in banner/ticker `date` fields).

## Agent-technique observations (what worked / what didn't, across subjects)

Worked on all three subjects:

- **Anatomy held.** Lock inside 15 s in all three (≈12–13 s); first local
  payoff inside 30–60 s in all three, each a small concrete fact that does
  not pay the core mystery (ports/houses in A, Orleans relieved in B, the
  documented 1462 campaign in C). The skeleton transfers from a single
  biography to an epoch/event (A) without forcing biography-shaped beats.
- **Direct register + honest claims coexist without hedges per line.** A
  keeps the transmission mechanism an open question instead of asserting
  rat/flea; B reports the voices as trial testimony («Juana afirma que
  escuchó…»); C attributes impalement to period sources («dicen las
  fuentes») and states the unknown scale in one plain line. The myth/legend
  is still sold straight in the prologue (stakes-in-mist image, banner,
  «santa o bruja» button) with no «es un cuento» per-line hedging.
- **Ramp discipline with calm bridges** passed a scripted check on all
  three (max Δ 0.14–0.22, angry max 0.38, sad max 0.24) and every line
  carries emotion/music/visual intent that `guion.py` forwards verbatim.
- **Irony at power, pity for victims** ports cleanly: walls/guards (A),
  nobles/judges/king (B), envoys signing far away (C) carry the irony;
  each subject gets exactly one clean pity stroke (A L11 families behind
  closed doors; B L11 war dead and L19 Joan's age; C L13–L14 peoples
  paying for the frontier).

Didn't work / friction:

- **Delivered duration overshot the estimate window** (see table): at
  152 wpm assumed articulation the scripts estimated 3.05–3.10 min, but
  this cycle's takes spoke at ≈141–146 wpm, delivering 3.20–3.29 min.
  Every line carrying an emotion direction (vs ~85% in the earlier temas
  pass, which landed +2–4 s over estimate) is a candidate cause, but a
  single cycle cannot prove it. Practical consequence for the technique:
  aim the segmenter estimate at ≈2.9–3.0 min if the delivered ceiling is
  hard, or treat 152 wpm as a mean with ±7% take variance.
- **Breath lint shapes punctuation first.** Any line over 12 words needs a
  comma/semicolon/colon/ellipsis inside it, so multi-sentence staccato
  lines must use colons or comma splices at phrase boundaries (as written
  in A L4/L18, C L11). It is satisfiable, but the writer feels it before
  the ear does.
- **Proper names are the ASR (and likely ear) weak point:** Mesina heard
  «Messina», Domrémy heard «Dombremy/Dombremi», Valaquia heard «Valakia»;
  Génova, Orleans, Reims, Dracul/Drácula, Stoker and Hungría came through.
  Whether the voice mispronounces the loose ones is an ear check — ASR
  alone cannot prove it. Compiègne was kept banner-only by design (B).

## Risks

- Single-take variance: IndexTTS is one take per line — pacing (see the
  delivered overshoot), intra-line pauses and proper-name pronunciation
  vary take to take; the ear decides, the stats only bound it.
- Delivered vs estimate: a script inside the segmenter window can deliver
  outside it (A/B here; C on the boundary). Reported as measured, with no
  prose padded or trimmed after rendering.
- Historical simplification, recorded per brief: A's port closures/empty
  houses are a conservative general claim, not a single-city record; B's
  ages are circa (birth c. 1412) and Compiègne rides the banner only; C's
  night-attack details are debated in the sources and the Vlad→Dracula
  link is later tradition, with only the 1897 novel documented.
- C's stakes image is verbal/visual suggestion only: narration names
  impalement solely as period-source reputation and every visual shot is
  a distant, body-free misty hill. If the operator wants that image
  softer or stronger, it is a one-line intent change, not a rewrite.

**Verdict: PENDING OPERATOR (pick A, B, C, custom — or judge the technique
itself).** Technique note for the record: no skill was loaded or installed
for this pass (`skill_resolution: none`); the prose follows the project's
craft law (anatomy from `craft/scenes.md`, direct register from
`craft/prose.md`, per-scene intent from `craft/scenes.md` § *Per-scene
creative intent*, cue types from `workers/music.md`) applied by the agent
directly.

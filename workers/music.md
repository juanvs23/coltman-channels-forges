# music — the bed

**Tool:** `/mnt/1TB/IA/ace-step-mcp` · stdio MCP `ace_step_generate`, over the engine at `/mnt/1TB/IA/ACE-Step-1.5` (API on port 8001)

**The cycle:** exclusive. The wrapper owns the lifecycle —`ace_step_status`,
`boot`, `warm`, `generate`, `shutdown`— and refuses a job when free VRAM is
low (1000 MiB warm, 5500 MiB cold). Measured peak ~5,5 GB. It shares the card
with the HTML render (which costs ~0) and with nothing else —music plus images
is a measured OOM. A timeout leaves an orphan GPU job: poll `ace_step_task_status`.

**The budget:** the tier allows 480 s per job with the LM (the API itself
accepts 10–600 s). A 15-minute piece is several jobs, and the seam between
them has no strategy yet: seeds are not reproducible, so a repeated seed does
not make two pieces match.

**The mood is a name.** `narrative.moods` resolves to `catalogs/music/<mood>.yaml`
—`energy`, `valence`, `tempo`—which are rules, not a prompt. The adapter turns
them into a prompt, a `bpm` and a `key_scale`; that mapping is a proposal that
nobody has listened to (the moods are still `provisional`).

**Cue-type translation (writer intent → socket call).** The writer authors a
cue `type` and a short `mood` phrase (`craft/scenes.md` § *Per-scene creative
intent*); this worker translates the type into the generation call. The mood
phrase rides into the caption as colour, never as a level or a tempo number
the writer did not write. One cue per `(type, channel)` —the assembler caches
by type and reuses the cue wherever the type recurs; a type absent from a
scene takes the channel default (neutral-bed unless the profile's mood
seeding says otherwise). Defaults below are starting values: suspense-dark
is the measured cell (the suspenso-v1 smoke caption/BPM below); the other
three rows are **provisional until listened to**, in the same honesty class
as the moods above. Generate at least the span the cue must fill (the loop
seam is the known limitation below); 60 s is the floor default, raised when
the span needs more.

| Cue type | Caption style (ACE prompt, instrumental) | BPM | Key/scale | Duration default |
| --- | --- | --- | --- | --- |
| suspense-dark | dark cinematic suspense underscore, low string drone, sparse piano notes, slow ominous pulse, tense atmosphere, instrumental background music, no vocals, minimal, slow build | 70 | D minor | 60 s (≥ span) |
| tension | cinematic tension underscore, pulsing low strings and muted percussion, rising pressure, sparse and urgent, instrumental, no vocals | 84 | D minor | 60 s (≥ span) |
| calm-resolve | calm reflective cinematic underscore, soft piano and warm sustained strings, resolved and quiet, instrumental, no vocals, slow settling decay | 66 | D major | 60 s (≥ span) |
| neutral-bed | neutral ambient background bed, soft sustained pads, low activity, unobtrusive under narration, instrumental, no vocals | 72 | C major | 60 s (≥ span) |

A cue type outside this table is refused by name here (add the row —with its
measured or provisional status stated— before a writer may use it), never
guessed into the nearest row.

**Output:** an audio file and `meta.json` under `/mnt/1TB/IA/music-library/`.
The wrapper's defaults are for songs (Spanish vocals, −14 LUFS); a bed under
narration wants instrumental, `lyrics` empty, and loudness left to the mixer.

**In the project:** the cue a scene actually uses is copied into the episode
project at `outputs/music/<scene>.wav`, so an episode's inputs live with the
episode and not only in the library the wrapper wrote to. `<scene>` is the
segmenter's scene name for that span. The mix laid from it lands beside it at
`outputs/music/<scene>-mix.wav` and is the file the timeline carries.

**The mix:** `tools/music_mix.py` (ffmpeg) is the single ducking owner. It
takes `--music`, `--narration` and `--out` paths plus a stated
`--duck-db` (positive dB depth) —required on every call, no default, and positive by
convention (12 means 12 dB under the voice at the narration's measured active
level, never −12). The narration is authoritative and is never time-stretched;
the music adapts: it is looped with `-stream_loop` and trimmed to the target as
a hard seam, sidechain-ducked by the narration, faded at the bed's own ends
(0.5 s in / 1.0 s out by default), and summed with the voice. Loudness is a
deterministic two-pass measure-then-gain: the mix is rendered to float, its
integrated loudness and true peak measured, then a constant gain is applied
toward −18 LUFS integrated (the voice-forge convention) under a −1.0 dBTP
ceiling (`--target-lufs` / `--ceiling-db` restate them when a caller must). If
the gain would breach the ceiling, the ceiling wins, the loudness undershoots,
the tool says so on stderr, and a latency-compensated lookahead limiter at the
same ceiling guards the render. Output is stereo WAV at the narration's sample
rate (a 22050 Hz voice stays 22050 Hz; a mono voice is duplicated to stereo
rather than the bed being collapsed). `--target-duration` defaults to the
narration's duration; stating a shorter one trims the narration to it, stating
a longer one pads silence after it while the loop carries on. `--music-gain-db`
defaults to 0.0. The ducking threshold is derived from `--duck-db`, the ratio
(`--duck-ratio`, default 10) and the narration's measured gated loudness, and
the derivation is printed on stderr; `--duck-attack-ms` / `--duck-release-ms`
(default 20 / 250) take a profile's declared `audio.ducking` envelope —e.g.
pasado-oscuro declares attack 15 / release 600 / ratio 5. The profile's
absolute threshold is not a CLI value: it only means something at one
narration level, so the depth intent is carried by `--duck-db` and the
threshold is re-derived per narration. The profile declares `bed_db` (duck
depth under the voice) and `music_gain_db` (constant bed gain); neither is
wired into the manifest yet, so the caller states both per call
(`--duck-db`, `--music-gain-db`). **Standing rule (operator, 2026-12-17,
v2, MANDATORY):** the bed must sit 50% below the voice at any moment —
pasado-oscuro declares `bed_db: -6` (duck target = voice − 6.02 dB = 0.5×
the voice) and `music_gain_db: -10.46` (static ceiling on the whole bed,
pauses included, landing it ~0.23× the voice — under the 50% ceiling with
margin); every other channel declares its own values under the same
principle.

**Measured guarantees** (`tests/test_music_mix.py`, synthetic lavfi tones):
output duration equals the target within 0.05 s, including targets longer than
both inputs; ducking depth at the music's frequency is at least `--duck-db`
− 3 dB under active voice versus music-only regions (12.65 dB measured for a
nominal 12); sample peak stays at or under the ceiling, including when the
ceiling binds against the loudness target; missing files, a missing or signed
`--duck-db`, an above-zero ceiling and an output path that would overwrite an
input all refuse nonzero with the reason on stderr and write nothing.

**Limitations, honestly:** the loop join is a hard cut —no crossfade is
attempted, so a cue whose end does not meet its head will click or jump at each
join, and generating a cue at least as long as the span avoids the seam
entirely. The stated depth holds at the narration's measured active level;
within real speech the instantaneous reduction follows the voice's dynamics
around it. When the ceiling binds, the mix is quieter than −18 LUFS by design
and the shortfall is reported, not hidden. Louder-than-target mixes are turned
down by the same constant gain; nothing is compressed to reach loudness.

## Per-channel bed typology (voice-music-catalog, 2026-12-17)

Each channel names ONE bed typology in `audio.music` (schema contract 6;
`tools/validate.py` refuses a style name with no file in
`catalogs/music-styles/`). It is **not a fixed catalog of sounds** — the
bed is built from THREE stacked layers, composed into every cue's caption
at generation time (operator rule, 2026-12-17):

1. **Channel layer (the AIR)** — the channel's constant identity, the one
   thing every cue keeps. For Pasado Oscuro: instrumental music with a
   mystery-centered ambiance (the epica-estridente air). The catalog
   entry carries this layer's RULES — instrumentation family, forbidden
   elements, anchor. Same air recognizable across the whole channel.
2. **Chapter layer (the COLOR)** — the chapter's subject/setting flavor,
   declared per chapter in its brief. A chapter about China colors the
   music with an Asian sonic feel; a Transylvania chapter with a darker
   Old-World weight. This coloration works **inside** the channel's rules
   — it never introduces a forbidden element (no medieval/folk if the air
   forbids it); it shades the air's instrumentation/scales, not replaces
   it. Two chapters of the same channel share the air but sound distinct.
3. **Scene layer (the MOMENT)** — the emotional state of the scene shapes
   rhythm and dynamics. The moment defines it: a battle is strident and
   fast; a sad moment slows down; a pause keeps the air but held and
   sparse; a build tightens (ostinato pressure rising); an impact moment
   (opening, a fight, the climax) sounds strong and dramatic. Never a
   generic pad at a peak.

The cue caption = **channel air + chapter color + moment state**. Layers
are generated per moment, never selected from a shelf of finished styles;
the same air stays recognizable because layer 1 is constant while layers
2–3 shift. `bed_db` is the bed's level under the voice in dB (relative,
declared per channel in the profile).

| Channel | Style (`catalogs/music-styles/`) | Status | BPM band | Tension curve | Forbidden |
|---|---|---|---|---|---|
| pasado-oscuro | epica-estridente | **approved** (operator, G direction 2026-12-16/17) | 84–104 (sample at 96) | strong from the first second; whisper-quiet↔fortissimo swings; soft only epilogue/closure | medieval instruments, hurdy-gurdy, folk instruments, soft pads at peaks, vocals |
| desde-el-inmaterium | imperium-sacro-industrial | **PROPOSED** — operator-directed 2026-12-17: sacred church (chants+organs) fused with technological/industrial sound; sample listen pending | 54–68 (sample at 60) | slow relentless build; cathedral-and-machine pressure; soft only in brief lulls | medieval folk instruments, bright adventure lift, pop/lyrical vocals (sacred wordless chants allowed) |
| dato-a-dato | electronica-downtempo (default) | **approved** (operator, E2 2026-12-24) | 100–112 (sample at 106) | even calm downtempo groove (`LRA 7.9`), steady under dual-voice narration | vocals, lyrics, heavy drops, harsh treble, folk, brass, choirs, horror dread |
| dato-a-dato | electronica-suave-4x4 (secondary) | **approved** (operator, E1 2026-12-24) | 96–106 (sample at 100) | steady simple 4/4 gentle pulse (`LRA 12.9`), engaging explainer energy | vocals, lyrics, bass drops, distortion, orchestral strings, guitars, heavy brass, horror drone |
| en-contexto | electronica-downtempo, electronica-suave-4x4, electronica-sobria (editorial) | **approved** (operator, 2026-12-26) | 68–112 | 3 editorial beds reused from dato-a-dato (zero duplicate WAVs): bright/steady/sober electronic | vocals, lyrics, TV fanfare, heavy drops, horror |
| en-contexto | marcha-editorial-crisis + epica-estridente (crisis/war/conflict) | **approved** (operator, 2026-12-26) | 90–112 (samples 96, 108) | strong heavy epic orchestral drive from second 1 (`LRA 5.6` / `8.1` + epica-estridente ref) | vocals, lyrics, cheerful triumph, soft ambient pads alone, pop beats |
| tecnologia-sin-humo | tech-pulse-clean (default) + synth-dry-minimal (secondary) | **approved** (operator, 2026-12-27) | 108–124 (samples 114, 118) | ultra-even minimalist tech pulse (`LRA 3.1` / `4.9`), always kept low under voice (`bed_db -6`, `music_gain_db -10.46`) | vocals, lyrics, heavy drops, harsh treble, folk, brass, choirs, horror |

**Captions (verbatim as generated).**

- electronica-suave-4x4 (= E1, `channels/dato-a-dato/branding/audio/music/electronica-suave-a-60s.wav`, operator-approved 2026-12-24):
  "soft minimal electronic background music, simple steady four-on-the-floor gentle kick drum and light crisp shaker, warm rounded synth pad chords, delicate mellow analog synth pluck melody, clean modern relaxed science explainer feel, steady unobtrusive energy, spacious midrange leaving room for spoken narration, instrumental only, no vocals, no lyrics, no drops, no aggressive bass, no distortion, no orchestral strings, no guitars" — 100 BPM, C major, −17.99 LUFS-I, LRA 12.9.
- electronica-downtempo (= E2, `channels/dato-a-dato/branding/audio/music/electronica-suave-b-60s.wav`, operator-approved 2026-12-24):
  "calm downtempo soft electronic underscore, simple minimalist drum machine beat with soft muted kick and subtle closed hi-hat, airy warm analog synthesizer chords, light sparkling bell-like synth arpeggio, sleek dark-mode modern laboratory atmosphere, gentle hypnotic steady groove, even volume under voiceover, instrumental background music, no vocals, no lyrics, no heavy drops, no harsh treble, no acoustic folk, no brass, no choir" — 106 BPM, D major, −17.99 LUFS-I, LRA 7.9.
- tech-pulse-clean (= A, `channels/tecnologia-sin-humo/branding/audio/music/tsh-tech-pulse-a-60s.wav`, operator-approved 2026-12-27):
  "clean modern software engineering explainer underscore, steady minimalist electronic groove inspired by calm downtempo, soft muted kick drum and crisp subtle closed hi-hat, warm plucked analog synth ostinato, airy dark-mode synthesizer chords, light sparkling digital arpeggio, focused analytical workbench mood, spacious midrange leaving room for spoken narration, even steady volume under voiceover, instrumental background music only, no vocals, no lyrics, no heavy drops, no harsh treble, no acoustic folk, no orchestral brass, no choir, no horror drone" — 114 BPM, A minor, −18.04 LUFS-I, LRA 3.1, TP −2.90 dBTP.
- synth-dry-minimal (= B, `channels/tecnologia-sin-humo/branding/audio/music/tsh-synth-dry-b-60s.wav`, operator-approved 2026-12-27):
  "sleek minimal tech documentary electronic underscore, tight dry muted bass synth pulse, crisp restrained drum machine beat with soft kick and delicate snare tick, subtle muted retro-modern synthwave arpeggio, cool witty smart energy without being frantic, clean dark studio atmosphere, wide open midrange for voiceover clarity, even unobtrusive dynamics, instrumental background music only, no vocals, no lyrics, no aggressive EDM drops, no distortion, no heavy guitars, no orchestral strings, no brass, no choir" — 118 BPM, E minor, −17.99 LUFS-I, LRA 4.9, TP −3.42 dBTP.

- epica-estridente (= cue G, tests/e2e/prueba-prologo, operator-approved):
  "epic strident striking emotional cinematic underscore, piercing high
  string accents and staccato swells, a crying solo cello and violin melodic
  motif that leads and soars with raw emotion, dramatic dynamic swings from
  whisper quiet to huge fortissimo peaks, bold brass fanfare stabs, cinematic
  percussion hits, rising dissonant emotional tension, strong from the first
  second, instrumental background music, no lyrics, no vocals, no medieval
  instruments, no hurdy-gurdy, no folk instruments" — 96 BPM, D minor.
- imperium-sacro-industrial (PROPOSED, operator-directed 2026-12-17):
  "sacred industrial Imperium underscore, pipe organ and wordless sacred
  choral chants fused with deep industrial drone, machine and technological
  textures, metal percussion hits, slow heavy synth pulse, sub-bass pressure,
  vast cathedral-and-machinery dread, slow relentless build, sacred wordless
  choral voices allowed, no lyrics, no pop vocals, no medieval folk
  instruments, no hurdy-gurdy, no bright adventure lift" — 60 BPM, D minor.
- epica-crisis-a (`channels/en-contexto/branding/audio/music/epica-crisis-a-60s.wav`, operator-approved 2026-12-26):
  "strong epic dark cinematic war march underscore, intense geopolitical conflict documentary music, heavy pounding taiko war drums and deep booming timpani, fierce driving low string staccato ostinato, bold powerful low brass horn swells and dramatic hits, serious imposing urgency from the very first second, tense dark dramatic orchestra, high impact news crisis energy, instrumental orchestral music only, no vocals, no lyrics, no soft ambient pads, no electronic chill beat, no cheerful major triumph, no pop" — 96 BPM, D minor, −18.0 LUFS-I, LRA 5.6.
- epica-crisis-b (`channels/en-contexto/branding/audio/music/epica-crisis-b-60s.wav`, operator-approved 2026-12-26):
  "powerful urgent epic orchestral crisis underscore, dramatic breaking war news documentary tension, relentless heavy cinematic percussion hits and rhythmic snare march, aggressive fast string ensemble ostinato, soaring tense violin motif over dark massive brass stabs, sub-bass cinematic weight, strong commanding energy right from the start, serious high-stakes atmosphere, instrumental background music only, no vocals, no lyrics, no soft synth chill, no upbeat happy fanfare, no acoustic guitar" — 108 BPM, C minor, −18.0 LUFS-I, LRA 8.1.

**Reference-bed analysis behind the typology**
(tests/e2e/voz-canal-v2/README.md § T3): the reference MP3's bed is a
constant-level underscore — RMS −23.4 dBFS mean in every 9.3-min segment
after the opening (5 s-window std 0.66–0.81 dB; −23.5 LUFS-I, LRA ≈3 LU).
Tempo estimates on the mixed narration+music read 152 BPM in all three
speech windows (112 in the outro) and key estimates are unstable across
windows — both LOW confidence: on a mixed track the tracker follows the
voice's syllable pulse, so neither number defines the typology. What the
analysis does fix is the bed's character: even, present, never competing —
which is why both entries above specify tension by instrumentation and
curve, and the level by the profile's `bed_db` under ducking, not by
generation loudness.

**Sample cues (60 s, generated 2026-12-17, −18 LUFS-I):**
`tests/e2e/voz-canal-v2/evidence/music/pasado-epica-estridente-60s.wav`,
`tests/e2e/voz-canal-v2/evidence/music/inmaterium-grimdark-industrial-60s.wav`
(the second is PROPOSED listening evidence, not an approved bed).

**Auth:** none locally — the API listens on port 8001 on this machine; a bearer
key is optional (`ACESTEP_API_KEY`). The wrapper is **not registered** in any
harness yet; registering it is the operator's step.

**Smoke:** `curl -s localhost:8001/health`

**The port.** Any replacement takes mood tokens, `duration_s` and
`instrumental`, and answers one audio file plus its duration, format and
measured loudness. It honours the duration within a stated tolerance and fails
with a typed error —busy, out of memory, timeout, refused— never with a short
file in silence. Boot and shutdown are the adapter's business; a paid API
makes them no-ops. Audio is not deterministic: a test asserts metadata, never
the waveform.

**Retire when:** the 480 s budget per job stops covering the tier's pieces, or
a composer answers the same `catalogs/music/` rules. Retiring is deleting this
entry; nothing under `catalogs/` or `agents/` names the tool.

# Channel voice v2 + per-channel music typology catalog

**Feature:** `voice-music-catalog`
**Branch:** `feat/voice-music-catalog` (channel-studio local; voice-forge used read-only via its CLI — Ming designs, IndexTTS narrates; NO voice-forge tracked edits expected)
**Status:** done — analysis + candidates pass complete; verdict PENDING OPERATOR (voice pick by ear; Inmaterium typology proposed)
**Route:** delegated direct (one writer: audio analysis + Ming design candidates + renders + catalog docs/profile fields)
**Delivery strategy:** `ask-on-risk`

## Operator decisions (2026-12-17)

- Current channel voice is **too calm** ("se nota que está hecho con IA", flat). Create a **new voice for Pasado Oscuro, closer to the reference narrator** in `/home/juanvs23/Documentos/El Ejército Maya que Obedecía a una Cruz la Rebelión que México OLVIDÓ - Guerra Brutal.mp3` — **without being the same speaker**: same family of traits (weight, presence, pace, diction energy), distinct identity. Ming creates the voice (design from brief), IndexTTS clones/renders it.
- **Each channel gets its own background-music type/form**, decided by a technical analysis of what type fits each channel; the music model then makes variations per type (like the image-style catalog). Pasado Oscuro direction already approved: epic-strident-emotional, non-medieval, bed −4 dB (G). Desde el Inmaterium needs its own typology derived from its identity (Warhammer-40k grimdark lore) — proposed, operator confirms.

## Tasks

- [x] **T1 — Reference voice technical analysis.** From the MP3 compute with librosa (pyin F0 median/p10/p90 + range in semitones, voiced ratio), articulation pace (already measured ~179 wpm speech / ~140 global — re-derive on 2–3 samples and state method), pause distribution, loudness dynamics (RMS/LUFS variance), spectral centroid/brightness proxy, and diction traits from the ASR transcript style (direct register already codified). Compare against the current `storyteller_grave` clone measured on the same metrics from `tests/e2e/prueba-prologo/evidence/prologo-limpio.wav`. Deliverable table: trait | reference | current voice | delta — in the feature evidence README.
- [x] **T2 — New voice candidates via Ming.** Write a voice-design brief from the T1 deltas (traits, NOT the reference speaker's identity: e.g. weight/pitch zone, close-mic presence, pace/attack, clarity — original voice, distinct timbre). Use voice-forge's Ming design flow (discover exact CLI from its README/docs; candidates → wavs). Generate **3 candidates**, render the SAME 3 test lines through IndexTTS cloning each candidate (one neutral, one escalation line, one reveal line from the approved prologue script), measure F0/pace/coverage per candidate. Deliverable: 3 candidate wavs + brief + measurements in `tests/e2e/voz-canal-v2/`. GPU serial (Ming design + IndexTTS), snapshots, never kill. If Ming design CLI is unusable, report exact blocker with the brief ready — do not fake candidates.
- [x] **T3 — Music typology analysis + catalog.** Analyze the reference MP3's background bed technically (tempo estimate via librosa beat-tracking on music-forward segments — label confidence, mixed narration+music is hard; chroma/key estimate, density/RMS curve across segments, spectral character) and define per-channel music typology entries mirroring the image-style pattern (`styles_available` roster): for Pasado Oscuro (from G approval + reference analysis) and Desde el Inmaterium (derived from its profile identity: grimdark sci-fi — propose, mark PROPOSED pending operator). Each entry: style name, instrumentation, tempo/bpm range, tension curve (where soft allowed), forbidden elements, ACE caption template. Wire as profile fields mirroring the image block if schema has a home (`audio` block — extend minimally with validation if needed) else document in `workers/music.md` per-channel sections and note the schema gap. Generate ONE sample cue per channel style (ACE, 60 s) as listening evidence.
- [x] **T4 — Docs/tests/close.** Catalog written into both profiles (pasado: approved fields; inmaterium: proposed fields marked pending) + `workers/music.md` typology table; locutor-norms note (voice v2 pending operator pick; music typology per channel). Tests: profile validation for any new fields; suite green. Evidence README with voice-candidate table + music analysis summary; verdict PENDING OPERATOR (voice pick is by ear — candidates are not adopted; catalog entries for inmaterium are proposals).

## Verification evidence

Full record: `tests/e2e/voz-canal-v2/README.md` (T1 delta table, T2 candidate
table, T3 bed analysis, hashes). Headlines:

- T1 (librosa pyin + faster-whisper small, same code both files): reference
  F0 median 77.6/78.5/80.3 Hz, span 10.6–12.1 st, centroid 2158–2289 Hz,
  articulation 165–178 wpm, pause median 0.60–0.62 s; current voice 94.4 Hz,
  6.5 st, 2359 Hz, 173 wpm, 0.72 s. Pace is not the gap; zone/contour/
  darkness/spacing are.
- T2: Ming `audition` ×6 exits 0 (attempt 1 medians 171/179/188 Hz;
  attempt 2 raw 182/164/160 — Spanish "grave" designs land high in this
  runtime regardless of wording). Final candidates derived −6 st, rendered
  ×3 lines each via IndexTTS (up/warm/render/down per candidate; GPU
  320 MiB idle ↔ 5581 MiB; never killed). Rendered medians 133.5/136.6/
  116.9 Hz, spans 8.2–9.0 st, articulation 172/188/182 wpm. Strict ASR
  coverage 0.878/0.878/0.857 — below the 0.90 pickability bar (losses are
  solely the «Csejte» + spelled-date ASR artifacts, identical across
  candidates; no dropped words). Temporary registrations removed
  (0 `voz-v2*` voices); `pasado-oscuro` slug unchanged.
- T3: reference bed −23.4 dBFS RMS in all six segments (opening std 1.76 dB,
  rest 0.66–0.81); tempo 152 BPM / key unstable = LOW confidence on the mix.
  `catalogs/music-styles/epica-estridente.yaml` (approved, Pasado) +
  `grimdark-industrial.yaml` (PROPOSED, Inmaterium) wired via optional
  schema `audio.music` + guide + validate.py resolution + brief.py. ACE
  cues 60.000 s each at −18.00/−17.99 LUFS-I (evidence/music/).
- `python3 tools/validate.py pasado-oscuro`: OK · `desde-el-inmaterium`: OK ·
  `python3 -m unittest discover -s tests`: **224 tests OK**.
- SHA-256: cand refs e7dbdaeb…/5c8f8b86…/fe340999…; renders aa3a0795…/
  1f24f226…/a38f2b29…; cues 50ef746d…/634fb3a5… (full hashes in
  `tests/e2e/voz-canal-v2/README.md`).

## Next step

Operator listens to the 3 voice candidates (`evidence/renders/cand-{a,b,c}.wav`)
+ 2 music samples (`evidence/music/`) and picks. On pick: re-register the
chosen candidate wav in voice-forge, flip `pasado-oscuro` `narrator.voice`,
and confirm/reject the Inmaterium `grimdark-industrial` proposal (then set
its `status: approved`). Nothing above adopts anything by itself.

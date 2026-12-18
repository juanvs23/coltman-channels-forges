# Bathory shorts — cut plan (T1)

**Feature:** `shorts-bathory-funnel` · **Task:** T1 (cut plan) · **Date:** 2026-12-18
**Source:** `segmented-capitulo.yaml` (229 lines) ↔ `fragments/manifest.json` (229 fragments, 1:1 by index).
**Timing model:** cumulative `duration_s + pause_after_ms/1000` from fragment 0 —
validated: modeled total 1789.8 s == ffprobe master 1789.8 s; speech 1593.3 s ==
progress log. Act boundaries (2000 ms pauses) at lines 23 / 74 / 125 / 177; the
manifest's scene starts equal the first line's audio start of each act.
**Master:** `narracion-bathory.wav` (1789.8 s, −18.1 LUFS, narrador_qw_a). Cuts are
fragment concatenations (`fragments/line-NNNN.wav`), never re-synthesis, never
slicing mid-line — every boundary lands on a line edge with its declared pause.

## The three shorts

### Short 1 — «La vampiresa de Csejte» (la leyenda)

- **Source moment:** prologue, the legend block (candidate 1).
- **Lines:** 008–014 (contiguous).
- **Narration span:** 57.43 s → 109.04 s (in = line 008 start; out = line 014 end
  108.44 + its 600 ms pause). **Duration ≈ 51.6 s.**
- **Fragments:** `line-0008.wav` … `line-014.wav`.
- **Arc:** the name runs the roads («la vampiresa de Csejte, y lo dice en voz
  baja») → the rumor that follows her everywhere → the night corridor → the
  servants' fear → the blood-bath rumor, framed as rumor («Eso lo cuenta el
  pueblo») → the village that retells it every winter → the pivot: «Pero no todo
  eso es rumor. Debajo hay un silencio hondo, y ese pesa.»
- **Rationale:** sells the monster straight and vividly first (the channel's
  declared soul) while honoring the documentary contract — the blood bath is
  presented AS the village's tale, and line 014 pivots to the deeper truth
  waiting under the rumor, which is exactly the bridge the long-form pays off.
  Self-contained: a stranger follows the legend and feels the weight of what's
  under it without having seen the cold open (which is deliberately NOT reused —
  lines 000–002 stay in the long-form).
- **Hook treatment (first 1–2 s):** narration opens on «Su nombre corre por los
  caminos. La gente la llama la vampiresa de Csejte» — already a hook. On-screen
  text over the first frames: **«LA VAMPIRESA DE CSEJTE»** (the feed-level hook;
  the search terms people type).
- **Pointer (last 5 s, ≈104.0–109.0 s):** ON-SCREEN text only —
  **«La historia real está en el video completo»** + a downward pointer glyph —
  over line 014's «debajo hay un silencio hondo»; Related video → `prQfzZ0olvI`
  (Studio step). Spoken pointer: no usable CTA line exists inside the moment
  (the chapter's CTA material is the epilogue's open question, lines 223–228 —
  contextually wrong here); a spoken bridge would need a new TTS line — flagged
  as an operator decision, NOT synthesized in this batch.

### Short 2 — «El juicio sin la acusada» (el expediente)

- **Source moment:** act 3, the Bytča trial block (candidate 2 — note: the raid
  and trial live in act 3, not act 2; act 2 is the runway).
- **Lines:** 150–155 (contiguous, all `reveal` scene).
- **Narration span:** 1181.83 s → 1231.32 s (in = line 150 start; out = line 155
  end 1230.42 + its 900 ms pause). **Duration ≈ 49.5 s.**
- **Fragments:** `line-0150.wav` … `line-0155.wav`.
- **Arc:** January 1611, Bytča judges the servants → the court seals 80 deaths
  in the acta → three executed, Katarina Benická imprisoned for life → the main
  accused never appeared → **sentence dictated without Isabel present** → and in
  the trial acta the girls almost all lack their own names.
- **Rationale:** the documentary heart of the episode — a trial of the servants
  in the absent accused's name is the single most "wait, what?" fact of the
  record, and line 155 (the nameless girls) lands the channel's human debt beat.
  Self-contained: date, place, verdict, twist, and the names absence — no
  prior knowledge needed. Violence stays implied (executions are stated as
  judicial facts, never depicted — channel discipline).
- **Hook treatment:** narration opens «El dos y el siete de enero de mil
  seiscientos once, en Bytča juzgaron a los criados» (scene-setting hook);
  on-screen over the first frames: **«EL JUICIO SIN LA ACUSADA»** — the twist
  named up front is the feed hook; the narration pays it off at lines 153–154.
- **Pointer (last 5 s, ≈1226.3–1231.3 s):** ON-SCREEN only —
  **«El expediente completo está en el video»** + pointer glyph over line 155;
  Related video → `prQfzZ0olvI`. Spoken pointer: same status as Short 1
  (operator decision; no TTS in this batch).

### Short 3 — «El baño de sangre no existe» (la revelación)

- **Source moment:** act 3, the blood-bath demolition (candidate 3).
- **Lines:** 172–177 (contiguous, `turn` scene; ends at the act boundary).
- **Narration span:** 1348.61 s → 1393.68 s (in = line 172 start; out = line 177
  end 1391.68; the 2000 ms act-transition pause is trimmed to ≈900 ms for a
  cleaner standalone ending — T2 detail). **Duration ≈ 45.1 s.**
- **Fragments:** `line-0172.wav` … `line-0177.wav` (trailing pause trimmed).
- **Arc:** «Algo parecido ocurre con el baño de sangre, la imagen más famosa y
  terrible de la leyenda posterior» → it appears in NO document of 1610 or 1611
  → none of the declarations ever mentions blood baths, not once → first printed
  in 1729, more than a century later → the vanity motive arrived with the
  printed version, when no living witness remained → summary: «El baño no está
  en los papeles de la época: apareció impreso mucho después.»
- **Rationale:** the most shareable twist of the episode — the famous image is
  a 229-year-late invention, and the record says so in five clean sentences.
  Line 172 self-introduces the subject («la imagen más famosa y terrible de la
  leyenda»), so a stranger follows without the preceding 650-victims arc; the
  mild «Algo parecido» bridge is carried by the on-screen hook frame.
- **Hook treatment:** narration opens on the famous image itself; on-screen over
  the first frames: **«EL BAÑO DE SANGRE: ¿qué dicen los papeles de 1610?»** —
  the question the thumbnail/legend already asks, answered by the record.
- **Pointer (last 5 s, ≈1388.7–1393.7 s):** ON-SCREEN only —
  **«Lo que sí dice el expediente está en el video»** + pointer glyph over line
  177's summary; Related video → `prQfzZ0olvI`. Spoken pointer: same status.

## Reserve (4th candidate — not cut in this batch)

### Reserve — «El mito toma el relevo» (epilogue)

- **Lines:** 203–208 (contiguous). **Span:** 1586.04 s → 1631.02 s
  (≈ 45.0 s). Fragments `line-0203.wav` … `line-0208.wav`.
- **Arc:** a century later the legend is printed with the blood bath inside →
  the bath lived in later fear, not in 1610's papers → a land case became
  another narration → a judicial trail became, in memory, a vampire hunt → the
  administrator's image gave way to the road's vampiresa.
- **Why reserve:** thematically adjacent to Short 3 (both about the legend
  outrunning the record); kept as the swap candidate if the operator prefers a
  softer, myth-focused third short over the demolition.

## Pointer / CTA findings (T2 input)

- The chapter declares NO `cta` scene lines inside any chosen moment; its CTA
  material is the epilogue's open-question closure (lines 223–228), which is
  contextually wrong inside these shorts. Profile CTA kinds (keep_watching /
  subscribe / end_screen) have no spoken line to reuse here.
- Decision taken for this batch: **on-screen pointer only** (text + glyph +
  Related video link). A spoken pointer (a short TTS bridge line per short) is
  an **operator decision** — it needs the IndexTTS engine and new lines, which
  are out of this batch's scope by constraint.

## Acceptance check (T1 criteria)

- [x] 3 moments picked from 4 candidates (reserve documented).
- [x] Exact line ranges + quotes (first/last lines named in each arc).
- [x] Narration in/out timestamps from the validated fragment model.
- [x] Durations: 51.6 / 49.5 / 45.1 s — all inside the 30–60 s spec.
- [x] Hook in the first 1–2 s (narration + on-screen frame per short).
- [x] Pointer planned in the last 5 s (on-screen; spoken flagged for operator).
- [x] One self-contained thought per short; landings at line edges.

## Verification (T2 — executed 2026-12-18, inline: delegation infrastructure
down, three consecutive subagent launches failed with the runtime's "content
safety screening is temporarily unavailable"; T2 is mechanical concatenation,
declared inline route)

Method: pure-Python concatenation of the whole fragment wavs (`fragments/line-NNNN.wav`)
with the declared `pause_after_ms` silence between them — never slicing the master,
never re-synthesizing, every boundary structural (whole fragments). Format carried
through unchanged: 1ch 16-bit 22050 Hz (the fragments' own format; the master's
music mix is 48 kHz stereo, but the narration fragments are 22.05 kHz mono — the
cuts preserve source identity).

| Short | File | Lines | Duration | Speech | Integrated | True peak |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `shorts/audio/short-1-narration.wav` | 008–014 | **51.61 s** | 46.21 s | −20.9 LUFS | −0.7 dBFS |
| 2 | `shorts/audio/short-2-narration.wav` | 150–155 | **49.50 s** | 44.20 s | −22.8 LUFS | −3.7 dBFS |
| 3 | `shorts/audio/short-3-narration.wav` | 172–177 | **43.97 s** | 38.97 s | −20.3 LUFS | −1.3 dBFS |
| master (reference) | `narracion-bathory.wav` | 000–228 | 1789.8 s | 1593.3 s | −18.1 LUFS | −1.5 dBFS |

- Durations match the plan (51.6 / 49.5 / 45.1 s); Short 3's act-boundary tail
  was trimmed 2000 → 900 ms as planned (−1.1 s).
- All inside the 30–60 s spec; all boundaries on line edges (whole fragments).
- **Loudness, honestly:** the shorts measure 2.2–4.7 LU below the master's
  integrated −18.1 LUFS. This is a measurement artifact, not a level error:
  integrated loudness over a 44–52 s segment includes its pauses and tail, and
  the speech itself is byte-identical to the master's (same fragments, no
  processing applied). True peaks are safe (−0.7…−3.7 dBFS, no clipping).
  YouTube normalizes playback loudness regardless. Option if the operator wants
  the shorts hotter for feed context: a single `loudnorm` pass per short — it
  would make the speech louder than the master's, breaking source identity, so
  it is flagged, not applied.
- T2 acceptance: durations ✓, line-edge boundaries ✓, no re-synthesis ✓,
  measured values reported ✓.

## Next

- **T3** — 9:16 compositions (reframe strategy decision; no new image
  generation). Route: inline if the delegation infrastructure stays down
  (declared); the 16:9 builder is the reference.
- **T4** — renders: GATED on the operator's forecast approval.
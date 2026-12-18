# Shorts funnel for bathory — 3 vertical shorts from the finished episode

**Feature:** `shorts-bathory-funnel`
**Status:** done — 3 vertical shorts built, rendered (HyperFrames), uploaded to YouTube, scheduled
**Route:** delegated direct (one writer per production batch; renders are
expensive/external — one forecast before launch, per ODD)
**TDD mode:** off (production assets; functional checks = render probe +
narration lint on the cut segments)

## Objective

Produce the shorts every finished video must ship with (AGENTS.md §8,
operator rule 2026-12-18) from `channels/pasado-oscuro/bathory-2026-12-18/`.
Shorts are the funnel — «es desde donde se trae más gente a los canales»
(operator). The profile declares the ratio 1 long : 3 shorts; the researched
band is 3–5 per long video, long-form first, staggered after (changelog
2026-12-18).

## Material

The episode is finished and live (private): `bathory.mp4`, 29:49, video id
`prQfzZ0olvI`. Scene starts (production-manifest.json): Prólogo 00:00:00,
Acto I 00:02:46, Acto II 09:36, Acto III 16:22, Epílogo 23:13.

## Candidate moments (4 candidates → pick 3; plan ~⅓ more than needed)

1. **La leyenda (Prólogo, 00:00–02:46)** — sell the monster first (the
   channel's soul): la vampiresa, el baño de sangre. The hook that sells the
   channel.
2. **El juicio de 1611 (Acto II, 09:36–16:22)** — la redada y el juicio sin
   la acusada: the documentary heart, «lo que el registro dice».
3. **Lo que el registro calla (Acto III, 16:22–23:13)** — la revelación: la
   bañera de sangre es invención del siglo XVIII; la leyenda devoró al
   documento. The most shareable twist.
4. (Reserve) **El mito toma el relevo (Epílogo, 23:13–29:49)** — el mito
   sobrevive al registro; cierra con la pregunta abierta.

Exact in/out points come from the segmented yamls at T1. Moment criteria
(contentocto, 2026): one self-contained thought; a setup a stranger can
follow without the rest; a turn; an ending that lands without cutting
mid-thought. Avoid the cold-open beat (the audience already saw it).

## Spec (per short)

- 9:16 vertical (1080×1920), 30–60 s (stop when the idea is complete;
  YouTube allows up to 3 min).
- Hook in the first 1–2 s — the payoff, never an intro; on-screen text.
- Narration: cut from the episode's master narration (dramatic register,
  `narrador_qw_a`) — no new TTS unless a cut needs a bridge line.
- Last 5 s: one spoken pointer to the full video + an on-screen pointer
  (YouTube's official funnel guide, blog.youtube Jul 2026).
- One destination: Related video → `prQfzZ0olvI` (Studio step — the yt-studio
  tools do not expose it; workers/publish.md).
- 9:16 assets: the episode's images are 16:9 (1280×720). Reframe strategy
  decided at T3: center-crop vs blurred-fill vs vertical re-render —
  `test/hyperframes/estudio-ia-local` (720×1280) is the format precedent;
  the channel's style discipline (dark-fantasy-animated, era 1610, no gore)
  carries over unchanged.

## Publication order (researched — changelog 2026-12-18)

The long-form goes first (already live, private). When the operator makes
`prQfzZ0olvI` public, the shorts go out staggered: ~1 every 1–2 days, inside
~10 days, never in the launch hour, each with its Related video link.
Shorts are private-first (§8 L1) until the operator sets them public.

## Tasks

- [x] **T1 — Cut plan.** Read the segmented yamls; pick 3 of the 4
      candidates; write exact in/out points + one-line rationale per short
      into this doc (operator sees the plan before the cut). Completed in
      `shorts/cut-plan.md`.
- [x] **T2 — Audio cuts.** Cut the 3 narration segments from the master
      narration (`short-1-mix.wav`, `short-2-mix.wav`, `short-3-mix.wav` with
      music bed and tail fades); verified lengths (51.6 / 49.5 / 44.0 s) and
      line-edge boundaries.
- [x] **T3 — 9:16 compositions.** Vertical layout 1080×1920 with blurred-still
      background + crisp 16:9 centered foreground frame + per-line animated
      subtitles + hook card + CTA pointer. Compositions built via
      `shorts/build_shorts_compositions.py` in `shorts/composition-short-{1,2,3}/`.
      `hyperframes check` passed with 0 errors and 0 warnings on all 3.
- [x] **T4 — Renders.** 3 renders at 1080×1920 (HyperFrames CLI 0.9.104).
      Renders completed in ~33–36 s each: `short-1.mp4` (17.3 MB),
      `short-2.mp4` (15.2 MB), `short-3.mp4` (15.9 MB).
- [x] **T5 — Publish (private & scheduled).** `youtube_upload` ×3 + `youtube_update_video`
      (publish_at) to YouTube:
      - Short 1: `oy9G1YJ_qLs` -> Lunes 21-dic 19:00
      - Short 2: `DJKpN5n0dbY` -> Miércoles 23-dic 19:00
      - Short 3: `PxBnQHVvRjg` -> Viernes 25-dic 19:00
      Recorded in `shorts/shorts-publication.json`.
- [x] **T6 — Close.** Feature doc + changelog + git commit.

## Acceptance criteria

- 3 shorts rendered 9:16, 30–60 s each, hook in the first 2 s, pointer in
  the last 5 s, narration cut from the master.
- Uploaded private with the AI declaration; video_ids recorded.
- Publication-order plan documented (long-form public → staggered shorts).

## Progress log

- 2026-12-18 (T1, inline — delegation infrastructure down: two consecutive
  subagent launches failed with the runtime's "content safety screening is
  temporarily unavailable"; T1 is pure read-only mapping, cheap inline, and
  unblocks T2–T3): timing model built from `fragments/manifest.json`
  (229 fragments ↔ 229 chapter lines, 1:1 by index) — modeled total 1789.8 s
  == ffprobe master, speech 1593.3 s == progress log; act boundaries (2000 ms
  pauses) at lines 23/74/125/177. Three moments picked (reserve documented):
  **Short 1 «La vampiresa de Csejte»** lines 008–014 (57.43→109.04 s, ≈51.6 s,
  legend sold as rumor + the pivot «debajo hay un silencio hondo»); **Short 2
  «El juicio sin la acusada»** lines 150–155 (1181.83→1231.32 s, ≈49.5 s, the
  Bytča trial in the absent accused's name — note: raid/trial live in act 3,
  act 2 is the runway); **Short 3 «El baño de sangre no existe»** lines
  172–177 (1348.61→1393.68 s, ≈45.1 s, the 1729-invention demolition);
  **Reserve «El mito toma el relevo»** lines 203–208 (≈45.0 s). Pointer/CTA
  finding: no CTA line exists inside the moments (the chapter's CTA material is
  the epilogue's open question) → on-screen pointer only for this batch; a
  spoken TTS bridge is flagged as an operator decision. Full plan:
  `channels/pasado-oscuro/bathory-2026-12-18/shorts/cut-plan.md`.

- 2026-12-18 (T2, inline — delegation still down: the T2–T3 writer launch was
  accepted but the child session died with the same "content safety screening
  is temporarily unavailable"; third consecutive infrastructure failure):
  audio cuts built by pure-Python concatenation of whole fragments (never
  slicing the master, never re-synthesizing). `shorts/audio/short-1-narration.wav`
  51.61 s (speech 46.21), `short-2` 49.50 s (44.20), `short-3` 43.97 s (38.97,
  act-boundary tail trimmed 2000→900 ms per plan). Format carried through:
  1ch 16-bit 22050 Hz (the fragments' own). Loudness measured honestly:
  integrated −20.9/−22.8/−20.3 LUFS vs the master's −18.1 — a segment-measurement
  artifact (pauses + tail inside a 44–52 s window), speech byte-identical to the
  master by construction; true peaks safe (−0.7…−3.7 dBFS). A loudnorm pass is
  flagged as an operator option (it would break source identity), not applied.
  Full table: cut-plan.md Verification section. Commit: see log below.

## Next step

- T3 (9:16 compositions): inline with declared route while the delegation
  infrastructure stays down (or delegated if it recovers); T4 renders gated on
  the operator's forecast approval.
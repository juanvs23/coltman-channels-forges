# Shorts funnel for bathory — 3 vertical shorts from the finished episode

**Feature:** `shorts-bathory-funnel`
**Status:** planning ready — production not launched (awaiting the operator's
go: moment pick + render forecast)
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

- [ ] **T1 — Cut plan.** Read the segmented yamls; pick 3 of the 4
      candidates; write exact in/out points + one-line rationale per short
      into this doc (operator sees the plan before the cut).
- [ ] **T2 — Audio cuts.** Cut the 3 narration segments from the master
      narration; verify lengths (30–60 s) and landings (no mid-thought cuts).
- [ ] **T3 — 9:16 compositions.** Decide the reframe strategy; build the 3
      vertical compositions (HyperFrames); text-window audit clean.
- [ ] **T4 — Renders.** 3 renders at 1080×1920. Expensive/external: one
      forecast before launch (cost + side effects), then execute.
- [ ] **T5 — Publish (private).** `youtube_upload` ×3 (private-first,
      language es, AI declaration in the description); record the video_ids;
      the Studio steps (synthetic-content toggle + Related video links)
      recorded as honest gaps until the seam exposes them.
- [ ] **T6 — Close.** Feature doc + engram mirror + work-unit commit.

## Acceptance criteria

- 3 shorts rendered 9:16, 30–60 s each, hook in the first 2 s, pointer in
  the last 5 s, narration cut from the master.
- Uploaded private with the AI declaration; video_ids recorded.
- Publication-order plan documented (long-form public → staggered shorts).

## Progress log

- (pending)

## Next step

- Operator's go on T1–T2 (cheap prep) and the T4 forecast before any render.
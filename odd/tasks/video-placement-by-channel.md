# Video placement by channel — episodes live under their channel, named with the publication date

**Feature:** `video-placement-by-channel`
**Status:** done
**Route:** direct inline (all files understood from this session's survey; the
move is mechanical and the path fixes are small, fully-understood edits)
**TDD mode:** off (no library behavior change; functional checks = validate.py
+ the unittest suite + a path-resolution smoke). Source: project convention
(unittest laws, no TDD declaration found for this kind of change).

## Objective

Fix the placement error the operator declared (2026-12-18): «todos los videos
debe vivir en su canal correspondiente y el nombre de la carpeta debe indicar
el nombre y la fecha de publicacion». A finished episode must live under its
channel, in a folder named `<episode>-<YYYY-MM-DD>` with the publication date.

## Problem

- The only finished video in the repo, `production/bathory/bathory.mp4`, lived
  in `production/` — an undeclared staging area. The README already documents
  `channels/` as holding «profiles, and the assets a run produced», and
  `docs/context.md`'s structure block never mentioned `production/` at all.
- bathory belongs to `pasado-oscuro` (its own manifest:
  `run: "pasado-oscuro/production-bathory"`).
- No upload record exists (no `publication.json`, empty `.store/studio.db`, no
  `video_id` anywhere); the operator set the publication date to **2026-12-18**
  (video rendered the same morning, 08:58).

## Scope (authorized)

1. Move `production/bathory/` → `channels/pasado-oscuro/bathory-2026-12-18/`.
2. Fix every path reference the move breaks (manifest absolute paths; the two
   scripts whose repo-root resolution is depth-based).
3. Codify the rule so no future run repeats the error: README, AGENTS.md §5,
   docs/context.md, docs/changelog.md.
4. Work-unit commit.

**Out of scope:** `production/peste-negra/` (a guion, not yet a video — stays
in `production/` as staging until it has one; the rule binds videos). The
actual YouTube upload (human decision, remote authorization, operator's).
The old `channels/pasado-oscuro/assets/` (previous-run history, untouched).

## Rules being codified

- A finished/published episode lives at `channels/<channel-id>/<episode>-<YYYY-MM-DD>/`,
  the date being the publication date.
- `production/` is staging for work in progress: it holds no finished episode;
  an episode moves into its channel at publication, named with that date.

## Tasks

- [x] **T1 — Move.** `production/bathory/` → `channels/pasado-oscuro/bathory-2026-12-18/`
      (tracked files rename via git; gitignored media moves with the directory).
- [x] **T2 — Fix broken references.**
      - `production-manifest.json`: `video` + `thumbnail` absolute paths →
        the new location; both verified to resolve to real files.
      - `merge_chapter.py`, `music/mix_cues.py`, `composition/build_composition.py`,
        `images/generate_images.py`: ALL FOUR had the same depth-based
        `parents[1]` repo-root resolution (the survey caught three initially;
        the fourth surfaced on reading) — replaced with a walk-up to the
        `AGENTS.md` marker, so the class of defect is gone, not patched.
      - Cosmetic comments/HEADER strings naming `production/bathory` updated
        (convert-on-touch). Historical records left untouched on purpose:
        `music/mix-results.json`, generated-file headers on disk,
        `.hyperframes/` renderer state — they record what happened at the
        old paths.
- [x] **T3 — Codify the rule.** README `channels/` row; AGENTS.md §5 (rewrote
      the «one directory, one file» law: profile = definition, episodes live
      under the channel); docs/context.md structure block (episode entry +
      `production/`'s declared staging role); docs/changelog.md dated entry.
- [x] **T4 — Verify.** `validate.py`: OK both channels (7 names resolve each).
      Suite: **233 tests OK**. Path smoke: walk-up finds the repo root from all
      four script locations; manifest `video` (1,050,787,029 B) and `thumbnail`
      (913,613 B) resolve. `py_compile` clean on all four scripts.
- [x] **T5 — Close.** Work-unit commit; feature doc + engram mirror updated.

## Acceptance criteria

- `channels/pasado-oscuro/bathory-2026-12-18/` holds the full episode;
  `production/` holds no finished video.
- `production-manifest.json` paths resolve to real files at the new location.
- Both channels still validate; the suite is green; the two scripts resolve the
  repo root from the new location.
- The rule is written in README + AGENTS.md + context.md + changelog.

## Progress log

- Survey: only one video exists in the repo (bathory.mp4); `production/` was
  never a documented directory; four scripts share the depth-based root
  resolution; 17 tracked files under `production/` (media gitignored).
- T1: plain `mv` of the whole directory; git renames the 16 tracked files,
  gitignored media moved with it. Operator set the publication date:
  2026-12-18 («Hoy, 2026-12-18»).
- T2: walk-up fix in all four scripts; manifest paths updated and verified.
- T3: README + AGENTS.md §5 + context.md + changelog.
- T4: validate OK ×2; suite 233 OK; path smoke OK; py_compile OK.
- T5: committed as one work-unit (see commit identity below).

## Next step

None owed by this feature. The upload anticipated here happened the same day
(operator: «hazlo, súbelo»): staged via `tools/publish.py`, pushed through
yt-studio as **private** — video id `prQfzZ0olvI`,
https://youtu.be/prQfzZ0olvI, thumbnail set, `publication.json` written back
(`status: published`). The folder date (2026-12-18) is the publication date,
per the operator's answer. Public push + slot choice remain the operator's
(§8 L1). `production/peste-negra/` moves to `channels/pasado-oscuro/` when it
has a video, per the codified rule.
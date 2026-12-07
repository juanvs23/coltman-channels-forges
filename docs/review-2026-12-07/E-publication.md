# E - Publication crafts review (seo, upload, analyst)

Line refs: agents/<name>/SKILL.md as printed by `tools/load.py oficio <name>` (line numbers match the file, frontmatter included). Read-only; nothing edited.

## BLOCKERS

### E1. No stage produces the thumbnail image, yet upload blocks on it
- upload:45-46 "What blocks a delivery: a missing thumbnail, an unparsable description, a duration outside the declared range."; upload:33 `seo_package` = "title, description, tags, hashtags, thumbnail text"; upload:47-48 guard "title, description, tags and thumbnail present".
- seo:58 "Thumbnail text: at most four words" and seo:78-79 output has only `thumbnail_text`. assembler render_manifest (agents/assembler/SKILL.md:150-180) carries `video`, `lines`, `measurements`, `gaps`: no thumbnail. `grep -i thumbnail` over agents/craft/catalogs/workers/tools finds no producer; only craft/montage.md:19 "Frame 0 is the thumbnail on every platform".
- Problem: upload's mandatory input does not exist in any upstream Output, so by its own rule every run is `blocked_by: ["thumbnail"]`, or the agent silently picks frame 0. Contradicts craft/platform.md:50-52 (thumbnail imagery is "seo's and production's problem") - neither owns it. The montage.md claim "Frame 0 is the thumbnail on every platform" is a platform fact with no source/date: UNVERIFIED.
- Fix: name an owner (production or assembler) for a thumbnail artifact and add it to the render_manifest and upload's World; or define the frame-0 extraction explicitly in upload.

### E2. The human gate for "private" has no definition or place in the flow
- upload:50-51 "every upload is created with `privacyStatus=private` unless a human gate explicitly changed it."; upload:24 "you do not decide to publish publicly".
- flows/tail.yaml:35-39 publish: `stage.succeeded: end`, no pause/interrupt; docs/contracts.md:1006 (V3) "the publish and budget approval gates are not interrupts yet"; contracts §8 L1 "A public push is a human decision" (guard `[planned: P5]`, not in this repo, see notice contracts.md:3-11). profile pasado-oscuro `default_visibility: private` (publication.destinations).
- Problem: the clause "unless a human gate explicitly changed it" is an unspecified escape hatch: no input field, no artifact, no gate exists that could carry that change, so an agent could take any "go public" instruction in prose as the gate. The Output hard-codes `"privacy": "private"` (upload:62) so the escape is also inconsistent with the schema. Private-first is un-checkable here.
- Fix: delete the exception (upload only ever creates private; making it public is a separate human action outside this stage) and keep `privacy` an enum of one value; or define the gate artifact.

## MAJOR

### E3. Upload's "duration outside the declared range" refers to a range the profile forbids declaring
- upload:45-46 quote above, and upload:32 "the measured duration".
- channels/pasado-oscuro profile lines 40-42: "the channel declares a SHAPE ... never a number of minutes. ... Declaring minutes here would cap every story". The profile has no duration range; the analyst's own list (analyst:36) has "length" as a profile lever.
- Also, render_manifest has no top-level `duration` field: the field is `measurements.achieved_duration_ms` (assembler:162). upload:32 names "per-scene start times" but the manifest lines carry `scene: hook` as a function (assembler:157, storytelling:125 "function": "hook|context|..."), not a scene id, so one function (e.g. `escalation`) can repeat across scenes and "scene starts" is ambiguous for chapters.
- Fix: drop the range check or point to a declared key; state chapters derive from `lines[].start` grouped by a unique scene id, and add that id to the manifest.

### E4. Contract 8 and the upload craft disagree on inputs and on where flags live
- contracts.md:346 "`production_manifest.json` + `seo_package.json` + `publication` block" vs upload:32 `render_manifest` from the assembler. (This is the origin snapshot, but upload cites it as its contract, upload:54.)
- contracts.md:356 L3 "the schema requires the `publication.youtube` block" vs profile `publication.destinations[] {id, medium, category, video_language, ...}` and `default_destination`.
- upload:34 profile "`publication` block: schedule, timezone, buffer, platform flags": does not say which destination; contracts.md:808 L3 (§13) "One run, one medium ... `topic_choice.json` carries a single destination or none" - upload has no `topic_choice` / destination input. It also cannot learn `archived` (see E5).
- Fix: add `destination` (from topic_choice) to upload's World; update §8 or note the delta.

### E5. Archived path is stated in upload but unreachable in the flow
- upload:18-21 "when the episode has no eligible destination, you do not touch the platform. You record `published: false, archived: true`"; contracts.md:360-363 §8 L5; §13 L5 (contracts.md:808).
- The Output schema (upload:58-71) has no `published` or `archived` keys; flows/tail.yaml:30-34 gives seo only `stage.succeeded|failed`, no `decision.archive` (flows/contract.yaml:26 lists it as `planned`, no reader). seo also does not receive the chosen destination, so it cannot know the run is archived and may fail its stage ("Policy fails closed", seo:65-66) on a run that should archive.
- Fix: add `published`/`archived` to publication.json, and give upload an `archived` input (topic_choice).

### E6. The feedback loop is not closed, and two routes contradict each other
- contracts.md:374-375 (§9) "`feedback.json` -> next episode's `audience_signal`". storytelling consumes `audience_signal` ("what worked last time, as levers, never as orders", storytelling:37); retention consumes it ("measured drop-off points", retention:32).
- craft/law.md:19-21 "the operator decides ... never automatic", and analyst:52-54 "Never propose a change to the channel ... the operator decides whether the channel's taste changes (see craft/law.md)". craft/law.md:73-75 "No tool writes this route."
- craft/law.md:63 "does not change on fewer than **three** episodes of evidence" vs analyst:29 "two episodes is not a trend" (implies 2 can be assessed) and §9 L3 "one data point is `low`".
- Evidence of non-consumption: `grep audience_signal` finds only storytelling, retention, contracts §9; nothing writes it, no flow stage `feedback` exists (flows/contract.yaml:15 stage_ids ends at `publish`; analyst:8 `stage: feedback`), no `AnalyticsPort` here (contracts.md:1005 V2). Only `hook`, `length`/`topic`(partly), `style` have a conceivable consumer (writer/retention); `title` and `thumbnail` levers have none: seo:39 "You never receive analytics" and seo's World has no `audience_signal`.
- Fix: give seo an optional `audience_signal` (title/thumbnail/topic) and add `feedback` to the flow, or remove the `title|thumbnail` levers from the closed set; reconcile the 2 vs 3 episode floor.

### E7. Analyst's inputs cannot support the levers it must choose between
- analyst:36 profile "the declared levers: hook floor, length, cadence, destinations" - the profile (pasado-oscuro) declares `hooks_min: 3`, `analytics.targets {ctr, average_view_duration_pct, retention_30s}`, `publication.schedule`; no `length` (see E3) and the analyst never names `analytics.targets`, the only declared thresholds it could compare against.
- analyst:37-38 `run` = "style, delivery, moods, structure": excludes the published `title`, `thumbnail_text`, publish time/slot and `video_id`, yet the lever set includes `title` and `thumbnail` (analyst:44-45) and a CTR reading (impressions/CTR) can only be attributed with those. Also no record of whether the video was ever made public (privacy) - analytics of a private video are empty.
- Fix: add `seo_package` and `publication.json` to analyst's World, cite `analytics.targets`, and state the precondition that the episode is public with a stated window.

### E8. craft/platform.md says seo carries a rule it does not carry
- craft/platform.md:52-55 "That is `seo`'s and `production`'s problem, and the seo craft already carries the rule: the title describes the story, never the gore."
- agents/seo/SKILL.md has no mention of shock, gore, graphic, or platform policy (`grep -i shock\|gore\|descriptive` returns nothing). Only the claim guard (seo:68-69) and brand_limits in the profile (seo:35) touch it; the profile's brand_limits is about narration.
- Fix: add a seo guard: "title/thumbnail text describe the story, never the act or injury" and cite craft/platform.md.

## MINOR

### E9. seo inputs omit the render manifest and the chosen destination
- seo:33-37 World = profile, brief, script only; the flow runs seo after montage (flows/tail.yaml:25-34). seo:59-60 "Chapters are not yours ... they exist only after the media is measured" - fine, but the seo stage, being after montage, could not use the measured duration for the description, and `eligible`/`blocked` (seo:77) are produced only in `topic_options`, a stage not in the tail flow (seo:8 `stage: topic_options, seo_package`; flows/contract.yaml:15 has no topic_options; it lives in contracts §13 graph, contracts.md:766).
- Policy check in seo_package: seo:65-66 "an unknown medium or content flag is a stage failure" needs the destination's medium, which is not an input to the seo_package stage.
- Fix: add `destination` (chosen) to seo's World, or state seo_package inherits it from topic_choice.

### E10. seo's CTA boundary is ambiguous
- seo:35 lists "CTA style" among its inputs; seo:55 "A description that states the promise and the contrast". ALREADY FIXED says the CTA belongs to the writer; seo still receives `cta_style` with no instruction about what to do with it (storytelling:50 uses it; rubric.md:31 `cta` owner writer). Risk: seo adds a CTA to the description that duplicates or contradicts the script's.
- Fix: remove `CTA style` from seo's inputs, or say "description may echo, never add".

### E11. Unverifiable or unsourced platform facts
- upload:50 "`privacyStatus=private`" (API field name, no source/date): UNVERIFIED. upload:40 "Chapters, when the platform takes them" - no rule given (YouTube's chapter requirements): UNVERIFIED.
- upload:43-44 "category, language, made-for-kids, paid promotion, AI use" as the platform flag set: UNVERIFIED; profile `uses_ai: true` is taken as the AI disclosure, craft/platform.md:57-63 "Disclosure is required" (no date/source for the requirement): UNVERIFIED.
- craft/platform.md:33 "(Jan 2026 carve-out)" and :59-60 "killed a true-crime channel in 2025": dated but no citation: UNVERIFIED. catalogs/media/youtube.yaml:4-6 admits `status: provisional`, `validated_against: null`, so seo's "Policy fails closed" check runs on an unvalidated subset; it lists only 8 flags (nudity ... misinformation) while profile instruments mention violence, so a flag like "child_abuse" named in platform.md:33 has no rule in the catalog and would fail closed.
- Fix: add `source` and `checked_on` to each platform claim, or move them to the media catalog.

### E12. Schedule sanity cannot be checked without `now` and a slot-selection rule
- upload:42 "Which declared slot the video targets, respecting the review buffer"; upload:53 "after `now + review_buffer_hours`". `now` is not an input; profile slots `["19:00","21:00"]`, `days: [fri, sun]` are tagged `[planned]` (profile lines 202-206) and contracts §8 L2 guard is `[planned: P5]`. Output `scheduled_for: null` with `privacy: private`: a private video with a scheduled time is a YouTube-specific behavior (scheduled publish switches visibility): UNVERIFIED, and it sits in tension with "private by default, always" (upload:15-16).
- Fix: pass `now` as an input, state the selection rule (earliest valid slot), and say scheduling records a proposal only (contracts §8 L2 "The schedule is a proposal").

### E13. Analyst "closed episode" guard vs moving metrics
- analyst:62-63 "Re-reading the same run twice gives the same finding; a second reading that differs says the measurement changed." Platform analytics change over time and no reading window (e.g. N days after publication) is declared, so the guard cannot be tested. Contradicts nothing explicit but is uncheckable; also `metric: ctr|retention|views` (analyst:73) vs §9 L1 "an impression is not a metric" is fine, but `views` is not in the declared targets (profile analytics.targets: ctr, average_view_duration_pct, retention_30s), so there is no target to compare "views" against.
- Fix: add `window_days` to the input and restrict `metric` to the profile's target names.

### E14. Overlap: upload "verifies" what seo owns
- upload:23-24 "a metadata author - the SEO package is already written; you verify it" while upload:47 guard "Metadata completeness" duplicates seo:66-67 guard and contracts §4 L3. Two owners of one rule (contradicts the project's "one owner per rule", contracts.md §4 L1 spirit). "Unparsable description" (upload:46) is undefined.
- Fix: upload checks presence only against seo's published fields list and defines "parsable" (length, no forbidden characters) or drops it.

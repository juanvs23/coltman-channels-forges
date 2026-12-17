# Upload system — multi-platform, ask-at-publish, profile-default

**Feature:** `upload-multiplatform`
**Branch:** `feat/voice-music-catalog` (channel-studio local; nothing pushed)
**Status:** done — multi-destination PublishPort built, guarded, documented;
stage mode proven, real push behind the operator's credential seam
**Route:** direct inline (design resolved in orchestrator context from this
session's seam survey; 8 interdependent files governed by contract §8 — the
tight coupling and production criticality argue against splitting across a
fresh-context writer)

## Objective

Close the publication gap (contract §8). The system must let a run publish to
**more than one platform**, **asking the operator** which at the publish stage,
**defaulting from the channel profile**. Operator directive 2026-12-17:
«el sistema debe permitir más de una plataforma al momento de subir, pregunta,
y por defecto toma la información del perfil del canal» — confirmed «procede»
with multi-destination-per-run.

## Design (follows contract §8's own extension recipe)

§8: «Add the platform block to the schema, the field to the publication
artifact, and the guard together.» The seams already exist: profile declares
`publication.destinations` (multi) + `default_destination`; `tail.yaml` has the
`publish` stage (actor `oficio:upload`); `human_choice` is the native operator
gate; `catalogs/media/<medium>.yaml` is the medium registry (youtube = policy
today). What's missing: the executable PublishPort, multi-platform, the
publication schema, the guard, and the contract/profile update.

Decisions (operator-confirmed defaults):
- **Multi-destination per run** — one run may publish to several platforms;
  `publication.json` carries a per-platform result. Supersedes «one run targets
  ONE» (profile comment + §8).
- **Ask at publish** via a `human_choice` gate: propose the profile's declared
  destinations, operator picks one or more (`option:<id>` / `custom:<list>` /
  cancel); default = profile `default_destination` (or all declared).
- **youtube first** + extensible registry; other platforms = register medium +
  adapter when the operator supplies medium/credentials.
- **Stage mode default** (no credentials): validate + package metadata +
  write `publication.json` (status staged, video_id null). **Upload mode**
  needs the platform's credentials (operator's; rule 14) — a real YouTube push
  is a human decision and stays private-first.
- **Private-first** always (§8 L1); flags from profile (§8 L3); partial upload
  = failure (§8 L4); archived run never touches the port (§8 L5).

## Tasks

- [x] **T1 — Platform registry.** `catalogs/media/youtube.yaml` extended with
  an `upload:` block (adapter id, metadata_supported, platform bounds,
  visibility enum + private default, chapters-from-scene-starts, credential
  requirements, adapter_status). validate.py medium-resolution hardening
  DEFERRED to T7 (bundle with the contract/profile update).
- [x] **T2 — Publication schema.** `schemas/publication.schema.json`:
  multi-destination (`platforms[]`), each carrying
  `{destination, medium, video_id, privacy, scheduled_for, status,
  metadata:{title, description, tags, hashtags, thumbnail_text,
  thumbnail_image}, chapters, flags…, blocked_by}` — description/thumbnail
  now travel (the draft gap).
- [x] **T3 — `tools/publish.py` (PublishPort).** Stage mode (validate +
  package + publication.json) + upload mode behind the credential seam (never
  faked, never probes); adapter dispatch per medium; multi-destination;
  metadata from seo_package, chapters from scene starts, flags from the
  profile destination; private-first; schedule ≥ now+buffer; blocked_by on any
  partial (nonzero exit). Smoke-tested: stage ok (private, 3 chapters,
  schedule vie-18 19:00), upload blocked (creds+client), missing thumbnail
  blocked.
- [x] **T4 — `workers/publish.md`.** Tool doc: the call, the two modes, the
  registry, the credential seam (operator wires it, rule 14), the §8 laws, the
  artifact, the measured guarantees, the honest limitations (upload untested
  until credentials; youtube only).
- [x] **T5 — `agents/upload/SKILL.md` redesign.** Multi-platform; the publish
  stage is a `human_choice` gate (propose the profile's destinations, default
  `default_destination`, `option:<id>`/`custom:<list>`/cancel); stage-then-gated
  upload; per-platform metadata; the new multi-destination `publication.json`
  output. Status stays `draft` (the project-wide craft convention).
- [x] **T6 — Guard `tests/test_publication_contract.py` (§8 P5).** 9 tests,
  all green: private-first (L1) + privacy-enum block; schedule ≥ now+buffer
  (L2); flags from profile (L3); upload-without-credentials fails the run (L4);
  missing metadata blocks (L4); multi-destination one-result-each; chapters
  from scene starts; artifact shape. L5 (archived never publishes) is the
  orchestrator graph guard's, declared out of scope for the port.
- [x] **T7 — Contract §8 + schema + profile + validate.** §8 rewritten: the
  PublishPort (tools/publish.py), the platform registry, multi-destination with
  the `human_choice` publish gate, stage/upload modes, guards no longer
  *planned*. `schemas/profile.schema.json` + the channel profile: «one run
  targets ONE» → multi-destination. `validate.py`: each destination's `medium`
  must resolve in `catalogs/media/` + `default_destination` must be declared.
- [x] **T8 — Close.** Feature doc + engram mirror (#2515) + work-unit commits
  (local: 4c63042 port/registry/schema, 120e3e1 guard/contract, dc09096
  worker/craft). 233 tests green throughout.

## Constraints

- No production secrets / CI / protected-branch pushes without explicit human
  approval (rule 14); remote upload authorization is the operator's.
- The youtube upload adapter's credential path is a SEAM the operator fills
  (OAuth); the build never hardcodes or probes for credentials.
- Channel-studio stays local (no push) until the operator says otherwise.

## Progress log

- Seam survey: contract §8 (laws L1–L5 + its own extension recipe), tail.yaml
  publish stage, profile `publication.destinations` (already multi), the
  `human_choice` gate (native operator question), `catalogs/media/youtube.yaml`
  (policy only), assembler render_manifest shape, no publication schema / no
  contract tests / no upload worker yet, googleapiclient NOT installed.
- Work unit 1 (T1–T3): registry upload block + publication schema +
  tools/publish.py. PublishPort smoke-tested (stage/upload/blocked paths).
  Suite green. Committed local (4c63042).
- Work unit 2 (T6–T7): the §8 guard (9 tests) + contract/schema/profile/
  validate update. 233 tests green, both channels validate. Committed local.
- Work unit 3 (T4–T5): workers/publish.md + the upload craft redesign. The
  §4 sockets law learned two new worker names (google-api-python-client,
  google-auth — the adapter's deps) and declared them in BANNED; PublishPort
  stays a concept (not a banned tool name). 233 tests green. Committed local.
- T8 close: the system meets all three operator requirements — multi-platform
  (registry + platforms[]), the ask (human_choice publish gate), the profile
  default (default_destination + destinations). Stage mode is the proven path;
  the real YouTube push needs the operator's OAuth (rule 14) — the seam is
  built and never faked. engram #2515.

## Operator's next decision

Wire the YouTube OAuth seam (install google-api-python-client + the three env
values) to turn stage-ready packages into real private pushes — or leave the
port in stage mode until a production run needs it.
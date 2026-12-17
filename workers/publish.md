# publish — the publication port

**Tool:** `tools/publish.py` · the PublishPort of contract §8 · CLI, no
server, no daemon.

**What it does.** Packages a finished video + its SEO metadata for one or more
platforms and records the publication. It never invents metadata (the SEO
package owns title/description/tags/thumbnail text), never invents chapters
(they come from the render manifest's scene starts), and never invents platform
flags (they come from the profile destination). It is the only place that
touches a platform, and it does so private-first.

**The call.**

```bash
python3 tools/publish.py \
  --manifest <production_manifest.json> --seo-package <seo_package.json> \
  --profile <channel profile.yaml> \
  --destinations <default|all|id1,id2> \
  --mode <stage|upload> --out <publication.json> [--now <ISO>] [--privacy <p>]
```

`--destinations` is the operator's choice at the publish gate (the `upload`
craft asks via `human_choice`, defaulting from the profile's
`default_destination`); `default` takes the profile default, `all` takes every
declared destination, or a comma-separated list of declared ids.

**The two modes.** `stage` (default) validates the package, derives chapters,
proposes the schedule, and writes the artifact with `status: staged` and
`video_id: null` — no credentials, no platform touched. This is the dry run and
the tested deliverable. `upload` performs the real push, and only behind the
credential seam below.

**The registry.** `catalogs/media/<medium>.yaml` is the platform registry: each
medium carries its content policy (checked before production) plus an `upload:`
block — adapter id, `metadata_supported`, platform bounds, visibility enum
(private default), chapters-from-scene-starts, and `credentials_for_upload`.
`validate.py` refuses a destination whose `medium` does not resolve here. Adding
a platform = add its registry file + its adapter; nothing in a channel profile
names a tool.

**The credential seam (upload mode).** A real push needs the platform's
credentials AND client. For youtube: `google-api-python-client` +
`google-auth`, and the env values `YOUTUBE_OAUTH_CLIENT_ID`,
`YOUTUBE_OAUTH_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`. The port reports what
is missing in `blocked_by` and fails the run; it never probes for, hardcodes,
or fakes a secret. **Wiring these is the operator's step (rule 14)** — the
build ships the seam, not the credentials. Until they are wired, `upload` mode
reports `failed` with the reason; that is correct, not a bug.

**The laws (§8).** Private-first unless a human gate set `--privacy` (L1 — a
public push is a human decision); the schedule proposal is never before
`now + review_buffer_hours` (L2); flags come from the profile destination (L3);
any platform with a non-empty `blocked_by` fails the run and the exit is nonzero
(L4 — a partial upload is a failure and says so). L5 (an archived run never
reaches this tool) is the orchestrator's guarantee.

**The artifact.** `schemas/publication.schema.json` — one result per platform
(`platforms[]`), each carrying `destination`, `medium`, `video_id`, `privacy`,
`scheduled_for`, `status`, the full `metadata` (title, **description**, tags,
hashtags, **thumbnail_text**, thumbnail_image), `chapters`, the flags, and
`blocked_by`. The description and thumbnail travel now (the draft upload schema
had dropped them).

**Measured guarantees** (`tests/test_publication_contract.py`, 9 tests): the
clean stage path is private with no blockers and no fake id; a privacy outside
the medium enum blocks; the schedule never precedes the buffer; flags match the
profile; upload without credentials fails the run; missing metadata blocks;
multi-destination yields one result each; chapters derive from scene starts;
the artifact carries the §8 fields.

**Limitations, honestly.** Only `youtube` is registered. `upload` mode is
**untested until the operator wires the OAuth seam** — no credentials exist in
this environment, so the real push path has never run; `stage` mode is the
proven one. The schedule is a proposal, not a commit; the slot choice and the
public/private decision stay with the operator.

**Retire when:** the platform clients move behind a different port, or a
composer answers the same §8 rules. Retiring is deleting this entry; nothing
under `catalogs/` or `agents/` names the tool.
# publish — the publication port

**Tool:** `tools/publish.py` · the PublishPort of contract §8 · CLI, no
server, no daemon.

**What it does.** Packages a finished video + its SEO metadata for one or more
platforms and records the publication. It never invents metadata (the SEO
package owns title/description/tags/thumbnail text), never invents chapters
(they come from the render manifest's scene starts), and never invents platform
flags (they come from the profile destination). It is the STAGING port — it
packages and validates private-first; the real push to a platform goes through
the platform's authenticated adapter (yt-studio for YouTube), below.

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

**The push — yt-studio (authenticated).** `tools/publish.py` stages: it
validates the package and writes `publication.json` (`status: staged`). The
real YouTube push goes through the `yt-studio` MCP server — opencode's
authenticated YouTube integration — which the agent invokes after staging:
`youtube_upload` (private by default), `youtube_set_thumbnail`,
`youtube_update_video`, `youtube_upload_captions`, and the playlist tools. The
returned `video_id`/URL is recorded back into `publication.json`
(`status: published`). The live channel is "Pasado Oscuro"; auth verified
2026-12-17.

**Post-upload, mandatory (until the seam covers it).** Two platform steps
the current yt-studio tools do not expose, both required by AGENTS.md §8:
the synthetic-content declaration — the API carries the status property
containsSyntheticMedia, but the installed tools preserve the field and never set
it, so the toggle is flipped in Studio, on every upload, by default (operator
rule 2026-12-18) — and the **Related video link** on every short (Studio →
Content → the short → Related video → the long-form it was cut from). Both are honest gaps until a tool exposes them; the description's
AI-authorship line and `publication.json`'s `uses_ai: true` travel with the
package in the meantime.

**Re-auth (yt-studio on Linux).** yt-studio's own `auth` flow carries two
Linux bugs: it opens the browser with macOS `open` (never opens here) and waits
only 60 s for the callback (too short for sign-in + 2FA + consent).
`tools/reauth-yt-studio.sh` idempotently patches both in the installed package
(xdg-open + a 300 s window), runs the flow, and verifies. Run it when the token
expires, and re-run after `npm update -g yt-studio-mcp` (the patch is
re-applied). To stop the refresh token dying every 7 days, the Google Cloud app
must be **Published**, not in Testing mode.

**The standalone env-var seam (publish.py `upload` mode).** publish.py also
carries an `upload` mode that pushes via `google-api-python-client` with
`YOUTUBE_OAUTH_CLIENT_ID/SECRET/REFRESH_TOKEN`. It is a standalone alternative
for environments without the yt-studio MCP, NOT the canonical path here; it
reports what is missing in `blocked_by` and never probes for or fakes a secret.
It stays untested by design (no credentials are wired for it — yt-studio is the
push).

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

**Limitations, honestly.** Only `youtube` is registered. The yt-studio push is
live-verified (auth valid, channel "Pasado Oscuro"); publish.py's `stage` mode
is the proven packaging path (9 guard tests); its standalone `upload` (env-var)
mode is untested by design (yt-studio is the push). The schedule is a proposal,
not a commit; the slot choice and the public/private decision stay with the
operator.

**Retire when:** the platform clients move behind a different port, or a
composer answers the same §8 rules. Retiring is deleting this entry; nothing
under `catalogs/` or `agents/` names the tool.
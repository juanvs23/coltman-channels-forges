# Integration — truthful tracking and reviewable delivery

**Feature:** `integration`
**Branch:** `docs-hygiene`
**Status:** done; the operator chose a direct fast-forward merge over the five-PR chain (see Decision)
**Route:** delegated direct (writer trigger: multiple non-trivial documentation files)
**Delivery strategy:** `ask-on-risk`
**Chain strategy:** `feature-branch-chain` (operator-selected)
**Receipt-driven development:** off (global setting; do not enable)
**TDD:** not applicable to this documentation-only unit; ordinary functional and structural checks remain required
**Canonical test runner:** `python3 -m unittest discover -s tests`
**Engram mirror:** `odd/integration/tasks`

## Objective

Correct the tracking inconsistencies found during the project review and prepare the accumulated work for a reviewable Feature Branch Chain.

## Scope

- Reconcile `odd/tasks/research-layer.md` with its recorded completion evidence.
- Reconcile the roadmap's repository-publication item with the public remote.
- Reconcile regime-debt counts against the declarations resolved through `tools/load.py`.
- Record the integration order, PR boundaries, verification gates, rollback boundaries, and issue requirements in this feature document.
- Update `docs/changelog.md` in the same work unit.

## Out of scope

- Push, issue creation, PR creation, merge, or rebase.
- Behavior changes to source, catalogs, flows, channels, or crafts.
- Enabling receipt-driven development.

## Tasks

- [x] **T1 — Make the tracking documents agree with current evidence.** Resolve the six research regimes through the door, correct the three identified inconsistencies, update the changelog, run the documented checks, and close with a Conventional Commit.
- [x] **T2 — Prepare the Feature Branch Chain.** Record the ordered review slices, exact commit boundaries, authored-line counts, dependency diagram, verification and rollback boundaries, approved-issue gates, and the remaining remote steps; close with a Conventional Commit.

## Acceptance criteria

- No corrected document retains a status or count contradicted by current evidence.
- Every regime-count claim is based on declarations read through `tools/load.py`.
- The integration map preserves cohesive work units and identifies any unavoidable `size:exception` honestly.
- No remote mutation has occurred.
- The working tree is clean and the feature document records observed verification and commit evidence.

## Verification

- `python3 -m unittest discover -s tests`
- `python3 tools/validate.py pasado-oscuro`
- `python3 tools/validate.py desde-el-inmaterium`
- Resolve all six regime flows with `tools/flows.py`.
- `git diff --check`
- Read back the feature document and its Engram mirror.

## Feature Branch Chain map (T2)

Base and state observed on 2026-12-07: `origin/master` is `26245eb`; local
`master` is `a520539`, one commit ahead, and that commit is already on origin
through `origin/docs-hygiene`. 22 commits sit above local `master`
(`git rev-list --count master..HEAD`), 65 files, 6042 insertions, 190 deletions.
Counts below are insertions + deletions per commit range (`git show --numstat`);
`e2e` is committed run evidence under `tests/e2e/`, not authored logic.

| # | Slice (PR) | Commits (oldest → tip) | Lines | e2e | Size |
| --- | --- | --- | --- | --- | --- |
| 1 | `flows` — the declarative resolver, regime dramatisation declarations, the operator-release contract, the second channel | `37bc96d` `5605be2` `1b22c2c` `573afe6` `a999cca` | 1691 | 0 | `size:exception` |
| 2 | `research-layer` — shared core, rigor, three relations, current-affairs | `0a87f6c` `abed9f6` `9d4eddd` `504ee2b` | 1727 | 0 | `size:exception` |
| 3 | `segmentation-assembly` — segmenter, speaker frontier, socket guard, assembler, run persistence, flow vocabulary | `5e38edb` `73e22c4` `e328c48` | 2423 | 153 | `size:exception` |
| 4 | `chapter-2-evidence` — corrected brief and measured re-renders | `91245d8` `0e023f4` `438c472` `8ee2978` `60ee524` | 454 | 179 | ~275 authored |
| 5 | `docs-ci` — README, CI, tracking and provenance cleanup, this map | `f1254ff` `2de0044` `096b885` `3855f3e` `59c6beb` + the T2 commit | 363 + T2 | 0 | under 400 |

**Honest exceptions.** Slices 1–3 exceed the 400-line advisory and each is one
cohesive work unit (a resolver and its gate; a research layer and its
vocabulary; a segmentation-to-render stage set). Slice 3 holds one 1623-line
commit (`5e38edb`: segmenter, speaker frontier and socket guard together);
splitting it would rewrite published history, which this unit forbids, so it
stays an exception. Existing branch names do not match these boundaries:
`origin/research-layer` is `60ee524`, i.e. slices 1–4; the slice branches are
created at the boundary commits above, never by rewriting.

**Dependency.**

```
master ← 1 flows ← 2 research-layer ← 3 segmentation-assembly ← 4 evidence ← 5 docs-ci
```

The order is the committed order; independence between slices was not tested,
so each PR is based on the previous slice branch.

**Verification gate (every PR).** `python3 -m unittest discover -s tests`, both
`tools/validate.py` runs, the six `tools/flows.py` regimes and `git diff
--check`; CI (`.github/workflows/ci.yml`) runs the same on push. Observed in a
detached worktree at each boundary on 2026-12-07: `a999cca` 32 tests OK,
`504ee2b` 54 OK, `e328c48` 61 OK, `60ee524` 61 OK, both channels validating at
each; the tip `59c6beb` ran 62 OK.
The four boundaries are the tips of slices 1–4; slice 5's tip is the branch head.

**Rollback boundary.** Each slice is one contiguous range, reverted with `git
revert <first>^..<tip>` on its PR merge. Nothing here changes state outside the
repository; the platform stays private-first (contract 8).

**Issue gate (proposed, not repository-enforced).** `.github/` holds only the
CI workflow: there are no issue or PR templates. Proposed: one issue per slice
stating objective, boundary commits and the `size:exception` reason; the
operator approves the issue before its PR is opened. The operator confirms or
replaces this rule.

**Remaining remote steps (all the operator's).**

1. Decide the base: push or retarget `master` (`26245eb` on origin, protected
   branch rule 8: explicit approval per change).
2. Create the five slice branches at the boundary commits and push them.
3. Open and approve the five issues.
4. Open the five PRs in order, each against the previous slice, and let CI run.
5. Merge in order; no rebase, no force-push.

## Decision (2026-12-07)

The operator approved merging now and doing what the branches need, in place of
the five-PR chain above. `master` on origin is unprotected and `origin/master`
(`26245eb`) is an ancestor of `docs-hygiene`, so `master` moved by fast-forward
with no merge commit and no history rewrite. The chain map stays as the
reviewable record of how the 24 commits group; the slice branches, issues and
PRs were not created. Both parties were right with what each knew: the map
warned that three slices exceed the size advisory, and the operator chose
speed with the whole history already public and CI-checked on the branch.

## Progress

- 2026-12-07: feature created; T1 is next. The existing integration diff is large, but the new documentation work is forecast below 400 authored changed lines.
- 2026-12-07: T1 closed in `3855f3e` (tracking matches the evidence) and the origin-residue cleanup in `59c6beb`; T2 recorded in `f137350` with the chain map and boundary verification (32, 54, 61, 61 tests OK at the four slice tips).
- 2026-12-07 (close of day): feature complete. The operator chose a direct fast-forward over the chain; `master` was advanced to `fd4d624` and, on the operator's order at the close of the day, to `3c4d7c1`; later commits stay on `docs-hygiene` until the operator advances `master` again.

## Next step

None. Work continues on the core (agents and flows) and on documenting the tool sockets.

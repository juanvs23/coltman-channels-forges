# Integration — truthful tracking and reviewable delivery

**Feature:** `integration`
**Branch:** `docs-hygiene`
**Status:** in progress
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
- [ ] **T2 — Prepare the Feature Branch Chain.** Record the ordered review slices, exact commit boundaries, authored-line counts, dependency diagram, verification and rollback boundaries, approved-issue gates, and the remaining remote steps; close with a Conventional Commit.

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

## Progress

- 2026-12-07: feature created; T1 is next. The existing integration diff is large, but the new documentation work is forecast below 400 authored changed lines.

## Next step

Execute T1 through one delegated writer.

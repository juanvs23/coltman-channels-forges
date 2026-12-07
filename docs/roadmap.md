# Roadmap

What is next, and the debts that are scheduled rather than hoped. A `[DEBT]`
marker names the shortcut; the resolution is a step here, not a wish.

## Now

- [x] **The sockets law (§4) has a guard and a probe.** `AGENTS.md` §4 — no
  catalog, craft or channel may name a tool — was a comment with no
  enforcement; nothing refused a tool name below the boundary. Landed
  2026-12-04: `tests/test_sockets.py` declares in one place every tool,
  model, endpoint and version this project has ever wired, fails while a
  name in `workers/` is undeclared (the swap is recorded at the moment the
  list grows, so the guard learns instead of being remembered), and refuses
  any declared name under `catalogs/` or `agents/`, naming the file, the
  line number and the line. `tools/probe.py` tests a candidate before it is
  registered: `--dry` (the default) checks every worker entry structurally —
  the call shape, the capability, the auth expectation, the cost note and
  the retire note — with no network and no process; `--live` runs one
  entry's smoke command and refuses more than one per invocation, because
  the card is one GPU at a measured 8188 MiB and two heavy generators at
  once is an impossibility, not a preference. The swap is now: write the
  entry, probe it dry and once live, re-run the suite — it fails until the
  new tool's name is declared. Retiring is deleting the entry: nothing
  below the boundary moves, because nothing there names the tool.
- [x] **Run persistence and the assembler contract land; the shared tail routes
  both new stages.** `tools/store.py` now keeps runs, artifacts, claims, gaps and
  capability calls in one SQLite database, with hashed stage artifacts and an
  atomic resume record. `agents/assembler` owns the single plan-and-execute
  montage pass: audio, scene track, then montage, with no committed stage
  re-rendered and no uncommitted stage skipped. The `segmentation` and
  `montage` stages are now declared in `flows/contract.yaml` and routed by
  every regime flow through `flows/tail.yaml`
  (`retention → segmentation → produce → montage → seo → publish`), and the
  six flows resolve V1–V5. This is a contract landing, not a measured video
  render.
- [x] **The repository is named and publicly published.** `origin` resolves to
  `https://github.com/juanvs23/coltman-channels-forges.git`; the operator
  confirmed on 2026-12-07 that the remote exists and is public.
  `origin/docs-hygiene` records the published branch at commit `096b885` when
  this correction was prepared.
- [ ] **Integration preparation remains separate.** Publication does not close
  the Feature Branch Chain planning or the remaining remote steps tracked in
  `odd/tasks/integration.md`.

## Next

- [ ] **Chapter 2 rendered with the ratified voice.** The brief is complete;
  the decoration engine's output has the defects `docs/narration-engine.md`
  measures, so the chapter is written by the strong model through the
  instrument and the prose it earns is kept line by line.
- [ ] **The two similar tests** the operator set: one chapter of Báthory, one
  regime of the catalog, both through the instrument —to know whether the
  register travels or was one episode's luck.
- [ ] **The narrator per posture.** Measured: the current throat serves
  witness-of-the-scene and carrier-of-the-rumour; the reader-of-the-file needs
  another throat and it is cloned with a measured reason, not on faith.

- [x] **The flows resolver landed; the motor has not.** `flows/` now holds
  the declarative flow — contract vocabulary, shared tail, six regime flows,
  the V1–V5 validator — and `tools/flows.py` resolves a regime's graph or
  refuses; nothing executes it. The engine decision is deferred (provisional
  B1: the session is the motor). Three things it does not close: prose is
  still unchecked (`PROSE-LINT` stays open — flows validate the graph, not
  the text); the dramatisation gate is declared — the operator declared
  `lore-canon: may` and `curious-facts: may_not` on 2026-12-03, and both
  regimes now resolve their writer —`facts-writer` and `canon-writer`,
  restored on 2026-12-04 after a wrong retirement — and `REGIME-REGISTRY`
  stays open (the narration register per regime, whether the scene sheet
  `craft/dramatisation.md` now applies to `lore-canon`, and who writes the
  one regime that has no writer of its own, `current-affairs`);
  and `AGENTS.md` §7 still holds — `flows/` never calls a model and never
  decides.

- [ ] **Source acquisition and imaginador remain decisions, not components.**
  The hybrid research layer has landed: `craft/research.md` owns the shared
  claim and claims-brief law, `agents/researcher/SKILL.md` applies each evidence
  regime's policy, and the four evidence flows route research to it. The agent
  consumes supplied source notes and never fetches its own facts; who acquires
  those notes, from where and with what budget is a separate decision.
  `fiction-original` stays provisionally on storytelling until the world-bible
  lifecycle decides imaginador. No acquisition adapter, imaginador, engine,
  state file or event log is part of this layer.

## Debts

### [DEBT] PROSE-LINT — there is no checker for the prose

**What was shortcut:** the narration engine's four invariables are verified
by eye. **Why it is justified:** the prompt reached its ceiling (measured,
five runs, four of the engine's six documented defects) and the invariables
are a verification problem. **Target:** `tools/prose-lint.py`, the sibling of
`gate.sh`: it reads a brief's exact block and a produced text, and reports
names and figures that do not match, statuses stated as documented where the
brief declares unknown, clauses with words outside the brief's material and
palette, and length out of range. **Steps:** (1) parse the brief's exact
block; (2) fuzzy-match every proper noun and figure against it, flag the
diff; (3) flag assertions on DESCONOCIDO lines; (4) flag out-of-vocabulary
content words; (5) `prose-lint <guion> <brief>` prints a report, exit 2 on
any invariant. **Guard:** a test in `tests/` with the corrupted run D text
must fail the lint by exactly the two findings named.

### [DEBT] REGIME-REGISTRY — six regimes have no narration register

**What was shortcut:** the prose craft was written for dramatic-history and
inherited as universal. **Why justified:** the register follows the posture,
and only one posture is proven. **Target:** each regime declares a
`narration:` block (register, posture, rhythm, human sentence, atmosphere)
and the profile's style choice is validated against the regime's ceiling.
**Steps:** (1) write the six blocks in the regime files; (2) split
`craft/prose.md` into hygiene (universal) and registers (per posture);
(3) `validate` refuses a style that contradicts the ceiling. The universal
dramatisation layer now exists at `craft/dramatisation.md`; the permission is
declared per regime in `catalogs/research/contract.yaml` —`may`, `may_not`,
`undeclared`— with one line of law per regime file, and the screenwriter
(`agents/screenwriter/SKILL.md`) —which imports the ten speculation conditions
and the eight forbidden validation gates— refuses a regime that is refused or
undeclared, never guessing a permission on its behalf. The operator's
decision on `curious-facts` and `lore-canon` is MADE (2026-12-03):
`curious-facts: may_not`, `lore-canon: may` — and both regimes now have the
writer that decision released: `facts-writer` and `canon-writer` were retired
to `docs/archive/` on 2026-12-04 on a wrong diagnosis and restored the same
day, byte-exact, because each was already the writer its regime asks for.
The writer family is four live writers —`screenwriter` (`dramatic-history`,
`may`; `fiction-original`, `may`), `documentary-writer`
(`technical-documentation`, `may_not`), `facts-writer` (`curious-facts`,
`may_not`) and `canon-writer` (`lore-canon`, `may`)—, and `current-affairs`
is the only regime with no writer of its own: it borrows
`documentary-writer` provisionally, and its permission is `may_not`.
What remains open, flagged and NOT closed by any of this: every regime's
`narration:` block (all six were absent when resolved through
`tools/load.py research <name>` on 2026-12-07), the prose hygiene/register
split, style-ceiling validation, whether speculation on the void is admitted,
and, for `lore-canon`, whether the scene sheet `craft/dramatisation.md` now
applies under `may`.

### [DEBT] SPEAKER-FRONTIER — resolved 2026-12-04

**What was shortcut:** `script.json` dropped the source contract's speaker mark,
so dialogue arrived embedded in prose and the chapter-2 segmenter run routed
zero lines to a second voice. **Why it is justified:** the contract repair and
its guard land without rewriting the immutable pre-fix measurement; only a new
run can prove the axis. **Fix landed 2026-12-04:** the four writers now declare
`NARRADOR (VO):` / `PERSONAJE (id):` or their narration-only refusal, the
segmenter maps the marks to `voice` and `speaker`, and
`tests/test_speaker_frontier.py` guards the frontier. **Resolved 2026-12-04:**
both dramatised writers declare `planning.anchors[].id`, and the guard requires
one-anchor resolution and rejection of undeclared ids.
`tests/e2e/speaker-frontier-cap2/` verifies the two-voice axis: 4 marked lines
became 4 routed dialogue lines, with 0 unmarked lines. Its dated addendum
identifies the manual join as pre-fix; no measured result was changed.

### [DEBT] CEILING-PER-REGIME — two regimes declare one

**What was shortcut:** only `dramatic-history` and `technical-documentation`
declare a `content_ceiling`. **Target:** the other four —`lore-canon`,
`curious-facts`, `fiction-original` and `current-affairs`— declare one;
`validate` refuses a channel whose style contradicts its regime's ceiling.
The 2026-12-07 door audit corrected these counts only: the four declarations
and style-ceiling validation remain open.

### [DEBT] SOCKET-GAPS — the sockets are documented, three joins are not built

**What was shortcut:** the 2026-12-07 review of the four tools found three
joins that a person does by hand. **Why justified:** the harness drives the
tools and the core had to work first. **Target:** (1) a role-to-voice mapper:
the segmenter emits `narration`/`dialogue`, voice-forge needs a catalog slug
with its own spelling, and the channel's `instruct` has no field there;
(2) a mood-to-parameters mapping for music (`energy`/`valence`/`tempo` to
prompt, `bpm`, `key_scale`), unheard and still `provisional`, plus a strategy
for pieces above the 480 s job; (3) per-line timings from the voice render, now
estimated. **Steps:** each is an adapter, never a catalog or a craft; the port
contracts in `workers/*.md` say what it must answer. The profile still has no
key that chooses an adapter (`adapters:`); that is the swap point for paid tools.

## Done this session

See `docs/changelog.md`. The short list: the research family completed and
provenanced, the door opened to `research`, the prose register and engine
written and measured, the YouTube line documented with citations, chapter 1
written, and the first honest record of what the measurements actually showed.
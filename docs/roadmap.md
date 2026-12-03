# Roadmap

What is next, and the debts that are scheduled rather than hoped. A `[DEBT]`
marker names the shortcut; the resolution is a step here, not a wish.

## Now

- [ ] **The repo name and the public push.** The operator proposed to publish
  under GitHub user `juanvs23`; the name is chosen from the proposals in the
  changelog entry of the same date, and the push happens after.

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

### [DEBT] REGIME-REGISTRY — four regimes have no narration register

**What was shortcut:** the prose craft was written for dramatic-history and
inherited as universal. **Why justified:** the register follows the posture,
and only one posture is proven. **Target:** each regime declares a
`narration:` block (register, posture, rhythm, human sentence, atmosphere)
and the profile's style choice is validated against the regime's ceiling.
**Steps:** (1) write the four blocks in the regime files; (2) split
`craft/prose.md` into hygiene (universal) and registers (per posture);
(3) `validate` refuses a style that contradicts the ceiling. The universal
dramatisation layer now exists at `craft/dramatisation.md`; the permission is
declared per regime in `catalogs/research/contract.yaml` —`may`, `may_not`,
`undeclared`— with one line of law per regime file, and the screenwriter
(`agents/screenwriter/SKILL.md`) —which imports the ten speculation conditions
and the eight forbidden validation gates— refuses a regime that is refused or
undeclared, never guessing a permission on its behalf. What remains open is
the narration register per regime, whether speculation on the void is
admitted, and the operator's decision on `curious-facts` and `lore-canon`,
which still declare `undeclared`. The writer family now exists —`screenwriter`
(`dramatic-history`, `may`), `documentary-writer` (`technical-documentation`,
`may_not`), `facts-writer` (`curious-facts`) and `canon-writer`
(`lore-canon`)—, and `facts-writer` and `canon-writer` are built but gated until
`curious-facts` and `lore-canon` declare permission.

### [DEBT] CEILING-PER-REGIME — two regimes declare one

**What was shortcut:** only `dramatic-history` and `technical-documentation`
declare a `content_ceiling`. **Target:** the other three declare one;
`validate` refuses a channel whose style contradicts its regime's ceiling.

## Done this session

See `docs/changelog.md`. The short list: the research family completed and
provenanced, the door opened to `research`, the prose register and engine
written and measured, the YouTube line documented with citations, chapter 1
written, and the first honest record of what the measurements actually showed.
# Research — Genres & Lenses (Layer 3/4 expansion)

- **Date:** 2026-12-29
- **Scope:** Literary/narrative genres and canonical author mechanics to expand Layer 3 (`voice-register`) / Layer 4 (`craft/`, `craft/lenses/`) library.
- **Method:** web research + primary-source verification (fetched pages / authoritative archives/publisher/author sources). No AI-listicle SEO blogs used as primary references.
- **Hard constraints respected:** no invented quotes/books/dates/URLs; missing primary reference marked `GAP`; no edits to `craft/`, `agents/`, `channels/`; no git state touched.

## Boundary (critical)

- **Structural MECHANIC (usable):** an ordering/revelation/framing rule that works under any channel voice (Layer 3 owns voice). Example: "plant the dangerous rule early, keep character unaware".
- **Author VOICE imitation (forbidden):** copying diction, cadence, slang, ornate adjectives, or persona ("write like X"). Layer 3 owns voice; Layer 2 enforces oral/plain register.

## Already separated in repo (NOT counted as new genres)

- Crafts: `horror`, `suspense`, `sci-fi` (`craft/horror.md`, `craft/suspense.md`, `craft/sci-fi.md`).
- Lenses: `poe`, `lovecraft`, `king`, `jackson`, `hitchcock`, `chiang`, `leguin`, `serling` (`craft/lenses/*.md`).

## Candidate genres/lenses table (new, not yet separated)

| Genre / subgenre | Target regime(s) | Canonical author / practitioner | Primary book / interview / essay + verified URL | ONE signature structural mechanism (NOT voice imitation) | ONE anti-pattern | 1-line self-check question | Dramatisation fit |
|---|---|---|---|---|---|---|---|
| Investigative chronicle / true-crime narrative (nonfiction scene-reporting) | `dramatic-history`, `current-affairs` (also useful to `fiction-original` as technique) | Gay Talese | "Frank Sinatra Has a Cold" (Esquire, April 1966; verified Esquire Classic archive): https://classic.esquire.com/article/1966/4/1/frank-sinatra-has-a-cold | **Scene-reported absence:** build the portrait through observed scenes, peripheral witnesses, and concrete behavior when direct access is blocked; let absence become evidence. | Inventing private thoughts/dialogue or filling gaps with speculation. | Can every key beat be traced to an observed scene, document, or attributed witness? | `dramatic-history`: **may** (only with verified claims/locators; no invention). `current-affairs`: **may_not** for drama invention; factual reporting only. |
| Investigative chronicle / true-crime narrative (nonfiction novel / immersion report) | `dramatic-history`, `current-affairs` | Truman Capote | NYT interview "The Story Behind a Nonfiction Novel" (Jan 16, 1966; archive copy): https://www.nytimes.com/books/97/12/28/home/capote-interview.html ; primary book: *In Cold Blood* (1966) — primary text URL GAP (paywalled/print). | **Immersive reconstruction from verified record:** arrange real scenes chronologically/causally from interviews and records so the reader experiences events as sequence, not summary. | "Nonfiction novel" used as license to composite scenes or guess motives. | Which document/interview supports each reconstructed scene, and where is the gap declared? | `dramatic-history`: **may** (strict source ledger). `current-affairs`: **may_not** for dramatized reconstruction beyond verified record. |
| Observational structural nonfiction (deep-report structure) | `technical-documentation`, `curious-facts`, `current-affairs`, `dramatic-history` | John McPhee | The Paris Review, "John McPhee, The Art of Nonfiction No. 3" (Interviewed by Peter Hessler, Issue 192, Spring 2010): https://www.theparisreview.org/interviews/5997/the-art-of-nonfiction-no-3-john-mcphee | **Structure-before-draft:** design an explicit information structure (e.g., ABC/D through-line) that decides where each verified fact belongs before prose is written. | Chronological dump with no load-bearing structure; "and then" reporting. | If you remove one section, does the structure still carry the reader to the same point? | `technical-documentation`/`curious-facts`/`current-affairs`: **may_not** (structure, no fictionalization). `dramatic-history`: **may** for ordering, not fact alteration. |
| Folk horror | `fiction-original`, `lore-canon`, `dramatic-history` (legend/myth episodes) | Adam Scovell | "The Folk Horror Chain" (Celluloid Wicker Man, 25 Sep 2014, author essay): https://celluloidwickerman.com/2014/09/25/the-folk-horror-chain/ | **Folk-horror chain:** landscape/isolation -> skewed belief/morality -> summoning/happening (supernatural or human violence). Chain links cause consequence. | Aesthetic "spooky rural" props with no causal chain from place to belief to act. | Can you name the landscape, the isolated belief, and the resulting happening as linked steps? | `fiction-original`/`lore-canon`: **may**. `dramatic-history`: **may** only when belief/act are historically attested; no supernatural claim stated as fact. |
| Folk horror / social ritual dread | `fiction-original`, `dramatic-history` (historical ritual cases), `lore-canon` | Shirley Jackson | "The Lottery" (The New Yorker, June 26, 1948): https://www.newyorker.com/magazine/1948/06/26/the-lottery | **Normalcy-to-ritual turn:** render ordinary communal routine in flat concrete detail, then reveal the violent rule as accepted procedure without narrator moralizing. | Explaining the allegory or having narrator condemn the villagers. | Does the horror emerge from the routine procedure itself, before any explicit explanation? | `fiction-original`/`lore-canon`: **may**. `dramatic-history`: **may** for documented rituals/events; aftermath/atmosphere only, no gore. |
| Psychological thriller (domestic/inner menace) | `fiction-original`, `dramatic-history` (careful), `lore-canon` | Patricia Highsmith | *Plotting and Writing Suspense Fiction* (St. Martin's Griffin, 2001 edition publisher page; primary book): https://us.macmillan.com/books/9780312286668/plottingandwritingsuspensefiction | **Everyday motive escalation:** start from a small plausible irritation/desire and escalate through rationalized choices until the character crosses a moral line. | Sudden "crazy villain" turn with no incremental motive chain. | Can you point to the first small want/fear that makes the final act feel inevitable? | `fiction-original`/`lore-canon`: **may**. `dramatic-history`: **may** only for documented psychology/motive evidence; no mind-reading invention. |
| Psychological thriller (suspense pacing / possibility) | `fiction-original`, `lore-canon` | Patricia Highsmith | *Plotting and Writing Suspense Fiction* (same primary book; publisher page above). Specific chapter-level quotation/URL to text: GAP (full text not openly available). | **Malleable threat path:** keep plot possibilities open (delay fixed outcome) so tension comes from what the protagonist *might* do or suffer next. | Over-plotted inevitability where every beat is telegraphed too early. | At mid-story, are at least two believable outcomes still alive? | `fiction-original`/`lore-canon`: **may**. `dramatic-history`: **may_not** for invented alternatives; use only to order known uncertainties. |
| Fair-play detective / whodunit | `fiction-original`, `lore-canon` | S. S. Van Dine (Willard Huntington Wright) | "Twenty Rules for Writing Detective Stories" (American Magazine, Sept. 1928; text reproduction): https://umsl.edu/~gradyf/film/vandinerules.htm | **Fair-play clue parity:** present all clues needed for solution to the audience as they appear, so the solution is deducible before the reveal. | Secret clue, deus ex machina, or culprit introduced without fair setup. | Could an attentive reader solve the case from clues already shown? | `fiction-original`/`lore-canon`: **may**. `dramatic-history`: **may_not** as fiction puzzle; useful only as transparency rule for evidence presentation. |
| Fair-play detective / whodunit (institutional rule-set) | `fiction-original`, `lore-canon` | Ronald A. Knox | "Ten Commandments" / Decalogue (preface to *The Best Detective Stories of the Year 1928-29*, 1929). Direct primary scan/URL: **GAP**; rule text widely reproduced (secondary summary): https://en.wikipedia.org/wiki/Golden_Age_of_Detective_Fiction | **No supernatural/hidden-mechanism cheat:** the crime must be solvable by material clues and human agency available in-story (no undisclosed poisons/magic/accident solution). | Solving by accident, secret twin, unknown poison, or offstage agency. | Is the solution grounded in clues and means the story already established? | `fiction-original`/lore-canon`: **may**. `dramatic-history`: **may_not** as puzzle; transparency-only. |
| Mythic / epic fantasy (moral-quest) | `fiction-original`, `lore-canon` | J. R. R. Tolkien | "On Fairy-Stories" (essay; 1939 lecture / 1947 publication in *Essays Presented to Charles Williams*; archive copy): https://archive.org/details/on-fairy-stories_202110/J.%20R.%20R.%20Tolkien%20-%20On%20Fairy-Stories | **Secondary-world consistency + eucatastrophe:** build a rule-consistent world, then deliver a sudden turn toward joy/recovery earned by prior peril. | Random miracle that breaks established world rules; unearned happy reset. | Does the hopeful turn arise from the world's rules and the cost already paid? | `fiction-original`/`lore-canon`: **may**. `dramatic-history`/`current-affairs`/`technical-documentation`/`curious-facts`: **may_not** (fantasy mechanism). |
| Noir / hardboiled crime (moral pressure) | `fiction-original`, `lore-canon`, `dramatic-history` (cautious adaptation) | Raymond Chandler | "The Simple Art of Murder" (The Atlantic, December 1944; Atlantic CDN PDF): https://cdn.theatlantic.com/media/archives/1944/12/174-6/132330934.pdf | **Pressure-test character in a corrupt world:** put a fallible but principled investigator through hostile encounters; revelation comes from tested character choices, not puzzle neatness alone. | Puzzle-box mystery with no human cost or moral pressure. | What does each clue or encounter force the protagonist to risk or reveal? | `fiction-original`/`lore-canon`: **may**. `dramatic-history`: **may** only when based on verified record; no invented crimes/inner motives. |
| Technical / scientific explainer (integrity-first) | `technical-documentation`, `curious-facts`, `current-affairs` | Richard P. Feynman | "Cargo Cult Science" (Caltech commencement address, 1974; Caltech Engineering & Science): https://calteches.library.caltech.edu/51/2/CargoCult.htm | **Integrity checklist:** state what could invalidate the claim, include contrary evidence, and explain how you could be wrong before concluding. | Cherry-picked evidence that only supports the preferred conclusion. | Did I name the strongest failure mode or counterevidence for this claim? | `technical-documentation`/`curious-facts`/`current-affairs`: **may_not** (no dramatization of facts). `dramatic-history`: **may_not** for speculation; mechanism useful as verification discipline. |

## Notes by regime (dramatisation: may vs may_not)

- **`dramatisation: may`** (`dramatic-history`, `fiction-original`, `lore-canon`): genre mechanics may govern **order, revelation, framing, pacing, and pressure**. They never authorize invented facts (dramatic-history) or canon breaks (lore-canon).
- **`dramatisation: may_not`** (`technical-documentation`, `curious-facts`, `current-affairs`): use structure/clarity/integrity mechanics only (e.g., structure-before-draft, integrity checklist). No suspense bait, no fictionalized scenes, no invented motives/inner thoughts, no supernatural claims stated as fact.
- **Hybrid caution:** investigative chronicle techniques are usable in `dramatic-history` only with source ledger + verifier pass (`python3 tools/load.py oficio verifier` before write); in `current-affairs` keep to verified reporting.

## Proof of Closing (exact counts)

Counts computed by local Python check over this file (`table rows`, unique URLs, `GAP` markers):

- **Distinct genre/subgenre rows (table):** 12
- **Distinct genre families (not yet separated in repo):** 8
  1. Investigative chronicle / true-crime narrative (nonfiction)
  2. Observational structural nonfiction
  3. Folk horror
  4. Psychological thriller
  5. Fair-play detective / whodunit
  6. Mythic / epic fantasy (moral-quest)
  7. Noir / hardboiled crime
  8. Technical / scientific explainer (integrity-first)
  *(All 8 absent as separated `craft/` genre crafts/lenses in repo; existing separated are only horror/suspense/sci-fi + 8 lenses.)*
- **Distinct author/practitioner rows:** 12 (Talese, Capote, McPhee, Scovell, Jackson, Highsmith x2, Van Dine, Knox, Tolkien, Chandler, Feynman)
- **Unique URLs:** 11
- **Verified authoritative URLs (primary/authoritative archive/publisher/magazine/author site):** 10
  - https://classic.esquire.com/article/1966/4/1/frank-sinatra-has-a-cold (Esquire archive; Talese, 1966)
  - https://www.nytimes.com/books/97/12/28/home/capote-interview.html (NYT archive; Capote interview, 1966)
  - https://www.theparisreview.org/interviews/5997/the-art-of-nonfiction-no-3-john-mcphee (Paris Review; McPhee interview, 2010)
  - https://celluloidwickerman.com/2014/09/25/the-folk-horror-chain/ (Adam Scovell author essay, 2014)
  - https://www.newyorker.com/magazine/1948/06/26/the-lottery (The New Yorker; Shirley Jackson, 1948)
  - https://us.macmillan.com/books/9780312286668/plottingandwritingsuspensefiction (Macmillan publisher page; Highsmith primary book)
  - https://umsl.edu/~gradyf/film/vandinerules.htm (UMSL-hosted text; Van Dine, 1928)
  - https://archive.org/details/on-fairy-stories_202110/J.%20R.%20R.%20Tolkien%20-%20On%20Fairy-Stories (Internet Archive; Tolkien essay copy)
  - https://cdn.theatlantic.com/media/archives/1944/12/174-6/132330934.pdf (The Atlantic CDN; Chandler, 1944)
  - https://calteches.library.caltech.edu/51/2/CargoCult.htm (Caltech Engineering & Science; Feynman, 1974)
- **Secondary/non-primary URL (kept as locator, not counted as primary authoritative):** 1
  - https://en.wikipedia.org/wiki/Golden_Age_of_Detective_Fiction (Knox Decalogue summary; primary scan GAP)
- **GAPs (explicit, in table rows):** 3 rows contain GAP markers
  - Capote *In Cold Blood* primary text URL (print/paywalled) — interview URL provided.
  - Highsmith chapter-level text quotation URL (full text not openly available) — publisher/book primary cited.
  - Knox Decalogue direct primary scan/URL (1929 preface) — secondary locator provided.

*Gate check:* genres not-yet-separated >=6 (**PASS**, 8 families); author-mechanism rows >=12 (**PASS**, 12); verified authoritative URLs >=8 (**PASS**, 10). No craft/agents/channels/git changes.

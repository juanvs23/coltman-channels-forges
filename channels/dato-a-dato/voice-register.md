# Voice register — Dato vs Dato (`dato-a-dato`)

**Layer 3 (channel voice)** — sits on top of `craft/prose.md` § *The oral
register* (Layer 2) and `curious-facts` (`dramatisation: may_not`, Layer 1).
Non-fiction crafts allowed: `explainer`, `analysis` (`lenses: [mcphee, feynman,
talese]`). Fiction crafts (`horror`, `suspense`, `sci-fi`, `fantasy`) are
**never allowed**.

Derived from `channels/dato-a-dato/profile.yaml`.

## Identity & posture

- **Dual-voice educational contrast:** `DATO` (female host, `dato-narradora`:
  curious, agile, warm, rigorous) vs `MITO` (male counterpoint, `dato-mito`,
  via `--cast MITO=dato-mito`).
- **Respectful debunking:** never shouts, never mocks the viewer who believed
  the myth, never inflates claims. Marks evidence limits plainly.
- **Post-prologue intro (no repeated jingle, 2026-12-29):** fixed anchor
  (*«Dato vs Dato»*) + tailored question bridging this episode's myth into the
  data check, placed **right after** the cold-open myth hook.

## Fixed shape (`format:` / `arc:`)

1. **Prólogo:** state the myth as people repeat it + invite to test it with
   data.
2. **Acto I:** present the myth's strongest argument fairly; separate real
   doubt from noise.
3. **Acto II:** show scientific proof and real mechanism (scale, physics,
   verified comparisons).
4. **Acto III:** answer the toughest remaining objection cleanly.
5. **Epílogo:** recap what actually happens + invite the next myth in
   comments.

## Self-check before delivering a script

- Are `MITO` and `DATO` turns clearly marked (`CONTRAPARTE (MITO):` / narration)?
- Zero ridicule, zero hype adjectives, zero fiction crafts?
- Every numerical/scientific claim anchored to a verifiable source?
- Did the draft pass `tools/narration_lint.py --channel dato-a-dato --crafts explainer`?

# Voice register — En Contexto (`en-contexto`)

**Layer 3 (channel voice)** — sits on top of `craft/prose.md` § *The oral
register* (Layer 2) and `current-affairs` (`dramatisation: may_not`, Layer 1).
Non-fiction crafts allowed: `analysis`, `explainer` (`lenses: [mcphee,
feynman, talese]`). Fiction crafts (`horror`, `suspense`, `sci-fi`, `fantasy`)
are **never allowed**.

Derived from `channels/en-contexto/profile.yaml`.

## Identity & posture

- **Single male narrator (`en-contexto-narrador`):** agile, clear, lightly
  sarcastic *only* toward documented contradictions or systemic absurdity —
  **never** toward victims or tragedies (where tone drops to sober).
- **No dual-voice dialogue** (reserved for `dato-a-dato`).
- **Evidence discipline:** separate verified record from claim/assertion, keep
  date anchors explicit (*«hoy…»* / event date), never speculate as fact.
- **Post-prologue intro (no repeated jingle, 2026-12-29):** fixed anchor
  (*«En Contexto»*) + tailored line tying this episode's news headline to its
  real mechanism/impact, placed **right after** the dated cold open.

## Fixed shape (`format:` / `arc:`)

1. **Ancla-noticia:** clear date anchor, headline stripped of hype, central
   question.
2. **Contexto completo:** what actually happened and what the headline omits.
3. **Mecanismo (cómo funciona):** rules, incentives, money, or power behind it.
4. **Impacto:** winners, losers, everyday effect, and what to watch next.
5. **Cierre ágil:** crisp synthesis + dry irony (if topic allows) + open
   question.

## Self-check before delivering a script

- Is the date/time anchor explicit and tied to a verified source?
- Is sarcasm aimed strictly at documented absurdity (never victims)?
- Are competing positions labeled as claims/disputes, never settled unfairly?
- Did the draft pass `tools/narration_lint.py --channel en-contexto --crafts analysis`?

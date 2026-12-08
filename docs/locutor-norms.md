# What a narrator does with silence: the norms behind `gap_ms`

Research report, 2026-12-08. It grounds one number — the silence around a CTA —
in what is published about voice-over and spoken delivery. Sources are ranked
**official > secondary > rumor**, and every claim below carries its tier.

## Sources

| Tier | Source | What it gives |
| --- | --- | --- |
| Official | EC1583 "Aplicación de técnicas de locución en medios masivos y digitales" (CONOCER, Mexico), elements E4898 institutional, commercial, scientific, narrative/documentary | What a competent locutor does: diaphragmatic support, inhale through the nose and exhale through the mouth, "ritmo de locución claro y comprensible", intention matched to the script, no hesitations. Rhythm is only named: slow, medium, fast. **No numeric pace or pause.** |
| Official | RAE (rae.es) | Not reachable (403). Not used. |
| Secondary | Bailly & Gouvernayre 2012, peer-reviewed, one French audiobook reader | Pause means: sentence-internal 366 ± 159 ms, sentence-initial 692 ± 172 ms, sentence-final 874 ± 293 ms, end of paragraph 1426 ± 425 ms. Breath mean 355 ± 145 ms, present in 69.7 % of mid/long pauses. Shortest pause carrying an inhalation: 250 ms. Rate 5.67 syllables/s. |
| Secondary | Rodero, pilot study on radio news | Listeners prefer a moderate, *varied* pace; slow reading and abuse of pauses are disliked; pauses should be strategic. |
| Rumor | Vendor and blog pace tables (130–160 wpm for narration, etc.) | Consistent with each other, none carries method or data. Used only as a sanity check on the channel's `reading_rate_wpm: 150`. |

## What the evidence says

1. **A paragraph-closing pause lasts about 1.0–1.9 s** in a real reader (secondary,
   n = one speaker). A CTA is a change of register, so it is a paragraph boundary
   in the ear: the floor is the mean minus one standard deviation, about 1000 ms.
2. **A long breath is the pause that carries an inhalation.** Breath itself
   averages ~355 ms; "one or two long breaths" is therefore about 1.0–2.8 s of
   silence (secondary, derived: 2 × 1426 ≈ 2850 ms).
3. **Silence is a tool, not a texture.** Rodero: abuse of pauses and slow pace
   are penalised. So the range needs a ceiling, and a CTA must not be wrapped in
   more silence than a narrator would take (secondary, pilot study).
4. **The standard is qualitative.** EC1583 demands clarity, intention and
   breath support but fixes no number. Any number we set is a channel decision
   and an ear test, not a norm (official, by absence).

## Limits of this evidence

One reader, one language (French), audiobook rather than documentary
voice-over; Rodero is a pilot. The range is a *defensible bracket*, not a law.
The operator's ear decides the default inside it.

## Decision

`retention.cta.gap_ms`: schema range **1000–2800** (was 0–5000), default stays
**1200** — inside the bracket, one breath. A longer, two-breath CTA is a channel
choice up to 2800. The retention agent treats the silence as a narrator's
breath, not a gap to be minimised or padded.

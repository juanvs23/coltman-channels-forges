# google-flow-style-probe

Manual exploratory probe (2026-12-19): 10 image generations via gflow (Google Flow / Nano Banana) using 10 catalog styles, same subject, to compare style fit and measure time/quota behavior. Not a deterministic CI test.

- Tool: `tools/gflow/run.sh` (gflow-cli 0.120.0)
- Model: nano2, aspect 16:9, count 1
- Subject: hooded medieval chronicler by candlelight (14th c.), no text/watermark
- Styles: dark-fantasy-animated, noir-photo, sepia-documentary, gothic-ink-wash, anime, charcoal, realistic, american-comic, nocturnal-blue, hard-shadows
- Evidence: `evidence/` (gitignored outputs + run log)

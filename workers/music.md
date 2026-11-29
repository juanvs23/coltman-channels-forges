# music — the bed

**Tool:** `/mnt/1TB/IA/ACE-Step` · API on port 8011, `POST /release_task`

**The cycle:** exclusive. Measured peak ~5,5 GB. It shares the card with the
HTML render (which costs ~0) and with nothing else —music plus images is a
measured OOM.

**The budget:** the tier allows 480 s per job with the LM. A 15-minute piece is
two jobs.

**The mood is a name.** `narrative.moods` resolves to `catalogs/music/<mood>.yaml`
—`energy`, `valence`, `tempo`—which are rules, not a prompt.

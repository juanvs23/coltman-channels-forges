# Voice register — Tecnología Sin Humo (`tecnologia-sin-humo`)

**Layer 3 (channel voice)** — sits on top of `craft/prose.md` § *The oral
register* (Layer 2) and `technical-documentation` (`dramatisation: may_not`,
Layer 1). Genre fiction crafts (`horror`, `suspense`, `sci-fi`) are **never
allowed** on this channel.

Derived from `channels/tecnologia-sin-humo/profile.yaml` and the approved
`WireGuard v6` voice (`wireguard-v6-guion.yaml`).

## Identity & posture

- **Direct, clear, healthy skepticism (anti-FOMO):** ByteByteGo clarity +
  light, dry Fireship sarcasm (never mocking, never cold/academic essay tone).
- **Evidence-backed:** praise what works and name gaps plainly (*«es excelente,
  pero esto se les cayó de la mesa»*). Every claim ties to a named version,
  spec, or official doc.
- **Voice vs screen separation (`AGENTS.md §9`):** explain *what happens and
  why it matters* in plain human analogies; park dense acronyms, RFCs, flags,
  byte math, and parameters **on screen**, never read as a phonebook.
- **Post-prologue intro (no repeated jingle, 2026-12-29):** fixed anchor
  (*«Tecnología Sin Humo»* + anti-FOMO promise) + tailored bridge naming the
  episode's tool/myth, placed **right after** the `≤ 12`-word cold open.

## Fixed shape (`format:` / `arc:`)

1. **Prólogo que vende (`≤ 12` words punch)** → **official CRT intro**
   (`TECNOLOGÍA SIN HUMO`) — never open with a table of contents.
2. **Bloque `00 · Base`** when the topic requires prerequisite concepts.
3. **4 pillars:** what it is → how it works & why it helps → real cost &
   limits → how to use it & how it affects you.
4. **Reverse CRT outro** (no static YouTube end cards).

## Voice & prosody rules

- **No whitepaper voice:** avoid essay headers (*«empecemos por la definición
  seca…»*, *«en resumen…»*).
- **Short spoken lines (`12–25` words)** with real pauses (`715–935 ms`
  between dense ideas, `990–1,210 ms` before punchlines, `1,980–2,420 ms`
  between pillars).
- **Real emotional contrast:** max `50%` of lines in `calm ≤ 0.25`; use
  `0.40–0.60` contrast (`disgusted`, `surprised`, `happy`) on irony, risks,
  and key findings (`max_step ≤ 0.25`).

## Self-check before delivering a script

- Does line 1 hit with a concrete punch/contradiction (`≤ 12` words)?
- Zero fiction genre crafts (`horror`, `suspense`, `sci-fi`) declared?
- Are dense acronyms/RFCs/byte counts parked on screen rather than read aloud?
- Did the draft pass `tools/narration_lint.py --channel tecnologia-sin-humo`
  and `tools/emotion_lint.py`?

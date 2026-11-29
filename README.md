# channel-studio

**The taste is the asset. The tools are sockets.**

This project holds what makes a channel sound like itself —its voice, its
styles, its crafts— and hands it out on request. It never calls a model, never
renders, never decides.

```
python3 tools/validate.py pasado-oscuro   # every NAME resolves
python3 tools/brief.py pasado-oscuro      # the plan an agent can hold
python3 tools/load.py oficio storytelling # the one door
```

- **`channels/`** — a channel is data: one directory, one YAML.
- **`catalogs/`** — 17 styles, 5 voices, deliveries, directions, structures,
  music, transitions. Rules and prompts, kept apart on purpose.
- **`agents/`** — the five crafts, as files behind the door. Never installed.
- **`tools/`** — validate, brief, load. Three small programs, no models.
- **`workers/`** — how to call the tools that already exist.

Read `AGENTS.md` before anything else. It is the law, and its first rule is
that nothing here loads until it is asked for.

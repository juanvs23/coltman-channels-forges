# Channels

A channel is a **directory** with a `profile.yaml` inside it. Nothing else is
required, and no Python change is allowed to create one (contract 1, L1).

```
channels/
  profile.guide.yaml   A GUIDE, NOT A CHANNEL: a worked example of a complete
                       profile. Its values are illustrative; no run reads it.
  <id>/
    profile.yaml       THE CHANNEL. This, and only this, is a channel.
```

## Create a channel

1. `mkdir channels/<id>` — lowercase, kebab-case, equal to `profile.id`.
2. Copy `profile.guide.yaml` into it as `profile.yaml` and change the **values**,
   never the key structure.
3. Write every prose value in the language declared by `language:`.
4. Validate:

```bash
uv run python -m network.tools.validate_profile channels/<id>/profile.yaml
```

An unknown key fails validation. It would claim a reader the network does not
have; declare the reader first (contract 1, L2).

## Why the guide is a file and a channel is a directory

Because the law says so, and the difference is load-bearing: the network
discovers channels by reading directories, so a loose file at the root of
`channels/` cannot be mistaken for one — and renaming it `profile.guide.yaml`
instead of `profile.example.yaml` makes that impossible to misread. The guide's
values demonstrate the shape; they are not a house style.

## What belongs in a profile

- Everything the channel *is*: voice, look, narrative taste, niche, schedule.
- Names that resolve in a catalog, never recipes.
- Numbers the channel has measured or deliberately chosen.

## What never belongs in a profile

- Secrets, credentials, tokens, API keys.
- Prompt bodies. Craft lives in the agent's `SKILL.md`.
- Content for one specific video. That is the brief, not the channel.

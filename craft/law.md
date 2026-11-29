# The feedback route — how a channel learns

The channel is data, and today it is data that never changes. `analyst` reads
what the platform measured and names one lever; without this file that reading
dies in a `feedback.json` nobody acts on. This is the route that closes it.

## The route

```
episode published
   ↓
analyst reads the numbers        → feedback.json: ONE lever, ONE experiment
   ↓
the operator decides             → take it, or leave it. Never automatic.
   ↓
the channel's profile changes    → a dated, reasoned edit to channels/<id>/
   ↓
validate must still pass         → a taste change is not a licence to break a name
```

## The three gates on the route

**1. The operator decides.** An `analyst` finding is a lever and an experiment,
never an instruction. No profile change happens because a metric moved. The
change happens because a human agreed.

**2. One change, one reason, one date.** A profile edit that closes a feedback
loop records: the `feedback.json` it answers, the lever it moved, the value
before and after, and the date. A profile with no history is a profile nobody
can learn from —including its author.

**3. `validate` must still pass.** Changing taste is free; breaking a name is
not. If a new style is not in `catalods/styles/`, the channel does not name it.
A taste change that fails validation is reverted, not patched.

## What a channel may learn, and what it may not

| May change by feedback | May never change by feedback |
| --- | --- |
| `image.default_style`, `styles_available` | `language` —one channel, one language |
| `narrator.delivery` —the stop, not the voice | `structure.kind`, `structure.template` |
| `narrative.tone`, `act_arc` prose | the content laws (`representation`, `brand_limits`) |
| `retention.max_revisions`, `open_loops_min` | `research.profile` —rigor is not a taste |
| `seo.keyword_lexicon`, `intents` | `publication.schedule` —operational, not creative |

The left column is what the audience responds to. The right column is what the
channel *is*; moving it to chase a number makes a different channel with the
same name, which is the failure this project exists to prevent.

## The floor

A channel does not change on fewer than **three** episodes of evidence, unless
the experiment is a revert of a change the same route made. Three episodes is
not a trend; it is the smallest number that catches a mistake.

## What is not here yet

No tool writes this route. The profile edit is still a human edit, and that is
deliberate: a channel that changes itself from a metric is a channel that
optimises into noise. The tool that belongs here is the one that *records* the
route —the dated history— not the one that takes the decision.

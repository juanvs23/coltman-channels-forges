"""channels narration_lint — the breathing and hook guards, as code.

Usage:
    python3 tools/narration_lint.py <segmented.yaml> [--ceiling 22] [--long-line 12]
                                    [--plan <planning.json|writer-output.json>]
                                    [--ctas <retention.json> --script <script.json> --channel <id>]

Three checks on the segmenter's lines, each of which the crafts state and none of
which could be tested while it was only a sentence (the 2026-12-07 review):

  ceiling  a sentence of more than 22 words (craft/prose.md: "Sentence ceiling")
  breath   a line of more than 12 words with no comma, semicolon, colon or
           ellipsis inside it: the voice model reads punctuation as breathing, so
           a long line with none is read in one breath
  hook     the first two lines of the `hook` scene carry at least one claim
           (craft/scenes.md: the hook "must carry at least one fact of the brief")

With `--plan` it also checks the hooks and resolutions the writer declares in its
`planning` (craft/scenes.md, *Hooks and resolutions*): the first hook is the prologue's,
`high`, in the first scene; every hook is paid by a later resolution and every
resolution pays a hook that exists; exactly one `peak`, and never the first hook's. A
writer that owes no hook declares `"hooks": []` and is not asked for one. Whether there
is a hook per chapter is not checked: the plan carries no chapters.

With `--ctas` (which needs `--plan`, `--script` and `--channel`) it checks the CTAs
`retention` wrote against the plan, the script and the channel's `retention.cta` policy:
one end screen, last; one subscribe, right after the `peak` resolution; every keep-watching
CTA right after a resolution and never before a hook; none inside the protected first
seconds; the subscribe and the end screen within 30 s when the peak is the last scene (one
closing gesture); at most one per `keep_watching_every_min` of video and none closer than that; only
the declared kinds; each personalised to a declared hook; each with at least the profile's
silence. Times are estimated as words over `narrator.reading_rate_wpm`.

It reads YAML, prints every violation with its line number and exits. It calls no
model and judges nothing about quality: it counts what the crafts say to count
(AGENTS.md §7). The first slice of the PROSE-LINT debt (docs/roadmap.md).

Exit codes: 0 clean · 1 violations · 2 the file is unreadable.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
# the writer marks who speaks (`NARRADOR (VO):`, `PERSONAJE (id):`): a mark is not said aloud
SPEAKER_MARK = re.compile(r"(?m)^\s*(?:NARRADOR \(VO\)|PERSONAJE \([^)]*\)):\s*")


def spoken_words(narration: str) -> int:
    """The words that are said aloud: a speaker mark is not one of them."""
    return len(SPEAKER_MARK.sub("", str(narration)).split())
INNER_MARK = re.compile(r"[,;:…]")


def sentences(text: str) -> list[str]:
    return [part for part in SENTENCE_END.split(text.strip()) if part.strip()]


def lint(segmented: dict, ceiling: int = 22, long_line: int = 12) -> list[str]:
    lines = segmented.get("lines")
    if not isinstance(lines, list) or not lines:
        raise ValueError("the file has no `lines`")
    found: list[str] = []
    for number, line in enumerate(lines, 1):
        text = str(line.get("text", ""))
        for sentence in sentences(text):
            words = len(sentence.split())
            if words > ceiling:
                found.append(f"line {number}: ceiling — a sentence of {words} words (max {ceiling}): {sentence[:60]}…")
        words = len(text.split())
        if words > long_line and not INNER_MARK.search(text.rstrip(".!?… ")):
            found.append(f"line {number}: breath — {words} words and no mark inside: {text[:60]}…")
    hook = [line for line in lines if line.get("scene") == "hook"][:2]
    if hook and not any(line.get("claims") for line in hook):
        found.append("hook: none of the first two lines carries a claim")
    return found


INTENSITIES = ("high", "medium", "low")


def _scene_number(scene: object) -> int:
    match = re.fullmatch(r"s(\d+)", str(scene))
    return int(match.group(1)) if match else -1


def lint_plan(plan: dict) -> list[str]:
    """The writer's declared hooks and resolutions, checked."""
    plan = plan.get("planning", plan)
    hooks, resolutions, peak = plan.get("hooks"), plan.get("resolutions"), plan.get("peak")
    if hooks is None or resolutions is None:
        return ["plan: `hooks` and `resolutions` are not declared"]
    found: list[str] = []
    ids = [h.get("id") for h in hooks] + [r.get("id") for r in resolutions]
    if len(set(ids)) != len(ids):
        found.append("plan: an id is used twice")
    for item in [*hooks, *resolutions]:
        if item.get("intensity") not in INTENSITIES:
            found.append(f"plan: {item.get('id')} has intensity {item.get('intensity')!r}, not high, medium or low")
    if hooks:
        first = hooks[0]
        if first.get("role") != "prologue" or first.get("intensity") != "high" or _scene_number(first.get("scene")) != 1:
            found.append("plan: the first hook must be the prologue's, `high`, in scene s1")
    hook_by_id = {h.get("id"): h for h in hooks}
    for hook in hooks:
        paid = [r for r in resolutions if r.get("pays") == hook.get("id")]
        if not paid:
            found.append(f"plan: hook {hook.get('id')} is never paid by a resolution")
        elif not any(_scene_number(r.get("scene")) > _scene_number(hook.get("scene")) for r in paid):
            found.append(f"plan: no resolution of hook {hook.get('id')} comes after it")
    for resolution in resolutions:
        if resolution.get("pays") not in hook_by_id:
            found.append(f"plan: resolution {resolution.get('id')} pays {resolution.get('pays')!r}, which is no hook")
    if resolutions:
        by_id = {r.get("id"): r for r in resolutions}
        if peak not in by_id:
            found.append("plan: `peak` must name exactly one declared resolution")
        elif hooks and by_id[peak].get("pays") == hooks[0].get("id"):
            found.append("plan: the peak cannot be the first hook's resolution")
    elif peak is not None:
        found.append("plan: a `peak` with no resolutions")
    return found


def lint_ctas(ctas_doc: dict, plan: dict, script: dict, policy: dict, rate_wpm: int) -> list[str]:
    """The CTAs retention wrote, checked against the plan, the script and the policy."""
    plan = plan.get("planning", plan)
    ctas = ctas_doc.get("ctas")
    if not isinstance(ctas, list) or not ctas:
        return ["ctas: `retention` wrote none"]
    scenes = script.get("scenes") or []
    order = [s.get("id") for s in scenes]
    words, running = {}, 0
    for scene in scenes:
        running += spoken_words(scene.get("narration", ""))
        words[scene.get("id")] = running
    duration_s = running / rate_wpm * 60
    hooks = {h.get("id"): h for h in plan.get("hooks") or []}
    resolutions = {r.get("id"): r for r in plan.get("resolutions") or []}
    hook_scenes = {h.get("scene") for h in hooks.values()}
    found: list[str] = []

    offsets: dict[str, float] = {}
    added = 0.0
    for earlier in ctas:   # each CTA pushes the later ones back by its own words and its two silences
        offsets[earlier.get("id")] = added
        added += len(str(earlier.get("text", "")).split()) / rate_wpm * 60 + 2 * int(earlier.get("gap_ms", 0)) / 1000

    def at(cta: dict) -> float:
        base = duration_s if cta.get("after_scene") == "end" else words.get(cta.get("after_scene"), 0) / rate_wpm * 60
        return base + offsets.get(cta.get("id"), 0.0)

    def hooks_open_at(scene: str) -> list[str]:
        if scene not in order:
            return []
        here = order.index(scene)
        paid_at = {}
        for resolution in resolutions.values():
            if resolution.get("scene") in order:
                paid_at.setdefault(resolution.get("pays"), order.index(resolution.get("scene")))
        return [h for h, hook in hooks.items() if hook.get("scene") in order and order.index(hook.get("scene")) <= here
                and paid_at.get(h, len(order)) > here]

    def next_hook_after(scene: str) -> str | None:
        here = order.index(scene) if scene in order else -1
        later = [h for h, hook in hooks.items() if hook.get("scene") in order and order.index(hook.get("scene")) > here]
        return later[0] if later else None

    kinds = [c.get("kind") for c in ctas]
    if kinds.count("end_screen") != 1 or kinds[-1] != "end_screen":
        found.append("ctas: there must be exactly one end_screen, and it is last")
    subscribes = [c for c in ctas if c.get("kind") == "subscribe"]
    if len(subscribes) != 1:
        found.append("ctas: there must be exactly one subscribe")
    elif subscribes[0].get("after_resolution") != plan.get("peak"):
        found.append("ctas: the subscribe must come right after the peak resolution")
    if len(subscribes) == 1 and kinds.count("end_screen") == 1 and order and subscribes[0].get("after_scene") == order[-1]:
        closing = at(ctas[-1]) - at(subscribes[0])
        if closing > 30:
            found.append(f"ctas: the subscribe and the end screen are one closing gesture, {closing:.0f} s apart (maximum 30)")
    keep = [c for c in ctas if c.get("kind") == "keep_watching"]
    limit = int(duration_s / 60 // policy["keep_watching_every_min"])
    if len(keep) > min(limit, len(resolutions)):
        found.append(f"ctas: {len(keep)} keep-watching CTAs for a {duration_s / 60:.1f} min video (at most {min(limit, len(resolutions))})")
    for cta in ctas:
        name = cta.get("id")
        if cta.get("kind") not in policy["kinds"]:
            found.append(f"ctas: {name} is of kind {cta.get('kind')!r}, which the channel does not allow")
        if cta.get("kind") == "community" and not policy.get("community"):
            found.append(f"ctas: {name} is a community CTA and the channel declares no community")
        if not str(cta.get("text", "")).strip():
            found.append(f"ctas: {name} has no text")
        if int(cta.get("gap_ms", 0)) < policy["gap_ms"]:
            found.append(f"ctas: {name} has less than the channel's {policy['gap_ms']} ms of silence")
        if cta.get("kind") == "keep_watching" and cta.get("personalised_to") != next_hook_after(cta.get("after_scene")):
            found.append(f"ctas: {name} must lean on the next hook after it ({next_hook_after(cta.get('after_scene'))}), not on {cta.get('personalised_to')!r}")
        if cta.get("kind") == "subscribe" and subscribes and cta.get("personalised_to") != (resolutions.get(plan.get("peak")) or {}).get("pays"):
            found.append(f"ctas: {name} must lean on the hook the peak pays, not on {cta.get('personalised_to')!r}")
        if cta.get("kind") != "end_screen" and at(cta) < policy["protected_first_s"]:
            found.append(f"ctas: {name} falls at {at(cta):.0f} s, inside the protected first {policy['protected_first_s']} s")
    for cta in keep + subscribes:
        resolution = resolutions.get(cta.get("after_resolution"))
        name = cta.get("id")
        if resolution is None or resolution.get("scene") != cta.get("after_scene"):
            found.append(f"ctas: {name} is not placed right after a declared resolution")
            continue
        scene = resolution.get("scene")
        still_open = [h for h in hooks_open_at(scene) if h != resolution.get("pays")]
        if still_open:
            found.append(f"ctas: {name} falls while hook {still_open[0]} is still open (a resolution that shares its scene with the next hook does not qualify)")
        following = order[order.index(scene) + 1] if scene in order and order.index(scene) + 1 < len(order) else None
        if following in hook_scenes:
            found.append(f"ctas: {name} sits right before a hook (scene {following})")
    placed = sorted((at(c), c.get("id")) for c in ctas if c.get("kind") != "end_screen")
    for (t1, n1), (t2, n2) in zip(placed, placed[1:]):
        if t2 - t1 < policy["keep_watching_every_min"] * 60 and (n1 in {c.get("id") for c in keep} or n2 in {c.get("id") for c in keep}):
            found.append(f"ctas: {n1} and {n2} are {int(t2 - t1)} s apart (minimum {policy['keep_watching_every_min'] * 60} s)")
    return found


def main(argv: list[str]) -> int:
    args, ceiling, long_line, plan_path, i = [], 22, 12, None, 0
    ctas_path = script_path = channel = None
    while i < len(argv):
        if argv[i] in ("--ctas", "--script", "--channel") and i + 1 < len(argv):
            if argv[i] == "--ctas":
                ctas_path = argv[i + 1]
            elif argv[i] == "--script":
                script_path = argv[i + 1]
            else:
                channel = argv[i + 1]
            i += 2
        elif argv[i] == "--plan" and i + 1 < len(argv):
            plan_path = argv[i + 1]
            i += 2
        elif argv[i] in ("--ceiling", "--long-line") and i + 1 < len(argv):
            value = int(argv[i + 1])
            ceiling, long_line = (value, long_line) if argv[i] == "--ceiling" else (ceiling, value)
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        data = yaml.safe_load(Path(args[0]).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("the root is not a mapping")
        found = lint(data, ceiling, long_line)
        if plan_path is not None:
            found += lint_plan(json.loads(Path(plan_path).read_text(encoding="utf-8")))
        if ctas_path is not None:
            if not (plan_path and script_path and channel):
                raise ValueError("--ctas needs --plan, --script and --channel")
            profile = yaml.safe_load((Path(__file__).resolve().parents[1] / "channels" / channel / "profile.yaml").read_text(encoding="utf-8"))
            if not isinstance(profile, dict):
                raise ValueError(f"channel {channel!r} has no readable profile")
            retention = profile.get("retention")
            policy = retention.get("cta") if isinstance(retention, dict) else None
            if not isinstance(policy, dict):
                raise ValueError(f"channel {channel!r} declares no `retention.cta` policy — "
                                 "--ctas needs it; declare it or do not run --ctas for this channel")
            narrator = profile.get("narrator")
            rate = narrator.get("reading_rate_wpm") if isinstance(narrator, dict) else None
            if rate is None:
                raise ValueError(f"channel {channel!r} declares no `narrator.reading_rate_wpm` — "
                                 "--ctas needs it to estimate CTA times")
            found += lint_ctas(json.loads(Path(ctas_path).read_text(encoding="utf-8")),
                               json.loads(Path(plan_path).read_text(encoding="utf-8")),
                               json.loads(Path(script_path).read_text(encoding="utf-8")),
                               policy, rate)
    except (OSError, yaml.YAMLError, ValueError) as error:
        print(f"UNREADABLE: {error}", file=sys.stderr)
        return 2
    for item in found:
        print(item)
    by = {kind: sum(1 for f in found if f" {kind} " in f or f.startswith(kind)) for kind in ("ceiling", "breath", "hook", "plan", "ctas")}
    print(f"{len(found)} violation(s): ceiling {by['ceiling']}, breath {by['breath']}, hook {by['hook']}, plan {by['plan']}, ctas {by['ctas']}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

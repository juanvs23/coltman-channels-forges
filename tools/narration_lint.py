"""channels narration_lint — the breathing and hook guards, as code.

Usage:
    python3 tools/narration_lint.py <segmented.yaml> [--ceiling 22] [--long-line 12]
                                    [--plan <planning.json|writer-output.json>]
                                    [--channel <id>]
                                    [--ctas <retention.json> --script <script.json> --channel <id>]

Core checks on the segmenter's lines (the crafts state them; the linter counts
them):

  ceiling  a sentence of more than 22 words (craft/prose.md: "Sentence ceiling")
  breath   a line of more than 12 words with no comma, semicolon, colon or
           ellipsis inside it: the voice model reads punctuation as breathing, so
           a long line with none is read in one breath
  hook     the first two lines of the `hook` scene carry at least one claim
           (craft/scenes.md: the hook "must carry at least one fact of the brief")
  repetition  one motif restated in variants (craft/prose.md: "Say it once"):
           accent-folded, crudely stemmed content words —stopwords, numeral
           words, digits and proper names excluded— where a pair of stems
           shares at least max(4, sentences/12) sentences, or an ordered
           content phrase (identical stems excluded) repeats at least
           max(3, sentences/14) times. Lexical, not semantic: it counts
           word-forms sharing sentences, never meanings

With `--plan` it also checks the hooks and resolutions the writer declares in its
`planning` (craft/scenes.md, *Hooks and resolutions*): the first hook is the prologue's,
`high`, in the first scene; every hook is paid by a later resolution and every
resolution pays a hook that exists; exactly one `peak`, and never the first hook's. A
writer that owes no hook declares `"hooks": []` and is not asked for one. Whether there
is a hook per chapter is not checked: the plan carries no chapters.

With `--channel <id>` it also checks the chapter-length floor the channel
declares (`seo.chapter_floor_min`, operator rule 2026-12-15): the estimated
duration —the segmenter's own formula, speech words over
`narrator.articulation_wpm` plus the sum of `pause_after_ms`, or, where the
voice was never measured, words over the global `narrator.reading_rate_wpm`
silences included— must not land below the floor. An under-floor chapter is
refused with the estimate shown; a channel that declares no floor is not
checked and no figure is invented. Test-scale proof pieces therefore fail
this check on a floor-declaring channel by design: they are not chapters.

With `--channel <id>` it also checks the script's global pace (words/min,
silences included) against the delivery band of `narrator.delivery`. The band
comes from the delivery's `pace` token (calibrated in code, anchored to own/reference
measurements: Pasado Oscuro global ~140 wpm, reference MP3 ~140 wpm;
slow 62-126, measured 126-160, brisk 160-185 wpm). When the delivery is
declared but its pace/rate cannot be resolved, the check reports a violation.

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

import itertools
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

import yaml

SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
# the writer marks who speaks (`NARRADOR (VO):`, `PERSONAJE (id):`, `CONTRAPARTE (id):`): a mark is not said aloud
SPEAKER_MARK = re.compile(r"(?m)^\s*(?:NARRADOR \(VO\)|PERSONAJE \([^)]*\)|CONTRAPARTE \([^)]*\)):\s*")


def scene_text(scene: dict) -> str:
    """Return spoken text from either `scene.narration` or `facts-dual-writer` `scene.turns[]`."""
    turns = scene.get("turns")
    if isinstance(turns, list) and turns:
        return "\n".join(str(t.get("text", "")) for t in turns if isinstance(t, dict))
    return str(scene.get("narration", ""))


def spoken_words(narration: str) -> int:
    """The words that are said aloud: a speaker mark is not one of them."""
    return len(SPEAKER_MARK.sub("", str(narration)).split())
INNER_MARK = re.compile(r"[,;:…]")


def sentences(text: str) -> list[str]:
    return [part for part in SENTENCE_END.split(text.strip()) if part.strip()]


# The repetition guard's closed classes, in folded form. STOPWORDS are Spanish
# function words only (articles, prepositions, conjunctions, pronouns,
# demonstratives, possessives, auxiliaries haber/ser/estar and quantifier
# determiners); NUMERAL_WORDS are cardinals and ordinals as words. "mismo/a"
# is deliberately not a stopword: "the same hand" is a claim, not glue.
STOPWORDS = frozenset("""
de del la el los las un una unos unas en y o u a ante bajo cabe con contra desde
durante entre hacia hasta mediante para por segun sin sobre tras excepto salvo como
se que quien quienes cual cuales cuanto cuanta cuantos cuantas cuyo cuya donde
cuando porque pues aunque mientras si
yo tu ella nosotros nosotras vosotros vosotras ellos ellas me te nos os le les lo
mi mis tu tus su sus nuestro nuestra nuestros nuestras vuestro vuestra vuestros
vuestras este esta esto estos estas ese esa eso esos esas aquel aquella aquello
aquellos aquellas
he has ha hemos haber habia habian haya hayan hay habido habiendo
soy eres era eras eramos eran fui fue fueron sea sean ser siendo es son estoy
estas estaba estabais estaban estar estando
cada ningun ninguna ninguno todo toda todos todas algun alguna algunos algunas
otro otra otros otras tal tales
ya tambien tampoco nunca jamas aun todavia apenas casi muy tan asi no ni mas
""".split())

NUMERAL_WORDS = frozenset("""
uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce
quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos
veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho
veintinueve treinta cuarenta cincuenta sesenta setenta ochenta noventa cien
ciento doscientos doscientas trescientos trescientas cuatrocientos cuatrocientas
quinientos quinientas seiscientos seiscientas setecientos setecientas
ochocientos ochocientas novecientos novecientas mil millon millones
primero primera segundo segunda tercero tercera cuarto cuarta quinto quinta
sexto sexta septimo septima octavo octava noveno novena decimo decima doble
triple
""".split())

WORD_TOKEN = re.compile(r"[^\W\d_]+|\d+")


def _fold(word: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", word.lower())
                   if unicodedata.category(ch) != "Mn")


def _stem(folded: str) -> str:
    """A crude suffix stem, defined here and not a lemmatiser: strip a plural
    -es/-s, then a final -a/-e/-o, so vista/visto and oído/oídas collapse."""
    if len(folded) > 4 and folded.endswith("es"):
        folded = folded[:-2]
    elif len(folded) > 3 and folded.endswith("s"):
        folded = folded[:-1]
    if len(folded) > 3 and folded[-1] in "aeo":
        folded = folded[:-1]
    return folded


def _repetition_violations(lines: list) -> list[str]:
    """One motif restated in variants, counted lexically (see module docstring)."""
    entries: list[tuple[int, str]] = []
    for number, line in enumerate(lines, 1):
        text = SPEAKER_MARK.sub("", str(line.get("text", "")))
        entries.extend((number, sentence) for sentence in sentences(text))
    if not entries:
        return []
    tokenised = [(number, WORD_TOKEN.findall(sentence)) for number, sentence in entries]
    proper = {_stem(_fold(word)) for _, words in tokenised for word in words[1:]
              if word[:1].isupper() and word.isalpha()}
    pair_hits: dict[tuple[str, str], list[tuple[int, int]]] = {}
    pair_example: dict[tuple[str, str], tuple[str, str]] = {}
    phrase_hits: dict[tuple[str, str], list[int]] = {}
    phrase_example: dict[tuple[str, str], tuple[str, str]] = {}
    for index, (number, words) in enumerate(tokenised):
        content: list[tuple[str, str]] = []
        for word in words:
            if word.isdigit():
                continue
            folded = _fold(word)
            stem = _stem(folded)
            if folded in STOPWORDS or folded in NUMERAL_WORDS or stem in proper:
                continue
            content.append((stem, word))
        stems = [stem for stem, _ in content]
        for pair in itertools.combinations(sorted(set(stems)), 2):
            pair_hits.setdefault(pair, []).append((index, number))
            pair_example.setdefault(pair, (next(w for s, w in content if s == pair[0]),
                                           next(w for s, w in content if s == pair[1])))
        for (first, first_word), (second, second_word) in zip(content, content[1:]):
            if first == second:  # "aldea por aldea": a distributive, not a variant
                continue
            phrase_hits.setdefault((first, second), []).append(number)
            phrase_example.setdefault((first, second), (first_word, second_word))
    total = len(entries)
    pair_threshold = max(4, math.ceil(total / 12))
    phrase_threshold = max(3, math.ceil(total / 14))
    found: list[str] = []
    flagged_pairs: set[tuple[str, str]] = set()
    for pair, hits in sorted(pair_hits.items(), key=lambda item: (-len(item[1]), item[0])):
        if len(hits) < pair_threshold:
            continue
        flagged_pairs.add(pair)
        line_nos = ", ".join(str(n) for n in sorted({number for _, number in hits}))
        first, second = pair_example[pair]
        found.append(f"lines {line_nos}: repetition — «{first}» / «{second}» share {len(hits)} "
                     f"sentences (threshold {pair_threshold}): state the distinction once, "
                     "plainly, then refer or be silent")
    for phrase, hits in sorted(phrase_hits.items(), key=lambda item: (-len(item[1]), item[0])):
        if len(hits) < phrase_threshold or tuple(sorted(phrase)) in flagged_pairs:
            continue
        line_nos = ", ".join(str(n) for n in sorted(set(hits)))
        first, second = phrase_example[phrase]
        found.append(f"lines {line_nos}: repetition — «{first} {second}» repeats {len(hits)} "
                     f"times (threshold {phrase_threshold}): state it once, then refer "
                     "plainly or be silent")
    return found


# Global pace bands per delivery pace token (words/min, silences included).
# References (no exaggerated speed):
# - Own measurement (Pasado Oscuro / IndexTTS-2.5): declared global 140 wpm,
#   delivered ~132-139 wpm; articulation 152 wpm (groups 146-165). (profile.yaml, locutor-norms.md)
# - Reference MP3 (competitor/reference): global ~140 wpm, articulation ~179 wpm. (locutor-norms.md)
# - Wainschenker 2001 (Rioplatense) sanity bands: slow 62-126, normal 126-179, fast 179-241.
# Bands are conservative: measured is anchored around our own 140 wpm and capped below "fast".
DEFAULT_DELIVERY_PACE_BANDS_WPM: dict[str, tuple[int, int]] = {
    "slow": (62, 126),
    "measured": (126, 160),
    "brisk": (160, 185),
}
DEFAULT_SCENE_MAX_GLOBAL_WPM = 185
# Backward-compat names used by tests/code.
DELIVERY_PACE_BANDS_WPM = DEFAULT_DELIVERY_PACE_BANDS_WPM
SCENE_MAX_GLOBAL_WPM = DEFAULT_SCENE_MAX_GLOBAL_WPM


def resolve_pace_band(narrator: dict | None) -> tuple[dict[str, tuple[int, int]], int]:
    """Resolve per-channel pace bands from narrator config, falling back to defaults."""
    bands = dict(DEFAULT_DELIVERY_PACE_BANDS_WPM)
    scene_max = DEFAULT_SCENE_MAX_GLOBAL_WPM
    pace_band = narrator.get("pace_band") if isinstance(narrator, dict) else None
    if not isinstance(pace_band, dict):
        return bands, scene_max
    for key in ("slow", "measured", "brisk"):
        value = pace_band.get(key)
        if (isinstance(value, list) and len(value) == 2
                and all(isinstance(n, int) and not isinstance(n, bool) for n in value)):
            bands[key] = (int(value[0]), int(value[1]))
    scene_max_value = pace_band.get("scene_max_wpm")
    if isinstance(scene_max_value, int) and not isinstance(scene_max_value, bool):
        scene_max = scene_max_value
    return bands, scene_max


def estimate_duration_s(lines: list, articulation_wpm: int | None = None,
                        reading_rate_wpm: int | None = None) -> tuple[float, str]:
    """A chapter's estimated duration in seconds, and the basis it was figured on.

    The segmenter's formula first (agents/segmenter): speech words —speaker
    marks excluded, exactly as everywhere here— at the voice's measured
    articulation rate, plus the sum of the authored `pause_after_ms`
    silences. Only a voice never measured falls back to the global reading
    rate (silences already inside it, so the pauses are not added a second
    time). With neither rate there is no honest estimate and this raises.
    """
    words = sum(spoken_words(str(line.get("text", ""))) for line in lines)
    if articulation_wpm:
        pauses_ms = sum(line.get("pause_after_ms") or 0 for line in lines
                        if isinstance(line.get("pause_after_ms"), int)
                        and not isinstance(line.get("pause_after_ms"), bool))
        speech_s = words / articulation_wpm * 60
        return speech_s + pauses_ms / 1000, (
            f"{words} speech words at {articulation_wpm} wpm articulation "
            f"({speech_s:.1f} s) + {pauses_ms / 1000:.1f} s of authored pauses")
    if reading_rate_wpm:
        return words / reading_rate_wpm * 60, (
            f"{words} speech words at the {reading_rate_wpm} wpm global reading rate, silences included")
    raise ValueError("no articulation or reading rate to estimate a duration from")


def global_wpm(lines: list, articulation_wpm: int | None = None,
               reading_rate_wpm: int | None = None) -> tuple[float, str]:
    """Global pace of the finished piece in words/min, silences included."""
    words = sum(spoken_words(str(line.get("text", ""))) for line in lines)
    estimated_s, basis = estimate_duration_s(lines, articulation_wpm, reading_rate_wpm)
    if estimated_s <= 0:
        raise ValueError("estimated duration is not positive")
    return words / (estimated_s / 60), basis


def lint_delivery_band(lines: list, pace_token: str | None, articulation_wpm: int | None = None,
                       reading_rate_wpm: int | None = None,
                       bands: dict[str, tuple[int, int]] | None = None) -> list[str]:
    """The script's global rate must fall within the delivery pace band."""
    if not pace_token:
        return ["pace: no delivery pace token declared to check the global rate band against"]
    bands = bands or DELIVERY_PACE_BANDS_WPM
    band = bands.get(str(pace_token))
    if band is None:
        return [f"pace: delivery pace token {pace_token!r} has no calibrated global-rate band"]
    try:
        observed, basis = global_wpm(lines, articulation_wpm, reading_rate_wpm)
    except ValueError as error:
        return [f"pace: cannot estimate global rate for delivery band check ({error})"]
    low, high = band
    if observed < low or observed > high:
        return [f"pace: global rate {observed:.1f} wpm is outside the {pace_token!r} delivery band "
                f"{low}-{high} wpm ({basis})"]
    return []


# Local (per-scene) exaggerated-speed ceiling. Own/reference measurements: ~132-140 wpm global.
# Above 185 wpm is "fast" by Wainschenker and exaggerated for this project's narration.
SCENE_MAX_GLOBAL_WPM = DEFAULT_SCENE_MAX_GLOBAL_WPM


def lint_scene_pace(lines: list, articulation_wpm: int | None = None,
                    reading_rate_wpm: int | None = None,
                    scene_max_wpm: int | None = None) -> list[str]:
    """Per-scene local pace guard: flag exaggerated speed moments."""
    limit = SCENE_MAX_GLOBAL_WPM if scene_max_wpm is None else scene_max_wpm
    by_scene: dict[str, list] = {}
    for line in lines:
        scene = str(line.get("scene") or "(none)")
        by_scene.setdefault(scene, []).append(line)
    found: list[str] = []
    for scene, scene_lines in by_scene.items():
        try:
            observed, basis = global_wpm(scene_lines, articulation_wpm, reading_rate_wpm)
        except ValueError:
            continue
        if observed > limit:
            found.append(f"pace: scene {scene!r} local rate {observed:.1f} wpm exceeds exaggerated-speed ceiling "
                         f"{limit} wpm ({basis})")
    return found



def lint_floor(lines: list, floor_min, articulation_wpm: int | None = None,
               reading_rate_wpm: int | None = None) -> list[str]:
    """The chapter-length floor (`seo.chapter_floor_min`): under it is refused."""
    try:
        floor_s = float(floor_min) * 60
    except (TypeError, ValueError):
        return [f"floor: `chapter_floor_min` {floor_min!r} is not a number of minutes"]
    try:
        estimated_s, basis = estimate_duration_s(lines, articulation_wpm, reading_rate_wpm)
    except ValueError:
        return [f"floor: the chapter floor is {floor_min:g} min but no rate is declared to estimate against it"]
    if estimated_s < floor_s:
        return [f"floor: estimated duration {estimated_s / 60:.1f} min is below the chapter floor "
                f"{floor_min:g} min ({basis}) — a chapter this channel declares "
                "must be written to the SEO target, not delivered at test scale"]
    return []


def lint(segmented: dict, ceiling: int = 22, long_line: int = 12,
         floor_min=None, articulation_wpm: int | None = None,
         reading_rate_wpm: int | None = None) -> list[str]:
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
    found += _repetition_violations(lines)
    found += _connector_violations(lines)
    if floor_min is not None:
        found += lint_floor(lines, floor_min, articulation_wpm, reading_rate_wpm)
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
        running += spoken_words(scene_text(scene))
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


GENRE_CRAFTS = ("horror", "suspense", "sci-fi", "fantasy")
NONFICTION_CRAFTS = ("explainer", "analysis")
ALL_CRAFTS = GENRE_CRAFTS + NONFICTION_CRAFTS
FICTION_LENSES = ("hitchcock", "poe", "king", "jackson", "lovecraft", "chiang", "leguin", "serling", "sanderson", "tolkien", "martin", "scovell", "highsmith", "vandine")
NONFICTION_LENSES = ("mcphee", "feynman", "talese", "capote")
ALL_LENSES = FICTION_LENSES + NONFICTION_LENSES
FORBIDDEN_AI_CONNECTORS = (
    "sin embargo", "no obstante", "por lo tanto", "por consiguiente",
    "asimismo", "cabe señalar", "por otro lado", "en conclusión",
    "en resumen", "en primer lugar",
)
_CONNECTOR_RE = re.compile(
    r"\b(" + "|".join(re.escape(c) for c in FORBIDDEN_AI_CONNECTORS) + r")\b",
    re.IGNORECASE,
)


def _connector_violations(lines: list) -> list[str]:
    found: list[str] = []
    for number, line in enumerate(lines, 1):
        text = str(line.get("text", ""))
        for match in _CONNECTOR_RE.finditer(text):
            found.append(f"connector: line {number} uses written/AI connector {match.group(0)!r} (replace with oral link)")
    return found


HORROR_CLICHES = (
    "sudor frío", "sangre helada", "se le heló", "tinieblas",
    "oscuridad absoluta", "silencio sepulcral", "silencio absoluto",
    "escalofrío", "heló la sangre", "corazón se detuvo", "noche eterna",
    "puro terror", "terror puro", "invierno en el pecho",
    "abrazo de la muerte", "sombra acecha",
)


def lint_crafts(data: dict, crafts: list[str], regime: str | None = None) -> list[str]:
    """Validate opt-in genre/mode crafts against the channel regime, cap, and cheap text checks."""
    found: list[str] = []
    if not crafts:
        return found
    if len(crafts) > 3:
        found.append(f"crafts: {len(crafts)} crafts declared (max 3; order is primary -> modifiers)")
    dramatisation = None
    if regime:
        regime_path = Path(__file__).resolve().parents[1] / "catalogs" / "research" / f"{regime}.yaml"
        if regime_path.is_file():
            doc = yaml.safe_load(regime_path.read_text(encoding="utf-8"))
            if isinstance(doc, dict):
                dramatisation = doc.get("dramatisation")
    for name in crafts:
        if name not in ALL_CRAFTS:
            found.append(f"crafts: unknown craft {name!r} (expected one of {', '.join(ALL_CRAFTS)})")
            continue
        if name in GENRE_CRAFTS and dramatisation is not None and dramatisation != "may":
            found.append(f"crafts: {name!r} is not allowed on regime {regime!r} (dramatisation: {dramatisation})")
    if "horror" in crafts:
        lines = data.get("lines") if isinstance(data.get("lines"), list) else []
        full_text = " ".join(str(ln.get("text", "")) for ln in lines if isinstance(ln, dict)).lower()
        words = max(1, len(re.findall(r"\b[\wáéíóúüñÁÉÍÓÚÜÑ]+\b", full_text)))
        cliche_hits = {c: full_text.count(c) for c in HORROR_CLICHES if c in full_text}
        total = sum(cliche_hits.values())
        per_1k = total / words * 1000.0
        if per_1k > 2.0:
            detail = ", ".join(f"{k!r}×{v}" for k, v in sorted(cliche_hits.items()))
            found.append(f"crafts: horror cliché density {per_1k:.2f}/1k exceeds 2.00/1k ({detail})")
    return found


def lint_lenses(lenses: list[str], regime: str | None = None) -> list[str]:
    """Validate opt-in author lenses against the channel regime and cap."""
    found: list[str] = []
    if not lenses:
        return found
    if len(lenses) > 3:
        found.append(f"crafts: {len(lenses)} lenses declared (max 3; order is primary -> modifiers)")
    dramatisation = None
    if regime:
        regime_path = Path(__file__).resolve().parents[1] / "catalogs" / "research" / f"{regime}.yaml"
        if regime_path.is_file():
            doc = yaml.safe_load(regime_path.read_text(encoding="utf-8"))
            if isinstance(doc, dict):
                dramatisation = doc.get("dramatisation")
    for name in lenses:
        if name not in ALL_LENSES:
            found.append(f"crafts: unknown lens {name!r} (expected one of {', '.join(ALL_LENSES)})")
            continue
        if name in FICTION_LENSES and dramatisation is not None and dramatisation != "may":
            found.append(f"crafts: lens {name!r} is not allowed on regime {regime!r} (dramatisation: {dramatisation})")
    return found


def main(argv: list[str]) -> int:
    args, ceiling, long_line, plan_path, i = [], 22, 12, None, 0
    ctas_path = script_path = channel = crafts_arg = lenses_arg = None
    while i < len(argv):
        if argv[i] in ("--ctas", "--script", "--channel", "--crafts", "--lenses") and i + 1 < len(argv):
            if argv[i] == "--ctas":
                ctas_path = argv[i + 1]
            elif argv[i] == "--script":
                script_path = argv[i + 1]
            elif argv[i] == "--crafts":
                crafts_arg = argv[i + 1]
            elif argv[i] == "--lenses":
                lenses_arg = argv[i + 1]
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
        regime_name = None
        if channel is not None:
            profile = yaml.safe_load((Path(__file__).resolve().parents[1] / "channels" / channel / "profile.yaml").read_text(encoding="utf-8"))
            if not isinstance(profile, dict):
                raise ValueError(f"channel {channel!r} has no readable profile")
            research = profile.get("research") if isinstance(profile.get("research"), dict) else {}
            regime_name = research.get("profile") if isinstance(research.get("profile"), str) else None
            seo = profile.get("seo") if isinstance(profile.get("seo"), dict) else {}
            narrator = profile.get("narrator") if isinstance(profile.get("narrator"), dict) else {}
            if seo.get("chapter_floor_min") is not None:
                found += lint_floor(data["lines"], seo["chapter_floor_min"],
                                    narrator.get("articulation_wpm"),
                                    narrator.get("reading_rate_wpm"))
            delivery_name = narrator.get("delivery")
            if isinstance(delivery_name, str) and delivery_name:
                delivery_path = Path(__file__).resolve().parents[1] / "catalogs" / "deliveries" / f"{delivery_name}.yaml"
                if not delivery_path.is_file():
                    found.append(f"pace: narrator.delivery {delivery_name!r} has no delivery catalog to resolve its pace")
                else:
                    delivery = yaml.safe_load(delivery_path.read_text(encoding="utf-8"))
                    pace_token = delivery.get("pace") if isinstance(delivery, dict) else None
                    bands, scene_max = resolve_pace_band(narrator)
                    found += lint_delivery_band(data["lines"], pace_token,
                                                narrator.get("articulation_wpm"),
                                                narrator.get("reading_rate_wpm"),
                                                bands=bands)
                    found += lint_scene_pace(data["lines"],
                                             narrator.get("articulation_wpm"),
                                             narrator.get("reading_rate_wpm"),
                                             scene_max_wpm=scene_max)
        active_crafts: list[str] = []
        if crafts_arg is not None:
            active_crafts = [c.strip() for c in crafts_arg.split(",") if c.strip()]
        elif isinstance(data.get("crafts"), list):
            active_crafts = [str(c).strip() for c in data["crafts"] if str(c).strip()]
        if active_crafts:
            found += lint_crafts(data, active_crafts, regime_name)
        active_lenses: list[str] = []
        if lenses_arg is not None:
            active_lenses = [l.strip() for l in lenses_arg.split(",") if l.strip()]
        elif isinstance(data.get("lenses"), list):
            active_lenses = [str(l).strip() for l in data["lenses"] if str(l).strip()]
        if active_lenses:
            found += lint_lenses(active_lenses, regime_name)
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
    by = {kind: sum(1 for f in found if f" {kind} " in f or f.startswith(kind)) for kind in ("ceiling", "breath", "hook", "plan", "ctas", "repetition", "connector", "floor", "pace", "crafts")}
    print(f"{len(found)} violation(s): ceiling {by['ceiling']}, breath {by['breath']}, hook {by['hook']}, plan {by['plan']}, ctas {by['ctas']}, repetition {by['repetition']}, connector {by['connector']}, floor {by['floor']}, pace {by['pace']}, crafts {by['crafts']}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

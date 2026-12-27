"""The crafts as valid Agent Skills — validated, never installed (AGENTS.md §1).

Run: python3 -m unittest discover -s tests

Four checks, one per way a craft can quietly stop working for a driver:
the frontmatter a harness reads, the four sections every craft owes, the
references a craft makes, and whether anything ever calls it.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
AGENTS = sorted(p for p in (ROOT / "agents").iterdir() if p.is_dir())

# Crafts that no flow runs, and why. A craft outside every flow must be named
# here with its reason; an unexplained orphan fails.
OUTSIDE_FLOW = {
    "analyst": "runs after publication, on measured performance — no regime stage",
    "facts-dual-writer": "alternate dual-voice curious-facts writer selected by channel format (e.g. dato-a-dato) without altering single-voice channels",
}

REQUIRED_SECTIONS = ("Identity", "World", "Output", "Guard")
DESCRIPTION_LIMIT = 1024  # the Agent Skills format's own ceiling


def read(agent: Path) -> tuple[dict, str]:
    text = (agent / "SKILL.md").read_text(encoding="utf-8")
    _, front, body = text.split("---", 2)
    return yaml.safe_load(front), body


def flow_actors() -> set[str]:
    actors: set[str] = set()
    for path in [*(ROOT / "flows" / "regimes").glob("*.yaml"), ROOT / "flows" / "tail.yaml"]:
        actors |= set(re.findall(r"oficio:([a-z-]+)", path.read_text(encoding="utf-8")))
    return actors


class TheFrontmatterCase(unittest.TestCase):
    def test_every_craft_declares_what_a_harness_reads(self) -> None:
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                front, _ = read(agent)
                self.assertEqual(front.get("name"), agent.name, "name must equal the directory")
                description = front.get("description", "")
                self.assertTrue(description.strip(), "description is empty")
                self.assertLessEqual(len(description), DESCRIPTION_LIMIT)
                meta = front.get("metadata") or {}
                for key in ("domain", "status", "contract"):
                    self.assertIn(key, meta, f"metadata.{key} missing")


class TheSectionsCase(unittest.TestCase):
    def test_every_craft_owes_identity_world_output_and_guard(self) -> None:
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                _, body = read(agent)
                headings = set(re.findall(r"^## (.+?)\s*$", body, flags=re.M))
                for section in REQUIRED_SECTIONS:
                    self.assertIn(section, headings, f"{agent.name} has no '## {section}'")


class TheReferencesCase(unittest.TestCase):
    def test_every_referenced_craft_and_doc_exists(self) -> None:
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                _, body = read(agent)
                for ref in set(re.findall(r"`?((?:craft|docs)/[a-z-]+\.md)`?", body)):
                    self.assertTrue((ROOT / ref).is_file(), f"{agent.name} cites missing {ref}")


class TheHandoffCase(unittest.TestCase):
    """Defects found reading the stages against each other (2026-12-07). Each is
    a contradiction between two crafts, not a style: one stage promised what
    another never produced."""

    def test_the_cta_is_authored_and_placed_by_retention(self) -> None:
        # the operator's design (2026-12-08): retention reads the finished script and
        # writes the CTA phrases and places them; the writer owns the literary hook, not
        # the CTA. On 2026-12-07 the segmenter was changed to say the writer authors it
        # (five documents against one, without asking); that was reverted.
        body = read(ROOT / "agents" / "segmenter")[1]
        self.assertIn("placed_by: retention", body)
        self.assertNotIn("placed_by: writer", body)
        self.assertNotIn("CTA is the writer's", body)
        self.assertIn("retention's text", body)

    def test_upload_takes_the_video_from_the_stage_that_makes_it(self) -> None:
        _, body = read(ROOT / "agents" / "upload")
        self.assertIn("render_manifest", body)
        self.assertNotIn("the media file path", body)

    def test_no_craft_says_the_voice_ignores_punctuation(self) -> None:
        # measured 2026-12-07: a comma or a full stop is a pause of about 0.3 s.
        # Two instructions claimed the opposite and told the writer not to use
        # punctuation for breath, which is how 27-38 word sentences got written.
        stale = ("does not read punctuation", "does not buy a pause", "Breath is not yours to author")
        paths = [*(a / "SKILL.md" for a in AGENTS), ROOT / "craft" / "prose.md", ROOT / "craft" / "prose-prompt.md"]
        for path in paths:
            text = path.read_text(encoding="utf-8")
            for phrase in stale:
                self.assertNotIn(phrase, text, f"{path.relative_to(ROOT)} still says: {phrase}")

    def test_the_writers_law_carries_the_ceiling_and_the_segmenter_sends_it_back(self) -> None:
        for name in ("prose.md", "prose-prompt.md"):
            self.assertIn("22 words", (ROOT / "craft" / name).read_text(encoding="utf-8"), name)
        self.assertIn("22 words", read(ROOT / "agents" / "segmenter")[1])

    def test_chapter_length_is_an_seo_decision_made_before_drafting(self) -> None:
        # Operator rule, 2026-12-15 (chapter-scale-seo; supersedes the
        # 2026-12-12 complete-script doctrine for chapters): a chapter runs
        # 27 minutes and up, governed by the SEO analysis at the moment.
        # Oficio seo derives target_duration_min from live sources and
        # records it into the chapter brief BEFORE the writer drafts; the
        # profile floor (seo.chapter_floor_min) bounds it from below. What
        # survives of the old doctrine: a script total is still the sum of
        # its chapters, no chapter inherits another's figure, and a short
        # chapter is a defect to declare —never padded to reach the number.
        body = read(ROOT / "agents" / "screenwriter")[1]
        flat = " ".join(body.split())
        self.assertIn("sum of all its chapters", body)
        self.assertIn("no chapter inherits another chapter's figure", flat)
        self.assertIn("required brief input", flat)
        self.assertIn("`target_duration_min` arrives in the chapter brief", flat)
        self.assertIn("seo.chapter_floor_min", flat)
        self.assertIn("target_duration_min", body)
        self.assertNotIn("a spoken narration of twenty to twenty-seven minutes", body)
        seo = read(ROOT / "agents" / "seo")[1]
        flat_seo = " ".join(seo.split())
        self.assertIn("chapter-length analysis", flat_seo)
        self.assertIn("current top-video lengths in the niche/topic", flat_seo)
        self.assertIn("platform long-form retention norms", flat_seo)
        self.assertIn("channel analytics if available", flat_seo)
        self.assertIn("target_duration_range_min", flat_seo)
        self.assertIn("target_duration_min", flat_seo)
        self.assertIn("duration_rationale", flat_seo)
        self.assertIn("hard lower bound", flat_seo)
        self.assertIn("a choice below it is refused", flat_seo)
        scenes = (ROOT / "craft" / "scenes.md").read_text(encoding="utf-8")
        flat_scenes = " ".join(scenes.split())
        self.assertIn("Chapter scale: the length decision comes before drafting", flat_scenes)
        self.assertIn("open-loop chains", flat_scenes)
        self.assertIn("Recap beats", flat_scenes)
        self.assertIn("narration_lint.py", flat_scenes)

    def test_a_distinction_is_stated_once_not_restated_in_variants(self) -> None:
        # Operator rule, 2026-12-12 (T10): a conceptual distinction is stated
        # once, plainly, in concrete words; afterwards the text refers or is
        # silent. Restating one motif in synonymic/elegant variants («sin
        # separar la vista del oído», «lo visto de lo oído») is the AI verbal
        # tic this kills — a defect, not style.
        body = read(ROOT / "agents" / "screenwriter")[1]
        self.assertIn("Say it once", body)
        self.assertIn("stated once, plainly", body)
        self.assertIn("elegant variants", body)
        self.assertIn("defect, not style", body)
        prose = (ROOT / "craft" / "prose.md").read_text(encoding="utf-8")
        self.assertIn("Say it once", prose)
        self.assertIn("stated once, plainly", prose)
        prompt = (ROOT / "craft" / "prose-prompt.md").read_text(encoding="utf-8")
        self.assertIn("restated in synonymic variants", prompt)

    def test_platform_native_register_is_the_shared_prose_law(self) -> None:
        # prose-register-v3 T1 (operator verdict 2026-12-15 on v2: improved
        # without doubt; prose still too contrived/formal, rare words like
        # «badajo» must go): the register is defined once in craft/prose.md
        # § Platform-native register, mirrored compactly in the prose
        # prompt, and pointed to —never divergently copied— by
        # docs/locutor-norms.md §10. Every writer already references
        # craft/prose.md § The oral register (the section above it).
        prose = (ROOT / "craft" / "prose.md").read_text(encoding="utf-8")
        flat = " ".join(prose.split())
        self.assertIn("Platform-native register (2026-12-15)", flat)
        self.assertIn("Common-frequency vocabulary", flat)
        self.assertIn("canonical bad example is «badajo»", flat)
        self.assertIn("la pieza que la hace sonar", flat)
        self.assertIn("in-line, in plain words, at first use", flat)
        self.assertIn("Short spoken sentences", flat)
        self.assertIn("Hook in the first line", flat)
        self.assertIn("Open loops, paid by the story", flat)
        self.assertIn("unanswered question or a promised payoff", flat)
        self.assertIn("Direct address and the senses, in moderation", flat)
        self.assertIn("anchored to the ticker's dates", flat)
        self.assertIn("Read-aloud test", flat)
        self.assertIn("if you stumble saying it, rewrite it", flat)
        self.assertIn("no obscenity, no perishable generational slang", flat)
        prompt = (ROOT / "craft" / "prose-prompt.md").read_text(encoding="utf-8")
        flat_prompt = " ".join(prompt.split())
        self.assertIn("Platform-native register (2026-12-15", flat_prompt)
        self.assertIn("«badajo» is the canonical bad example", flat_prompt)
        self.assertIn("open loop", flat_prompt)
        self.assertIn("Read-aloud test: if you stumble saying it, rewrite it", flat_prompt)
        norms = (ROOT / "docs" / "locutor-norms.md").read_text(encoding="utf-8")
        flat_norms = " ".join(norms.split())
        self.assertIn("## 10. Prose register: plain platform language", flat_norms)
        self.assertIn("craft/prose.md", flat_norms)
        self.assertIn("does not carry a divergent copy", flat_norms)
        for name in ("screenwriter", "canon-writer", "documentary-writer", "facts-writer", "storytelling"):
            with self.subTest(writer=name):
                self.assertIn("craft/prose.md", read(ROOT / "agents" / name)[1])

    def test_the_platform_register_is_direct_not_written(self) -> None:
        # prose-register-v4 (operator verdict 2026-12-16 on v3 prose: still
        # too "culta" for YouTube narration; reference = Guerra Brutal
        # channel, real YouTube historical narration, transcribed and
        # analyzed by the operator): the platform register now governs
        # syntax too — short subject-verb-complement sentences with
        # staccato emphasis, chronological telling, concrete nouns, plain
        # signposting, spoken connectors, at most one instant metaphor, no
        # chiasmus/inversion/aphorism/literary recap, and the
        # «¿lo diría Guerra Brutal o suena escrito?» test. Direct is not
        # bland: the reference is direct AND dramatic. The 2026-12-15
        # vocabulary locks above stay: those rules are kept, not replaced.
        prose = (ROOT / "craft" / "prose.md").read_text(encoding="utf-8")
        flat = " ".join(prose.split())
        self.assertIn("Direct register (2026-12-16)", flat)
        self.assertIn("Short, punchy, subject-verb-complement", flat)
        self.assertIn("«Los mayas obedecen.»", flat)
        self.assertIn("«Se odian. Se derrocan. Se vuelven a levantar.»", flat)
        self.assertIn("paragraph average, not a per-couplet rule", flat)
        self.assertIn("Chronological, direct telling", flat)
        self.assertIn("«En 1847 estalla la Guerra de Castas.»", flat)
        self.assertIn("Concrete nouns, not abstractions", flat)
        self.assertIn("Machetes, fusiles, sombrero, carta", flat)
        self.assertIn("Plain signposting", flat)
        self.assertIn("«La razón es simple.»", flat)
        self.assertIn("Spoken connectors", flat)
        self.assertIn("«y entonces», «mientras tanto», «para entenderlo»", flat)
        self.assertIn("At most one metaphor, concrete and instant", flat)
        self.assertIn("No chiasmus, no inversion, no aphorism", flat)
        self.assertIn("no literary recap", flat)
        self.assertIn("¿lo diría Guerra Brutal o suena escrito?", flat)
        self.assertIn("Direct is not bland", flat)
        self.assertIn("«Y esa obediencia se rompe con machetes y fusiles.»", flat)
        prompt = (ROOT / "craft" / "prose-prompt.md").read_text(encoding="utf-8")
        flat_prompt = " ".join(prompt.split())
        self.assertIn("Direct register (2026-12-16", flat_prompt)
        self.assertIn("¿lo diría Guerra Brutal o suena escrito?", flat_prompt)
        norms = (ROOT / "docs" / "locutor-norms.md").read_text(encoding="utf-8")
        flat_norms = " ".join(norms.split())
        self.assertIn("Direct register (2026-12-16", flat_norms)
        self.assertIn("prose-register-v4", flat_norms)

    def test_legend_is_sold_first_and_paid_later_not_hedged_per_line(self) -> None:
        # myth-sell-first-v7 (operator verdict 2026-12-15 on prologue v6:
        # narration good; repeatedly saying "it's a tale/myth" kills the
        # tension — it pays off what should be sold first and paid later):
        # the v6 per-line «es un cuento» framing is replaced by structural
        # framing — prologue sells the monster straight under LA LEYENDA,
        # banners LA LEYENDA -> LOS DOCUMENTOS -> LA HIPÓTESIS carry the
        # layers, the PAYOFF section debunks (palatine, conspiracy
        # attributed+disputed, false data named), open-question ending.
        # Record discipline unchanged: legend never asserted as fact
        # inside DOCUMENTOS/HIPÓTESIS. Defined once in craft/scenes.md,
        # synced in docs/locutor-norms.md §9, pointed to by screenwriter.
        scenes = (ROOT / "craft" / "scenes.md").read_text(encoding="utf-8")
        flat_scenes = " ".join(scenes.split())
        self.assertIn("Sell first, pay off later: monster framing and section banners", flat_scenes)
        self.assertIn("no per-line «es un cuento» hedges", flat_scenes)
        self.assertIn("LA LEYENDA", flat_scenes)
        self.assertIn("LOS DOCUMENTOS", flat_scenes)
        self.assertIn("LA HIPÓTESIS", flat_scenes)
        self.assertIn("The PAYOFF section does the debunking; the prologue does not hedge", flat_scenes)
        self.assertIn("open-question ending", flat_scenes)
        self.assertIn("never becomes a documented fact inside LOS DOCUMENTOS or LA HIPÓTESIS", flat_scenes)
        # Operator refinement 2026-12-15 (same run): invitational turn,
        # settled-vs-open discipline — settled facts stated straight, the
        # open ending reserved for genuinely open territory.
        self.assertIn("invitational, never contemptuous", flat_scenes)
        self.assertIn("Settled vs open is not blurred", flat_scenes)
        self.assertIn("two or three honest options left standing", flat_scenes)
        self.assertIn("no fake ambiguity", flat_scenes)
        norms = (ROOT / "docs" / "locutor-norms.md").read_text(encoding="utf-8")
        flat_norms = " ".join(norms.split())
        self.assertIn("Sell-first legend structure (2026-12-15, `myth-sell-first-v7`)", flat_norms)
        self.assertIn("craft/scenes.md", flat_norms)
        self.assertIn("does not carry a divergent copy", flat_norms)
        self.assertIn("Sell first, pay off later", read(ROOT / "agents" / "screenwriter")[1])

    def test_the_segmenter_reports_a_measured_estimate_against_the_seo_target(self) -> None:
        # chapter-scale-seo (2026-12-15) revises the 2026-12-12 position: the
        # chapter target now arrives with the writer's planning (seo chose
        # it before drafting), so the segmenter reports its measured
        # estimate against that context and flags under-floor deliveries by
        # name — while still inventing no length, emitting no target field
        # of its own, and never stretching the cut to reach a figure. A
        # script-level total is still the sum of the chapter estimates.
        body = read(ROOT / "agents" / "segmenter")[1]
        flat = " ".join(body.split())
        self.assertIn("measured estimate", body)
        self.assertIn("sum of its", body)
        self.assertIn("`duration_estimate_s`", body)
        self.assertIn("target_duration_min", body)
        self.assertIn("flag it by name back to the writer", flat)
        self.assertIn("lands below it", flat)
        self.assertIn("seo.chapter_floor_min", flat)
        self.assertNotIn("duration_target_min", body)
        self.assertNotIn("shortfall:", body)
        self.assertNotIn("duration against the declared target", body)
        self.assertNotIn("report the shortfall", body)

    def test_no_agent_uses_tempo_to_pace_the_narration(self) -> None:
        # Replaces the 2026-12-07 test that required production to declare `tempo` and
        # the assembler to route it. The operator heard both stretchers sound robotic
        # (2026-12-08): narration is paced by spacing, and the segmenter owns the pause.
        self.assertNotIn('"tempo"', read(ROOT / "agents" / "production")[1])
        self.assertNotIn("and tempo", read(ROOT / "agents" / "assembler")[1])
        self.assertNotIn("one pace control", read(ROOT / "agents" / "assembler")[1])
        for path in (ROOT / "schemas" / "profile.schema.json", ROOT / "channels" / "profile.guide.yaml"):
            self.assertNotIn("`tempo` brings it", path.read_text(encoding="utf-8"), path.name)
            self.assertNotIn("tempo` brings it to this", path.read_text(encoding="utf-8"), path.name)

    def test_one_reading_rate_the_writers_read_and_the_segmenter_counts_once(self) -> None:
        # The rate has one owner (the channel's `narrator` block) and one meaning: global,
        # silences included. The old text divided by it and then added the silences.
        for name in ("screenwriter", "canon-writer", "documentary-writer", "facts-writer"):
            body = read(ROOT / "agents" / name)[1]
            self.assertIn("narrator.reading_rate_wpm", body, f"{name} leaves Z free")
            self.assertIn("back-filled after", body, f"{name} declares the estimate before the prose")
        segmenter = read(ROOT / "agents" / "segmenter")[1]
        self.assertIn("narrator.articulation_wpm", segmenter)
        self.assertNotIn("the e2e used 150", segmenter)
        self.assertIn("counts them twice", segmenter)
        self.assertNotIn("pauses that carry weight", read(ROOT / "agents" / "production")[1])
        self.assertIn("articulation_wpm", (ROOT / "schemas" / "profile.schema.json").read_text(encoding="utf-8"))

    def test_the_segmenter_transmits_writer_intent_and_validates_bounds_never_invents_it(self) -> None:
        # narrator-intent-chain (supersedes Point 3's lookup assignment): the
        # writer authors per-scene intent; the segmenter transmits it unchanged
        # after validating emotion against the profile policy bounds, applies
        # policy defaults only when the writer omitted, and flags/refuses
        # out-of-policy intent instead of silently rewriting it. Dialogue may
        # carry its own authored semantic emotion (with emotion_context), never
        # narration music/visual intent.
        body = read(ROOT / "agents" / "segmenter")[1]
        flat = " ".join(body.split())
        self.assertIn("narrator.emotion_policy", body)
        self.assertIn("emotion: null", body)
        self.assertIn("exactly as the rates are", body)
        self.assertIn("writer intent is authoritative within bounds", flat)
        self.assertIn("policy defaults apply only when the writer omitted", flat)
        self.assertIn("never silently rewrite", flat)
        self.assertIn("flagged and refused back to the writer by name", flat)
        self.assertIn("Dialogue carries its own semantic emotion only when authored", flat)
        self.assertIn("never narration `music`/`visual` intent from the", flat)
        self.assertNotIn("assigned —never invented— from", flat)
        self.assertNotIn("You assign the direction", flat)

    def test_emotion_intent_is_a_ramped_arc_the_segmenter_validates_by_name(self) -> None:
        # emotion-visual-v2 T1 (operator verdict 2026-12-15: intent steps heard as
        # exaggerated/abrupt): the writer authors a per-line intensity ramp into/out
        # of peaks, axis-family switches pass through a neutral/low bridge, and the
        # segmenter validates consecutive-line delta <= max_step, flagging violations
        # by name —never clamping silently.
        scenes = (ROOT / "craft" / "scenes.md").read_text(encoding="utf-8")
        flat_scenes = " ".join(scenes.split())
        self.assertIn("Emotion intent is an ARC, not a scene constant", flat_scenes)
        self.assertIn("specifies intensity **per line**", flat_scenes)
        self.assertIn("never step-switches between distant values on adjacent lines", flat_scenes)
        self.assertIn("`max_step`", flat_scenes)
        self.assertIn("Axis-family switches pass through neutral/low", flat_scenes)
        self.assertIn("never clamps an intensity silently", flat_scenes)
        body = read(ROOT / "agents" / "segmenter")[1]
        flat = " ".join(body.split())
        self.assertIn("narrator.emotion_policy.max_step", flat)
        self.assertIn("default **0.25**", flat)
        self.assertIn("min(intensity[n−1], intensity[n]) ≤ 0.15", flat)
        self.assertIn("flagged and refused back to the writer by name", flat)
        self.assertIn("never clamped in silence", flat)
        self.assertIn("escalation` angry ≤ 0.4", flat)

    def test_every_writer_authors_intent_defined_once_in_the_shared_scene_contract(self) -> None:
        # narrator-intent-chain T1: the three fields are defined once in
        # craft/scenes.md § Per-scene creative intent; each of the five regime
        # writers references that section and authors intent only.
        scenes = (ROOT / "craft" / "scenes.md").read_text(encoding="utf-8")
        flat_scenes = " ".join(scenes.split())
        self.assertIn("Per-scene creative intent: the writer decides, downstream translates", flat_scenes)
        self.assertIn("emotion: {emotion: <axis>, intensity: <0..1>}", flat_scenes)
        self.assertIn("music: {type: <cue-type>, mood: <short phrase>}", flat_scenes)
        # emotion-visual-v2 (T2): the visual field grows banner/ticker beside shot.
        self.assertIn("visual: {shot: <one-line shot description>, banner?: {title, date, key_point}, ticker?: [{date, text}]}", flat_scenes)
        self.assertIn("banner: {title, date, key_point}", flat_scenes)
        self.assertIn("ticker: [{date, text}", flat_scenes)
        for cue_type in ("suspense-dark", "tension", "calm-resolve", "neutral-bed"):
            self.assertIn(cue_type, scenes)
        for name in ("screenwriter", "canon-writer", "documentary-writer", "facts-writer", "storytelling"):
            with self.subTest(writer=name):
                body = read(ROOT / "agents" / name)[1]
                flat = " ".join(body.split())
                self.assertIn("Per-scene creative intent", flat)
                self.assertIn("craft/scenes.md", flat)
                self.assertIn("`emotion`", flat)
                self.assertIn("`music`", flat)
                self.assertIn("`visual`", flat)
                self.assertIn("no music", flat)
                self.assertIn("prompts", flat)

    def test_the_assembler_consumes_per_scene_cues_with_one_ducking_owner(self) -> None:
        # narrator-intent-chain T4: group by music type, one cached cue per
        # (type, channel), mixes in order; tools/music_mix.py stays the single
        # ducking owner; one still per visual intent via the image worker.
        body = read(ROOT / "agents" / "assembler")[1]
        flat = " ".join(body.split())
        self.assertIn("group consecutive lines by music type", flat)
        self.assertIn("one cue per (type, channel)", flat)
        self.assertIn("cached by type", flat)
        self.assertIn("never one bed for the whole piece unless the cues themselves say so", flat)
        self.assertIn("single ducking owner", flat)
        self.assertIn("exactly one still through the image capability", flat)
        # T7: the assembler is a VIDEO assembler — composition timed by the
        # fragments manifest (exact measured spans, never guessed), rendered
        # and verified by ffprobe + boundary frames.
        self.assertIn("composition timed by the manifest", flat)
        self.assertIn("never estimated from word counts or a reading", flat)
        self.assertIn("Compose and render the video", flat)
        self.assertIn("extracted frames at scene boundaries", flat)
        # emotion-visual-v2 T3: the composition carries crossfades, Ken Burns,
        # a synced lower-third banner, a top ticker (scene items else the
        # episode-level collected ticker) and inline SVG accents when the
        # writer's visual intent declares them —absent intent, absent layer.
        self.assertIn("crossfade transitions", flat)
        self.assertIn("Ken Burns zoom/pan", flat)
        self.assertIn("lower-third HTML banner per scene", flat)
        self.assertIn("top marquee ticker", flat)
        self.assertIn("episode-level collected", flat)
        self.assertIn("inline SVG accents", flat)
        self.assertIn("visual layers executed, not invented", flat)
        render = (ROOT / "workers" / "render.md").read_text(encoding="utf-8")
        self.assertIn("Composition inputs", render)
        self.assertIn("fragments manifest", render)
        self.assertIn("Composition v2 layers", render)
        self.assertIn("crossfades", render)
        self.assertIn("Ken Burns", render)
        self.assertIn("banner clips", render)
        self.assertIn("ticker clips", render)
        self.assertIn("episode-level collected", render)
        self.assertIn("SVG overlay clip", render)
        self.assertIn("mid-fade moment", render)
        music = (ROOT / "workers" / "music.md").read_text(encoding="utf-8")
        for cue_type in ("suspense-dark", "tension", "calm-resolve", "neutral-bed"):
            self.assertIn(cue_type, music)
        self.assertIn("single ducking owner", music)
        images = (ROOT / "workers" / "images.md").read_text(encoding="utf-8")
        self.assertIn("Visual-intent translation", images)
        self.assertIn("anchor travels", images)

    def test_the_segmenters_ordinary_pause_is_the_faithful_band(self) -> None:
        # Reference MP3 measured 2026-12-13: phrase-break gaps median 0.57 s, concentrated
        # in 0.5-0.8 s. Ordinary pauses target that band; routine 1200-1800 ms guidance
        # and the old 1400 example are gone (narration-pacing-mp3-rebase, T2).
        body = read(ROOT / "agents" / "segmenter")[1]
        self.assertIn("500–800 ms", body)
        self.assertIn("~600", body)
        self.assertNotIn("pause_after_ms: 1400", body)

    def test_one_mechanism_materialises_the_pause(self) -> None:
        # Single pause owner (T3): the voice capability's per-line fragment join makes
        # the gap once; the assembler preserves it and adds no second empty segment.
        assembler = read(ROOT / "agents" / "assembler")[1]
        self.assertIn("never add a second empty", assembler)
        voice = (ROOT / "workers" / "voice.md").read_text(encoding="utf-8")
        self.assertIn("materialised here and nowhere else", voice)

    def test_the_hook_must_carry_a_fact_and_no_rule_makes_atmosphere_the_only_legal_material(self) -> None:
        # the 2026-12-07 review traced the empty hook to rules that said what the hook
        # may not do and never that it must carry a fact; one read "dramatisation wins
        # the scene and loses the fact"
        scenes = (ROOT / "craft" / "scenes.md").read_text(encoding="utf-8")
        self.assertIn("at least one fact of the brief", scenes)
        self.assertIn("The hook is never", scenes)
        self.assertNotIn("loses the fact", (ROOT / "craft" / "dramatisation.md").read_text(encoding="utf-8"))
        self.assertIn("carry at least one located fact", (ROOT / "craft" / "rubric.md").read_text(encoding="utf-8"))
        self.assertIn("the hook carries a fact", read(ROOT / "agents" / "screenwriter")[1])

    def test_no_craft_names_the_origin_project_as_a_source(self) -> None:
        for agent in AGENTS:
            _, body = read(agent)
            self.assertNotIn("| the network |", body, f"{agent.name} names the origin as a source")


class TheCoverageCase(unittest.TestCase):
    def test_every_craft_is_run_by_a_flow_or_explained(self) -> None:
        actors = flow_actors()
        for agent in AGENTS:
            with self.subTest(agent=agent.name):
                self.assertTrue(agent.name in actors or agent.name in OUTSIDE_FLOW,
                                f"{agent.name} is in no flow and not in OUTSIDE_FLOW")

    def test_no_flow_runs_a_craft_that_does_not_exist(self) -> None:
        names = {a.name for a in AGENTS}
        self.assertFalse(flow_actors() - names)

    def test_the_outside_list_does_not_rot(self) -> None:
        for name in OUTSIDE_FLOW:
            self.assertNotIn(name, flow_actors(), f"{name} now has a flow: drop it from OUTSIDE_FLOW")


if __name__ == "__main__":
    unittest.main()

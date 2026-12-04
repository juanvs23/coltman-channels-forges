"""The writer-to-segmenter speaker frontier, guarded as an executable law."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAMATISED_WRITERS = ("screenwriter", "canon-writer")
NARRATION_ONLY_WRITERS = ("documentary-writer", "facts-writer")
WRITERS = DRAMATISED_WRITERS + NARRATION_ONLY_WRITERS

NARRATION_ONLY_LAW = """**There is no second voice here.** Every line is `NARRADOR (VO):`. A
`PERSONAJE (id):` mark would be a dramatised mouth, and this regime admits none;
the fact carries itself, and no invented witness speaks it."""


def agent_section(name: str, heading: str) -> str:
    """Return one agent section, or refuse by naming the missing contract."""
    path = ROOT / "agents" / name / "SKILL.md"
    relative = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")
    marker = f"## {heading}\n"
    if marker not in text:
        raise AssertionError(
            f"REFUSED: {relative} — missing ## {heading}; "
            "the speaker frontier cannot be checked"
        )
    section = text.split(marker, 1)[1]
    next_heading = section.find("\n## ")
    if next_heading != -1:
        section = section[:next_heading]
    return section


class TheSpeakerFrontierCase(unittest.TestCase):
    """Law: spoken lines carry a speaker mark; prose tags do not route voices."""

    def test_dramatised_writers_declare_the_speaker_mark(self) -> None:
        for name in DRAMATISED_WRITERS:
            with self.subTest(writer=name):
                output = " ".join(agent_section(name, "Output").split())
                relative = f"agents/{name}/SKILL.md"
                for mark in ("`NARRADOR (VO):`", "`PERSONAJE (id):`"):
                    self.assertIn(
                        mark,
                        output,
                        f"REFUSED: {relative} — Output must declare the {mark} speaker mark",
                    )
                self.assertIn(
                    "`planning.anchors`",
                    output,
                    f"REFUSED: {relative} — Output must bind the character id to planning.anchors",
                )

    def test_dramatised_writers_declare_resolvable_anchor_ids(self) -> None:
        for name in DRAMATISED_WRITERS:
            with self.subTest(writer=name):
                output = " ".join(agent_section(name, "Output").split())
                relative = f"agents/{name}/SKILL.md"
                self.assertIn(
                    '"anchors": [{"id": "...",',
                    output,
                    f"REFUSED: {relative} — Output planning.anchors must declare "
                    "an id field for every anchor",
                )
                self.assertIn(
                    "`PERSONAJE (id):` resolves to exactly one anchor",
                    output,
                    f"REFUSED: {relative} — Output must declare that a spoken "
                    "mark resolves to exactly one anchor",
                )
                self.assertIn(
                    "a mark that names an id no anchor declares is a defect "
                    "the segmenter rejects",
                    output,
                    f"REFUSED: {relative} — Output must declare that an "
                    "undeclared anchor id is a defect the segmenter rejects",
                )

    def test_narration_only_writers_refuse_a_second_voice(self) -> None:
        for name in NARRATION_ONLY_WRITERS:
            with self.subTest(writer=name):
                output = agent_section(name, "Output")
                self.assertIn(
                    NARRATION_ONLY_LAW,
                    output,
                    f"REFUSED: agents/{name}/SKILL.md — Output must declare "
                    "NARRADOR (VO): only and refuse a dramatised mouth",
                )

    def test_the_segmenter_reads_the_mark(self) -> None:
        world = " ".join(agent_section("segmenter", "World").split())
        craft = " ".join(agent_section("segmenter", "Craft").split())
        path = "agents/segmenter/SKILL.md"
        for mark in ("`NARRADOR (VO):`", "`PERSONAJE (id):`"):
            self.assertIn(
                mark,
                world,
                f"REFUSED: {path} — World must name the arriving {mark} mark",
            )
        self.assertIn(
            "`planning.anchors`",
            world,
            f"REFUSED: {path} — World must bind the speaker id to planning.anchors",
        )
        self.assertIn(
            "a line marked `PERSONAJE (id):` is emitted `voice: dialogue` "
            "with `speaker: <id>`",
            craft,
            f"REFUSED: {path} — Craft must map PERSONAJE (id): to voice: dialogue "
            "and speaker: <id>",
        )

    def test_no_writer_output_permits_an_embedded_tag_as_speaker(self) -> None:
        for name in WRITERS:
            with self.subTest(writer=name):
                output = " ".join(agent_section(name, "Output").split())
                relative = f"agents/{name}/SKILL.md"
                self.assertNotRegex(
                    output,
                    r"(?i)embedded tag (?:is|may be|can be|serves as) (?:a|the) speaker\b",
                    f"REFUSED: {relative} — Output permits a bare embedded tag as the speaker",
                )
                refusal = (
                    "an embedded tag"
                    if name in DRAMATISED_WRITERS
                    else "no invented witness speaks it"
                )
                self.assertIn(
                    refusal,
                    output,
                    f"REFUSED: {relative} — Output must refuse a bare embedded tag "
                    "as the speaker",
                )


if __name__ == "__main__":
    unittest.main()

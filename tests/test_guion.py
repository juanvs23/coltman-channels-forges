"""tools/guion.py: the segmenter's roles become names the voice socket can render.

Run: python3 -m unittest discover -s tests

The real segmented chapter (tests/e2e/segmenter-cap2) is the data; the dialogue
path, which that chapter does not exercise, uses a small file written here.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REAL = ROOT / "tests" / "e2e" / "segmenter-cap2" / "evidence" / "segmented-cap2.yaml"


def guion(segmented: Path, channel: str, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "tools" / "guion.py"), str(segmented), channel, *extra],
                          capture_output=True, text=True)


def write(directory: str, lines: list[dict]) -> Path:
    path = Path(directory) / "seg.yaml"
    path.write_text(yaml.safe_dump({"episode": "t/ep", "lines": lines}, allow_unicode=True), encoding="utf-8")
    return path


def line(role: str, speaker: str | None = None, text: str = "Una frase.", pause: int = 500) -> dict:
    return {"scene": "hook", "text": text, "voice": role, "speaker": speaker, "pause_after_ms": pause,
            "claims": [], "gap": None, "cta": None}


class TheRealChapterCase(unittest.TestCase):
    def test_the_narration_keeps_every_line_in_order_and_gets_the_channel_voice(self) -> None:
        result = guion(REAL, "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = yaml.safe_load(result.stdout)
        src = yaml.safe_load(REAL.read_text(encoding="utf-8"))["lines"]
        self.assertEqual(len(out["lines"]), len(src))
        sys.path.insert(0, str(ROOT / "tools"))
        from spoken import spoken
        digits = 0
        for got, want in zip(out["lines"], src):
            self.assertEqual(got["text"], spoken(want["text"]), "the text is the spoken form of the original")
            if not any(ch.isdigit() for ch in want["text"]):
                self.assertEqual(got["text"], want["text"], "a line without digits stays verbatim")
            digits += any(ch.isdigit() for ch in want["text"])
            self.assertFalse(any(ch.isdigit() for ch in got["text"]), "no digit may reach the voice")
            self.assertEqual(got["pause_after_ms"], want["pause_after_ms"])
            # the channel narrator since 2026-12-17 (operator pick; the profile,
            # the voices catalog and workers/voice-slugs.yaml all moved together)
            self.assertEqual(got["voice"], "narrador-qw-a")

    def test_a_number_the_normaliser_cannot_resolve_refuses_the_guion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = guion(write(tmp, [line("narration", text="Medía 3.5 metros de ancho.")]), "pasado-oscuro")
        self.assertEqual(result.returncode, 1)
        self.assertIn("line 1", result.stderr)
        self.assertIn("3.5", result.stderr)

    def test_a_year_is_spelled_for_the_voice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = guion(write(tmp, [line("narration", text="Fue en 1610, ante el notario.")]), "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(yaml.safe_load(result.stdout)["lines"][0]["text"], "Fue en mil seiscientos diez, ante el notario.")

    def test_a_pause_marker_passes_verbatim_and_digits_outside_it_are_spelled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = guion(write(tmp, [line("narration", text="Fue en 1610 [pause 500ms] ante el notario.")]), "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(yaml.safe_load(result.stdout)["lines"][0]["text"],
                         "Fue en mil seiscientos diez [pause 500ms] ante el notario.")

    def test_nothing_the_segmenter_keeps_for_itself_is_forwarded(self) -> None:
        out = yaml.safe_load(guion(REAL, "pasado-oscuro").stdout)
        for item in out["lines"]:
            self.assertEqual(set(item), {"voice", "text", "pause_after_ms"})

    def test_the_output_is_deterministic(self) -> None:
        self.assertEqual(guion(REAL, "pasado-oscuro").stdout, guion(REAL, "pasado-oscuro").stdout)


class TheRefusalCase(unittest.TestCase):
    def refused(self, lines: list[dict], *extra: str, channel: str = "pasado-oscuro") -> str:
        with tempfile.TemporaryDirectory() as directory:
            result = guion(write(directory, lines), channel, *extra)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "", "a refusal prints no guion")
        return result.stderr

    def test_a_dialogue_line_without_a_cast_names_the_speaker(self) -> None:
        self.assertIn("'inquisidor' is not cast", self.refused([line("dialogue", "inquisidor")]))

    def test_a_cast_voice_with_no_slug_is_refused_not_guessed(self) -> None:
        message = self.refused([line("dialogue", "inquisidor")], "--cast", "inquisidor=alex_deep")
        self.assertIn("alex_deep", message)
        self.assertIn("voice-slugs.yaml", message)

    def test_a_voice_in_no_catalog_is_refused(self) -> None:
        self.assertIn("in no catalog", self.refused([line("dialogue", "x")], "--cast", "x=nobody"))

    def test_an_unknown_role_is_refused(self) -> None:
        self.assertIn("neither narration nor dialogue", self.refused([line("chorus")]))

    def test_a_missing_silence_is_refused(self) -> None:
        broken = line("narration")
        del broken["pause_after_ms"]
        self.assertIn("pause_after_ms", self.refused([broken]))

    def test_an_empty_text_is_refused(self) -> None:
        self.assertIn("text is empty", self.refused([line("narration", text="  ")]))

    def test_a_dialogue_line_with_no_speaker_is_refused(self) -> None:
        self.assertIn("names no speaker", self.refused([line("dialogue", None)]))


class TheEmotionCase(unittest.TestCase):
    """Per-line emotion: the segmenter's policy shorthand becomes the voice
    socket's Emotion mapping (one axis at full weight, intensity as given);
    absent/null emits nothing; malformed refuses loudly."""

    def directed(self, emotion: object) -> dict:
        base = line("narration")
        base["emotion"] = emotion
        return base

    def refused(self, lines: list[dict]) -> str:
        with tempfile.TemporaryDirectory() as directory:
            result = guion(write(directory, lines), "pasado-oscuro")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "", "a refusal prints no guion")
        return result.stderr

    def test_a_directed_line_carries_the_converted_emotion(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory, [self.directed({"emotion": "sad", "intensity": 0.3}),
                                     self.directed({"emotion": "angry", "intensity": 0.5})])
            result = guion(path, "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = yaml.safe_load(result.stdout)
        self.assertEqual(out["lines"][0]["emotion"], {"sad": 1.0, "intensity": 0.3})
        self.assertEqual(out["lines"][1]["emotion"], {"angry": 1.0, "intensity": 0.5})

    def test_a_null_or_absent_emotion_emits_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory, [self.directed(None), line("narration")])
            result = guion(path, "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = yaml.safe_load(result.stdout)
        self.assertTrue(all("emotion" not in item for item in out["lines"]))

    def test_an_unknown_axis_is_refused(self) -> None:
        self.assertIn("unknown emotion axis 'joyful'",
                      self.refused([self.directed({"emotion": "joyful", "intensity": 0.3})]))

    def test_a_malformed_emotion_is_refused(self) -> None:
        for bad in ({"emotion": "sad", "intensity": 1.5},
                    {"emotion": "sad", "intensity": -0.1},
                    {"emotion": "sad", "intensity": "loud"},
                    {"emotion": "sad", "intensity": True},
                    {"emotion": "sad"},
                    {"intensity": 0.3},
                    {"emotion": "sad", "intensity": 0.3, "hint": "grimm"},
                    "sad",
                    0.3):
            self.assertIn("line 1", self.refused([self.directed(bad)]), repr(bad))
            self.assertIn("emotion", self.refused([self.directed(bad)]), repr(bad))


class TheMusicVisualCase(unittest.TestCase):
    """Writer music/visual intent: forwarded verbatim when well-shaped,
    absent/null emits no key, malformed refuses loudly (intent chain T3)."""

    def directed(self, **extra: object) -> dict:
        base = line("narration")
        base.update(extra)
        return base

    def refused(self, lines: list[dict]) -> str:
        with tempfile.TemporaryDirectory() as directory:
            result = guion(write(directory, lines), "pasado-oscuro")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "", "a refusal prints no guion")
        return result.stderr

    def test_music_and_visual_pass_through_verbatim(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory, [
                self.directed(music={"type": "suspense-dark", "mood": "sustained dread"},
                              visual={"shot": "una vela sobre papeles sin firmar"}),
                self.directed(music={"type": "tension", "mood": "presión creciente"}),
                self.directed(visual={"shot": "la puerta cerrándose al fondo"}),
            ])
            result = guion(path, "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = yaml.safe_load(result.stdout)
        self.assertEqual(out["lines"][0]["music"], {"type": "suspense-dark", "mood": "sustained dread"})
        self.assertEqual(out["lines"][0]["visual"], {"shot": "una vela sobre papeles sin firmar"})
        self.assertEqual(out["lines"][1]["music"], {"type": "tension", "mood": "presión creciente"})
        self.assertNotIn("visual", out["lines"][1])
        self.assertNotIn("music", out["lines"][2])
        self.assertEqual(out["lines"][2]["visual"], {"shot": "la puerta cerrándose al fondo"})

    def test_a_null_or_absent_music_visual_emits_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory, [self.directed(music=None, visual=None), line("narration")])
            result = guion(path, "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = yaml.safe_load(result.stdout)
        self.assertTrue(all("music" not in item and "visual" not in item for item in out["lines"]))

    def test_malformed_music_is_refused(self) -> None:
        for bad in ({"type": "tension"},
                    {"mood": "presión"},
                    {"type": "tension", "mood": "presión", "bpm": 90},
                    {"type": "", "mood": "presión"},
                    {"type": "tension", "mood": "   "},
                    {"type": 90, "mood": "presión"},
                    {"type": "tension", "mood": None},
                    "tension"):
            message = self.refused([self.directed(music=bad)])
            self.assertIn("line 1", message, repr(bad))
            self.assertIn("music", message, repr(bad))

    def test_an_extended_visual_banner_and_ticker_pass_through_verbatim(self) -> None:
        # emotion-visual-v2 T2: banner {title,date,key_point} and ticker [{date,text}]
        # ride beside shot; absent fields stay absent on the line.
        banner = {"title": "La campana sin badajo", "date": "1610", "key_point": "una línea tachada en el archivo"}
        ticker = [{"date": "1610", "text": "el archivo registra la campana"},
                  {"date": "hace cincuenta años", "text": "nadie la oyó sonar"}]
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory, [
                self.directed(visual={"shot": "la torre de noche", "banner": banner, "ticker": ticker}),
                self.directed(visual={"shot": "la torre de noche", "banner": banner}),
                self.directed(visual={"shot": "la torre de noche", "ticker": ticker}),
                self.directed(visual={"shot": "la torre de noche"}),
            ])
            result = guion(path, "pasado-oscuro")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = yaml.safe_load(result.stdout)
        self.assertEqual(out["lines"][0]["visual"], {"shot": "la torre de noche", "banner": banner, "ticker": ticker})
        self.assertEqual(out["lines"][1]["visual"], {"shot": "la torre de noche", "banner": banner})
        self.assertEqual(out["lines"][2]["visual"], {"shot": "la torre de noche", "ticker": ticker})
        self.assertEqual(out["lines"][3]["visual"], {"shot": "la torre de noche"})

    def test_malformed_extended_visual_is_refused(self) -> None:
        good_banner = {"title": "T", "date": "1610", "key_point": "K"}
        for bad in ({"shot": "x", "banner": {"title": "T", "date": "1610"}},
                    {"shot": "x", "banner": {"title": "T", "date": "1610", "key_point": "K", "extra": "e"}},
                    {"shot": "x", "banner": {"title": "", "date": "1610", "key_point": "K"}},
                    {"shot": "x", "banner": {"title": "T", "date": 1610, "key_point": "K"}},
                    {"shot": "x", "banner": "T 1610"},
                    {"shot": "x", "banner": None},
                    {"shot": "x", "ticker": []},
                    {"shot": "x", "ticker": "1610 el archivo"},
                    {"shot": "x", "ticker": [{"date": "1610"}]},
                    {"shot": "x", "ticker": [{"text": "el archivo"}]},
                    {"shot": "x", "ticker": [{"date": "1610", "text": "el archivo", "extra": "e"}]},
                    {"shot": "x", "ticker": [{"date": "  ", "text": "el archivo"}]},
                    {"shot": "x", "ticker": [{"date": "1610", "text": 7}]},
                    {"shot": "x", "ticker": ["1610 el archivo"]},
                    {"shot": "x", "ticker": None},
                    {"banner": good_banner},
                    {"shot": "x", "caption": "hola"}):
            message = self.refused([self.directed(visual=bad)])
            self.assertIn("line 1", message, repr(bad))
            self.assertIn("visual", message, repr(bad))

    def test_malformed_visual_is_refused(self) -> None:
        for bad in ({},
                    {"shot": "x", "prompt": "draw this"},
                    {"shot": ""},
                    {"shot": "   "},
                    {"shot": 7},
                    {"camera": "close-up"},
                    "una vela"):
            message = self.refused([self.directed(visual=bad)])
            self.assertIn("line 1", message, repr(bad))
            self.assertIn("visual", message, repr(bad))


class TheDialogueCase(unittest.TestCase):
    def test_a_cast_speaker_gets_the_cast_voice_and_the_narrator_keeps_the_channel_voice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write(directory, [line("narration"), line("dialogue", "reo", "No lo sé."), line("narration")])
            result = guion(path, "pasado-oscuro", "--cast", "reo=lucia_grave")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = yaml.safe_load(result.stdout)
        # the narrator keeps the channel voice and the cast speaker gets the one cast for them
        # (channel narrator = narrador-qw-a since 2026-12-17, operator pick)
        self.assertEqual([item["voice"] for item in out["lines"]], ["narrador-qw-a", "lucia-grave", "narrador-qw-a"])
        self.assertEqual(out["lines"][1]["text"], "No lo sé.")


class TheTempoCase(unittest.TestCase):
    def test_tempo_is_written_on_every_line_only_when_asked(self) -> None:
        plain = yaml.safe_load(guion(REAL, "pasado-oscuro").stdout)
        self.assertTrue(all("tempo" not in item for item in plain["lines"]))
        stretched = yaml.safe_load(guion(REAL, "pasado-oscuro", "--tempo", "0.78").stdout)
        self.assertTrue(all(item["tempo"] == 0.78 for item in stretched["lines"]))

    def test_a_tempo_outside_the_range_or_not_a_number_is_refused(self) -> None:
        for bad in ("2.0", "0.2", "rapido"):
            result = guion(REAL, "pasado-oscuro", "--tempo", bad)
            self.assertEqual(result.returncode, 1, bad)
            self.assertEqual(result.stdout, "", "a refusal prints no guion")


class TheSlugTableCase(unittest.TestCase):
    def test_every_slug_is_for_a_catalog_voice(self) -> None:
        slugs = yaml.safe_load((ROOT / "workers" / "voice-slugs.yaml").read_text(encoding="utf-8"))
        for name in slugs:
            self.assertTrue((ROOT / "catalogs" / "voices" / f"{name}.yaml").is_file(), name)


if __name__ == "__main__":
    unittest.main()

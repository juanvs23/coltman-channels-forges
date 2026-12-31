"""tools/narration_lint.py: the breathing and hook guards, counted instead of promised.

The real chapter-2 segmentation is the data: the review of 2026-12-07 counted by
hand 51 sentences over 22 words and 11 long lines with no mark inside, and the tool
must find exactly those.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REAL = ROOT / "tests" / "e2e" / "segmenter-cap2" / "evidence" / "segmented-cap2.yaml"
sys.path.insert(0, str(ROOT / "tools"))
import narration_lint  # noqa: E402


def line(text: str, scene: str = "context", claims: list | None = None) -> dict:
    return {"scene": scene, "text": text, "voice": "narration", "speaker": None,
            "pause_after_ms": 600, "claims": claims or [], "gap": None, "cta": None}


class TheRealChapterCase(unittest.TestCase):
    def test_it_finds_what_the_review_counted_by_hand(self) -> None:
        found = narration_lint.lint(yaml.safe_load(REAL.read_text(encoding="utf-8")))
        self.assertEqual(sum(1 for f in found if ": ceiling" in f), 51)
        self.assertEqual(sum(1 for f in found if ": breath" in f), 11)
        # the repetition guard's density thresholds are scaled to the file's
        # sentence count: cap2's pairs recur at most 7 times in 166 sentences,
        # below the scaled threshold, so the guard adds nothing here
        self.assertEqual(sum(1 for f in found if ": repetition" in f), 0)

    def test_the_command_exits_1_on_violations_and_names_the_line(self) -> None:
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(REAL)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stdout, r"line \d+: ceiling")
        self.assertIn("violation(s)", result.stdout)
        self.assertIn("repetition 0", result.stdout)


class TheRulesCase(unittest.TestCase):
    def test_a_clean_chapter_passes(self) -> None:
        data = {"lines": [line("En 1610, el palatino abre la investigación, por orden del rey.", "hook", ["c1"]),
                          line("Casi trescientas personas declaran, y la mayoría no vio nada.")]}
        self.assertEqual(narration_lint.lint(data), [])

    def test_a_sentence_over_the_ceiling_is_found(self) -> None:
        long_sentence = " ".join(["palabra,"] * 23).rstrip(",") + "."
        found = narration_lint.lint({"lines": [line(long_sentence, "hook", ["c1"])]})
        self.assertTrue(any("ceiling" in f and "23 words" in f for f in found))

    def test_a_long_line_with_no_mark_inside_is_found_and_a_short_one_is_not(self) -> None:
        unmarked = "El notario escribe con la cara dentro de esa luz y el resto de la casa en sombra."
        self.assertTrue(any("breath" in f for f in narration_lint.lint({"lines": [line(unmarked, "hook", ["c1"])]})))
        self.assertEqual(narration_lint.lint({"lines": [line("El notario escribe.", "hook", ["c1"])]}), [])

    def test_a_hook_with_no_claim_in_its_first_two_lines_is_found(self) -> None:
        atmosphere = {"lines": [line("Hay frío, y la puerta está abierta.", "hook"),
                                line("Una vela de sebo, sin luz que alcance.", "hook"),
                                line("Un dato, por fin.", "hook", ["c1"])]}
        self.assertIn("hook: none of the first two lines carries a claim", narration_lint.lint(atmosphere))

    def test_a_chapter_with_no_lines_is_unreadable_not_clean(self) -> None:
        with self.assertRaises(ValueError):
            narration_lint.lint({"lines": []})


class TheRepetitionCase(unittest.TestCase):
    def test_a_motif_restated_in_variants_is_refused_by_name_with_its_lines(self) -> None:
        data = {"lines": [
            line("El notario escribió lo que el declarante había visto y oído.", "hook", ["c1"]),
            line("La hoja no separaba la vista del oído."),
            line("Todo quedó junto, sin marcar lo visto ni lo oído."),
            line("Nadie distinguió lo visto de lo oído en el papel."),
            line("La sala quedó en silencio tras la lectura."),
            line("El siguiente declaró a la mañana siguiente."),
        ]}
        found = [f for f in narration_lint.lint(data) if "repetition" in f]
        self.assertEqual(len(found), 1, found)
        self.assertIn("lines 1, 2, 3, 4", found[0])
        self.assertIn("share 4 sentences", found[0])
        self.assertIn("«oído»", found[0])
        self.assertIn("«visto»", found[0])

    def test_a_phrase_repeated_three_times_is_refused(self) -> None:
        data = {"lines": [
            line("El notario escribió, con la misma mano, la primera declaración.", "hook", ["c1"]),
            line("La segunda declaración quedó escrita con la misma mano."),
            line("La cifra final entró con la misma mano que las demás."),
            line("La sala quedó en silencio tras la lectura."),
            line("El siguiente declaró a la mañana siguiente."),
            line("Nadie preguntó por el origen de aquella frase."),
        ]}
        found = [f for f in narration_lint.lint(data) if "repetition" in f]
        self.assertEqual(len(found), 1, found)
        self.assertIn("«misma mano» repeats 3 times", found[0])
        self.assertIn("lines 1, 2, 3", found[0])

    def test_plain_referent_repetition_passes(self) -> None:
        # a name, a number in words and the subject noun repeated plainly, with
        # a different partner each time: referents, not a restated motif
        data = {"lines": [
            line("György Thurzó abrió el expediente en 1610 por orden del rey.", "hook", ["c1"]),
            line("El expediente creció aldea por aldea durante aquel otoño."),
            line("De la casa salieron cuatro criados hacia Bytča."),
            line("Los cuatro criados esperaban junto a la puerta."),
            line("El expediente guardó cada nombre en orden."),
            line("Elisabeth no compareció ante el tribunal en enero."),
        ]}
        self.assertEqual(narration_lint.lint(data), [])

    def test_the_pair_threshold_boundary_three_passes_four_refuses(self) -> None:
        # the pair co-occurs without ever sitting adjacent, so only the pair
        # threshold (4) can refuse these — the phrase threshold is not in play
        variants = [
            "Unos contaron lo visto en la sala, otros repitieron lo oído.",
            "La vista de unos quedó mezclada en la hoja con el oído de otros, sin marca.",
            "Lo visto aquel día en la aldea se juntó con lo oído en el camino, sin firma.",
            "Nadie separó en el papel, lo visto aquella mañana, de lo oído la víspera.",
        ]
        three = {"lines": [line(variants[0], "hook", ["c1"])] + [line(v) for v in variants[1:3]]}
        self.assertEqual([f for f in narration_lint.lint(three) if "repetition" in f], [])
        four = {"lines": [line(variants[0], "hook", ["c1"])] + [line(v) for v in variants[1:]]}
        self.assertTrue(any("share 4 sentences" in f for f in narration_lint.lint(four)))


GOOD_PLAN = {
    "hooks": [{"id": "h1", "scene": "s1", "role": "prologue", "intensity": "high"},
              {"id": "h2", "scene": "s4", "role": "chapter", "intensity": "medium"}],
    "resolutions": [{"id": "r1", "scene": "s3", "pays": "h1", "intensity": "medium"},
                    {"id": "r2", "scene": "s7", "pays": "h2", "intensity": "high"}],
    "peak": "r2",
}


class ThePlanCase(unittest.TestCase):
    def broken(self, **change) -> list[str]:
        plan = {**GOOD_PLAN, **change}
        return narration_lint.lint_plan(plan)

    def test_a_good_plan_passes_and_the_whole_writer_output_is_accepted_too(self) -> None:
        self.assertEqual(narration_lint.lint_plan(GOOD_PLAN), [])
        self.assertEqual(narration_lint.lint_plan({"planning": GOOD_PLAN}), [])

    def test_a_plan_with_no_declaration_is_refused(self) -> None:
        self.assertEqual(narration_lint.lint_plan({"title": "x"}), ["plan: `hooks` and `resolutions` are not declared"])

    def test_the_first_hook_must_be_the_prologues_high_and_in_s1(self) -> None:
        bad = [dict(GOOD_PLAN["hooks"][0], intensity="medium"), GOOD_PLAN["hooks"][1]]
        self.assertTrue(any("first hook must be" in f for f in self.broken(hooks=bad)))
        bad = [dict(GOOD_PLAN["hooks"][0], scene="s2"), GOOD_PLAN["hooks"][1]]
        self.assertTrue(any("first hook must be" in f for f in self.broken(hooks=bad)))

    def test_an_unpaid_hook_and_a_resolution_that_pays_nothing_are_found(self) -> None:
        self.assertTrue(any("never paid" in f for f in self.broken(resolutions=[GOOD_PLAN["resolutions"][0]], peak="r1")))
        orphan = [GOOD_PLAN["resolutions"][0], dict(GOOD_PLAN["resolutions"][1], pays="h9")]
        self.assertTrue(any("which is no hook" in f for f in self.broken(resolutions=orphan)))

    def test_a_resolution_before_its_hook_does_not_pay_it(self) -> None:
        early = [dict(GOOD_PLAN["resolutions"][0], scene="s1"), GOOD_PLAN["resolutions"][1]]
        self.assertTrue(any("comes after" in f for f in self.broken(resolutions=early)))

    def test_the_peak_is_one_declared_resolution_and_never_the_first_hooks(self) -> None:
        self.assertTrue(any("exactly one" in f for f in self.broken(peak="r9")))
        self.assertTrue(any("never" in f or "cannot be the first" in f for f in self.broken(peak="r1")))

    def test_an_intensity_outside_high_medium_low_is_found(self) -> None:
        bad = [GOOD_PLAN["hooks"][0], dict(GOOD_PLAN["hooks"][1], intensity="loud")]
        self.assertTrue(any("not high, medium or low" in f for f in self.broken(hooks=bad)))

    def test_a_writer_that_owes_no_hook_declares_none_and_passes(self) -> None:
        self.assertEqual(narration_lint.lint_plan({"hooks": [], "resolutions": [], "peak": None}), [])

    def test_the_command_reads_a_plan_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            plan = Path(directory) / "plan.json"
            plan.write_text(json.dumps(dict(GOOD_PLAN, peak="r1")), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(REAL), "--plan", str(plan)],
                                    capture_output=True, text=True)
        self.assertIn("plan: the peak cannot be the first hook's resolution", result.stdout)


POLICY = {"protected_first_s": 15, "keep_watching_every_min": 10, "gap_ms": 1200,
          "kinds": ["keep_watching", "subscribe", "end_screen"]}
RATE = 150


def make_script(first_scene_words: int = 300) -> dict:
    functions = ["hook", "context", "reveal", "context", "hook", "escalation", "turn", "reveal", "closure"]
    scenes = []
    for number, function in enumerate(functions, 1):
        count = first_scene_words if number == 1 else 300
        scenes.append({"id": f"s{number}", "function": function, "narration": " ".join(["palabra"] * count)})
    return {"scenes": scenes}


CTA_PLAN = {
    "hooks": [{"id": "h1", "scene": "s1", "role": "prologue", "intensity": "high"},
              {"id": "h2", "scene": "s5", "role": "chapter", "intensity": "medium"}],
    "resolutions": [{"id": "r1", "scene": "s3", "pays": "h1", "intensity": "medium"},
                    {"id": "r2", "scene": "s8", "pays": "h2", "intensity": "high"}],
    "peak": "r2",
}


def cta(cid: str, kind: str, scene: str, resolution: str | None = None, **extra) -> dict:
    item = {"id": cid, "kind": kind, "after_scene": scene, "gap_ms": 1200, "text": "Sigue viendo.", "personalised_to": "h2"}
    if resolution:
        item["after_resolution"] = resolution
    item.update(extra)
    return item


def good_ctas() -> dict:
    return {"ctas": [cta("c1", "keep_watching", "s3", "r1", personalised_to="h2"),
                     cta("c2", "subscribe", "s8", "r2"),
                     cta("c3", "end_screen", "end")]}


class TheCtaCase(unittest.TestCase):
    def check(self, ctas: dict, script: dict | None = None, policy: dict | None = None) -> list[str]:
        return narration_lint.lint_ctas(ctas, CTA_PLAN, script or make_script(), policy or POLICY, RATE)

    def test_good_ctas_pass(self) -> None:
        self.assertEqual(self.check(good_ctas()), [])

    def test_no_ctas_is_refused(self) -> None:
        self.assertEqual(self.check({"ctas": []}), ["ctas: `retention` wrote none"])

    def test_there_is_exactly_one_end_screen_and_it_is_last(self) -> None:
        ctas = good_ctas(); del ctas["ctas"][-1]
        self.assertTrue(any("end_screen" in f for f in self.check(ctas)))

    def test_the_subscribe_follows_the_peak_resolution(self) -> None:
        ctas = good_ctas(); ctas["ctas"][1] = cta("c2", "subscribe", "s3", "r1")
        self.assertTrue(any("peak resolution" in f for f in self.check(ctas)))

    def test_a_keep_watching_right_before_a_hook_is_found(self) -> None:
        ctas = good_ctas()
        plan = dict(CTA_PLAN, resolutions=[dict(CTA_PLAN["resolutions"][0], scene="s4"), CTA_PLAN["resolutions"][1]])
        ctas["ctas"][0] = cta("c1", "keep_watching", "s4", "r1", personalised_to="h2")
        found = narration_lint.lint_ctas(ctas, plan, make_script(), POLICY, RATE)
        self.assertTrue(any("right before a hook" in f for f in found))

    def test_a_cta_not_after_a_resolution_is_found(self) -> None:
        ctas = good_ctas(); ctas["ctas"][0] = cta("c1", "keep_watching", "s2", "r1", personalised_to="h2")
        self.assertTrue(any("right after a declared resolution" in f for f in self.check(ctas)))

    def test_a_cta_inside_the_protected_first_seconds_is_found(self) -> None:
        # s1 is 30 words = 12 s at 150 wpm: a CTA after it falls inside the first 15 s
        plan = dict(CTA_PLAN, resolutions=[dict(CTA_PLAN["resolutions"][0], scene="s1"), CTA_PLAN["resolutions"][1]])
        ctas = good_ctas(); ctas["ctas"][0] = cta("c1", "keep_watching", "s1", "r1", personalised_to="h2")
        found = narration_lint.lint_ctas(ctas, plan, make_script(first_scene_words=30), POLICY, RATE)
        self.assertTrue(any("protected first 15 s" in f for f in found))

    def test_the_count_grows_with_the_length_and_is_capped_by_it(self) -> None:
        # 9 scenes of 300 words at 150 wpm = 18 min: one keep-watching per 10 min = at most 1
        ctas = good_ctas()
        ctas["ctas"].insert(1, cta("c1b", "keep_watching", "s8", "r2", personalised_to="h2"))
        self.assertTrue(any("keep-watching CTAs for a 18.0 min video" in f for f in self.check(ctas)))
        longer = {"scenes": make_script()["scenes"] * 1}
        for scene in longer["scenes"]:
            scene["narration"] = " ".join(["palabra"] * 600)   # 36 min
        self.assertEqual([f for f in narration_lint.lint_ctas(ctas, CTA_PLAN, longer, POLICY, RATE) if "keep-watching CTAs for" in f], [])

    def test_two_ctas_closer_than_the_spacing_are_found(self) -> None:
        plan = dict(CTA_PLAN, resolutions=[dict(CTA_PLAN["resolutions"][0], scene="s7"), CTA_PLAN["resolutions"][1]])
        ctas = good_ctas(); ctas["ctas"][0] = cta("c1", "keep_watching", "s7", "r1", personalised_to="h2")
        found = narration_lint.lint_ctas(ctas, plan, make_script(), POLICY, RATE)
        self.assertTrue(any("apart" in f for f in found))

    def test_when_the_peak_is_the_last_scene_the_subscribe_and_the_end_screen_are_one_closing(self) -> None:
        plan = dict(CTA_PLAN, resolutions=[CTA_PLAN["resolutions"][0], dict(CTA_PLAN["resolutions"][1], scene="s9")])
        near = {"ctas": [cta("c2", "subscribe", "s9", "r2"), cta("c3", "end_screen", "end")]}
        self.assertEqual(narration_lint.lint_ctas(near, plan, make_script(), POLICY, RATE), [])
        far = {"ctas": [cta("c2", "subscribe", "s9", "r2", text=" ".join(["palabra"] * 100)), cta("c3", "end_screen", "end")]}
        found = narration_lint.lint_ctas(far, plan, make_script(), POLICY, RATE)
        self.assertTrue(any("one closing gesture" in f for f in found))

    def test_a_peak_earlier_than_the_last_scene_has_no_closing_distance(self) -> None:
        self.assertEqual(self.check(good_ctas()), [])   # subscribe after s8, the end screen after s9: no 30 s rule

    def test_a_kind_the_channel_does_not_allow_and_a_community_with_none_are_found(self) -> None:
        ctas = good_ctas(); ctas["ctas"].insert(1, cta("c1c", "community", "s3", "r1", personalised_to="h2"))
        found = self.check(ctas)
        self.assertTrue(any("does not allow" in f for f in found))
        policy = dict(POLICY, kinds=POLICY["kinds"] + ["community"])
        self.assertTrue(any("declares no community" in f for f in self.check(ctas, policy=policy)))

    def test_a_keep_watching_leans_on_the_next_hook_and_the_subscribe_on_the_hook_the_peak_pays(self) -> None:
        ctas = good_ctas(); ctas["ctas"][0]["personalised_to"] = "h1"
        self.assertTrue(any("next hook after it (h2)" in f for f in self.check(ctas)))
        ctas = good_ctas(); ctas["ctas"][1]["personalised_to"] = "h1"
        self.assertTrue(any("hook the peak pays" in f for f in self.check(ctas)))

    def test_a_cta_that_falls_while_a_hook_is_open_is_found(self) -> None:
        # the real chapter 2: r1 and hook h2 share scene s3, so after s3 h2 is still unpaid
        plan = dict(CTA_PLAN, hooks=[CTA_PLAN["hooks"][0], dict(CTA_PLAN["hooks"][1], scene="s3")])
        ctas = good_ctas(); ctas["ctas"][0] = cta("c1", "keep_watching", "s3", "r1", personalised_to="h2")
        found = narration_lint.lint_ctas(ctas, plan, make_script(), POLICY, RATE)
        self.assertTrue(any("is still open" in f for f in found))

    def test_a_cta_pushes_the_later_ones_back_by_its_own_words_and_silences(self) -> None:
        ctas = good_ctas()
        ctas["ctas"][0]["text"] = " ".join(["palabra"] * 150)   # 60 s of speech
        # c1 falls at 360 s; c2 at 960 s alone, pushed to 960 + 60 + 2.4 = 1022.4 s: 662.4 s apart.
        # Without the push they would be 600 s apart and 11 minutes (660 s) would refuse them.
        eleven = narration_lint.lint_ctas(ctas, CTA_PLAN, make_script(), dict(POLICY, keep_watching_every_min=11), RATE)
        self.assertFalse(any("apart" in f for f in eleven))
        twelve = narration_lint.lint_ctas(ctas, CTA_PLAN, make_script(), dict(POLICY, keep_watching_every_min=12), RATE)
        self.assertTrue(any("apart" in f for f in twelve))

    def test_a_cta_that_names_no_hook_has_no_text_or_too_little_silence_is_found(self) -> None:
        ctas = good_ctas(); ctas["ctas"][0] = cta("c1", "keep_watching", "s3", "r1", personalised_to="h9", text="", gap_ms=100)
        found = self.check(ctas)
        for expected in ("must lean on the next hook", "no text", "less than the channel's 1200 ms"):
            self.assertTrue(any(expected in f for f in found), expected)

    def test_the_real_channels_policy_loads_and_the_command_demands_its_inputs(self) -> None:
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(REAL), "--ctas", "x.json"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--ctas needs --plan, --script and --channel", result.stderr)
        # pasado-oscuro recalibrated 155/198 -> 140/152 on 2026-12-15 (short-v9-style
        # T1: operator verdict on short v8 + measured IndexTTS-2.5 pace — chapter
        # groups 149-165 wpm articulation, delivered globals ~132 chapter / ~139
        # prologue-short; 198 was the Chatterbox voice). desde-el-inmaterium is
        # untouched at 150 with no declared articulation (its IndexTTS pace is
        # unmeasured — do not invent). Both values are locked, neither is loosened.
        expected_rates = {"pasado-oscuro": (140, 152), "desde-el-inmaterium": (150, None)}
        for channel, (reading_rate, articulation) in expected_rates.items():
            profile = yaml.safe_load((ROOT / "channels" / channel / "profile.yaml").read_text(encoding="utf-8"))
            cta_policy = profile["retention"]["cta"]
            self.assertEqual(cta_policy["protected_first_s"], 15)
            self.assertIn("subscribe", cta_policy["kinds"])
            self.assertEqual(profile["narrator"]["reading_rate_wpm"], reading_rate, channel)
            if articulation is None:
                self.assertNotIn("articulation_wpm", profile["narrator"], channel)
            else:
                self.assertEqual(profile["narrator"]["articulation_wpm"], articulation, channel)

    def test_a_channel_with_no_cta_policy_is_refused_by_name_not_a_traceback(self) -> None:
        fixture = ROOT / "channels" / "tmp-lint-no-cta"
        self.addCleanup(shutil.rmtree, fixture, ignore_errors=True)
        fixture.mkdir(parents=True, exist_ok=True)
        (fixture / "profile.yaml").write_text(
            "id: tmp-lint-no-cta\nnarrator:\n  reading_rate_wpm: 150\n", encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            plan = Path(directory) / "plan.json"
            script = Path(directory) / "script.json"
            ctas = Path(directory) / "ctas.json"
            plan.write_text(json.dumps(CTA_PLAN), encoding="utf-8")
            script.write_text(json.dumps(make_script()), encoding="utf-8")
            ctas.write_text(json.dumps(good_ctas()), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(REAL),
                 "--plan", str(plan), "--script", str(script), "--ctas", str(ctas),
                 "--channel", "tmp-lint-no-cta"],
                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("declares no `retention.cta` policy", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("KeyError", result.stderr)


class TheSpokenWordsCase(unittest.TestCase):
    def test_a_speaker_mark_is_not_a_spoken_word(self) -> None:
        text = "NARRADOR (VO): Uno dos tres.\nNARRADOR (VO): Cuatro cinco.\nPERSONAJE (reo): Seis."
        self.assertEqual(narration_lint.spoken_words(text), 6)
        self.assertEqual(narration_lint.spoken_words("CONTRAPARTE (MITO): Siete ocho."), 2)
        self.assertEqual(narration_lint.spoken_words("Sin marcas aqui."), 3)
        dual_scene = {"turns": [
            {"role": "dialogue", "speaker": "MITO", "text": "Uno dos."},
            {"role": "narration", "text": "Tres cuatro cinco."},
        ]}
        self.assertEqual(narration_lint.spoken_words(narration_lint.scene_text(dual_scene)), 5)

class TheDeliveryBandCase(unittest.TestCase):
    def _lines(self, words_per_line: int, count: int, pause_ms: int = 600) -> list:
        lines = [line(" ".join(["palabra"] * words_per_line) + ".") for _ in range(count)]
        for item in lines:
            item["pause_after_ms"] = pause_ms
        return lines

    def test_global_rate_inside_measured_band_passes(self) -> None:
        # 300 words, 128.6s speech at 140wpm articulation + 0 pauses = 128.6s => 140 wpm global
        lines = self._lines(10, 30, pause_ms=0)
        self.assertEqual(narration_lint.lint_delivery_band(lines, "measured", articulation_wpm=140, reading_rate_wpm=140), [])

    def test_global_rate_outside_measured_band_is_found(self) -> None:
        # 300 words, 120s speech at 150wpm + 0 pauses = 120s => 150 wpm global but with huge pauses -> slow
        lines = self._lines(10, 30, pause_ms=10000)
        found = narration_lint.lint_delivery_band(lines, "measured", articulation_wpm=150, reading_rate_wpm=140)
        self.assertTrue(any("outside the 'measured' delivery band" in f for f in found), found)

    def test_fast_global_rate_outside_measured_band_is_found(self) -> None:
        # 300 words at 300wpm articulation, no pauses => 300 wpm
        lines = self._lines(10, 30, pause_ms=0)
        found = narration_lint.lint_delivery_band(lines, "measured", articulation_wpm=300, reading_rate_wpm=140)
        self.assertTrue(any("outside the 'measured' delivery band" in f for f in found), found)

    def test_unknown_pace_token_is_reported(self) -> None:
        lines = self._lines(10, 10)
        found = narration_lint.lint_delivery_band(lines, "frantic", articulation_wpm=150)
        self.assertTrue(any("no calibrated global-rate band" in f for f in found), found)

    def test_missing_pace_token_is_reported(self) -> None:
        lines = self._lines(10, 10)
        found = narration_lint.lint_delivery_band(lines, None, articulation_wpm=150)
        self.assertTrue(any("no delivery pace token" in f for f in found), found)

    def test_scene_pace_flags_exaggerated_local_speed(self) -> None:
        # fast scene: 100 words at 300wpm, no pauses => 300 wpm
        fast = [line(" ".join(["palabra"] * 10) + ".", scene="hook") for _ in range(10)]
        for item in fast:
            item["pause_after_ms"] = 0
        # normal scene: 100 words at 150wpm articulation, 1000ms pauses => 100/(40s+10s)=120 wpm
        normal = [line(" ".join(["palabra"] * 10) + ".", scene="context") for _ in range(10)]
        for item in normal:
            item["pause_after_ms"] = 1000
        found = narration_lint.lint_scene_pace(fast, articulation_wpm=300, reading_rate_wpm=140)
        found += narration_lint.lint_scene_pace(normal, articulation_wpm=150, reading_rate_wpm=140)
        self.assertTrue(any("scene 'hook'" in f and "exaggerated-speed ceiling" in f for f in found), found)
        self.assertFalse(any("scene 'context'" in f for f in found), found)

    def test_the_cap2_script_is_2868_spoken_words_not_3176(self) -> None:
        script = json.loads((ROOT / "tests" / "e2e" / "cta-cap2" / "evidence" / "script.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(narration_lint.spoken_words(s["narration"]) for s in script["scenes"]), 2868)


class TheFloorCase(unittest.TestCase):
    """seo.chapter_floor_min (chapter-scale-seo, 2026-12-15): the estimate
    path narration_lint already had —words over a rate, plus authored
    pauses at articulation— extended with the floor refusal. Under-floor
    chapters are refused with the estimate shown; at-floor passes; a
    channel with no declared floor is never checked."""

    def words_line(self, words: int, pause: int = 600, scene: str = "context") -> dict:
        # one comma-bearing sentence of `words` words, split so no sentence
        # breaks the 22-word ceiling
        text = " ".join(["palabra,"] * (words - 1) + ["palabra."])
        return line(text, scene, ["c1"] if scene == "hook" else [], )
        # (line() signature: text, scene, claims)

    def chapter(self, total_words: int, per_line: int = 20, pause: int = 600) -> list:
        made, remaining = [], total_words
        while remaining > 0:
            take = min(per_line, remaining)
            made.append(self.words_line(take, pause))
            remaining -= take
        return made

    def test_an_under_floor_chapter_is_refused_with_the_estimate_shown(self) -> None:
        # 40 words at 198 wpm articulation + two 600 ms pauses = 13.3 s;
        # a 1-minute floor refuses it and shows the basis
        found = narration_lint.lint_floor(self.chapter(40), 1, articulation_wpm=198)
        self.assertEqual(len(found), 1, found)
        self.assertIn("below the chapter floor 1 min", found[0])
        self.assertIn("0.2 min", found[0])
        self.assertIn("198 wpm articulation", found[0])
        self.assertIn("1.2 s of authored pauses", found[0])

    def test_an_at_floor_chapter_passes(self) -> None:
        # 200 words at 198 wpm = 60.6 s speech, plus ten 600 ms pauses:
        # 66.6 s against a 1-minute floor
        self.assertEqual(narration_lint.lint_floor(self.chapter(200), 1, articulation_wpm=198), [])

    def test_the_reading_rate_fallback_figures_the_estimate_without_double_counting(self) -> None:
        # no measured articulation: the global rate already contains the
        # silences, so pauses are not added again (200 words at 100 wpm = 2.0 min)
        found = narration_lint.lint_floor(self.chapter(200), 3, reading_rate_wpm=100)
        self.assertTrue(any("2.0 min is below the chapter floor 3 min" in f for f in found), found)
        self.assertIn("silences included", found[0])

    def test_no_rate_to_estimate_against_refuses_by_name(self) -> None:
        found = narration_lint.lint_floor(self.chapter(20), 27)
        self.assertTrue(any("no rate is declared" in f for f in found), found)

    def test_lint_carries_the_floor_when_asked_and_skips_it_otherwise(self) -> None:
        data = {"lines": [line("En 1610, el palatino abre la investigación, por orden del rey.", "hook", ["c1"])]}
        self.assertFalse(any("floor" in f for f in narration_lint.lint(data)))
        found = narration_lint.lint(data, floor_min=27, articulation_wpm=198)
        self.assertTrue(any("floor:" in f and "27 min" in f for f in found), found)

    def test_the_command_refuses_an_under_floor_file_on_a_floor_channel(self) -> None:
        # pasado-oscuro declares the 27-minute floor: a two-line proof piece
        # fails this check by design —test scale is not a chapter
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "proof.yaml"
            path.write_text(yaml.safe_dump({"lines": [
                line("En lo alto de la torre, colgaba una campana sin sonido, y aun así sonaba.", "hook", ["c1"]),
                line("Nadie la había oído en cincuenta años, pero sonaba cada noche.")]}), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(path),
                                     "--channel", "pasado-oscuro"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("floor: estimated duration", result.stdout)
        self.assertIn("27 min", result.stdout)
        self.assertIn("floor 1", result.stdout)

    def test_the_command_asks_no_floor_of_a_channel_that_declares_none(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "proof.yaml"
            path.write_text(yaml.safe_dump({"lines": [
                line("En lo alto de la torre, colgaba una campana sin sonido, y aun así sonaba.", "hook", ["c1"])]}), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(path),
                                     "--channel", "desde-el-inmaterium"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("floor 0", result.stdout)


class TheFlagsCase(unittest.TestCase):
    def test_the_ceiling_is_a_flag_not_a_constant(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "s.yaml"
            path.write_text(yaml.safe_dump({"lines": [line("Uno, dos, tres, cuatro, cinco, seis.", "hook", ["c1"])]}), encoding="utf-8")
            run = lambda *extra: subprocess.run([sys.executable, str(ROOT / "tools" / "narration_lint.py"), str(path), *extra], capture_output=True, text=True)
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--ceiling", "4").returncode, 1)


class TheGenreCraftsCase(unittest.TestCase):
    def test_may_regime_allows_opt_in_suspense(self) -> None:
        self.assertEqual(narration_lint.lint_crafts({"lines": [line("La puerta quedó abierta.")]}, ["suspense"], "lore-canon"), [])

    def test_may_not_regime_allows_explainer_and_analysis_and_refuses_fiction(self) -> None:
        self.assertEqual(narration_lint.lint_crafts({"lines": [line("Un paquete UDP.")]}, ["explainer", "analysis"], "technical-documentation"), [])
        self.assertEqual(narration_lint.lint_lenses(["mcphee", "feynman", "talese"], "current-affairs"), [])
        found = narration_lint.lint_crafts({"lines": [line("Un paquete UDP.")]}, ["fantasy"], "technical-documentation")
        self.assertTrue(any("not allowed on regime" in f for f in found), found)
        bad_lens = narration_lint.lint_lenses(["sanderson"], "current-affairs")
        self.assertTrue(any("not allowed on regime" in f for f in bad_lens), bad_lens)
        self.assertEqual(narration_lint.lint_lenses(["sanderson", "tolkien", "martin"], "lore-canon"), [])
        too_many_crafts = narration_lint.lint_crafts({"lines": []}, ["horror", "suspense", "sci-fi", "fantasy"], "fiction-original")
        self.assertTrue(any("max 3" in f for f in too_many_crafts), too_many_crafts)
        too_many_lenses = narration_lint.lint_lenses(["hitchcock", "poe", "king", "jackson"], "fiction-original")
        self.assertTrue(any("max 3" in f for f in too_many_lenses), too_many_lenses)

    def test_horror_cliche_density_and_unknown_craft(self) -> None:
        cliche_doc = {"lines": [line("Sintió sudor frío y sangre helada en las tinieblas.")]}
        found = narration_lint.lint_crafts(cliche_doc, ["horror"], "fiction-original")
        self.assertTrue(any("horror cliché density" in f for f in found), found)
        unknown = narration_lint.lint_crafts({"lines": []}, ["romance"], "fiction-original")
        self.assertTrue(any("unknown craft" in f for f in unknown), unknown)

    def test_forbidden_ai_connectors_are_caught_universally(self) -> None:
        doc = {"lines": [line("La puerta estaba abierta. Sin embargo, nadie entró. En resumen, era tarde.", "s1", ["c1"])]}
        found = narration_lint.lint(doc)
        self.assertTrue(any("connector:" in f and "Sin embargo" in f for f in found), found)
        self.assertTrue(any("connector:" in f and "En resumen" in f for f in found), found)


if __name__ == "__main__":
    unittest.main()

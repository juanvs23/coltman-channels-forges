"""tools/spoken.py: the digits become the words the voice must say.

Run: python3 -m unittest discover -s tests

The cases come from what the voice engine got wrong on 2026-12-08: 1610 read as
"2610", 1492 as "142", 1.500 as "500", "siglo XVI" as "siglo XI", 9:30 as
"9 parientas". Each sentence below is one of them, plus the rules around it.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from spoken import Unresolved, cardinal, spoken  # noqa: E402


class TheCardinalsCase(unittest.TestCase):
    def test_the_years_are_cardinals(self) -> None:
        self.assertEqual(spoken("en 1610 ante"), "en mil seiscientos diez ante")
        self.assertEqual(spoken("estalló en 1847 y"), "estalló en mil ochocientos cuarenta y siete y")
        self.assertEqual(spoken("el 12 de octubre de 1492 llegaron"),
                         "el doce de octubre de mil cuatrocientos noventa y dos llegaron")
        self.assertEqual(spoken("en 2024."), "en dos mil veinticuatro.")

    def test_the_thousands_separator_is_not_a_decimal(self) -> None:
        self.assertEqual(spoken("Murieron 1.250 personas"), "Murieron mil doscientas cincuenta personas")
        self.assertEqual(spoken("12.000 cabezas"), "doce mil cabezas")
        self.assertEqual(spoken("Pagaron 1.500 pesos"), "Pagaron mil quinientos pesos")

    def test_millions_take_de_only_when_exact(self) -> None:
        self.assertEqual(spoken("1.250.000 soldados"), "un millón doscientos cincuenta mil soldados")
        self.assertEqual(spoken("2.000.000 soldados"), "dos millones de soldados")

    def test_a_number_that_is_already_followed_by_mil_stays_a_plain_cardinal(self) -> None:
        self.assertEqual(spoken("40 mil volúmenes y 3 días"), "cuarenta mil volúmenes y tres días")

    def test_hundreds_and_ones_agree_with_the_noun(self) -> None:
        self.assertEqual(spoken("200 personas"), "doscientas personas")
        self.assertEqual(spoken("200 hombres"), "doscientos hombres")
        self.assertEqual(spoken("21 hombres y 21 mujeres"), "veintiún hombres y veintiuna mujeres")
        self.assertEqual(spoken("1 día y 31 días"), "un día y treinta y un días")

    def test_a_year_before_an_article_stays_masculine(self) -> None:
        # "la" ends in -a but is not a noun: the heuristic must not turn a year feminine.
        self.assertEqual(spoken("En 1700 la sala"), "En mil setecientos la sala")

    def test_cardinal_function_edges(self) -> None:
        self.assertEqual(cardinal(0), "cero")
        self.assertEqual(cardinal(100), "cien")
        self.assertEqual(cardinal(101), "ciento uno")
        self.assertEqual(cardinal(100_000), "cien mil")
        self.assertEqual(cardinal(21), "veintiuno")
        self.assertEqual(cardinal(999_999_999).split()[0], "novecientos")


class TheOtherFormsCase(unittest.TestCase):
    def test_decimals_and_percent(self) -> None:
        self.assertEqual(spoken("medía 2,75 metros"), "medía dos con setenta y cinco metros")
        self.assertEqual(spoken("el 3,5 por ciento"), "el tres con cinco por ciento")
        self.assertEqual(spoken("0,05"), "cero con cero cinco")
        self.assertEqual(spoken("Más del 35 % de"), "Más del treinta y cinco por ciento de")
        self.assertEqual(spoken("el 35%."), "el treinta y cinco por ciento.")

    def test_times(self) -> None:
        self.assertEqual(spoken("antes de las 9:30"), "antes de las nueve y media")
        self.assertEqual(spoken("a las 1:15"), "a las una y cuarto")
        self.assertEqual(spoken("a las 9:00"), "a las nueve en punto")
        self.assertEqual(spoken("a las 0:05"), "a las doce y cinco")
        self.assertEqual(spoken("a las 18:40"), "a las seis y cuarenta")

    def test_ranges(self) -> None:
        self.assertEqual(spoken("1914-1918"), "mil novecientos catorce a mil novecientos dieciocho")

    def test_ordinals(self) -> None:
        self.assertEqual(spoken("durante el 2.º asedio"), "durante el segundo asedio")
        self.assertEqual(spoken("la 3.ª vez"), "la tercera vez")
        self.assertEqual(spoken("el 1.er día"), "el primer día")
        self.assertEqual(spoken("el 1.º de mayo"), "el primero de mayo")
        self.assertEqual(spoken("el 10.º"), "el décimo")

    def test_roman_numerals(self) -> None:
        self.assertEqual(spoken("en el siglo XVI"), "en el siglo dieciséis")
        self.assertEqual(spoken("Carlos V"), "Carlos quinto")
        self.assertEqual(spoken("Felipe II"), "Felipe segundo")
        self.assertEqual(spoken("Alfonso XIII"), "Alfonso trece")

    def test_a_lone_letter_is_not_a_number(self) -> None:
        self.assertEqual(spoken("Malcolm X"), "Malcolm X")
        self.assertEqual(spoken("la vitamina C"), "la vitamina C")


class TheRefusalsCase(unittest.TestCase):
    def test_an_ambiguous_decimal_point_is_refused(self) -> None:
        with self.assertRaises(Unresolved):
            spoken("medía 3.5 metros")

    def test_a_date_with_dashes_or_a_fraction_is_refused(self) -> None:
        for text in ("el 12-10-2024", "1/2 litro"):
            with self.assertRaises(Unresolved):
                spoken(text)

    def test_a_number_glued_to_a_letter_is_refused(self) -> None:
        with self.assertRaises(Unresolved):
            spoken("una hoja A4")

    def test_out_of_range_is_refused(self) -> None:
        with self.assertRaises(Unresolved):
            spoken("1.000.000.000 de años")
        with self.assertRaises(Unresolved):
            spoken("el 25.º")


class TheBracketCase(unittest.TestCase):
    def test_a_pause_marker_passes_verbatim(self) -> None:
        self.assertEqual(spoken("Llegó [pause 500ms] y se fue."), "Llegó [pause 500ms] y se fue.")
        self.assertEqual(spoken("Silencio [pause] absoluto"), "Silencio [pause] absoluto")

    def test_digits_outside_brackets_are_still_spelled(self) -> None:
        self.assertEqual(spoken("Fue en 1610 [pause 1s] ante el notario."),
                         "Fue en mil seiscientos diez [pause 1s] ante el notario.")

    def test_any_bracket_span_survives_untouched(self) -> None:
        self.assertEqual(spoken("dijo [nota 3] en voz baja"), "dijo [nota 3] en voz baja")

    def test_a_fraction_inside_brackets_is_not_refused(self) -> None:
        self.assertEqual(spoken("espera [pause 1/2] y sigue"), "espera [pause 1/2] y sigue")


class TheUntouchedCase(unittest.TestCase):
    def test_text_without_numbers_is_returned_as_it_came(self) -> None:
        text = "La silla que había junto a la mesa, estaba vacía… «¿Quién?», preguntó."
        self.assertEqual(spoken(text), text)

    def test_the_result_has_no_digit_left(self) -> None:
        for text in ("en 1610", "1.250 personas", "2,75 metros", "9:30", "siglo XVI", "35 %"):
            self.assertFalse(any(ch.isdigit() for ch in spoken(text)), text)


if __name__ == "__main__":
    unittest.main()

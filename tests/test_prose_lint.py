import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.prose_lint import lint_text


# Minimal brief exact block for the run-D case (chapter 2, dramatic-history).
BRIEF = """
## LOS HECHOS, EN ORDEN
**1.** En 1610 el palatino György Thurzó abrió la investigación por orden del rey de Hungría.
Los notarios tomaron casi trescientas declaraciones en los pueblos alrededor de las propiedades de Elisabeth.
La mayoría no había visto nada: repetían lo que les había llegado. No consta una sola queja formal antes de aquel año.

**2.** Cuatro criados de su casa fueron detenidos e interrogados bajo tortura, que era la forma habitual de arrancar una confesión en aquel siglo.
De sus confesiones salieron entre 36 y 51 muertes.
""".strip()

# Run D corrupted sample (docs/narration-engine.md): "detenimos" corrupts "detenidos",
# and "No hubo una sola queja formal..." turns the brief's "no consta..." unknown into assertion.
RUN_D = """
En 1610, el palatino György Thurzó abrió la investigación por orden del rey
de Hungría; los notarios recorrieron los pueblos alrededor de las
propiedades de Elisabeth Báthory para recoger casi trescientas
declaraciones. La mayoría de los testimonios no aportaba una visión real,
sino que repetía el rumor que ya habitaba en el aire. No hubo una sola
queja formal antes de aquel año. Solo el eco de lo dicho.

Cuatro criados de su casa fueron detenimos e interrogados bajo tortura;
aquella era la forma habitual para arrancar una confesión en aquel siglo.
De sus confesiones salieron entre 36 y 51 muertes. El dolor se volvió
cifra. El veredicto se escribió con sangre.
""".strip().replace("fueron detenidos", "fueron detenimos")


class TestProseLint(unittest.TestCase):
    def test_corrupted_run_d_fails_with_two_named_findings(self):
        found = lint_text(RUN_D, BRIEF)
        self.assertEqual(len(found), 2, found)
        self.assertTrue(any("detenimos" in f and "detenidos" in f for f in found), found)
        self.assertTrue(any("status" in f and "No hubo" in f for f in found), found)

    def test_clean_text_passes(self):
        clean = RUN_D.replace("detenimos", "detenidos").replace("No hubo una sola", "No consta una sola")
        self.assertEqual(lint_text(clean, BRIEF), [])


if __name__ == "__main__":
    unittest.main()

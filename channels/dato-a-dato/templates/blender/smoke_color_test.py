"""Smoke test for Dato vs Dato Blender base kit — verifies EEVEE Standard hex fidelity."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
import lab_scene as lab  # noqa: E402


def main() -> None:
    lab.reset_scene(width=1280, height=720, fps=30)

    mat_board = lab.make_matte_material("MatBoard", lab.PALETTE["board"], roughness=0.88)
    mat_mid = lab.make_matte_material("MatMid", lab.PALETTE["matte_mid"], roughness=0.72)
    mat_dato = lab.make_emissive_material("MatDato", lab.PALETTE["dato"], strength=1.0)
    mat_mito = lab.make_emissive_material("MatMito", lab.PALETTE["mito"], strength=1.0)
    mat_ok = lab.make_emissive_material("MatOk", lab.PALETTE["verified"], strength=1.0)

    # Matte plinth + laboratory test blocks (color + bevel + lighting smoke).
    lab.add_beveled_box("BasePlinth", (0.0, 0.0, -0.15), (4.8, 3.2, 0.3), mat_board, bevel_width=0.05)
    lab.add_beveled_box("SampleWall", (0.0, 1.35, 0.9), (4.6, 0.25, 1.8), mat_mid, bevel_width=0.04)

    # Pure emissive swatches facing camera so rendered RGB can be measured directly.
    lab.add_beveled_box("DatoSwatch", (-1.3, 0.0, 0.72), (0.9, 0.45, 0.9), mat_dato, bevel_width=0.06)
    lab.add_beveled_box("MitoSwatch", (0.0, 0.0, 0.72), (0.9, 0.45, 0.9), mat_mito, bevel_width=0.06)
    lab.add_beveled_box("VerifiedSwatch", (1.3, 0.0, 0.72), (0.9, 0.45, 0.9), mat_ok, bevel_width=0.06)

    lab.add_lab_lights()
    lab.add_camera(location=(0.0, -5.8, 2.5), target=(0.0, 0.1, 0.65), lens_mm=44.0)

    out_png = HERE / "smoke" / "color-check.png"
    lab.render_frame(out_png, frame=1)
    print(f"RENDERED {out_png}")


if __name__ == "__main__":
    main()

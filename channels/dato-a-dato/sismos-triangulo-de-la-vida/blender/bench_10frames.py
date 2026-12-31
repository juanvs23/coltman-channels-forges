"""Benchmark 10 animated frames in Blender 5.2 EEVEE Standard for 1:1 speed check."""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import room_cutaway as rc  # noqa: E402
import lab_scene as lab  # noqa: E402


def main() -> None:
    rc.build_room()
    cam = lab.add_camera(location=(6.1, -9.2, 4.15), target=(-0.05, 0.15, 1.05), lens_mm=40.0)
    out_dir = HERE / "bench_10"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Animate lateral shake on all room objects + camera drift across 10 frames (t = 0.5..0.8s)
    t_all0 = time.perf_counter()
    times = []
    for f in range(1, 11):
        t = 0.5 + (f - 1) / 30.0
        env = min(1.0, max(0.0, (t - 0.5) / 0.6))
        ang = 0.58 + (0.42 - 0.58) * (t / 5.0)
        cam.location = (math.sin(ang) * 11.0, -math.cos(ang) * 11.0, 4.15)
        cam.rotation_euler = (Vector((-0.05, 0.15, 1.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        for obj in bpy.data.objects:
            if obj.name.startswith("Sofa"):
                obj.location.x = obj.location.x + env * math.sin(t * 9.0) * 0.005
        t0 = time.perf_counter()
        lab.render_frame(out_dir / f"f_{f:04d}.png", frame=f)
        dt = time.perf_counter() - t0
        times.append(dt)
        print(f"FRAME {f:02d}: {dt:.2f}s", flush=True)

    total = time.perf_counter() - t_all0
    avg = sum(times) / len(times)
    warm_avg = sum(times[1:]) / max(1, len(times) - 1)
    print(f"BLENDER_BENCH total_10f={total:.2f}s avg={avg:.2f}s warm_avg={warm_avg:.2f}s est_150f={warm_avg*150:.1f}s")


if __name__ == "__main__":
    main()

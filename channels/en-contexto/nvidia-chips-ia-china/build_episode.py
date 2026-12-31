#!/usr/bin/env python3
"""Mix all 4 audio masters and build 16:9 + 3x 9:16 compositions for Pilot #1."""

from __future__ import annotations

import json
import sys
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
TEMPLATES = EP_DIR.parent / "templates"
sys.path.insert(0, str(TEMPLATES))

import build_audio_mix  # type: ignore
import build_episode_16x9  # type: ignore
import build_short_9x16  # type: ignore

SHORT_META = {
    "short-1": {
        "kicker": "EN CONTEXTO · CASO REAL",
        "title_html": "Un <span class=\"hl\">secador de pelo</span> burló los controles",
        "stat": "DOJ",
        "stat_label": "Expediente judicial EE. UU.",
        "cards": [
            {"from": 0, "num": "01 · EL TRUCO", "title": "Calor + etiquetas", "note": "Despegaron series de servidores reales antes de inspección.", "tone": "yellow"},
            {"from": 5, "num": "02 · EL ENGAÑO", "title": "Cajas vacías", "note": "Almacenes falsos en terceros países; chips reales a China.", "tone": "red"},
            {"from": 8, "num": "03 · SINGAPUR", "title": "Caso Megaspeed", "note": "Cargos penales y ley nueva de rastreo en Washington.", "tone": "blue"},
        ],
        "cta": "Mira la ley completa en el canal",
    },
    "short-2": {
        "kicker": "EN CONTEXTO · S. 6088",
        "title_html": "La ley de chips IA <span class=\"hl\">NO trae botón</span> de apagado",
        "stat": "1 año",
        "stat_label": "Plazo para verificar ubicación",
        "cards": [
            {"from": 0, "num": "01 · REGLA BASE", "title": "Blackwell y H200", "note": "Presunción de denegación + aviso de 15 días al Congreso.", "tone": "blue"},
            {"from": 7, "num": "02 · MITO VS LEY", "title": "Rastrear, no freír", "note": "Auditorías o pings; prohíbe exigir kill switch remoto.", "tone": "green"},
            {"from": 10, "num": "03 · LA NUBE", "title": "12M TPP + multas", "note": "Cierra alquiler remoto y duplica sanciones civiles.", "tone": "yellow"},
        ],
        "cta": "Quién gana y quién pierde en el canal",
    },
    "short-3": {
        "kicker": "EN CONTEXTO · 331–0",
        "title_html": "Trump amagó con vetar… y votaron <span class=\"hl\">331 a 0</span>",
        "stat": "-4.6%",
        "stat_label": "Nvidia · 22 dic 2026 ($134.93)",
        "cards": [
            {"from": 0, "num": "01 · ARITMÉTICA", "title": "Veto sin margen", "note": "Consenso unánime en Senado y 331–0 en la Cámara.", "tone": "yellow"},
            {"from": 5, "num": "02 · IMPACTO GLOBAL", "title": "Bolsa, China y UE", "note": "NVDA cae; Pekín amenaza represalias; Europa protesta.", "tone": "red"},
            {"from": 10, "num": "03 · TU BOLSILLO", "title": "Nube más cara", "note": "Auditorías y costos que bajan hasta los servicios de IA.", "tone": "blue"},
        ],
        "cta": "Análisis completo con fuentes en el canal",
    },
}


def main() -> None:
    # 1. Audio masters (Editorial beds + subtle factory SFX)
    build_audio_mix.build_mix(
        EP_DIR, "long", EP_DIR / "script/segmented.yaml",
        bed_name="electronica-downtempo",
        sfx_events=[
            (0.2, "pop.mp3", -14.0),
            (1.8, "ping.mp3", -15.0),
        ],
    )
    for sid, bed in [("short-1", "electronica-downtempo"), ("short-2", "electronica-suave-4x4"), ("short-3", "electronica-sobria")]:
        build_audio_mix.build_mix(
            EP_DIR, sid, EP_DIR / f"script/{sid}_seg.yaml",
            bed_name=bed,
            sfx_events=[(0.15, "pop.mp3", -14.0)],
        )

    # Add beat-aligned subtle transitions on long if needed (already mixed above cleanly)
    # 2. HyperFrames compositions
    build_episode_16x9.build_16x9(EP_DIR, "long")
    for sid, meta in SHORT_META.items():
        build_short_9x16.build_short(EP_DIR, sid, meta)

    print("DONE building audio + HyperFrames compositions for Pilot #1!")


if __name__ == "__main__":
    main()

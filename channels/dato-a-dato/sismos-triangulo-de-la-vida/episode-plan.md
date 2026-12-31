# Dato vs Dato — Piloto #1: «Triángulo de la vida» vs realidad sísmica

- **Régimen:** `curious-facts` (`dramatisation: may_not` — ameno, claro, lineal paso a paso, en contrapunto, sin burla).
- **Fórmula visual (v2 aprobada):** `branding/visual-motion-spec.md` (`dark_always`: `#222326` tablero, `#15171A` escenario 3D, `#03F7FD` cyan `DATO`, `#FD8B03` naranja `MITO`, `#18A87A` `VERIFICADO`, `#F5A623` `¿TÚ QUÉ CREES?`, logo DD oficial).
- **Ambiente especial del episodio:** **cuarto en corte + mesa de sacudida sismológica** (una misma maqueta mate en **Three.js + `THREE.Box3`** dentro de HyperFrames, reutilizada en mito, ondas P/S, caída de objetos y adobe + traza sismográfica sutil en SVG).
- **Audio aprobado:** dúo **`dato-mito`** (hombre `#FD8B03`, `~136 Hz`, vía `--cast MITO=dato-mito`) ↔ **`dato-narradora`** (mujer `#03F7FD`, `~215 Hz`) · música **`electronica-downtempo`** (`E2` default) / **`electronica-suave-4x4`** (`E1` secundaria, `bed_db: -6`, `music_gain_db: -10.46`) · SFX de `assets/sfx/sfx-map.yaml`.
- **Duración objetivo:** **~8–12 min** (ritmo `145–160 wpm` ≈ `1,200–1,800` palabras habladas).
- **Stack visual:** **~85–90% HTML + SVG (GSAP) en HyperFrames** + **1 maqueta protagonista Three.js + `Box3` en 2–3 ángulos/estados** + **0–2 imágenes generadas** (solo soporte si aplica).
- **Claims:** `claims-brief.yaml` + `verifier-report.json` (`verdict: pass_with_gaps`, 2026-12-25; 5 `fixes[]` aplicados).

## Estructura lineal en contrapunto (1 tema, mito → paso a paso → lo real)

| Bloque | Tiempo aprox. | Contrapunto (`MITO` vs `DATO`) | Visual principal (Ambiente: cuarto sísmico `#15171A`) |
|---|---:|---|---|
| **0. Apertura (paradoja + choque)** | `0:00–0:45` | `MITO` abre directo en frase 1 («nunca te metas bajo la mesa…») → `DATO` plantea la prueba + `¿TÚ QUÉ CREES?` (A vs B). Sin intro lenta. | **Logo DD discreto (0.8 s)** → **Tarjeta `MITO` izq. (`#FD8B03`)** + **Pausa `¿TÚ QUÉ CREES?`**. |
| **1. De dónde salió la idea** | `0:45–2:00` | `MITO` explica por qué suena lógico → `DATO` traza origen (Doug Copp, correos virales; *no citar año sin fuente primaria*). | **Línea temporal SVG** (origen viral → rechazo oficial USGS/Cruz Roja → redes) en `IBM Plex Mono`. |
| **2. Paso 1 — Cómo llega un sismo** | `2:00–3:45` | `MITO` pregunta por el colapso plano → `DATO` explica ondas P (`5–8 km/s`) vs S (`3–5 km/s`) y alerta temprana (`ShakeAlert`). | **SVG animado Ondas P (cyan) vs S (naranja)** + barra de alerta temprana. |
| **3. Paso 2 — Qué te lesiona de verdad** | `3:45–5:45` | `DATO` separa **lesiones en edificios comerciales NZ** (`61%` no estructural, `42%` contenidos; `~90%` leves) vs **muertes en colapso** (`>75%` global; `>90%` adobe/mampostería en casos como Bam 2003). | **Gráfico comparativo SVG de barras animadas** (`#03F7FD` vs `#FD8B03`) + pie de fuente (`MBIE/NZSEE` · `USGS OFR 2008-1160`). |
| **4. Paso 3 — El «triángulo» en la maqueta** | `5:45–7:30` | `MITO` defiende el hueco al lado del sofá → `DATO` prueba losa + sacudida lateral en el cuarto en corte. | **Three.js + `Box3` (`#15171A`)**: cuarto en corte + mueble deslizándose + overlay SVG + **sello `MITO DESMONTADO`**. |
| **5. Objeción extra — ¿Y el marco de la puerta?** | `7:30–8:30` | `MITO` lanza la duda escolar → `DATO` muestra estructura moderna + puerta batiente. | **SVG planta/corte simple** + **sello `MITO DESMONTADO`**. |
| **6. Allí está el detalle (adobe y límites)** | `8:30–9:30` | `MITO` pregunta por adobe/mampostería sin refuerzo → `DATO` marca el límite con honestidad + gap ético (sin ensayo controlado). | **Tarjeta `CON MATIZ` (`#F5A623`)** + **misma maqueta Three.js** en variante muro sin refuerzo vs marco sismorresistente. |
| **7. Cierre — Lo real + pregunta abierta** | `9:30–10:30` | Resumen lineal de 3 pasos (**Agacharse · Cubrirse · Sujetarse**) + **sello `VERIFICADO` (`#18A87A`)** + pregunta real para comentarios. | **3 tarjetas en secuencia** + logo DD + invitación al próximo tema. |

## Shorts derivados (3 × 90 s autoconclusivos, 1080×1920, modo oscuro `#15171A`, apuntan al canal)

1. **Short 1 (`~90 s`):** *«¿Por qué falla el "triángulo de la vida"?»* — Arco completo (mito → prueba en maqueta Three.js → `MITO DESMONTADO` → qué hacer) + cierre apuntando al canal.
2. **Short 2 (`~90 s`):** *«La onda P te avisa antes del golpe»* — Arco completo (mito → SVG Ondas P vs S → ShakeAlert → regla práctica) + cierre apuntando al canal.
3. **Short 3 (`~90 s`):** *«¿El marco de la puerta es el lugar más seguro?»* — Arco completo (mito escolar → origen adobe → realidad moderna → qué hacer) + cierre apuntando al canal.

## Títulos SEO candidatos (probar en publicación)
- *«¿Sirve el "Triángulo de la Vida" en un sismo? Lo que dicen los datos reales»*
- *«El mito del triángulo de la vida desmontado con física sísmica»*
- *«Por qué te enseñaron mal qué hacer en un terremoto (y qué sí funciona)»*

## Siguiente paso
1. Escribir guion dual-voz con **`facts-dual-writer`** + pasada obligatoria de **`oficio humanizer`** (`rewrite`, frases ≤22 palabras, cero calcos IA), usando estrictamente `claims-brief.yaml` + `verifier-report.json`.
2. Pasar **`retention` → `segmenter` → `narration_lint.py` → `guion.py`** (prueba real de la cadena dual-voz en fábrica).
3. Construir **`templates/components/` (P0.3)** + inserto **Three.js + `Box3` multi-instante** → mezclar audio (`voice-forge` + `music_mix.py` + `sfx_mix.py`) → render HyperFrames (`--gpu --browser-gpu`) → H.265 NVENC (`cq 23`) + miniatura `1280×720` + 3 Shorts (`90 s` autoconclusivos → canal).

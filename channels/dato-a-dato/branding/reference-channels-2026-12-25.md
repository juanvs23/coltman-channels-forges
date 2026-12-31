# Referentes de Dato vs Dato — Análisis real (YouTube Data API, 2026-12-25)

Datos extraídos en vivo con `creator-research` (`get_channel_about`, `list_videos`, `get_transcript`, `get_video_heatmap`).

## 1. Tabla comparativa

| Canal | Antigüedad | Subs | Vistas totales | Videos | Duración fuerte | Señales medidas |
| --- | --- | ---: | ---: | ---: | --- | --- |
| **CuriosaMente** (`@curiosamente`) | 2013-10 | 4.67M | 1.01B | 973 | Largos `8–12 min` · Shorts `54–74 s` | `~152 wpm`; *¿Capitalismo o socialismo?* `6.89M` (`3.41%` likes, `29K` com.); Shorts recientes `2.39M` y `1.58M`. |
| **Te lo Pinto** (`@telopintofacil` / *Mr Sticky*) | 2024-04 | 634K | 148.5M | 352 | Largos `19–30 min` | Outlier reciente `1.89M` en 7 días (`nzERQA-KpVI`, `0.45%` likes, `99` com.). Cero gráficos recargados; abre con paradoja directa. |
| **Los Ecomonos** (`@ecomonos`) | 2025-03 | 477K | 46.4M | 130 | Largos `8–12 min` | *Socialismo con plátanos* `731K` (**`7.01%` likes**, `3,700` com., `145 wpm`); *Coche vs Leasing* `1.40M`. Metáfora única recurrente. |
| **Ambos Bandos** (`@ambosbandos`) | 2026-10 | 53 | 18.5K | 28 | Largos `22–25 min` | Waterloo `1,980` vistas (`0.71%` likes, `91 wpm`). Buena premisa editorial, arranque lento e intro atmosférica de ~30 s. |

## 2. Qué tomamos para `Dato vs Dato` (y qué evitamos)

### Tomar
1. **De `Te lo Pinto`:** simplicidad radical. Piezas geométricas legibles en 0.5 s en el móvil; la claridad del argumento vence al fotorrealismo. Abrir en la frase 1 con una **paradoja o choque concreto**.
2. **De `Los Ecomonos`:** **1 metáfora/maqueta recurrente por episodio** (en lugar de mil escenas sueltas), frases directas, humor ligero y participación alta en comentarios.
3. **De `CuriosaMente`:** ritmo de **`145–160 wpm`**, duración **`8–12 min`**, cierre con pregunta abierta real, y **Shorts (`50–70 s`) como embudo real**.
4. **De `Ambos Bandos`:** mostrar con respeto los **dos lados** (pero en contraste ágil `MITO` vs `DATO`, nunca una narración lenta).

### Evitar
- Intros lentas/atmosféricas (`91 wpm`, 30 s sin pregunta ni paradoja).
- Fotorrealismo caro en Blender que retrasa producción y no mejora comprensión.
- Títulos genéricos sin tensión A vs B o sin mito reconocible.

## 3. Impacto directo en Blender 3D y animaciones

- **Blender 3D (`EEVEE`, `View Transform: Standard`):** **maquetas minimalistas tipo "ficha de laboratorio"** (piezas simples biseladas, mate `#2A2D32`/`#1D2025`, fondo `#15171A`, acentos `#03F7FD` cyan `DATO` y `#FD8B03` naranja `MITO`).
- **1 maqueta protagonista reutilizada** durante todo el episodio (en Piloto #1: *el mismo cuarto-sección* para mostrar el mito, ondas P, ondas S, caída de objetos y adobe — coherencia visual instantánea).
- **Animaciones:** curvas secas de instrumento (`cubic-bezier(0.22, 1, 0.36, 1)`), `MITO` entra por la izquierda (naranja) ↔ `DATO` desliza por la derecha (cyan), cambio visual cada `4–7 s`, transiciones `200–280 ms` compartiendo `#15171A`.

## 4. Hallazgos visuales reales en miniaturas (`branding/refs/`)

- **`CuriosaMente` (`curiosamente-capitalismo.jpg`):** composición **1 vs 1 simétrica** con **`VS`** central y contraste frío (izq.) vs cálido (der.) — valida exactamente nuestro código cyan `#03F7FD` vs naranja `#FD8B03` y logo `DD`.
- **`Te lo Pinto` (`telopinto-soldados.jpg`):** pantalla dividida **antes → después** con una flecha gruesa, **0 palabras**. Se lee en 0.2 s en móvil.
- **`Los Ecomonos` (`ecomonos-socialismo.jpg`):** minimalismo extremo (mono + flecha + plátano sobre fondo limpio, **0 palabras**). En comentarios, su código propio genera comunidad leal (`3,800` y `2,200` likes en los dos comentarios top).
- **`Ambos Bandos` (`ambosbandos-waterloo.jpg`):** sobrecargada (mapa + explosiones + banderas + 3 líneas de texto gigante). Confirma que **menos elementos y mayor contraste** ganan siempre.

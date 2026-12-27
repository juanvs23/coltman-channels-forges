# Competencia: cadencia real (ES + EN) — canales activos channel-studio

- Fecha: 2026-12-27
- Alcance: SOLO LECTURA de investigación (este archivo es el reporte guardado pedido por el operador).
- Fuentes reales:
  - `creator-research.list_videos` (YouTube vía yt-dlp), `strategy=recent`, `limit=30` por canal. Snapshot 2026-12-27.
  - `creator-research.analyze_creator` (ronda 1, muestra 20) para confirmaciones.
  - Local: `channels/dato-a-dato/seo-research-2026-12-24.md`, `channels/en-contexto/seo-research-2026-12-26.md` (señales demanda YouTube Data API; no cadencia).
- Limitaciones: `websearch` sin resultados; `tubemind` `invalid_grant`; páginas YouTube no renderizables por curl/webfetch. La cadencia es de la muestra reciente (30) y mezcla formatos del canal.
- Cálculo: mediana de días entre publicaciones (gaps consecutivos). **Largo = >180 s**. **Short = ≤180 s** (se reporta también ≤60 s). `posts/sem = 7 / mediana_gap`. *N/A* = sin suficientes piezas para mediana. Artefacto: shorts publicados el mismo día pueden dar mediana 0.

## Regla de proyecto (comparación)

- `AGENTS.md` §8: “Entre video largo y video largo hay ≥7 días…”; ratio 1 long : 3 shorts (pasado-oscuro); shorts 85–88 s (≤90).
- Perfiles (`delivery.ratio`): 1:3 en pasado-oscuro, dato-a-dato, en-contexto, tecnologia-sin-humo, el-umbral. `desde-el-inmaterium`: largo 28–32 min.
- Traducción práctica: “1 largo/semana” = 1 long/sem máx (≥7 días) + 3 shorts por long.

---

## 1) Lista exacta de canales medidos (ronda 2)

Base: 37 canales únicos medidos (+1 extra). Memorias de Pez aparece en 2 nichos (misma medición).

| # | Canal | Idioma | Nicho usado |
|---:|---|:---:|---|
| 1 | Magnus Mefisto (@MagnusMefisto) | ES | pasado-oscuro |
| 2 | Pero Eso Es Otra Historia (@PeroEsoEsOtraHistoria) | ES | pasado-oscuro |
| 3 | Memorias de Pez (@MemoriasDePez) | ES | pasado-oscuro / en-contexto |
| 4 | Wendigoon (@Wendigoon) | EN | pasado-oscuro |
| 5 | The Why Files (@TheWhyFiles) | EN | pasado-oscuro |
| 6 | MrBallen (@MrBallen) | EN | pasado-oscuro |
| 7 | 3Huntle0 (UCDEWsKupQhosFAXq5afxH5Q) | ES | desde-el-inmaterium (verificación aparte) |
| 8 | La Voz de Horus (@LaVozdeHorus) | ES | desde-el-inmaterium (mixto) |
| 9 | Luetin09 (@Luetin09) | EN | desde-el-inmaterium |
| 10 | Baldermort (@Baldermort) | EN | desde-el-inmaterium |
| 11 | WesHammer (@WesHammer) | EN | desde-el-inmaterium |
| 12 | Oculus Imperia (@OculusImperia) | EN | desde-el-inmaterium |
| 13 | Curiosamente (@Curiosamente) | ES | dato-a-dato |
| 14 | QuantumFracture (@QuantumFracture) | ES | dato-a-dato |
| 15 | CdeCiencia (@CdeCiencia) | ES | dato-a-dato |
| 16 | Kurzgesagt (@kurzgesagt) | EN | dato-a-dato |
| 17 | Veritasium (@veritasium) | EN | dato-a-dato |
| 18 | MinutePhysics (@MinutePhysics) | EN | dato-a-dato |
| 19 | VisualPolitik (@VisualPolitik) | ES | en-contexto |
| 20 | El Orden Mundial / EOM (@ElOrdenMundial) | ES | en-contexto |
| 21 | Johnny Harris (@johnnyharris) | EN | en-contexto |
| 22 | RealLifeLore (@RealLifeLore) | EN | en-contexto |
| 23 | CaspianReport (@CaspianReport) | EN | en-contexto |
| 24 | TLDR News Global (@TLDRnewsGLOBAL) | EN | en-contexto |
| 25 | Nate Gentile (@NateGentile7) | ES | tecnologia-sin-humo |
| 26 | DotCSV (@DotCSV) | ES | tecnologia-sin-humo |
| 27 | midudev (@midudev) | ES | tecnologia-sin-humo |
| 28 | Fireship (@Fireship) | EN | tecnologia-sin-humo |
| 29 | ByteByteGo (@ByteByteGo) | EN | tecnologia-sin-humo |
| 30 | NetworkChuck (@NetworkChuck) | EN | tecnologia-sin-humo |
| 31 | Two Minute Papers (@TwoMinutePapers) | EN | tecnologia-sin-humo |
| 32 | Relatos de la Noche (@RelatosdelaNoche) | ES | el-umbral |
| 33 | DrossRotzank (@DrossRotzank) | ES | el-umbral |
| 34 | MundoCreepy (@MundoCreepy) | ES | el-umbral |
| 35 | Mr. Nightmare (@MrNightmare) | EN | el-umbral |
| 36 | Nexpo (@Nexpo) | EN | el-umbral |
| 37 | Isaac Arthur (@isaacarthurSFIA) | EN | el-umbral |
| 38 | (extra) The Infographics Show (@TheInfographicsShow) | EN | adyacente dark/educativo |

---

## 2) Medición por canal (ronda profunda, ES + EN)

### 2.1 pasado-oscuro (historia oscura / misterio histórico)

| Competidor | Idioma | n | Mediana gap (días) | Posts/sem (mix) | Largos (>180s) | Shorts (≤180s / ≤60s) | Largos/sem | Shorts/sem | Duración mediana (total) | Dur. mediana largo | Dur. mediana short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Magnus Mefisto | ES | 30 | 2.01 | 3.49 | 20 | 10 / 5 | 1.78 | 1.83 | 23.3 min | 31.3 min | 69 s |
| Pero Eso Es Otra Historia | ES | 30 | 3.21 | 2.18 | 14 | 16 / 2 | 0.63 | 7.55 | 2.9 min* | 53.8 min | 106 s |
| Memorias de Pez (frontera historia/actualidad) | ES | 30 | 1.33 | 5.26 | 29 | 1 / 1 | 4.69 | N/A | 19.4 min | 19.6 min | 0 s |
| Wendigoon | EN | 30 | 20.08 | 0.35 | 30 | 0 / 0 | 0.35 | N/A | 116.9 min | 116.9 min | N/A |
| The Why Files | EN | 30 | 3.00 | 2.33 | 27 | 3 / 2 | 2.28 | 0.31 | 145.0 min | 165.1 min | 52 s |
| MrBallen | EN | 30 | 1.00 | 7.00 | 23 | 7 / 3 | 3.50 | 7.00 | 30.6 min | 33.5 min | 71 s |

\* Mediana total baja por mezcla con shorts; largo típico ~54 min cada ~11 días.

**ES vs EN:** ES comparable narrado (PEEOH) 0.63 largos/sem. EN 0.35–3.50 (Wendigoon lento/largo; MrBallen alto volumen de equipo).
**Vs 1 largo/sem:** alineada/realista.

### 2.2 desde-el-inmaterium (lore Warhammer 40K)

| Competidor | Idioma | n | Mediana gap (días) | Posts/sem (mix) | Largos (>180s) | Shorts (≤180s / ≤60s) | Largos/sem | Shorts/sem | Duración mediana (total) | Dur. mediana largo | Dur. mediana short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3Huntle0 | ES | 30 | 7.94 | 0.88 | 29 | 1 / 1 | 0.94 | N/A | 21.8 min | 21.9 min | 0 s |
| La Voz de Horus (mixto gameplay/podcast) | ES | 30 | 5.42 | 1.29 | 24 | 6 / 1 | 1.15 | 0.20 | 99.7 min | 126.8 min | 84 s |
| Luetin09 | EN | 30 | 19.82 | 0.35 | 30 | 0 / 0 | 0.35 | N/A | 77.9 min | 77.9 min | N/A |
| Baldermort | EN | 30 | 7.00 | 1.00 | 28 | 2 / 1 | 1.00 | 5.70* | 35.6 min | 36.0 min | 78 s |
| WesHammer | EN | 30 | 11.71 | 0.60 | 30 | 0 / 0 | 0.60 | N/A | 38.1 min | 38.1 min | N/A |
| Oculus Imperia | EN | 30 | 20.24 | 0.35 | 30 | 0 / 0 | 0.35 | N/A | 37.2 min | 37.2 min | N/A |

\* Baldermort shorts: 2 en muestra (gap 1.23d entre esos 2) → inestable.

**ES vs EN:** ES narrado comparable (3Huntle0) 0.94/sem. EN puro 0.35–1.0/sem (mediana ~0.48).
**Vs 1 largo/sem:** ligeramente ambiciosa pero defendible.

### 2.3 dato-a-dato (mitos vs ciencia/datos)

| Competidor | Idioma | n | Mediana gap (días) | Posts/sem (mix) | Largos (>180s) | Shorts (≤180s / ≤60s) | Largos/sem | Shorts/sem | Duración mediana (total) | Dur. mediana largo | Dur. mediana short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Curiosamente | ES | 30 | 2.37 | 2.96 | 15 | 15 / 3 | 1.00 | 1.00 | 5.5 min | 10.2 min | 92 s |
| QuantumFracture | ES | 30 | 2.18 | 3.21 | 11 | 19 / 0 | 1.75 | 2.23 | 1.9 min | 44.8 min | 98 s |
| CdeCiencia | ES | 30 | 1.97 | 3.56 | 9 | 21 / 19 | 0.78 | 5.33 | 42 s | 12.4 min | 35 s |
| Kurzgesagt | EN | 30 | 2.15 | 3.26 | 10 | 20 / 0 | 0.58 | 3.50 | 78 s | 14.6 min | 72 s |
| Veritasium | EN | 30 | 3.09 | 2.26 | 8 | 22 / 1 | 0.59 | 1.42 | 90 s | 36.0 min | 75 s |
| MinutePhysics | EN | 30 | 12.99 | 0.54 | 18 | 12 / 12 | 0.30 | 0.33 | 4.2 min | 5.2 min | 39 s |

**ES vs EN:** ES largos/sem 0.78–1.75 (mediana ~1.0). EN 0.30–0.59 (mediana ~0.59). Grandes EN: pocos largos de alta producción + shorts.
**Vs 1 largo/sem:** alineada.

### 2.4 en-contexto (noticias/geopolítica/actualidad explicada)

| Competidor | Idioma | n | Mediana gap (días) | Posts/sem (mix) | Largos (>180s) | Shorts (≤180s / ≤60s) | Largos/sem | Shorts/sem | Duración mediana (total) | Dur. mediana largo | Dur. mediana short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| VisualPolitik | ES | 30 | 1.00 | 7.00 | 26 | 4 / 4 | 6.82 | artefacto* | 20.9 min | 21.8 min | 50 s |
| Memorias de Pez | ES | 30 | 1.33 | 5.26 | 29 | 1 / 1 | 4.69 | N/A | 19.4 min | 19.6 min | 0 s |
| El Orden Mundial (EOM) | ES | 30 | 1.00 | 7.00 | 11 | 19 / 5 | 1.74 | 7.00 | 1.9 min | 16.9 min | 94 s |
| Johnny Harris | EN | 30 | 2.00 | 3.50 | 9 | 21 / 3 | 0.40 | 3.50 | 1.8 min | 50.4 min | 91 s |
| RealLifeLore | EN | 30 | 8.97 | 0.78 | 30 | 0 / 0 | 0.78 | N/A | 33.3 min | 33.3 min | N/A |
| CaspianReport | EN | 30 | 9.27 | 0.76 | 30 | 0 / 0 | 0.76 | N/A | 16.2 min | 16.2 min | N/A |
| TLDR News Global | EN | 30 | 1.00 | 6.98 | 30 | 0 / 0 | 6.98 | N/A | 8.7 min | 8.7 min | N/A |

\* Artefacto: 4 shorts con gaps mismo día (mediana 0).

**ES vs EN:** dos modelos. (A) Reactor diario: VisualPolitik 6.82, Memorias 4.69, TLDR 6.98. (B) Explainer profundo: RLL 0.78, Caspian 0.76, Johnny Harris 0.40 largos + 3.5 shorts.
**Vs 1 largo/sem:** insuficiente para actualidad reactiva; aceptable para explainer evergreen.

### 2.5 tecnologia-sin-humo (tech/herramientas/IA/software)

| Competidor | Idioma | n | Mediana gap (días) | Posts/sem (mix) | Largos (>180s) | Shorts (≤180s / ≤60s) | Largos/sem | Shorts/sem | Duración mediana (total) | Dur. mediana largo | Dur. mediana short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nate Gentile | ES | 30 | 4.85 | 1.44 | 14 | 16 / 5 | 0.88 | 1.17 | 2.3 min* | 29.6 min | 75 s |
| DotCSV | ES | 30 | 13.98 | 0.50 | 28 | 2 / 1 | 0.50 | 0.01 | 37.6 min | 51.7 min | 54 s |
| midudev | ES | 30 | 0.18 | 39.50 | 18 | 12 / 11 | 8.62 | 6.85 | 9.9 min | 12.0 min | 49 s |
| Fireship | EN | 30 | 2.08 | 3.36 | 30 | 0 / 0 | 3.36 | N/A | 5.7 min | 5.7 min | N/A |
| ByteByteGo | EN | 30 | 20.00 | 0.35 | 26 | 4 / 2 | 0.35 | 0.15 | 6.7 min | 6.9 min | 79 s |
| NetworkChuck | EN | 30 | 1.37 | 5.12 | 13 | 17 / 9 | 1.89 | 2.92 | 1.7 min* | 23.6 min | 59 s |
| Two Minute Papers | EN | 30 | 2.09 | 3.34 | 26 | 4 / 4 | 3.26 | artefacto* | 6.2 min | 6.4 min | 32 s |

\* Mediana total baja por mezcla shorts. midudev es outlier de volumen/dev-streaming.

**ES vs EN:** ES profundo (Nate 0.88/sem, 30 min; DotCSV 0.50/sem) vs EN profundo (ByteByteGo 0.35/sem). EN alto ritmo corto/medio (Fireship 3.36/sem 5.7 min).
**Vs 1 largo/sem:** realista (referencia Nate).

### 2.6 el-umbral (mitos/folclore no-griego, sci-fi, terror/suspense)

| Competidor | Idioma | n | Mediana gap (días) | Posts/sem (mix) | Largos (>180s) | Shorts (≤180s / ≤60s) | Largos/sem | Shorts/sem | Duración mediana (total) | Dur. mediana largo | Dur. mediana short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Relatos de la Noche | ES | 30 | 3.77 | 1.85 | 29 | 1 / 1 | 1.80 | N/A | 39.4 min | 39.4 min | 33 s |
| DrossRotzank | ES | 30 | 1.00 | 7.00 | 17 | 13 / 0 | 3.50 | 3.50 | 12.0 min | 14.8 min | 83 s |
| MundoCreepy | ES | 30 | 7.00 | 1.00 | 30 | 0 / 0 | 1.00 | N/A | 52.7 min | 52.7 min | N/A |
| Mr. Nightmare | EN | 30 | 3.04 | 2.30 | 30 | 0 / 0 | 2.30 | N/A | 26.3 min | 26.3 min | N/A |
| Nexpo | EN | 30 | 55.96 | 0.13 | 30 | 0 / 0 | 0.13 | N/A | 48.2 min | 48.2 min | N/A |
| Isaac Arthur (sci-fi) | EN | 30 | 2.00 | 3.50 | 21 | 9 / 1 | 2.34 | 1.01 | 29.9 min | 33.3 min | 69 s |

**ES vs EN:** ES 1.0–3.5 largos/sem. EN 0.13–2.34. Nicho acepta 1/sem; calidad/atmósfera manda.
**Vs 1 largo/sem:** conservadora-segura.

---

## 3) pasado-oscuro: Guerra Brutal / Historia Brutal + similares (comparación directa)

Medición 2026-12-27 (list_videos, n reciente):

| Canal | n | Mediana gap (días) | Largos/sem | Shorts/sem | Dur. mediana total | Dur. mediana largo | Vistas (señal muestra reciente) | Estilo/formato observado |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **Guerra Brutal** (@guerra.brutal, UCj5hSuEsu_qepUxZMWSsWlQ) | 30 | 1.99 | **3.52** | 0 | 60.3 min | 60.3 min | 3k–95k (ej. 95k, 16k, 12k, 6.9k) | Historia bélica/épica dramatizada, narración larga (50–78 min), ganchos de brutalidad/consecuencia (“Por Qué…”, “Tres Batallas…”). Sin shorts. |
| **Historia Brutal** (@HistoriaBrutal) | 4 | 2.42 | N/A (1 largo) | 0.99 | 57.5 s | 5.6 min (1 video) | 357–15.9k | **Canal muy pequeño/nuevo** (4 videos): 3 shorts + 1 corto. No comparable a 28–32 min. |
| **Historia Incomprendida** (@HistoriaIncomprendida) | 30 | 1.66 | **4.22** | 0 | 29.1 min | 29.1 min | 17k–97k | Historia oscura/misterio/listas (“Las formas más dolorosas…”, “25 misterios…”), tono sensacional, narrado largo. Todo largo. |
| **Detrás De La Historia** (@DetrásDeLaHistoria-y9n) | 30 | 2.00 | **3.50** | 0 | 130.5 min | 130.5 min | 4k–53k | “Duérmete con…” / casos oscuros, maratones 1.5–2.2 h, misterio/true crime histórico. |
| **Susurros del Tiempo** (@susurrosdeltiempoYT) | 30 | 1.00 | **7.00** | 0 | 58.2 min | 58.2 min | 80–619 (baja tracción) | Misterios/secretos históricos, títulos clicky, 48–61 min, volumen diario con tracción baja. |
| **Pero Eso Es Otra Historia** (referencia) | 30 | 3.21 (mix) | **0.63** | 7.55 | 2.9 min (mix) | 53.8 min | (ronda 1) | Historia divulgativa con humor/rigor, ~1 largo cada ~11 días + muchos shorts. |

**Comparación directa vs pasado-oscuro (1 long/sem, 28–32 min, dramatización oscura, 1:3 shorts):**
- **Guerra Brutal**: el más cercano en dramatización histórica, pero **volumen mucho mayor** (3.52 largos/sem) y duración mayor (~60 min). No usa shorts. Modelo fábrica de largos.
- **Historia Brutal** (@HistoriaBrutal hallado): **no comparable** hoy (4 videos, casi solo shorts). No sirve como benchmark.
- **Historia Incomprendida / Detrás De La Historia / Susurros del Tiempo**: confirman que en ES existe competencia de alto volumen (3.5–7 largos/sem) en historia oscura, con calidad/tracción mixta (Susurros tracción baja; Detrás maratones “para dormir”).
- **PEEOH** (0.63 largos/sem, 54 min) sigue siendo referencia de calidad semanal.
- **Conclusión:** 1 largo/semana de 28–32 min para pasado-oscuro es **sostenible y diferenciado por calidad/rigor**. Copiar 3–7/sem implica otro modelo de producción y menor curación. Mantener 1 largo/sem + 3 shorts.

---

## 4) desde-el-inmaterium: verificación Huntleo/3Huntle0 + benchmark W40K puro

### 4.1 Verificación (evidencia)

| Canal | Qué muestra hoy (títulos recientes) | Medición | Conclusión |
|---|---|---:|---|
| **3Huntle0** (@3Huntle0, UCDEWsKupQhosFAXq5afxH5Q) | 30/30 recientes son lore W40K (“El Reflejo Agrietado \| Warhammer 40k Lore”, “La perdición del Lobo…”, “Leman Russ vs Angron - La Noche del Lobo…”, etc.). 0 reacciones. | 0.94 largos/sem, mediana 21.8 min, 29/30 largos | **Contenido actual: lore W40K puro.** No contaminado por reacciones en muestra reciente. |
| **2Huntleo / Huntleo** (@gohuntleo, UCdsyPdJKUVmlUD2KnWHdEeA) | “Huntleo reacciona a...”, “Reaccionarium 2...”, streams/reacciones (1.3k–12k s). | 47.2 largos/sem (streams), mediana 25.6 min | **Canal de reacciones/variedad** (otro proyecto). Este sí contamina si se mezcla. |

**Decisión (instrucción operador):** excluir 3Huntle0 del benchmark de lore W40K para evitar contaminación por ecosistema Huntleo/reacciones, y usar solo canales puros de lore.

### 4.2 Benchmark limpio (sin 3Huntle0) — lore W40K puro

| Canal | Idioma | n | Mediana gap largos (días) | Largos/sem | Shorts/sem | Dur. mediana largo | Pureza lore (observada) |
|---|---:|---:|---:|---:|---:|---:|---|
| **La Voz de Horus** (@LaVozdeHorus) | ES | 30 | 6.11 | 1.15 | 0.20 | 126.8 min | Mixto (gameplay/podcast/lore) — no puro narrado; referencia ecosistema ES. |
| **Luetin09** (@Luetin09) | EN | 30 | 19.82 | 0.35 | 0 | 77.9 min | Lore profundo/ensayo, puro. |
| **Baldermort** (@Baldermort) | EN | 30 | 7.00 | 1.00 | 5.70* | 36.0 min | Lore W40K (shorts ocasionales, inestable). |
| **WesHammer** (@WesHammer) | EN | 30 | 11.71 | 0.60 | 0 | 38.1 min | Lore puro. |
| **Oculus Imperia** (@OculusImperia) | EN | 30 | 20.24 | 0.35 | 0 | 37.2 min | Lore narrativo puro. |
| **40K Theories** (@40KTheories) | EN | 30 | 10.44 | 0.67 | N/A | 69.0 min | Lore/teorías/podcast (mayormente lore). |
| **Sandman of Terra** (@SandmanofTerra) | EN | 30 | 3.96 | 1.77 | 0.32 | 88.1 min | Lore narrado puro, muy activo. |

\* shorts Baldermort inestables (2 en muestra).

**Lectura del benchmark limpio (puros):** mediana EN ~**0.67 largos/sem** (rango 0.35–1.77). Solo Sandman of Terra >1/sem sostenido con pureza lore. Norma de nicho: **1 largo cada 7–20 días**.

**Implicación para desde-el-inmaterium (28–32 min, lore puro):** 1 largo/semana es **límite superior realista** (alcanzable, disciplina alta). Aceptable **1 cada 7–10 días**. Priorizar canon/calidad sobre volumen. No usar 2Huntleo como referencia; 3Huntle0 excluido del benchmark por instrucción del operador (aunque su muestra actual sea lore puro).

---

## 5) Resumen ejecutivo

| Canal | Mediana largos/sem ES (rango) | Mediana largos/sem EN (rango) | Regla “1 largo/sem” | Cadencia realista recomendada |
|---|---:|---:|---:|---|
| pasado-oscuro | 0.63–4.69 (narrado comparable 0.63) | 0.35–3.50 | Alineada | 1 largo/sem + 3 shorts |
| desde-el-inmaterium | 1.15 mixto; (excl. 3Huntle0 por instrucción) | 0.35–1.77 (puros) | Límite superior realista | 1 largo/sem (o cada 7–10 días) + 1–3 shorts |
| dato-a-dato | 0.78–1.75 | 0.30–0.59 | Alineada | 1 largo/sem + 3 shorts |
| en-contexto | 1.74–6.82 | 0.40–6.98 (bimodal) | Baja para reactivo | Explainer: 1 largo/sem + 3–5 shorts; Reactivo: 2–3 largos/sem + shorts |
| tecnologia-sin-humo | 0.50–0.88* (sin midudev outlier) | 0.35–3.36 | Alineada | 1 largo/sem + 1–3 shorts |
| el-umbral | 1.00–3.50 | 0.13–2.34 | Conservadora-segura | 1 largo/sem + 3 shorts (escalar a 2/sem con banco de guiones) |

**Conclusión general:** con evidencia real (38 canales medidos en total, 30 videos recientes c/u), **1 largo/semana es la base correcta para 5/6 canales**. Excepción: **en-contexto** (bimodal: reactivo diario vs explainer semanal). En W40K lore puro, el benchmark limpio sitúa la norma en 0.35–1.0 largos/sem (Sandman 1.77 es outlier alto). En historia oscura ES, hay fábricas de 3.5–7/sem pero con trade-off de calidad/tracción; 1/sem + shorts es posicionamiento sostenible.

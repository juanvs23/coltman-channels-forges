# SEO / analytics — siguiente episodio `pasado-oscuro` (timeless)

- **Fecha de investigación:** 2026-12-29
- **Canal:** `pasado-oscuro` (ES, `history/dramatization`, `narrative-history`, formato fijo: prólogo → 3 actos → epílogo; `dramatisation: may`)
- **Ya cubiertos:** `bathory-2026-12-18`, `peste-negra` (no repetir). 
- **Fuentes leídas (repo):** `channels/pasado-oscuro/profile.yaml`, `channels/pasado-oscuro/voice-register.md`, `reports/siguientes-episodios-2026-12-27.md` (irrelevante para este canal; trata `tecnologia-sin-humo` y `el-umbral`).
- **Método (evidencia real):** `creator-research.search_youtube_videos` (YouTube Data API; métricas/fechas/URLs devueltas por la herramienta, snapshot 2026-12-29) + búsquedas web para fuentes primarias (National Archives UK Discovery, dyatlovpass.com case files, Wikipedia/bibliografía académica para localizar primarias). **No se inventan métricas, fechas ni URLs.** Donde una métrica no fue verificada, se marca `N/D`.

## Restricciones de encaje (del canal)
- Formato inmutable: **1 historia/capítulo** = prólogo (vende mito/leyenda directo) → 3 actos (resolver mito con documentos/pruebas) → epílogo (consecuencias reales: ¿capturaron?, ¿descubrieron?, ¿qué fue del protagonista?).
- Rigor = disciplina (claims con locator en `source_notes`), no registro académico. Drama = registro, no licencia para inventar.
- Sin gore; *aftermath* y atmósfera. Emoción en rampa (`max_step`), nunca escalón.
- Gate pre-TTS: `python3 tools/narration_lint.py <segmented.yaml> --channel pasado-oscuro [--crafts ...]`.

---

## Ranking (3 candidatos)

| # | Candidato | Intención de búsqueda / por qué ahora | Encaje formato | Riesgo |
|---|---|---|---|---|
| 1 | **Vlad el Empalador (el Drácula real: mito vs archivo)** | "Drácula existió / historia real / Vlad Tepes" (curiosidad mito-vs-realidad, evergreen + picos por cultura pop) | Perfecto: leyenda vampírica → documentos/crónicas → consecuencias políticas/muerte/legado | Violencia histórica: solo *aftermath*/atmósfera (prohibido gore) |
| 2 | **El Incidente del Paso Dyatlov (1959)** | Misterio sin resolver + "qué pasó en realidad" (reapertura oficial 2019–2020 mantiene interés) | Perfecto: mito/teorías → diarios/expediente → cierre oficial + lo que queda abierto | No caer en paranormal inventado; distinguir teoría vs expediente |
| 3 | **Jack el Destripador (Whitechapel, 1888)** | True crime histórico evergreen + picos por ADN/noticias | Encaja (leyenda → archivos policiales/cartas → no identidad probada / consecuencias sociales) | Muy saturado; cercanía temática con asesino serial (Bathory ya hecho); riesgo gore → estricto *aftermath* only |

---

## Candidato 1 (RECOMENDADO): Vlad el Empalador — "El Drácula real"

### 1) Keyword objetivo & intención de búsqueda
- **Primaria:** `vlad el empalador historia real` / `drácula historia real`
- **Secundarias:** `vlad tepes mito vs realidad`, `quién fue drácula en la vida real`, `vlad el empalador documental`, `conde drácula verdadero`
- **Intención:** curiosidad histórica (mito-vs-realidad) + morbo histórico contenido (figura "oscura") + viaje/cultura pop como puerta de entrada. Audiencia ES/LATAM busca desmitificar la leyenda vampírica con la historia real.

### 2) Competencia YouTube (evidencia real, múltiples fuentes independientes)
| Video (canal) | Views | Fecha publicación | Duración | URL |
|---|---:|---|---:|---|
| Así es el castillo real de DRÁCULA en Transilvania 🧛‍♂️🏰 (Luisito Comunica) | 26,559,326 | 2019-06-28 | 16:41 (1001s) | https://www.youtube.com/watch?v=zge0FVqIqAw |
| Visité el Oscuro Castillo de Drácula en Transilvania (Clavero) | 4,232,127 | 2025-01-25 | 16:41 (1001s) | https://www.youtube.com/watch?v=NCm6cBSTMLo |
| El HOMBRE que inspiró a DRÁCULA \| Documental (Detrás del Enigma) | 3,119,054 | 2026-10-09 | 21:31 (1291s) | https://www.youtube.com/watch?v=s5dgOPzOHCg |
| Vlad the Impaler: The True Story of Dracula (History Documentary) (Real History) | 3,065,597 | 2022-03-20 | 59:56 (3596s) | https://www.youtube.com/watch?v=BtCjc5OwBi4 |
| Vlad, o Empalador: A História do "Drácula” na Vida Real (Vida de Mochila) | 1,781,601 | 2026-01-03 | 94:53 (5693s) | https://www.youtube.com/watch?v=GWDIFBxViNM |
| ¿Conoces la historia real de Drácula? \| Vlad el Empalador… (Raquel de la Morena) | 1,474,644 | 2023-01-15 | 32:24 (1944s) | https://www.youtube.com/watch?v=hnnfszZZrps |
| DRÁCULA - Draw My Life (Draw The Life TikTak) | 1,024,545 | 2016-10-31 | 5:35 (335s) | https://www.youtube.com/watch?v=KLxewZKipms |
| La auténtica y escalofriante historia de Vlad «el Empalador» (Pero eso es otra Historia) | 763,808 | 2021-07-29 | 18:25 (1105s) | https://www.youtube.com/watch?v=CSJl8xWXL8A |
| Así es el Castillo de DRÁCULA que NADIE conoce \| No está en TRANSILVANIA (Lethal Crysis) | 763,927 | 2026-06-14 | 18:44 (1124s) | https://www.youtube.com/watch?v=la_uZQO8mFo |
| El CONDE DRACULA existió realmente… (The Wild Project / clip) | 713,767 | 2024-05-24 | 10:57 (657s) | https://www.youtube.com/watch?v=IjBF48GklhQ |
| Vlad el Empalador - La Verdadera Historia de Drácula… (DOCUMENTARY PLUS) | 468,913 | 2024-08-27 | 51:14 (3074s) | https://www.youtube.com/watch?v=ta4Hf3USPsE |
| ¿Anticristo o Héroe? \| El Verdadero DRÁCULA… (Sociedad Estoica) | 423,754 | 2025-10-22 | 25:56 (1556s) | https://www.youtube.com/watch?v=ARYL8e9OY5o |
| La VERDAD de Vlad el EMPALADOR - El DRÁCULA REAL (Escoces Gamer) | 434,176 | 2026-07-05 | 29:17 (1757s) | https://www.youtube.com/watch?v=zzHyZm6MlgQ |
| Esto Hizo Vlad el EMPALADOR para Detener a un Imperio INVENCIBLE (Leyendas Legendarias) | 446,606 | 2026-04-18 | 37:55 (2275s) | https://www.youtube.com/watch?v=9PmxcvN1a3o |

**Lectura competitiva (derivada de los datos):** los top masivos son *travel/vlog* (castillo) o clips; los documentales "historia real" ES de 20–60 min rinden 0.4M–3.1M. **Hueco:** narración *story-first* en formato capítulo (prólogo-acto-epílogo) que separe mito vampírico de expediente histórico (crónicas otomanas/alemanas/rusas + carta propia) y cierre con consecuencias reales — sin tono youtuber, sin gore, sin "top curiosidades".

### 3) Fuentes primarias históricas disponibles para verificar claims
> Usar como `source_notes` (locator por claim); no dramatizar nada no soportado.

- **Carta de Vlad III a Matías Corvino (11 Feb 1462)** — carta propia reportando campaña contra otomanos (cifra de víctimas reportada por Vlad; tratar como claim del propio actor, no como conteo neutral). Localización académica citada en literatura (archivo húngaro / copias; ver Andreescu, Treptow). Punto de partida: https://romaniaatlas.com/guides/vlad-the-impaler (resume "11 February 1462" + 23,884) y https://en.wikipedia.org/wiki/Vlad_the_Impaler (síntesis con referencias a ediciones).
- **Skazanie o Drakule voievode ("The Tale about Voivode Dracula")** — tradición textual rusa (manuscritos s. XV–XVIII; >20 mss. según Wikipedia/síntesis académica). Útil para anécdotas/moraleja política (verificar como tradición literaria, no acta judicial).
- **Relatos alemanes/sajones sobre Vlad (s. XV)** — panfletos/cuentos en espacio germánico (hostiles); incluyen episodios de empalamiento. Ver mención en https://en.wikipedia.org/wiki/Vlad_the_Impaler y estudio: https://draculamap.com/vlad-iii-dracula-research/stefan-andreescu-vlad-tepes-dracula-between-legend-and-historical-truth (Andreescu, PDF en draculamap).
- **Michel Beheim, "Von ainem wutrich der hies Trakle waida von der Walachei" (1463)** — poema alemán contemporáneo (fuente hostil/propaganda; tratar como tal).
- **Laonikos Chalkokondyles (historiador bizantino, s. XV)** — menciona campañas de Vlad contra otomanos.
- **Tursun Beg (cronista otomano, c. 1500)** — referido como "Kazıklı Voyvoda" (Impaler Lord) (citado en síntesis académica: https://brewminate.com/vlad-the-impaler-tyrant-of-wallachia-in-medieval-romania / Studocu extracto que referencia Tursun Beg).
- **Documentos diplomáticos húngaros/valacos/otomanos** (cartas, tratados, registros de tributo) — para cronología (reinado 1448 breve, 1456–1462, 1476; prisión en Hungría; campañas). Recopilaciones: Radu R. Florescu & Raymond T. McNally; Kurt W. Treptow (traducciones de fuentes).
- **Bram Stoker, _Dracula_ (1897)** — fuente literaria (para el MITO, no para hechos históricos). Útil en prólogo para separar ficción de archivo.

### 4) Crafts recomendados (Layer-4) y por qué
- **`suspense` (principal, recomendado):** el formato ya es "vender el mito → resolver con documentos". Suspense gobierna retención de información (retraso de la revelación "no era vampiro, era príncipe de frontera"), revelación por capas (primero la leyenda, luego crónica hostil, luego carta propia, luego consecuencia). Encaja sin inventar.
- **`horror` (opcional, MUY contenido):** solo para atmósfera de época (bosque, empalados como *aftermath* descrito con distancia/registro, no gráfico) — máximo 1–2 beats. **Riesgo:** pasarse a gore/shock. Si se usa, aplicar `horror` craft (restraint, aftermath, no acto).
- **Recomendación:** `crafts: [suspense]` (y NO horror salvo un beat de aftermath estrictamente no gráfico). El "horror" real aquí es político/moral, no visceral.

### 5) Título sugerido + ángulo de hook + 3 momentos Short (85–88 s)
- **Título (trabajo):** `Vlad el Empalador: el hombre real detrás de Drácula` (claro, keyword-forward). Alternativa más de canal: `Drácula existió: la historia real que la leyenda ocultó`.
- **Hook (prólogo):** "Antes de los colmillos y la capa, hubo un príncipe de Valaquia que hizo algo peor que morder cuellos: convirtió el miedo en un arma de Estado. La leyenda lo llamó monstruo. Los archivos cuentan por qué." (vende mito directo, promete resolver con archivos).
- **3 Shorts (85–88 s, self-contained, payoff en primeros segundos):**
  1. **"Drácula no era vampiro"** — abre con la imagen del vampiro popular (1 frase) → corte: nombre real Vlad III, por qué "Drăculea" / por qué "Țepeș" (empalador) según fuentes → cierre: "la historia real es más oscura que la novela". (mito→dato).
  2. **"El bosque de empalados (lo que dicen las crónicas)"** — abre con la escena reportada ante el ejército otomano (atmósfera/aftermath, no gore) → atribuye a crónicas otomanas/alemanas (marcar como fuente hostil) → cierre: propaganda + terror psicológico como arma.
  3. **"La carta que escribió el propio Vlad"** — abre con "¿y si escuchamos al monstruo?" → carta a Matías Corvino (11 feb 1462), qué reclama, cómo se justifica → cierre: capturado/encarcelado después, el mito creció más que el hombre.

**Riesgo de verificación (obligatorio en research):** separar (a) leyenda literaria (Stoker), (b) propaganda hostil (panfletos alemanes/sajones), (c) crónicas otomanas, (d) actos auto-reportados (carta a Corvino), (e) consenso historiográfico moderno. Cada claim con locator; cifras de víctimas = "reportadas por X", nunca como hecho neutral.

---

## Candidato 2: Incidente del Paso Dyatlov (Urales, 1959)

### 1) Keyword objetivo & intención de búsqueda
- **Primaria:** `paso dyatlov que paso realmente` / `incidente paso dyatlov documental`
- **Secundarias:** `misterio paso dyatlov explicado`, `9 excursionistas dyatlov caso real`, `paso dyatlov archivos`, `dyatlov pass explicación oficial`
- **Intención:** misterio real + resolución ("¿qué pasó de verdad?"). Audiencia busca explicación coherente y narrada; alto interés en ES/LATAM por canales de misterio.

### 2) Competencia YouTube (evidencia real, múltiples fuentes independientes)
| Video (canal) | Views | Fecha publicación | Duración | URL |
|---|---:|---|---:|---|
| ¿Quién Fue el Verdadero Culpable? \| El Misterio de Chernobyl (Detrás del Enigma) | 3,001,954 | 2025-12-25 | 37:04 (2224s) | https://www.youtube.com/watch?v=QnSXAFdYzXM |
| After 67 Years, The Dyatlov Pass Mystery Is Solved (Kallmekris Clips) | 2,366,870 | 2026-05-02 | 86:47 (5207s) | https://www.youtube.com/watch?v=5FMwltCG56Q |
| Murieron Huyendo de Algo… ¿Pero de Qué? \| El Paso Dyatlov (Detrás del Enigma) | 1,935,061 | 2026-01-17 | 28:28 (1708s) | https://www.youtube.com/watch?v=-XetggwiGP4 |
| El misterio del paso Dyatlov \| Relatos del lado oscuro (José Ramón Cantalapiedra) | 1,406,587 | 2021-09-07 | 73:24 (4404s) | https://www.youtube.com/watch?v=7Di66bNvkms |
| El Paso del Diablo RESUMEN DEFINITIVO Y FINAL EXPLICADO (LordOzuTV) | 1,189,560 | 2020-03-10 | 21:00 (1260s) | https://www.youtube.com/watch?v=qfMBfGydSu8 |
| Las Extrañas Muertes de los 9 Excursionistas del Paso de Dyatlov \| Documental (Aura Tenebrosa) | 858,156 | 2022-05-27 | 42:03 (2523s) | https://www.youtube.com/watch?v=xnXYVeoP4fI |
| Querían hacer un DOCUMENTAL sobre la MUERTE de 9 personas… (Terror y misterio) | 632,861 | 2024-10-09 | 21:10 (1270s) | https://www.youtube.com/watch?v=sfsXVwjj1DE |
| Diátlov: El misterio que congeló Rusia \| RESUMEN COMPLETO (Ahora Veremos) | 593,084 | 2025-07-08 | 25:32 (1532s) | https://www.youtube.com/watch?v=aO2BkUvxPTo |

**Lectura competitiva:** demanda muy fuerte en ES (1.9M/1.4M/0.86M/0.59M) con formatos mixtos (misterio narrado, resumen película, documental largo). **Hueco:** relato de archivo en formato pasado-oscuro (prólogo vende la leyenda aterradora, actos abren diarios/expediente/fotos forenses gradualmente, epílogo da consecuencia oficial 2019–2020 y lo que queda honestamente abierto) — con tono serio, sin "yeti/alien" como payoff.

### 3) Fuentes primarias históricas disponibles para verificar claims
- **Expediente criminal soviético / case files (escaneados y transcritos):** Dyatlov Pass Case Files (índice + scans) — https://dyatlovpass.com/case-files ; vol. 2 — https://dyatlovpass.com/case-files-volume-2 ; vol. 3-6 — https://dyatlovpass.com/case-files-3-6 . (Repositorio central con documentos del caso; usar páginas específicas por documento al investigar.)
- **Decisión de abrir caso (26.II.59) / protocolos:** listados en case files (p. ej. "Decision to open a case 26.II.59" en índice) — https://dyatlovpass.com/case-files
- **Protocolos de inspección de escena (feb. 1959):** "Protocol inspection scene February 27, 1959…" (case files 3-6) — https://dyatlovpass.com/case-files-3-6
- **Diarios del grupo / cronología:** https://dyatlovpass.com/diaries y copia de diario del grupo (23 Jan 1959) — https://dyatlovpass.com/dyatlov-group-diary
- **Búsqueda 1959 / fotos / cronología de rescate:** https://dyatlovpass.com/1959-search
- **Materiales de nueva investigación (2019+):** https://dyatlovpass.com/investigation-materials (rúbrica/materiales; verificar cada claim contra documento enlazado).
- **Acta de cierre / resolución (mencionada en repositorio):** "Resolution to close the case" listada en https://dyatlovpass.com/rubric-case-files (abrir documento específico antes de citar texto).

**Nota de verificación:** distinguir (a) documento de expediente (primario), (b) análisis posterior (secundario), (c) teoría popular (no evidencia). La explicación de avalancha/losa (revisión oficial rusa 2019–2020) debe citarse como conclusión oficial específica, no como "misterio resuelto" absoluto si el guion mantiene lo abierto.

### 4) Crafts recomendados (Layer-4) y por qué
- **`suspense` (recomendado):** caso construido para retención por información faltante (tienda cortada desde dentro, huellas descalzas, lesiones dispares). El craft controla el orden de revelación (descubrimiento de tienda → cuerpos 1-2 → cedro → barranco → autopsias → expediente cierra/ reabre) sin inventar.
- **`horror` (no recomendado como craft dominante):** riesgo de convertir tragedia real en shock; además `profile` limita aftermath/no gore. La atmósfera ya la da el suspense + facts.
- **Recomendación:** `crafts: [suspense]`.

### 5) Título sugerido + ángulo de hook + 3 momentos Short (85–88 s)
- **Título (trabajo):** `Paso Dyatlov: la noche en que la montaña se tragó a nueve` (emocional + keyword). Alternativa clara: `Paso Dyatlov: lo que dicen los archivos de 1959`.
- **Hook (prólogo):** "Nueve esquiadores expertos entraron a los Urales y nunca volvieron. Cuando los encontraron, la tienda estaba abierta desde adentro… y los cuerpos contaban historias que no encajaban entre sí." (vende leyenda/misterio directo).
- **3 Shorts (85–88 s):**
  1. **"Cortaron la tienda desde adentro"** — abre con hallazgo de la tienda vacía (dato de expediente) → qué encontraron dentro (ropa, comida) → pregunta pagada: "¿de qué huían?".
  2. **"Los dos primeros cuerpos"** — hallazgo junto al cedro, hoguera apagada, pies descalzos (expediente) → contraste con quienes seguían vivos en la tienda → escalada.
  3. **"El cierre oficial (y lo que no cierra)"** — reapertura/revisión oficial 2019–2020 (avalancha/losa como hipótesis oficial) vs lesiones que siguen generando duda → cierre honesto: "el expediente cerró; la duda no del todo".

**Riesgo de verificación:** no afirmar causas no probadas (ovni/militar/yeti). Cada lesión/fecha debe salir del case file o de documento citado.

---

## Candidato 3: Jack el Destripador (Whitechapel, 1888)

### 1) Keyword objetivo & intención de búsqueda
- **Primaria:** `jack el destripador historia real` / `quien fue jack el destripador`
- **Secundarias:** `jack el destripador sospechosos`, `cartas de jack el destripador`, `whitechapel 1888 caso real`, `jack el destripador identidad`
- **Intención:** true crime histórico + misterio de identidad ("¿quién era?") + curiosidad por documentos/cartas. Evergreen con picos por noticias ADN/documentales.

### 2) Competencia YouTube (evidencia real, múltiples fuentes independientes)
| Video (canal) | Views | Fecha publicación | Duración | URL |
|---|---:|---|---:|---|
| TODO sobre el MISTERIOSO caso de JACK EL DESTRIPADOR (Paulettee) | 3,209,232 | 2018-03-11 | 26:05 (1565s) | https://www.youtube.com/watch?v=oY-R3sdzOrA |
| The UnXplained: Jack the Ripper's Unsolvable Killing Spree (History) | 2,373,610 | 2024-04-28 | 30:02 (1802s) | https://www.youtube.com/watch?v=GVASftNawjY |
| UNMASKING JACK the RIPPER (HD)… Best Ever Ripper Documentary (Grimegraph) | 2,182,488 | 2020-10-22 | 74:31 (4471s) | https://www.youtube.com/watch?v=DTCBrK0Rn9U |
| JACK EL DESTRIPADOR - "LOS ASESINATOS DE WHITECHAPEL" (Alvaro Matus / Canal del Crimen) | 1,030,796 | 2025-01-26 | 94:42 (5682s) | https://www.youtube.com/watch?v=Bx0o1SVE0uE |
| The Truth About Jack the Ripper (It’s Not What You Think) (Today I Found Out) | 919,413 | 2026-10-29 | 66:14 (3974s) | https://www.youtube.com/watch?v=tB0A9UTVEvM |
| Los ASESINOS EN SERIE más SANGUINARIOS… (Memorias de Pez) | 888,904 | 2026-05-11 | 24:56 (1496s) | https://www.youtube.com/watch?v=hZiZbCq1Bgg |
| JACK EL DESTRIPADOR, TODO sobre el Caso… (Estela Naïad) | 410,752 | 2021-10-03 | 42:54 (2574s) | https://www.youtube.com/watch?v=rxm0WvFSkEQ |
| Jack The Ripper: History's Darkest Mystery \| Part 1 (Real Crime) | 513,092 | 2025-12-08 | 61:25 (3685s) | https://www.youtube.com/watch?v=pk6sWHcMZmQ |
| Black Mango #Podcast 11 - Halloween (Jack el Destripador…) (Luisardo) | 509,790 | 2023-10-30 | 124:54 (7494s) | https://www.youtube.com/watch?v=JYTAhtsEvDQ |

**Lectura competitiva:** demanda enorme y evergreen (varios >1M; ES largo 1.03M en 2025). **Hueco:** versión pasado-oscuro en formato capítulo (prologue vende la leyenda del "monstruo sin rostro" → actos abren expediente policial/cartas/prensa → epílogo consecuencias: pánico social, víctimas nombradas, sospechosos/carta "Dear Boss"/From Hell como piezas, identidad nunca probada en tribunal) con rigor de archivo y *aftermath only* (no gore). **Riesgo de diferenciación:** tema serial-killer cercano a Bathory (ya cubierto).

### 3) Fuentes primarias históricas disponibles para verificar claims
- **National Archives UK (Metropolitan Police, MEPO) — caso Whitechapel/Jack the Ripper:**
  - MEPO 3/140 (case papers, victims, photographs) — referencia listada en Discovery (browse/series): https://discovery.nationalarchives.gov.uk/browse/r/h/C110679
  - MEPO 3/141 (memoranda/correspondence incl. informes clave) — https://discovery.nationalarchives.gov.uk/browse/r/h/C110679 (serie)
  - MEPO 3/142 ("The Whitechapel Murders ('Jack the Ripper'). Patrolling, rewards, hoax letters...") — https://discovery.nationalarchives.gov.uk/details/r/C1256551
  - MEPO 3/3153 / carta "Dear Boss" (25 Sep 1888) + covering letter Central News — https://discovery.nationalarchives.gov.uk/details/r/C11443671 ; imagen/objeto: https://images.nationalarchives.gov.uk/asset/40816
  - MEPO 3/3155 etc. (otros items extraídos) — https://discovery.nationalarchives.gov.uk/browse/r/h/C110679
- **Guía/selección de documentos National Archives (PDF educativo con fuentes):** https://cdn.nationalarchives.gov.uk/documents/education/jacktheripper.pdf
- **Hoax letter "Dear Boss" (contexto oficial NA):** https://nationalarchives.gov.uk/explore-the-collection/stories/hoax-letter-signed-by-jack-the-ripper (fecha 9 Oct 1888 context / ref MEPO 3/142).
- **Inquest records (coroner, City of London / Middlesex) — p. ej. Catherine Eddowes:** guía LMA/City of London (PDF referenciado por búsqueda): https://zlvyqxhywgxjmkblynsd.supabase.co/storage/v1/object/public/documents/7328085d-d044-4435-8b7f-ee248bbb4602/police-files/lma_research_guide_44_whitechapel_murders.pdf (verificar descarga y locator exacto antes de citar textualmente).
- **Prensa de época (contemporánea, tratar como fuente periodística, no forense):** The Star, Daily News, etc. (accesibles vía archivos/bibliotecas; usar solo con locator).

**Nota de verificación:** separar (a) víctimas canónicas confirmadas por investigación (Mary Ann Nichols, Annie Chapman, Elizabeth Stride, Catherine Eddowes, Mary Jane Kelly — confirmar contra MEPO/inquests), (b) cartas (muchas hoax; "Dear Boss"/"Saucy Jacky"/"From Hell" con estatus distinto), (c) sospechosos (nunca acusados/condenados). No afirmar identidad.

### 4) Crafts recomendados (Layer-4) y por qué
- **`suspense` (recomendado):** identidad desconocida + revelación documental escalonada (crímenes → cartas → pánico mediático → sospechosos → vacío). Encaja perfecto.
- **`horror` (NO recomendado):** alto riesgo de caer en gore/shock; el material ya es sensible. Canal exige aftermath/atmósfera, nunca el acto.
- **Recomendación:** `crafts: [suspense]` (estricto). Aplicar `prose` oral + no gore.

### 5) Título sugerido + ángulo de hook + 3 momentos Short (85–88 s)
- **Título (trabajo):** `Jack el Destripador: el caso que la policía nunca cerró` (keyword + promesa de archivo). Alternativa: `Whitechapel 1888: la caza del asesino sin rostro`.
- **Hook (prólogo):** "En el otoño de 1888, un barrio de Londres aprendió a temer la niebla. Llegaban cartas firmadas con un nombre que nadie pudo probar… y cinco mujeres quedaron en el centro de un misterio que la policía jamás cerró." (vende leyenda, nombra costo humano sin gore).
- **3 Shorts (85–88 s):**
  1. **"La carta que creó al monstruo"** — "Dear Boss" (NA/MEPO ref) + cómo la prensa convirtió un crimen en leyenda → cierre: ¿firma real o engaño?
  2. **"Cinco nombres, no un titular"** — nombrar víctimas canónicas (con respeto) + patrón/Whitechapel → cierre: el caso se volvió mito y borró a las personas.
  3. **"El sospechoso que nunca fue"** — sospechosos mencionados por archivos/época (presentados como sospechosos, no culpables) → cierre: ningún tribunal lo resolvió.

**Riesgo de verificación/política:** no gore, no sensacionalismo de heridas; tratar víctimas con nombre y dignidad; toda sospecha atribuida a fuente; identidad = no probada.

---

## Recomendación final (para production)

1. **Hacer #1 Vlad el Empalador** (mejor encaje leyenda→archivo→consecuencias, diferencia clara vs Bathory/peste-negra, demanda alta, hueco narrativo real).
2. **Backup #2 Dyatlov** (suspense documental excelente; requiere disciplina para no caer en teoría paranormal).
3. **#3 Jack el Destripador** solo si se quiere pico de búsqueda true-crime; requiere cuidado extra (gore/ética/saturación).

### Siguiente paso obligatorio (antes de guion)
- `python3 tools/load.py oficio researcher` → brief con `source_notes` y locators primarios por claim.
- `python3 tools/load.py oficio verifier` (obligatorio) → verificar locators/cifras/citas; si falta fuente, emitir `research_requests[]`.
- Luego `python3 tools/load.py oficio screenwriter` + `python3 tools/load.py oficio humanizer`.
- Pre-TTS: `python3 tools/narration_lint.py <segmented.yaml> --channel pasado-oscuro --crafts suspense`.

### Limitaciones de esta investigación
- Métricas/fechas/URLs de YouTube provienen de `creator-research.search_youtube_videos` (snapshot 2026-12-29); YouTube puede actualizar conteos después.
- No se usó heatmap/retención de videos competidores (no requerido); se priorizó evidencia de demanda/competencia y fuentes primarias.
- Algunas fuentes primarias están indicadas como repositorios/colecciones (MEPO, case files) y requieren abrir el documento específico por claim en la fase de research/verificación.
- `reports/siguientes-episodios-2026-12-27.md` no contenía candidatos para `pasado-oscuro` (solo otros canales).

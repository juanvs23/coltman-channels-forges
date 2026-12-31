# Dato vs Dato — Especificación Visual, Three.js 3D y Animaciones (v2)

Estado: **APROBADA (2026-12-25)** — basada en la identidad v3 (`brand.yaml`, `dark_always`), los 4 referentes verificados (`reference-channels-2026-12-25.md`) y el benchmark 1:1 de motores 3D.

## 1. Fórmula editorial (ADN del canal)

| Pilar | Referente | Aplicación en Dato vs Dato |
| --- | --- | --- |
| **Un solo tema** | *CuriosaMente* | 1 episodio = 1 tema profundo (nunca listas sueltas). Largo `8–12 min`, Shorts **`90 s` autoconclusivos** (apuntan al canal), ritmo `145–160 wpm`. |
| **Explicación lineal, paso a paso** | *Los Ecomonos* | Cada concepto se construye sobre el anterior en orden claro, con una metáfora/maqueta protagonista que vuelve durante todo el episodio. |
| **En contrapunto** | *Ambos Bandos* (ágil) | 2 voces con roles fijos: **`MITO` / `CONTRAPARTE`** (hombre `dato-mito`, `#FD8B03`) ↔ **`DATO`** (mujer `dato-narradora`, `#03F7FD`). Respeto total, cero burla, cero intro lenta. |
| **Ambientes especiales por tema** | *Te lo Pinto* + HTML/SVG + Blender | Simplicidad radical legible en 0.5 s en el móvil, pero **cada episodio tiene su propio escenario/ambiente temático** (no una plantilla monótona). |

## 2. Sistema visual en 3 capas (espejo de la música por capas)

1. **Capa 1 — AIRE del canal (constante en todo episodio):**
   - Fondo oscuro grafito `#15171A` / `#222326`, logo doble-D oficial (`logo-dd-transparent.png`).
   - Semántica de color fija: **`#03F7FD` cyan** (`DATO` / ciencia / evidencia), **`#FD8B03` naranja** (`MITO` / objeción / riesgo), **`#18A87A` verde** (`VERIFICADO`), **`#F5A623` ámbar** (`¿TÚ QUÉ CREES?` / `CON MATIZ`).
   - Tipografías integradas: `Outfit` (títulos), `IBM Plex Mono` (cifras, ejes, fuentes), `Inter` (subtítulos y cuerpo).
2. **Capa 2 — AMBIENTE del episodio (especial según el tema):**
   - Cada episodio define una **maqueta 3D protagonista (Three.js)** + **textura/grilla/motivos SVG propios** que reaparecen a lo largo del video:
     - *Sismos (Piloto #1):* cuarto en corte + mesa de sacudida sismológica (losa, sofá, escritorio, estante, lámpara, traza sismográfica sutil).
     - *Pirámides / Orión:* desierto nocturno geométrico en corte (ejes astronómicos cyan, constelación discreta).
     - *Tierra plana vs esférica:* observatorio / horizonte curvo (sol, ángulos y sombras de Eratóstenes).
3. **Capa 3 — MOMENTO (estado en pantalla):**
   - `MITO`, `DATO`, `¿TÚ QUÉ CREES?`, `PRUEBA SVG`, `VERIFICADO`, `MITO DESMONTADO`, `CON MATIZ`.

## 3. Regla de 3D acotado y régimen de motores (fijada 2026-12-25)

- **Principio de ROI:** **85–90% HTML/SVG + CSS (GSAP)**. El 3D se usa **solo en casos altamente acotados** donde la explicación sería imposible o pobre en 2D (volumen real, cortes espaciales, órbitas, trayectorias).
- **Régimen oficial de 3D y animación:**
  - **Three.js (WebGL2) en HyperFrames — PRINCIPAL** para todo el 3D y animaciones del canal (`three@0.170.0` offline vendored en `channels/dato-a-dato/templates/threejs/vendor/`).
    - **Herramientas bajo demanda y a medida:** `THREE.Box3` (guard multi-instante de colisiones, 0 deps), `RoundedBoxGeometry` / `Line2` (`examples/jsm`), `@dimforge/rapier3d-compat` (física WASM determinista pre-simulada en array para `hf-seek`), y modelos `.glb` CC0 con `GLTFLoader` (Kenney / Quaternius / Smithsonian) para objetos complejos sin modelarlos a mano.
    - **Gotcha crítico de `hyperframes render`:** `check`/`snapshot` siguen symlinks externos, pero `render` los bloquea (`404` silencioso → canvas negro). Copiar o hardlinkear (`ln`) `three.module.min.js` dentro de `<episodio>/assets/vendor/`.
  - **Blender 5.2.4 LTS (`EEVEE Standard`) — EXTREMO / EXCEPCIONAL:** solo modelado orgánico/escultura, fractura/fluidos pesados o cálculos que Three.js + `.glb` no puedan resolver.
  - **Godot 4 — FUERA de momento** (añade `.tscn`/`GDScript`/export intermedio sin ventaja frente a Three.js dentro de HyperFrames).
  - **WebGPU crudo — DESCARTADO** (demasiados tokens en WGSL/pipelines sin ventaja real aquí).
- **Benchmark real 1:1 (`1280×720`, misma escena animada, 2026-12-25):**
  - Three.js + `THREE.Box3` + HyperFrames (`150 frames`, 5 s @ 30 fps): **`5.6 s` render** (`8.40 s` CLI total), `2.8 MB` MP4 H.264 listo con overlays, hex `L1 = 1` (4:2:0), cuña translúcida limpia. Corrió en Intel iGPU (ANGLE Mesa RPL-P).
  - Blender 5.2.4 LTS `EEVEE Standard` (`10 frames` medidos): `69.40 s` (`6.95 s/frame` warm, `nvidia-smi 0%`), proyectado **`~1,043 s` (~17.4 min)** para 150 frames (~**186× más lento**), `7.04 MB` / 10 PNGs, hex `L1 = 0`, stipple en transparencia.

### Aspecto de los diseños 3D

- **Color exacto (sin tone-mapping cinematográfico):** en Three.js `SRGBColorSpace` + `THREE.NoToneMapping`; en casos extremos de Blender `View Transform: Standard` (NO `AgX`), para respetar `#15171A`, `#03F7FD`, `#FD8B03` y `#18A87A`.
- **Estilo:** **maqueta de laboratorio mate** (*clean technical diorama*):
  - Geometría simple, bordes limpios (`RoundedBoxGeometry` cuando el plano lo pida), legible al instante en móvil.
  - Materiales mate grafito/hormigón oscuro (`#2A2D32`, `#1D2025`, `#363B42`), suelo infinito `#15171A` con grilla fina opcional.
  - **Acentos emisivos sutiles** solo en lo que explica la física (vectores de onda cyan `#03F7FD`, zonas de impacto/riesgo naranja `#FD8B03`, marco seguro verde `#18A87A`).
  - Transparencia limpia (`transparent: true, depthWrite: false`). Sin fotorrealismo pesado, sin texturas ruidosas, sin *motion blur* exagerado.
- **Cámara 3D:** órbita calmada de un solo eje (`10°–20°` en `5–7 s`, *ease-in-out*) o plano lateral técnico fijo tipo corte arquitectónico cuando se comparan trayectorias.
- **Uso por episodio:** 1 maqueta protagonista reusable en 2–3 ángulos/estados (no escenas sueltas inconexas), impulsada por `hf-seek` (`renderAt(t)` puro, `window.__hf.buildReady`, `data-no-timeline`) dentro de `channels/dato-a-dato/<episodio>/`.

## 4. Gramática de animaciones (HyperFrames + GSAP)

- **Frase 1 = paradoja / choque directo:** cero intros lentas ni *lower-thirds* en los primeros `15 s`. Logo `DD` discreto (`0.8 s`).
- **Curva base (instrumento de medición):** `cubic-bezier(0.22, 1, 0.36, 1)` (salida ágil, frenado limpio, sin rebote infantil).
- **Sellos de veredicto:** golpe seco corto (`140 ms`, `scale 1.12 → 1.0`).
- **Lado fijo según la voz:**
  - **`MITO` (hombre, `#FD8B03`):** entra desde la **izquierda**, borde izquierdo naranja.
  - **`DATO` (mujer, `#03F7FD`):** desliza desde la **derecha** (`whoosh-short`), el SVG **se dibuja en vivo** (`stroke-dashoffset`, barras creciendo, ondas propagándose).
  - **`¿TÚ QUÉ CREES?` (`#F5A623`):** pausa de `1.2–2.0 s` con opciones A/B y barra de progreso fina.
- **Transición HTML/SVG ↔ Three.js:** *cross-fade* o deslizamiento lateral `200–280 ms` compartiendo exactamente `#15171A` (mismo DOM y timeline).
- **Ritmo visual:** un cambio ligero cada **`4–7 s`** (resaltar cifra, encender vector, avanzar paso lineal, revelar fuente).
- **Audio sincronizado:** electrónica suave (`electronica-downtempo` default / `electronica-suave-4x4` secundaria, `bed_db: -6`, `music_gain_db: -10.46`) + SFX sutiles de `assets/sfx/sfx-map.yaml` (máx. 1 cada `2–4 s`, volumen `0.15–0.26`).
- **Cierre participativo:** pregunta abierta real para comentarios (sin mendigar likes), más 3 Shorts (**`90 s` autoconclusivos**, cierre que apunta al canal).

## 5. Elenco permanente y regla de presencia en pantalla (fijada 2026-12-25)

- **Elenco fijo (`templates/components/character-rig.js`, HTML+SVG *cel-shaded*):**
  - **`DATO` (presentadora fija, `#03F7FD`):** voz `res-f-joven-gruesa-152` (`v3/take-5`).
  - **`MITO` (presentador fijo, `#FD8B03`):** voz `dato-mito-v3` (`v3/take-4`).
- **Cuándo SÍ salen en pantalla (NO 100 % del episodio):**
  - **Siempre:** saludo inicial, cierre final y **CTAs**.
  - **De apoyo:** contrapuntos directos (`MITO` objeta ↔ `DATO` responde) y conceptos abstractos difíciles de ilustrar literalmente.
- **Cuándo salen de cuadro (manda la evidencia visual):**
  - **Fenómeno / acción concreta:** mostrar el hecho (p. ej. casa en corte sacudiéndose en `Three.js` / diagrama SVG animado).
  - **Datos escritos:** gráficas, barras, comparativas e infografías limpias a pantalla completa.
  - **Organizaciones / fuentes:** mostrar **logo o insignia editorial limpia** + crédito verificable (p. ej. `USGS`, `FEMA`, `GNS`, `MBIE`). *(Nota legal: con **Cruz Roja / Media Luna Roja** evitar el emblema protegido en fondo blanco como si implicara afiliación; usar tarjeta tipográfica editorial neutral.)*
- **Lip-sync determinista:** envolvente **RMS a `30 fps`** desde el `.wav` real (4 aperturas de boca), y emociones del `guion.yaml` impulsando cejas, ojos, postura y gestos (`hf-seek` seguro).

## 6. Estándar v3 promovido (9:16 Shorts y base 16:9 larga — aprobado 2026-12-25)

Aprobado sobre `Short 1 v3` (`short-1-delivery.mp4`) y portado nativamente a `1920×1080` (`build_short_16x9.py`) como molde para episodios largos:

- **Librería de movimiento (`templates/components/cinema-motion.js`):** funciones puras `hf-seek`-seguras (`enterStyle`, `stampPop`, `lerpCamera`, `hitShake`, curvas `easeOutCubic/Expo/Back`).
- **Cuatro modos de puesta en escena (§5):** `soloM` / `soloD` (host protagonista o split 2 columnas en 16:9), `evidence` (pantalla completa sin hosts), y `duo` (cierre/CTA; en 16:9 flanquean los 3 pasos centrados con margen limpio).
- **Subtítulos karaoke palabra por palabra:** `templates/build_short_audio.py` genera `audio/words.json` anclado a valles RMS reales (sin Whisper), resaltando la palabra activa en bloques cortos (3–5 palabras en 9:16; 1 línea horizontal de 4–6 palabras en 16:9).
- **Props dedicados por beat:** cero reciclado de diagramas entre líneas distintas; logos SVG oficiales (`assets/branding/orgs/usgs.svg`, `fema.svg`) + tarjeta neutral `Cruz Roja`.
- **Iluminación ambiental por escena:** crossfade suave entre tres atmósferas (`myth` naranja, `science` cian, `danger` ámbar/rojo oscuro).
- **Audio v3 (sin EQ de voces):** recorte de aire muerto exterior (`rms > 0.015`), pausas ajustadas (`280–460 ms`), cama dual contextual (`electronica-suave-b` ↔ `electronica-sobria`), *drop* seco `0.35 s` previo al giro principal, `riser` hacia el clímax y foley real `AST+CLAP` sincronizado vía `foley-sync.json`.
- **Herramientas y estilo sí; contenido y estructura NO (regla operador 2026-12-25):** todos los episodios comparten el mismo motor/estilo v3 (`cinema-motion.js`, `character-rig.js`, watermarks, mood lighting, barra karaoke, logos SVG reales), pero **cada episodio diseña props, diagramas y estructura propios del tema** — prohibido calcar la misma secuencia de escenas o gráficos.
- **Saludo ágil obligatorio de elenco (`≤ 6 s`):** al abrir, close-up rápido a **`MITO`** (*«Hola, yo soy Mito»*), close-up rápido a **`DATO`** (*«Y yo Dato»*), y entrada directa al tema (*«y te hablaremos de…»*) antes del primer choque/paradoja.
- **Energía vocal base (`happy: 0.45–0.52`, respaldado por evidencia):** base expresiva y alegre (principio de positividad / *CATLM* de Mayer & Fiorella + estudios de entusiasmo vocal y *emotionality flips*): sostiene la atención y la intención de seguir viendo; alterna con **`sad`/`calm`/`afraid`** solo en muertes, miedo o riesgo grave para evitar el efecto monótono (curva en U invertida de *arousal*, congruencia audiovisual).
- **Humor ligero obligatorio (micro-chistes):** incluir **3–5 remates cortos e ingeniosos** por episodio largo (complicidad entre `MITO` y `DATO`, analogías simpáticas, ironía suave sobre el mito — nunca burlándose del oyente). **Prohibido** hacer bromas sobre muertes, víctimas o tragedias reales.

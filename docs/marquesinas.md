# Regla de marquesinas / sobreimpresos (canales)

Regla operativa para texto/grafismo sobreimpreso en video. Objetivo: distribución consistente (los últimos no lo estuvieron). Se implementa como plantillas HTML/CSS/SVG en HyperFrames (un componente por tipo), alimentadas por el plan de montaje; no en un editor aparte.

## 1. Definiciones (no mezclar)

| Tipo | Qué es | Uso |
|---|---|---|
| **Lower third** | Banda inferior con nombre/tema/contexto | Identificar sujeto, lugar, dato-fuente, o tema del bloque |
| **Chapter card** | Tarjeta de bloque/capítulo (pantalla o golpe) | Inicio de bloque/acto (prólogo, cap 1, etc.) |
| **Data card / cifra** | Tarjeta con dato/fecha/cifra clave | Un hecho puntual (fecha, número, “qué pasó”) |
| **Ticker / cinta** | Cinta de texto en movimiento (marquesina real) | **Excepcional**: solo si el formato lo pide (p. ej. “noticia/urgencia”). Por defecto NO usar. |
| **CTA card** | Llamado a acción gráfico | Según `retention.cta` (nunca en primeros 15 s) |
| **Caption/subtítulo** | Texto de locución palabra a palabra | Accesibilidad/shorts; es OTRO sistema (SRT/quemado), no “marquesina” |

## 2. Reglas de distribución (obligatorias)

- **Jerarquía:** 1 solo tipo de sobreimpreso dominante a la vez. Nunca lower-third + data card + ticker simultáneos.
- **Frecuencia lower-third:** solo en **cambio de bloque/tema o cuando entra un sujeto/lugar clave**. No por escena; no más de 1 cada ~60–90 s como guía, y nunca repetir el mismo texto.
- **Chapter card:** 1 por bloque/acto (5 en la estructura base) + opcional apertura. Dura lo justo (2–4 s) con entrada/salida animada limpia.
- **Data card/cifra:** solo cuando el dato es el punto del momento (fecha, número, “resultado”). Máx. 1 por bloque salvo necesidad real.
- **Ticker/cinta:** desactivado por defecto. Si se usa (formato actualidad), 1 sola, zona inferior, velocidad legible, sin competir con lower-third/caption.
- **Duración:** lower-third 3–6 s; data card 2–5 s; chapter card 2–4 s. Entrada/salida ≥ 200 ms (animar hijo, no el `.clip`).
- **Zona segura:** contenido dentro del 90% action-safe; texto clave dentro del 80% title-safe. Lower-third anclado a banda inferior segura (no tapar caras/acción). En 9:16 respetar safe-area vertical (UI).
- **Estilo único por canal:** tipografía, color, posición y animación salen de la identidad del canal (variables). No inventar estilos por episodio.
- **Nada sobre carga:** si la escena ya tiene texto quemado/caption denso, no añadir lower-third. El sobreimpreso aclara, no decora.
- **CTA:** solo según política de retención; nunca en los primeros 15 s; respiro `gap_ms` alrededor de la línea hablada.

## 3. Cuándo usar cada uno (guía por régimen)

- **Narrativos (dramatic-history/lore-canon/fiction-original):** chapter cards por acto; lower-third solo para lugar/fecha/sujeto clave; data card para fecha/cifra pivotal. Sin ticker.
- **Curious-facts (Dato a Dato):** chapter/card por bloque/tema; data card para el dato-número; lower-third raro (fuente/tema). Sin ticker.
- **Current-affairs (En Contexto):** chapter card por sección (qué pasó/cómo funciona/resultado); data card para fecha/cifra; lower-third para fuente/sujeto/ubicación. Ticker solo si se define como firma del formato (decisión explícita).

## 4. Implementación (HyperFrames)

- 1 composición/componente por tipo (`lower-third`, `chapter-card`, `data-card`; `ticker` opcional) con variables (`data-var-text`, colores por `var(--id)`).
- Colocar en pista `graphics` (host de escena/overlay), nunca sobre pista de captions; cada elemento con `class="clip" data-start data-duration`.
- Animar un hijo (nunca tween de `display/visibility/autoAlpha` sobre `.clip`); transform por GSAP.
- Validar: `npx hyperframes check --json` + snapshot en el frame de entrada/salida y en 9:16/16:9.

## 5. Checklist por episodio

- [ ] Lista de sobreimpresos (tipo, texto, inicio, duración) derivada del guion/segmentación.
- [ ] Ninguno en primeros 15 s salvo chapter card de apertura.
- [ ] No hay dos tipos dominantes a la vez; frecuencia lower-third respetada.
- [ ] Safe-area ok en 16:9 y 9:16; legible en móvil.
- [ ] Estilo = identidad del canal (variables), no ad-hoc.

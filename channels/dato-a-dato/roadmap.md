# Roadmap — Dato vs Dato (`dato-a-dato`)

Estado: ACTIVO (base plantada). Los otros 2 canales de curiosidades (`la-historia-rara`, `mente-en-corto`) están creados y PAUSADOS.
Fecha base: 2026-12-20.

## Estrategia

- Empezar por Dato vs Dato; pausar los otros 2 y abrirlos solo cuando haya hueco/validación.
- Plantar bases → preparar flujo → probar agentes de escritura actuales; si no convencen, cambiar.
- **Estructura base de este régimen:** modular (NO 5-actos dramáticos). Plantilla `modular-blocks` (hook + bloques + cierre), con micro-gancho por bloque.

## Cómo NO ser genérico (posición de canal)

Referencia observada: **Ambos Bandos** (ES, historia/conflictos) — no es "otro canal de historia": tiene ángulo claro ("desde ambos bandos / el por qué"), formato consistente ("Explicación Animada") y promesa repetible en el título. La lección: ángulo + formato fijo + promesa explícita > volumen genérico.

**Posición de Dato vs Dato (a defender):**
- Promesa: "un dato que de verdad no sabías, explicado con su **por qué**" (no lista inflada).
- Formato fijo: **N datos por episodio** (número fijo a definir; 10/12/15), 1 bloque = 1 dato = (gancho + dato + mecanismo/causa + cierre). Duración estable.
- Regla de verdad: cada dato verificable; si la fuente no cierra, se marca la duda. Sin cifras infladas, sin mito vendido como hecho.
- Tono: curioso, claro, ágil, sobrio (nunca sensacionalista, nunca "500 DATOS IMPRESIONANTES").
- Identidad: nombre "Dato vs Dato" + ritmo/voz/visual consistentes (marca de canal, no compilación anónima).

**Anti-patrón (mar rojo a evitar):** compilaciones de 1-3 h "400/900 datos" genéricos, sin fuente, miniatura grito, mismo molde que todos.

## Proyecto (fases)

### Fase A — Base del canal (ahora)
- [x] Perfil creado y validado (`channels/dato-a-dato/profile.yaml`, régimen `curious-facts`).
- [x] Estructura modular `modular-blocks` creada.
- [x] Identidad de voz `dato-narrador` creada (provisional, **femenina**). Slug/voz real pendiente.
- [ ] **Definir ángulo, formato fijo y promesa explícita** (posición no genérica; decisión de canal).
- [ ] **Definir voz femenina** (timbre/edad/actitud) y diseñar voz real (voice-forge) + mapear slug.
- [ ] **Buscar/definir animación** (estilo de animación del canal, lenguaje visual, pipeline) y confirmar identidad visual/roster.
- [ ] Definir música propia (mood/estilo curiosidad-ligera) + muestra ACE.

### Fase B — Formato y SEO (antes del 1er episodio)
- [ ] Fijar formato: N datos por episodio, duración objetivo, plantilla de guion por bloque.
- [ ] Investigación SEO real: 20-30 títulos con autocompletado/People Also Ask (clusters: ciencia, cuerpo, historia rara, espacio, mente) + número fijo ganador.
- [ ] Definir línea editorial: qué entra / qué no (salud/psico sin evidencia, política, etc.).
- [ ] Plantilla de bloque (guion): hook → dato → por qué (mecanismo/fuente) → micro-cierre/puente.

### Fase C — Prueba de producción
- [ ] Episodio piloto (1 tema, N datos) con flujo completo curious-facts.
- [ ] Evaluar agentes de escritura actuales (claridad, veracidad, ritmo, gancho por bloque). Cambiar si no convence.
- [ ] Ajustar pacing/retención (CTA policy ya definida; medir).

### Fase D — Publicación
- [x] **Canal YouTube creado/verificado + alias `youtube-multi`** (canal_id `UCEkX9kpk9QY8WRvDxEmUwqw`, alias `dato-a-dato`, nombre "Dato vs Dato"). (Fundamental)
- [ ] **Configuración del canal (SEO/setup, fundamental)**:
  - [ ] Nombre/handle (@) claro, buscable y consistente (marca + tema).
  - [ ] Avatar/logo (cuadrado, legible a 98px) y banner (>=2048x1152, safe area 1235x338; promesa + cadencia).
  - [ ] Descripción/About (primeras 2 líneas: para quién / qué obtiene / por qué confiar) + temas, cadencia, CTA; enlaces (web/redes/landing) con el principal primero; email de contacto.
  - [ ] Palabras clave de canal (YouTube Studio > Ajustes > Canal) + país + idioma; nombre/descripción coherentes con keywords.
  - [ ] Marca de agua de video; trailer para no suscritos + video destacado para suscritos; secciones/playlists en Home ("empieza aquí"/pilares).
  - [ ] Defaults de subida (plantilla descripción/hashtags/categoría), audiencia (no infantil salvo aplique), verificación teléfono (features).
- [ ] Primer lote (3-5 episodios) y cadencia.

## Riesgos

- Deriva a "genérico de compilación" → se contrarresta con formato fijo + regla de verdad.
- Datos falsos/virales → research obligatorio (curious-facts) + marcar duda.
- Solapamiento con "La Historia Rara" → Dato vs Dato es mix; Historia Rara es solo historia puntual (y está pausada).

## Notas

- 1 canal = 1 idioma, 1 voz, 1 oficio, 1 voz SEO.
- Publicación siempre privada por defecto; subir/publicar es decisión humana.
- Cambios de voz real = voice-forge + `workers/voice-slugs.yaml`; personalidad = perfil.

## Pendientes


# Roadmap — Pasado Oscuro (ACTIVO)

Estado: ACTIVO (canal probado E2E; Báthory publicado 2026-12-20; La Peste Negra programada 2026-12-27). Régimen: `dramatic-history`. Idioma: `es`. Identidad: atemporal — el formato fijo manda, la época rota por historia. Branding v3 «crónica de expediente» aprobado 2026-12-24.

## Hecho
- [x] Piloto E2E completo: La Peste Negra (producción, render y `publication.json` con `video_id`; publica 2026-12-27, privada hasta entonces) + Báthory producido, publicado (`prQfzZ0olvI`) con 3 shorts.
- [x] Voz/música/estilo base operativos (catálogo dark-fantasy-animated / lucia_grave / somber).
- [x] Canal YouTube creado/verificado + alias `youtube-multi` (canal_id `UC5XoxEZfIXD2g43AUcztMYw`, alias `pasado-oscuro`).
- [x] Configuración SEO/canal base (API): handle, avatar/banner, país PA + idioma es, descripción, keywords, secciones Home (Subidas recientes, Populares, playlists por tema; secciones indefinidas limpiadas).
- [x] Identidad atemporal + formato fijo (prólogo → 3 actos → epílogo; arco leyenda → resolver el mito → consecuencias) en `profile.yaml`; descripción de canal actualizada (2026-12-24).
- [x] Branding v3 «crónica de expediente» aprobado: `brand.yaml` v3 (`cronica-expediente`), `brand-sheet.html`, `preview-mobile-layout.html`, 5 emblemas de papel por tema (nunca por época), fuentes locales (Cormorant Garamond + Special Elite con licencias).
- [x] Pipeline de peso de exportación: master 8M → H.265 NVENC (`tools/recode_h265_nvenc.sh`) + guard de no publicar directo (`publish_episode.py`: `publish_at` nunca pasado, privado/programado).

## Pendientes
- [x] **Remake La Peste Negra (v3, desde cero)** — **COMPLETO (2026-12-24)**, plan: `odd/tasks/peste-negra-remake-v3.md`. 92/92 imágenes nuevas QA PASS, branding v3 «crónica de expediente» + Natural Earth + facsímiles HTML, `hyperframes check` `errors=0`, H.265 NVENC (`431M` largo / `14M, 12M, 14M` shorts). Subidos privados/programados (`yslbQ5fuGyk`, `Vt1HGCxi0es`, `wIl-YdQeloA`, `-xjmR0m9m10`; `containsSyntheticMedia=True`; 4 viejos borrados). Pendiente manual Studio: tarjeta **Related video** en los 3 shorts → `yslbQ5fuGyk`.
- [x] **Aplicar branding v3 a las composiciones de episodio**: implementado en `channels/pasado-oscuro/peste-negra/remake-v3/composition/v3_components.py`, `build_composition_v3.py` y `remake-v3/shorts/build_shorts_v3.py`.
- [x] Decidir si La Peste Negra (render actual con marquesinas antiguas, programa 2026-12-27) se re-renderiza con v3 o se deja tal cual. (Reemplazado por remake v3.)
- [ ] Pendiente Studio (operador): primeras 2 líneas de descripción (promesa + CTA), enlaces (1º principal) + email de contacto, marca de agua, trailer para no suscritos + destacado para suscritos, defaults de subida, idioma del canal (`es`).
- [ ] Checklist post-publicación: tarjeta Related en shorts (apunta al video largo, que va primero); verificar toggle synthetic-content en Studio de los videos ya subidos (API solo cubre subidas nuevas vía `publish_episode.py`).
- [ ] Bajar presupuesto de imágenes por episodio (≤180, más secciones HTML).
- [ ] Siguiente episodio: aplicar lecciones (marquesinas v3, presupuesto de imágenes, animación HTML/Blender).

# Estructura de videos (política)

Cada episodio vive dentro de su canal. Nada de assets/guiones/renders fuera de `channels/<channel>/`.

```text
channels/<channel>/
  <video_name>/
    publish.yaml
    16x9/
      <video_name>.mp4
      assets/
        guion.yaml
        brief.md
        claim.md          # fuentes/claims/verificación
        images/
        audio/
        music/
        hyperframes/
        thumbnail.jpg     # siempre en assets/
    9x16/
      short-01.mp4
      short-02.mp4
      assets/
        ...
```

Reglas:
- Nombres de formato: `16x9` y `9x16` (no usar `16:9` ni `9/16`).
- `publish.yaml` es la fuente de verdad del episodio (largo + shorts): canal, SEO (título/descripción/tags), idioma, categoría, privacidad, `publish_at`, disclosure IA (`uses_ai: true`), rutas de archivos, thumbnail y `video_id`.
- Imágenes/thumbnail siempre dentro de `assets/`.
- Subida determinista: usar `tools/publish_episode.py` / `tools/publish_all.py` con la credencial del alias del canal (`tools/youtube-multi/config/tokens/<alias>_upload.json`). El canal se infiere por la carpeta `channels/<channel>/`.

## Flujo autónomo (preferencia del operador)
- Al seleccionar tema, definir también **fecha/hora de publicación** (`publish_at`) y dejarla en `publish.yaml`.
- Producción autónoma: guion → assets → render 16x9/9x16 → `publish.yaml` completo.
- Al terminar el render, ejecutar `tools/release.sh <publish.yaml> --upload` para subir/programar al canal mapeado por carpeta.
- Antes de la acción remota de subida, confirmar destino/operación/credencial (regla de autorización remota).
- Hora por defecto de publicación: **19:00 America/Panama (UTC-05:00)**, salvo indicación distinta.

- En `publish.yaml` incluir siempre destino explícito: `channel: <alias>` y `channel_id: <UC...>` (por si acaso), además de `channel_url`.

## Política de Shorts (obligatoria)
- Cada short es un **guion nuevo** (no un recorte sin arco), con su propio CTA.
- Duración objetivo: **mínimo 2:35, máximo 3:00** (155–180 s).
- El arco del guion debe **cerrar** dentro del short y dirigir al canal/video largo de forma **explícita** (CTA verbal + visual/texto en pantalla).
- Formato: `9x16` (1080x1920), imagen cubre viewport completo, con paneos laterales.
- Nota de compatibilidad: YouTube Shorts permite hasta 3:00; TikTok upload/app permite >=3:00 (API segura 3:00); **Facebook Reels por API limita 3–90 s**. Si se publica en Facebook por API, se requiere versión ajustada o publicación manual.
- Cada short tiene su **propio guion** y su **propio HyperFrames/proyecto de montaje**; las **imágenes se reutilizan** (referencia compartida desde `16x9/assets/images/` o pool común del episodio).

## CTA y marquesinas (obligatorio)
- **CTA largo (16x9):** mínimo 3 momentos: (1) apertura suave tras hook, (2) mitad (suscribirse/seguir), (3) cierre fuerte explícito (ver siguiente video + suscribirse + comentario). Verbal + texto en pantalla.
- **CTA short (9x16):** guion propio con CTA explícito en cierre (dirigir al video largo/canal). Verbal + texto en pantalla; arco cerrado.
- **Marquesinas/lower-thirds:** definir plantilla fija por canal (nombre, episodio/relato, dato clave). Deben aparecer en: intro, inicio de cada relato/bloque y cierre/moraleja. No opcionales.
- Control: el guion debe marcar bloques `[CTA]` y `[MARQUESINA]`; el HyperFrames debe contener los componentes correspondientes. `check_episode.py` valida presencia.

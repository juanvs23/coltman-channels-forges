# Social Setup Playbook — Configuración de redes para los 6 canales activos

**Fecha:** 2026-12-30
**Fuentes:** `docs/research-multiplatform-2026-12-25.md` y `docs/research-short-form-apis-2026-12-28.md`
**Alcance:** preparación manual única de cuentas (YouTube ya existe) para Facebook Reels, Instagram Reels, TikTok, Threads y X (opcional), sobre los 6 canales activos: `desde-el-inmaterium`, `pasado-oscuro`, `el-umbral`, `en-contexto`, `tecnologia-sin-humo`, `dato-a-dato`.

> **Regla de oro (no negociable):** ninguna de las plataformas ofrece API oficial para **crear** cuentas de marca (todas exigen verificación humana, teléfono/email y anti-bot). Las cuentas se crean **una sola vez, a mano, por canal**. La automatización empieza después, solo en **publicación, programación y analítica**. Este playbook no promete ni supone creación automática de cuentas por API.
>
> **Convención de placeholders:** todo `<ENTRE_CORCHETES>` es un valor a completar por el operador. No pegar aquí tokens, IDs ni emails reales: los secretos viven en `config/tokens/` (ver §2.8).

---

## 1. Checklist por canal

Una fila por canal activo. Completar en orden; cada celda es un entregable verificable.

| Canal | @handle | Email (dedicado, con 2FA) | Página Facebook | IG Professional vinculada | TikTok | Threads | Link en bio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `desde-el-inmaterium` | `@<handle-inmaterium>` | `<email-inmaterium>` | `<Página FB "Desde el Inmaterium">` (id `<PAGE_ID>`) | `<@ig-user>` tipo Business/Creator, vinculada a la Página | `<@tiktok-inmaterium>` | `<@threads-inmaterium>` | `<landing-url>` (página por canal → último episodio / playlist de YouTube) |
| `pasado-oscuro` | `@<handle-pasado>` | `<email-pasado>` | `<Página FB "Pasado Oscuro">` (id `<PAGE_ID>`) | `<@ig-user>` vinculada a la Página | `<@tiktok-pasado>` | `<@threads-pasado>` | `<landing-url>` |
| `el-umbral` | `@<handle-umbral>` | `<email-umbral>` | `<Página FB "El Umbral">` (id `<PAGE_ID>`) | `<@ig-user>` vinculada a la Página | `<@tiktok-umbral>` | `<@threads-umbral>` | `<landing-url>` |
| `en-contexto` | `@<handle-contexto>` | `<email-contexto>` | `<Página FB "En Contexto">` (id `<PAGE_ID>`) | `<@ig-user>` vinculada a la Página | `<@tiktok-contexto>` | `<@threads-contexto>` | `<landing-url>` |
| `tecnologia-sin-humo` | `@<handle-tech>` | `<email-tech>` | `<Página FB "Tecnología sin Humo">` (id `<PAGE_ID>`) | `<@ig-user>` vinculada a la Página | `<@tiktok-tech>` | `<@threads-tech>` | `<landing-url>` |
| `dato-a-dato` | `@<handle-dato>` | `<email-dato>` | `<Página FB "Dato a Dato">` (id `<PAGE_ID>`) | `<@ig-user>` vinculada a la Página | `<@tiktok-dato>` | `<@threads-dato>` | `<landing-url>` |

**Canales excluidos a propósito:** `la-historia-rara` y `mente-en-corto` (inactivos). No crearles nada hasta reactivarlos.

Notas de la tabla:

- **@handle consistente** en las 5 plataformas sociales (mismo nombre exacto que el canal de YouTube) — es lo que hace funcionan los prompts de búsqueda «búscalo en YouTube como <canal>».
- **Email dedicado por canal** (nunca el personal), con verificación en 2 pasos activada desde el día 1.
- **Página de Facebook:** una por canal, creada en el Business Portfolio (§2), no en una cuenta personal suelta.
- **IG Professional:** tipo Business o Creator, **vinculada a la Página de Facebook del mismo canal** (requisito duro de la API de Instagram).
- **Link en bio:** una landing por canal (puede ser una página simple del canal o un agregador) que apunte al episodio largo más reciente / playlist. Es el funnel principal de Instagram y TikTok, donde los captions **no** son clicables.

---

## 2. Meta Developer App — un único App para los 6 canales

Se crea **una sola vez** y sirve a los 6 canales (6 Páginas Facebook + 6 cuentas IG). Tipo: **Business**.

### 2.1 Cuenta de desarrollador y App

1. Entrar en `developers.facebook.com` con la cuenta de Meta del operador y completar la verificación de desarrollador (teléfono/email).
2. **Create App** → tipo **Business**.
3. Anotar el `<APP_ID>` y la `<APP_SECRET>` en el gestor de contraseñas del operador (nunca en el repo).

### 2.2 Meta Business Portfolio

1. Entrar en `business.facebook.com` (Meta Business Manager) y crear **un** portfolio: `<Nombre Portfolio>` (p. ej. el nombre del operador/estudio).
2. Dentro del portfolio, **crear las 6 Páginas de Facebook** (una por canal, con el @handle consistente).
3. En el portfolio, dejar al operador como **Admin** del portfolio y de cada Página.

### 2.3 Cuentas Instagram Professional vinculadas

Para cada canal:

1. Crear la cuenta de Instagram con el @handle del canal (app móvil o web).
2. Cambiarla a **cuenta Professional** (Business o Creator) desde Ajustes de la cuenta.
3. **Vincularla a la Página de Facebook del mismo canal**: Business Manager → Account → Cuentas de Instagram → Conectar cuenta (o desde la app de IG: Configuración → Cuenta → Cuentas vinculadas).
4. Anotar el `<IG_USER_ID>` (id numérico de la cuenta IG Business Discovery) — se obtiene vía `GET /me?fields=business_discovery.username(<@ig-user>){users.id}` o desde el endpoint de cuentas del portfolio.

### 2.4 Productos y scopes exactos

En el dashboard del App (Meta for Developers), agregar los productos **Facebook Login para Empresas**, **API gráfica de Instagram** y **API de Threads**, y solicitar los siguientes scopes:

| Scope | Para qué |
| --- | --- |
| `pages_show_list` | Listar las Páginas del portfolio (`/me/accounts`) |
| `pages_read_engagement` | Leer métricas/engagement de las Páginas |
| `pages_manage_posts` | Publicar en las Páginas (incl. `video_reels`) |
| `instagram_business_basic` | Leer el perfil IG Business y sus ids |
| `instagram_business_content_publish` | Crear y publicar Reels (`media_publish`) |
| `threads_basic` | Identidad de Threads (§4) |
| `threads_content_publish` | Publicar en Threads (§4) |

### 2.5 Modo desarrollo vs. modo live (trampa conocida)

- En **Development Mode**, los admins/developers/testers del App pueden llamar `video_reels` y `media_publish` de inmediato para **sus propias** Páginas e IG — no hace falta App Review pública para empezar.
- Para que las publicaciones sean **visibles al público general** puede hacer falta **Live Mode** con Standard Access sobre `pages_manage_posts` + `instagram_business_content_publish`.
- **Prueba de humo obligatoria:** primer post de prueba → abrirlo en navegador incógnito (sin sesión) y confirmar visibilidad pública. Si no se ve, el problema es el modo/acceso, no el código.

### 2.6 Cadena de tokens hasta el token no expirable

Objetivo: que la automatización **nunca se rompa en silencio cada 60 días**.

1. **Token de usuario corto (1 h):** OAuth normal con los scopes de §2.4 → sirve solo para intercambiar.
2. **Token de usuario largo (60 d):** `GET /oauth/access_token?grant_type=fb_exchange_token...` → caduca en 60 días; **no** usarlo como token de producción.
3. **System User Token (no expira) — el de producción:**
   - Business Manager → **Configuración → Usuarios → System Users** → crear `<system-user-automation>` (rol: Admin o Employee).
   - Asignarle assets: las **6 Páginas** + las **6 cuentas IG** (permisos: administer/manage posts + content publish).
   - Generar token para el App `<APP_ID>` con los scopes de §2.4 → ese token **no caduca**.
4. Guardar el resultado en `config/tokens/meta_pages.json`.

### 2.7 Dónde vive la configuración: `config/tokens/meta_pages.json` (gitignored)

- Ruta: `config/tokens/meta_pages.json` en la raíz del repo.
- **Antes de guardar nada:** agregar la línea `config/tokens/` al `.gitignore` (hoy el repo **no** la incluye; este playbook no modifica `.gitignore`, es paso manual del operador).
- Formato sugerido (solo placeholders aquí; valores reales únicamente en el archivo gitignored):

```json
{
  "app_id": "<APP_ID>",
  "portfolio_id": "<BUSINESS_PORTFOLIO_ID>",
  "system_user_id": "<SYSTEM_USER_ID>",
  "channels": {
    "pasado-oscuro": {
      "page_id": "<PAGE_ID>",
      "page_name": "<Página FB>",
      "ig_user_id": "<IG_USER_ID>",
      "ig_username": "<@ig-user>",
      "page_access_token": "<SYSTEM_USER_TOKEN>",
      "threads_user_id": "<THREADS_USER_ID>"
    }
  }
}
```

- Verificación de seguridad tras guardar: `git check-ignore -v config/tokens/meta_pages.json` debe devolver la regla; `git status` no debe listar el archivo.

---

## 3. TikTok — dos rutas: borrador inmediato hoy, Direct Post público después

Crear **un** App en `developers.tiktok.com` (Developer account del operador), tipo propio del estudio, y agregar los productos **Login Kit** y **Content Posting API**. Scopes: `user.info.basic`, `video.upload` (Creator Inbox) y `video.publish` (Direct Post).

### 3.1 Ruta A — inmediata, sin auditoría (empezar aquí)

Mientras el App **no** esté auditado, TikTok fuerza todo a `SELF_ONLY` (privado) y solo en cuentas privadas (máx. 5 usuarios/24 h) — eso **no sirve** para publicar en los canales. La ruta útil sin auditoría es:

1. OAuth Login Kit con scope **`video.upload`**.
2. Subir cada Short (85–88 s) a la **Creator Inbox** como borrador (`POST /v2/post/publish/inbox/video/init/` con `source_info.source = FILE_UPLOAD`).
3. Publicar el borrador a mano desde **TikTok Studio** (desktop): ~30 s por Short; con 3 Shorts por episodio son ~90 s/semana — aceptable hasta que el volumen justifique la auditoría.
4. En el borrador/caption: declarar autoría IA y poner el pointer de búsqueda (ver §5).

### 3.2 Ruta B — Direct Post público (auditoría UX de TikTok)

`PUBLIC_TO_EVERYONE` solo tras pasar la **TikTok API Audit**. El App se somete a revisión de cumplimiento UX; TikTok pide un **video demo de la UI del App** que demuestre:

- Sin privacidad pre-seleccionada por defecto (el usuario elige).
- Toggle **explícito** de `is_aigc` (contenido generado con IA).
- Toggles explícitos de divulgación comercial cuando aplique.
- Dropdown de creador/info **dinámico** (no hardcodeado).
- Sin marcas de agua ni enlaces quemados en el video.

Pasos:

1. Completar el formulario de auditoría en el dashboard de TikTok for Developers con el demo video.
2. Esperar veredicto (puede tardar semanas; no bloquea la Ruta A).
3. Al aprobar: `video.publish` + `PUBLIC_TO_EVERYONE`, límites ~15 posts/día/creador y 6 init/min.

### 3.3 Funnel en el perfil de TikTok (independiente de la auditoría)

- **Botón de cuenta de YouTube** en el perfil de TikTok: enlazar la cuenta de YouTube del canal desde TikTok (en la mayoría de regiones **no** requiere los 1 000 seguidores).
- **Link en bio:** se desbloquea al llegar a **1 000 seguidores** (cuenta Personal o Business; Business pierde parte de la música trending — irrelevante, el audio es original ACE-Step).
- Mientras tanto: prompt hablado/en pantalla en los últimos 5 s («búscalo completo en YouTube como <canal>»).

---

## 4. Threads (y nota corta de X)

### 4.1 Threads — OAuth propio y límites duros

Threads tiene su propia API (`graph.threads.net/v1.0/`) y su propio OAuth, **independiente del token de Meta de §2** (aunque la identidad parte de la cuenta IG del canal):

1. En el mismo Meta App (§2), producto **Threads API**; scopes `threads_basic` + `threads_content_publish`.
2. OAuth del usuario dueño de la cuenta IG → token de usuario → **token long-lived de 60 días**.
3. **Refresh obligatorio:** programar refresco del token antes de los 60 días (cron propio); si caduca, la publicación falla en silencio. Anotar `<THREADS_USER_ID>` por canal en `config/tokens/meta_pages.json`.
4. Límites duros del contenido:
   - **Texto ≤ 500 caracteres** por post (los captions de Shorts van recortados: gancho + pointer, no el caption largo).
   - Video: `≤ 300 s`, `≤ 1 GB` — nuestros 85–88 s entran sobrados.
   - **Media solo por URL HTTPS pública** (no hay push binario local): requiere staging temporal (p. ej. R2/S3 con URL presigned) o subida manual.
   - Máx. **250 posts/24 h** (holgado para nuestro ritmo).
5. En el texto del post: declaración de autoría IA + pointer al canal de YouTube (links en texto de Threads sí funcionan como funnel, a diferencia de IG).

### 4.2 X (Twitter) — de pago, opcional, posponer

- **No existe tier gratuito.** Es pay-per-use con créditos: **$0.015/post**, **$0.20/post si lleva URL**, $0.005 por metadata de media.
- Regla de costo: **0 URLs en el post principal** (una URL multiplica ×13 el costo). El link de YouTube va en una respuesta (reply) propia o en la bio del perfil.
- Decisión recomendada: **no activar X hasta que un canal demuestre tracción** en el resto de plataformas; cuando se active, presupuestar los créditos aparte y publicar con el mismo Short universal.

---

## 5. Qué ocurre al subir cada Short (85–88 s, ≤ 90 s)

El export universal del proyecto (`AGENTS.md §8`: 9:16, 1080×1920, 30 fps, **H.264 MP4 `yuv420p` + AAC 48 kHz**, faststart, ≤ 300 MB) cumple todos los caps a la vez. **Para Meta/TikTok mantener H.264** (el transcodor de `rupload` de Meta es marcadamente más fiable con H.264 que con el H.265 NVENC que ya se usa para YouTube).

**Declaración de autoría IA: SIEMPRE `true` en todas las plataformas.** No es opcional ni condicional:

| Plataforma | Parámetro de IA | Obligatorio |
| --- | --- | --- |
| YouTube Shorts | `containsSyntheticMedia` (vía `uses_ai: true` en `publication.json`) | Sí — `tools/publish_episode.py` lo setea al subir |
| Facebook Reels | `is_ai_generated=true` en la fase `finish` de `video_reels` | Sí |
| Instagram Reels | `is_ai_generated=true` en el contenedor `media` (etiqueta "AI info" de Meta) | Sí |
| TikTok | `post_info.is_aigc: true` en `video/init/` | Sí — omitirlo arriesga supresión del For You feed |
| Threads | Sin parámetro dedicado documentado en la investigación (2026-12-25/28) | Declarar autoría IA en el texto del post (≤ 500 chars) |
| X (si se activa) | Sin parámetro dedicado documentado | Declarar autoría IA en el texto del post |

Comportamiento y funnel por plataforma al subir un Short de 85–88 s:

| Plataforma | ¿El Short pasa los caps? | Cuota API | Funnel hacia el video largo |
| --- | --- | --- | --- |
| **YouTube Shorts** | Sí (`≤ 180 s`, 9:16). Ojo: `> 60 s` con reclamo de Content ID = bloqueo global | Vía API propia (`publish_episode.py`) | Link nativo *Related video* al episodio largo (manual, nativo) |
| **Facebook Reels** | Sí — el cap estricto de la API es `3–90 s`; 85–88 s entra con margen | **30 posts API/24 h por Página** | URL completa de YouTube en el **primer comentario** (o caption); los links de FB son clicables — el funnel de menor fricción |
| **Instagram Reels** | Sí (target estándar 5–90 s; discovery no-seguidores `≤ 3 min`) | 100 posts API/24 h (máx. 400 contenedores/24 h) | Captions/comments **no clicables** → «video completo en el link del perfil» + pointer hablado en los últimos 5 s + link único por canal en bio |
| **TikTok** | Sí — y `> 60 s` califica para **Creator Rewards** | ~15 posts/día/creador; 6 init/min (solo tras auditoría; antes, Ruta A de §3.1) | Botón de YouTube en el perfil (sin gate de 1k en la mayoría de regiones) + link en bio al llegar a 1 000 seguidores + «búscalo en YouTube: <canal>» hablado/en pantalla en los últimos 5 s |
| **Threads** | Sí (video `≤ 300 s`); el texto del post debe recortarse a **≤ 500 chars** | 250 posts/24 h | Link de YouTube en el texto del post (clicable) + bio del perfil |
| **X (opcional)** | Sí (media `≤ 20 min` estándar) | Pay-per-use ($0.015/post sin URL) | Link de YouTube **nunca** en el post principal (×13 costo): en reply propia o en bio |

Orden de publicación recomendado por episodio (regla general del proyecto: el largo primero, los Shorts escalonados ~1 cada 1–2 días dentro de ~10): YouTube largo → Short en YouTube con Related video → mismo Short a Meta (FB+IG, un solo App/token) → TikTok (Ruta A borrador) → Threads. Nunca publicar directo: toda subida queda privada/programada para revisión del operador (`publish_at` jamás en fecha pasada).

---

## Resumen de secretos y verificaciones

| Secreto | Dónde vive | Caduca |
| --- | --- | --- |
| `<APP_SECRET>` Meta | Gestor de contraseñas del operador | No (rotar manualmente) |
| System User Token (6 Páginas + 6 IG) | `config/tokens/meta_pages.json` (gitignored) | **No expira** |
| Token OAuth TikTok | `config/tokens/` (gitignored), mismo patrón | Refrescar vía refresh token |
| Token Threads (60 d) | `config/tokens/meta_pages.json` | **60 días — refresh programado obligatorio** |
| Credenciales X (si se activa) | Gestor de contraseñas + `config/tokens/` | N/A (créditos de pago) |

Verificación final del setup (por canal): post de prueba de humo visible en incógnito en FB/IG, borrador visible en TikTok Studio, post ≤ 500 chars visible en Threads, y `git status` limpio de `config/tokens/`.
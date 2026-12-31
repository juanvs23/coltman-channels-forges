# Banco de voces — Audición Dato vs Dato (2026-12-24)

## Pareja aprobada para `dato-a-dato` (Dato vs Dato)

| Rol | Slug (`voice-forge` y `catalogs/voices/`) | Origen | F0 (ref) | Span (ref) | Centroide (ref) | Voiced | WAV respaldado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **DATO** (femenina, presentadora fija) | **`res-f-joven-gruesa-152`** *(mapeada por `dato-narradora` en `workers/voice-slugs.yaml`)* | v3 `take-5` | `152.1 Hz` *(ref técnico; oído: femenina joven algo gruesa, llamativa)* | `6.70 st` | `2637 Hz` | `0.677` | `candidates-v3/dato-mito-v3/take-5.wav` (elenco permanente 2026-12-25) |
| **MITO** (masculina, presentador fijo, `--cast MITO=dato-mito`) | **`dato-mito-v3`** *(mapeada por `dato-mito` en `workers/voice-slugs.yaml`)* | v3 `take-4` | `134.7 Hz` *(ref técnico; oído: hombre joven voz suave)* | `9.22 st` | `2321 Hz` | `0.668` | `candidates-v3/dato-mito-v3/take-4.wav` (elenco permanente 2026-12-25) |

## Banco de reserva guardado para otros canales (etiqueta `reserve` en `voice-forge`)

> Sin asignar a ningún canal todavía. Candidatas naturales para `en-contexto` (contraparte femenina o narrador), `la-historia-rara`, `mente-en-corto`, o personajes secundarios.

| Slug (`voice-forge`) | Género (oído operador) | Origen | F0 (ref) | Span (ref) | Centroide (ref) | Voiced | Perfil sugerido |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `dato-narradora` *(ex-oficial)* | Femenina | v2 `take-4` | `218.1 Hz` | `5.74 st` | `2307 Hz` | `0.694` | Guardada intacta en `voice-forge` (cálida, serena, documental) |
| `res-m-protagonista-98` *(ex-oficial)* | Masculina | v3 `take-1` | `97.5 Hz` | `8.10 st` | `2543 Hz` | `0.662` | Hombre medio-grueso protagonista (guardada intacta en `voice-forge`) |
| `dato-mito` *(ex-oficial)* | Masculina | v1 `take-3` | `149.0 Hz` | `11.14 st` | `2252 Hz` | `0.678` | Usable **sin EQ** (guardada intacta en `voice-forge`) |
| `res-m-suave-219` | Masculina suave | v3 `take-2` | `218.8 Hz` *(F0 alta; al oído suena masculina suave)* | `7.90 st` | `2186 Hz` | `0.706` | Masculina suave / divulgación cercana |
| `res-f-madura-163` | Femenina | v3 `take-3` | `163.0 Hz` | `9.30 st` | `2580 Hz` | `0.660` | Femenina, algo seductora / mujer mayor |
| `res-f-agil-210` | Femenina | v1 `take-1` | `209.5 Hz` | `10.31 st` | `2662 Hz` | `0.697` | Clara, ágil, brillante (divulgación rápida / shorts) |
| `res-f-calida-210` | Femenina | v2 `take-1` | `209.5 Hz` | `7.00 st` | `2368 Hz` | `0.690` | Cálida, redonda, serena (disponible / doc) |
| `res-f-grave-163` | Femenina | v2 `take-3` | `163.4 Hz` | `11.67 st` | `2406 Hz` | `0.677` | Grave y muy expresiva (ojo: `p10 113.1` en borde grave) |
| `res-m-media-134` | Masculina | v1 `take-1` | `133.5 Hz` | `10.09 st` | `2666 Hz` | `0.666` | Conversacional limpia y joven (`mente-en-corto` / tech) |
| `res-m-calida-125` *(asignada a `en-contexto`, 2026-12-26)* | Masculina | v2 `take-0` | `124.5 Hz` | `10.80 st` | `2307 Hz` | `0.728` | **En uso:** `en-contexto-narrador` en `workers/voice-slugs.yaml` |
| `res-m-grave-114` | Masculina | v2 `take-1` | `113.6 Hz` | `6.30 st` | `2315 Hz` | `0.657` | Grave y sobria (análisis / crónica seria) |

Todas las 17 tomas crudas también permanecen archivadas en `candidates/` (v1) y `candidates-v2/` (v2).

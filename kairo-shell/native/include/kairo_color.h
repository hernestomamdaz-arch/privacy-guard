/*
 * kairo_color: extracción de paleta y generación de esquemas de color.
 *
 * API en C pura para que Rust (core/) y cualquier otro lenguaje puedan
 * llamarla por FFI. La implementación está en C++ (src/palette.cpp).
 *
 * Los colores se representan como 0xRRGGBB.
 */
#ifndef KAIRO_COLOR_H
#define KAIRO_COLOR_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Esquema de colores completo que usa la shell (inspirado en Material You). */
typedef struct KairoScheme {
    uint32_t background;
    uint32_t surface;
    uint32_t surface_high;
    uint32_t outline;
    uint32_t on_background;
    uint32_t on_surface_variant;
    uint32_t primary;
    uint32_t on_primary;
    uint32_t primary_container;
    uint32_t secondary;
    uint32_t tertiary;
    uint32_t error;
} KairoScheme;

/*
 * Extrae hasta `max_colors` colores dominantes de una imagen RGBA8.
 * `out` debe tener espacio para `max_colors` elementos.
 * Devuelve cuántos colores se escribieron (ordenados de más a menos
 * dominante), o 0 si la entrada no es válida.
 */
size_t kairo_extract_palette(const uint8_t *rgba, size_t width, size_t height,
                             uint32_t *out, size_t max_colors);

/*
 * Elige, entre los colores de una paleta, el mejor "color semilla":
 * el que combina dominancia con saturación (evita grises y negros).
 */
uint32_t kairo_pick_seed(const uint32_t *palette, size_t count);

/* Genera un esquema completo a partir de un color semilla. dark != 0 => oscuro. */
KairoScheme kairo_scheme_from_seed(uint32_t seed, int dark);

#ifdef __cplusplus
}
#endif

#endif /* KAIRO_COLOR_H */

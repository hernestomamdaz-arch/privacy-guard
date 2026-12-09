// Pruebas mínimas de kairo_color (sin dependencias externas).
#include "kairo_color.h"

#include <cstdio>
#include <cstdlib>
#include <vector>

static int failures = 0;
#define CHECK(cond)                                                     \
    do {                                                                \
        if (!(cond)) {                                                  \
            std::fprintf(stderr, "FALLO %s:%d: %s\n", __FILE__, __LINE__, #cond); \
            ++failures;                                                 \
        }                                                               \
    } while (0)

static double luminance(uint32_t c) {
    return 0.2126 * ((c >> 16) & 0xFF) + 0.7152 * ((c >> 8) & 0xFF) + 0.0722 * (c & 0xFF);
}

int main() {
    // Imagen 100x100: 70% azul, 30% naranja.
    const size_t w = 100, h = 100;
    std::vector<uint8_t> img(w * h * 4);
    for (size_t i = 0; i < w * h; ++i) {
        const bool blue = i < (w * h * 7) / 10;
        img[i * 4 + 0] = blue ? 30 : 240;
        img[i * 4 + 1] = blue ? 60 : 140;
        img[i * 4 + 2] = blue ? 200 : 20;
        img[i * 4 + 3] = 255;
    }

    uint32_t pal[5] = {};
    const size_t n = kairo_extract_palette(img.data(), w, h, pal, 5);
    CHECK(n >= 2);
    CHECK(pal[0] == 0x1E3CC8);  // el azul es el dominante

    const uint32_t seed = kairo_pick_seed(pal, n);
    CHECK(seed == 0x1E3CC8 || seed == 0xF08C14);

    const KairoScheme dark = kairo_scheme_from_seed(seed, 1);
    const KairoScheme light = kairo_scheme_from_seed(seed, 0);
    CHECK(luminance(dark.on_background) - luminance(dark.background) > 150);
    CHECK(luminance(light.background) - luminance(light.on_background) > 150);
    CHECK(luminance(dark.primary) > luminance(dark.on_primary));

    // Entradas inválidas.
    CHECK(kairo_extract_palette(nullptr, w, h, pal, 5) == 0);
    CHECK(kairo_pick_seed(nullptr, 0) == 0x6750A4);

    if (failures == 0) std::puts("kairo_color: todas las pruebas pasaron");
    return failures == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}

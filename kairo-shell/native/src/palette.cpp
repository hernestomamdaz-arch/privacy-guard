// Implementación de kairo_color en C++17.
//
// - Extracción de paleta: k-means sobre una muestra de píxeles, con
//   inicialización determinista (k-means++ con semilla fija) para que el
//   mismo fondo siempre produzca los mismos colores.
// - Esquema: se trabaja en HSL y se fijan luminosidades por rol, de forma
//   que el contraste texto/fondo sea siempre legible.

#include "kairo_color.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <random>
#include <vector>

namespace {

struct Rgb {
    float r, g, b;  // 0..255
};

struct Hsl {
    float h, s, l;  // h: 0..360, s/l: 0..1
};

uint32_t pack(const Rgb &c) {
    auto ch = [](float v) {
        return static_cast<uint32_t>(std::clamp(std::lround(v), 0L, 255L));
    };
    return (ch(c.r) << 16) | (ch(c.g) << 8) | ch(c.b);
}

Rgb unpack(uint32_t c) {
    return {static_cast<float>((c >> 16) & 0xFF), static_cast<float>((c >> 8) & 0xFF),
            static_cast<float>(c & 0xFF)};
}

Hsl to_hsl(const Rgb &c) {
    const float r = c.r / 255.f, g = c.g / 255.f, b = c.b / 255.f;
    const float mx = std::max({r, g, b}), mn = std::min({r, g, b});
    const float l = (mx + mn) / 2.f;
    if (mx - mn < 1e-6f) return {0.f, 0.f, l};
    const float d = mx - mn;
    const float s = l > 0.5f ? d / (2.f - mx - mn) : d / (mx + mn);
    float h;
    if (mx == r)
        h = (g - b) / d + (g < b ? 6.f : 0.f);
    else if (mx == g)
        h = (b - r) / d + 2.f;
    else
        h = (r - g) / d + 4.f;
    return {h * 60.f, s, l};
}

float hue_to_rgb(float p, float q, float t) {
    if (t < 0.f) t += 1.f;
    if (t > 1.f) t -= 1.f;
    if (t < 1.f / 6.f) return p + (q - p) * 6.f * t;
    if (t < 1.f / 2.f) return q;
    if (t < 2.f / 3.f) return p + (q - p) * (2.f / 3.f - t) * 6.f;
    return p;
}

Rgb from_hsl(Hsl c) {
    c.h = std::fmod(std::fmod(c.h, 360.f) + 360.f, 360.f);
    c.s = std::clamp(c.s, 0.f, 1.f);
    c.l = std::clamp(c.l, 0.f, 1.f);
    if (c.s < 1e-6f) return {c.l * 255.f, c.l * 255.f, c.l * 255.f};
    const float q = c.l < 0.5f ? c.l * (1.f + c.s) : c.l + c.s - c.l * c.s;
    const float p = 2.f * c.l - q;
    const float h = c.h / 360.f;
    return {hue_to_rgb(p, q, h + 1.f / 3.f) * 255.f, hue_to_rgb(p, q, h) * 255.f,
            hue_to_rgb(p, q, h - 1.f / 3.f) * 255.f};
}

float dist2(const Rgb &a, const Rgb &b) {
    const float dr = a.r - b.r, dg = a.g - b.g, db = a.b - b.b;
    return dr * dr + dg * dg + db * db;
}

uint32_t hsl(float h, float s, float l) { return pack(from_hsl({h, s, l})); }

}  // namespace

extern "C" size_t kairo_extract_palette(const uint8_t *rgba, size_t width, size_t height,
                                        uint32_t *out, size_t max_colors) {
    if (!rgba || !out || width == 0 || height == 0 || max_colors == 0) return 0;

    // 1) Muestreo: como máximo ~16k píxeles, ignorando los casi transparentes.
    const size_t total = width * height;
    const size_t step = std::max<size_t>(1, total / 16384);
    std::vector<Rgb> samples;
    samples.reserve(total / step + 1);
    for (size_t i = 0; i < total; i += step) {
        const uint8_t *p = rgba + i * 4;
        if (p[3] < 128) continue;
        samples.push_back({static_cast<float>(p[0]), static_cast<float>(p[1]),
                           static_cast<float>(p[2])});
    }
    if (samples.empty()) return 0;

    const size_t k = std::min(max_colors, samples.size());

    // 2) Inicialización k-means++ determinista.
    std::mt19937 rng(0x6b6169u);  // "kai"
    std::vector<Rgb> centers;
    centers.reserve(k);
    centers.push_back(samples[samples.size() / 2]);
    std::vector<float> d(samples.size());
    while (centers.size() < k) {
        double sum = 0.0;
        for (size_t i = 0; i < samples.size(); ++i) {
            float best = std::numeric_limits<float>::max();
            for (const auto &c : centers) best = std::min(best, dist2(samples[i], c));
            d[i] = best;
            sum += best;
        }
        if (sum <= 0.0) break;  // todos los píxeles iguales
        std::uniform_real_distribution<double> dist(0.0, sum);
        double target = dist(rng);
        size_t pick = 0;
        for (; pick < samples.size() - 1; ++pick) {
            target -= d[pick];
            if (target <= 0.0) break;
        }
        centers.push_back(samples[pick]);
    }

    // 3) Iteraciones de Lloyd.
    std::vector<size_t> assign(samples.size(), 0);
    std::vector<size_t> counts(centers.size(), 0);
    for (int iter = 0; iter < 12; ++iter) {
        bool changed = false;
        for (size_t i = 0; i < samples.size(); ++i) {
            size_t best = 0;
            float bd = std::numeric_limits<float>::max();
            for (size_t c = 0; c < centers.size(); ++c) {
                const float dd = dist2(samples[i], centers[c]);
                if (dd < bd) {
                    bd = dd;
                    best = c;
                }
            }
            if (assign[i] != best || iter == 0) {
                changed = changed || assign[i] != best;
                assign[i] = best;
            }
        }
        std::vector<std::array<double, 3>> acc(centers.size(), {0, 0, 0});
        std::fill(counts.begin(), counts.end(), 0);
        for (size_t i = 0; i < samples.size(); ++i) {
            auto &a = acc[assign[i]];
            a[0] += samples[i].r;
            a[1] += samples[i].g;
            a[2] += samples[i].b;
            ++counts[assign[i]];
        }
        for (size_t c = 0; c < centers.size(); ++c) {
            if (counts[c] == 0) continue;
            centers[c] = {static_cast<float>(acc[c][0] / counts[c]),
                          static_cast<float>(acc[c][1] / counts[c]),
                          static_cast<float>(acc[c][2] / counts[c])};
        }
        if (!changed && iter > 0) break;
    }

    // 4) Ordenar por dominancia.
    std::vector<size_t> order(centers.size());
    for (size_t i = 0; i < order.size(); ++i) order[i] = i;
    std::sort(order.begin(), order.end(), [&](size_t a, size_t b) { return counts[a] > counts[b]; });

    size_t written = 0;
    for (size_t idx : order) {
        if (counts[idx] == 0) continue;
        out[written++] = pack(centers[idx]);
    }
    return written;
}

extern "C" uint32_t kairo_pick_seed(const uint32_t *palette, size_t count) {
    if (!palette || count == 0) return 0x6750A4;  // violeta por defecto
    uint32_t best = palette[0];
    float best_score = -1.f;
    for (size_t i = 0; i < count; ++i) {
        const Hsl h = to_hsl(unpack(palette[i]));
        // Dominancia decreciente con la posición; penaliza grises y extremos de luz.
        const float dominance = 1.f / (1.f + 0.35f * static_cast<float>(i));
        const float light_ok = 1.f - std::fabs(h.l - 0.5f) * 1.6f;
        const float score = dominance * (0.25f + h.s) * std::max(light_ok, 0.05f);
        if (score > best_score) {
            best_score = score;
            best = palette[i];
        }
    }
    return best;
}

extern "C" KairoScheme kairo_scheme_from_seed(uint32_t seed, int dark) {
    const Hsl s = to_hsl(unpack(seed));
    const float h = s.h;
    // Saturación acotada: ni gris apagado ni neón.
    const float sat = std::clamp(s.s, 0.35f, 0.80f);
    const float neutral = std::min(sat * 0.25f, 0.18f);

    KairoScheme k{};
    if (dark) {
        k.background = hsl(h, neutral, 0.07f);
        k.surface = hsl(h, neutral, 0.11f);
        k.surface_high = hsl(h, neutral, 0.17f);
        k.outline = hsl(h, neutral, 0.38f);
        k.on_background = hsl(h, neutral * 0.5f, 0.92f);
        k.on_surface_variant = hsl(h, neutral, 0.75f);
        k.primary = hsl(h, sat, 0.76f);
        k.on_primary = hsl(h, sat, 0.16f);
        k.primary_container = hsl(h, sat * 0.8f, 0.28f);
        k.secondary = hsl(h + 25.f, sat * 0.6f, 0.76f);
        k.tertiary = hsl(h + 60.f, sat * 0.7f, 0.78f);
        k.error = 0xF2B8B5;
    } else {
        k.background = hsl(h, neutral, 0.97f);
        k.surface = hsl(h, neutral, 0.93f);
        k.surface_high = hsl(h, neutral, 0.88f);
        k.outline = hsl(h, neutral, 0.55f);
        k.on_background = hsl(h, neutral, 0.10f);
        k.on_surface_variant = hsl(h, neutral, 0.30f);
        k.primary = hsl(h, sat, 0.38f);
        k.on_primary = hsl(h, sat * 0.3f, 0.98f);
        k.primary_container = hsl(h, sat * 0.8f, 0.86f);
        k.secondary = hsl(h + 25.f, sat * 0.5f, 0.40f);
        k.tertiary = hsl(h + 60.f, sat * 0.6f, 0.38f);
        k.error = 0xB3261E;
    }
    return k;
}

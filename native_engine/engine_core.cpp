#include <pybind11/pybind11.h>
#include <cmath>
#include <cstdio>
#include <string>

namespace py = pybind11;

// Entropia de Shannon (0-8 bits por byte) de los primeros max_bytes del archivo.
// Valores > ~7.2 en un ejecutable suelen indicar que esta empaquetado o cifrado.
// Devuelve -1 si no se puede leer el archivo.
double entropia_archivo(const std::string &ruta, long max_bytes) {
    FILE *f = std::fopen(ruta.c_str(), "rb");
    if (!f) return -1.0;

    unsigned long long cuenta[256] = {0};
    unsigned long long total = 0;
    unsigned char buffer[65536];
    size_t leidos;
    {
        py::gil_scoped_release sin_gil;  // permitir que otros hilos de Python sigan
        while ((max_bytes <= 0 || (long)total < max_bytes) &&
               (leidos = std::fread(buffer, 1, sizeof(buffer), f)) > 0) {
            if (max_bytes > 0 && (long)(total + leidos) > max_bytes)
                leidos = (size_t)(max_bytes - (long)total);
            for (size_t i = 0; i < leidos; ++i) cuenta[buffer[i]]++;
            total += leidos;
        }
    }
    std::fclose(f);

    if (total == 0) return 0.0;
    double h = 0.0;
    for (int i = 0; i < 256; ++i) {
        if (cuenta[i] == 0) continue;
        double p = (double)cuenta[i] / (double)total;
        h -= p * std::log2(p);
    }
    return h;
}

PYBIND11_MODULE(engine_core, m) {
    m.doc() = "Motor C++ de Privacy Guard";
    m.def("entropia_archivo", &entropia_archivo, py::arg("ruta"), py::arg("max_bytes") = 8 * 1024 * 1024,
          "Entropia de Shannon de un archivo (bits por byte)");
}

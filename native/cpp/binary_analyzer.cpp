// Analizador de ejecutables: busca funciones de C propensas a buffer overflow.
#include <algorithm>
#include <cctype>
#include <cstring>
#include <fstream>
#include <set>
#include <string>
#include <vector>

#include "pg_native.h"

namespace {

const char *const kPeligrosas[] = {"strcpy", "strcat", "sprintf", "gets", "scanf"};
constexpr std::size_t kMaxBytes = 50u * 1024u * 1024u;  // 50 MB

bool es_ident(unsigned char c) { return std::isalnum(c) || c == '_'; }

// true si 'nombre' aparece como simbolo completo (sin letras/digitos/_ pegados)
bool contiene_simbolo(const std::vector<char> &datos, const std::string &nombre) {
    auto it = datos.begin();
    while ((it = std::search(it, datos.end(), nombre.begin(), nombre.end())) != datos.end()) {
        bool antes_ok = it == datos.begin() || !es_ident(static_cast<unsigned char>(*(it - 1)));
        auto fin = it + static_cast<std::ptrdiff_t>(nombre.size());
        bool despues_ok = fin == datos.end() || !es_ident(static_cast<unsigned char>(*fin));
        if (antes_ok && despues_ok) return true;
        ++it;
    }
    return false;
}

}  // namespace

extern "C" int pg_scan_dangerous(const char *path, char *out, size_t out_len) {
    if (!path || !out || out_len == 0) return -1;
    out[0] = '\0';

    int tipo = pg_detect_exec(path);
    if (tipo == PG_EXEC_ERROR) return -1;
    if (tipo == PG_EXEC_NONE) return 0;

    std::ifstream f(path, std::ios::binary);
    if (!f) return -1;
    std::vector<char> datos(kMaxBytes);
    f.read(datos.data(), static_cast<std::streamsize>(datos.size()));
    datos.resize(static_cast<std::size_t>(f.gcount()));

    std::set<std::string> encontradas;  // ordenadas alfabeticamente
    for (const char *nombre : kPeligrosas)
        if (contiene_simbolo(datos, nombre)) encontradas.insert(nombre);

    std::string lista;
    for (const auto &n : encontradas) {
        if (!lista.empty()) lista += ',';
        lista += n;
    }
    std::size_t n = std::min(lista.size(), out_len - 1);
    std::memcpy(out, lista.data(), n);
    out[n] = '\0';
    return static_cast<int>(encontradas.size());
}

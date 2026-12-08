#include <math.h>
#include <stdio.h>

#include "pg_native.h"

int pg_detect_exec(const char *path) {
    FILE *file = fopen(path, "rb");
    if (!file) return PG_EXEC_ERROR;

    unsigned char buffer[4];
    size_t leidos = fread(buffer, 1, sizeof(buffer), file);
    fclose(file);

    if (leidos >= 2 && buffer[0] == 'M' && buffer[1] == 'Z') return PG_EXEC_PE;
    if (leidos == 4 && buffer[0] == 0x7F && buffer[1] == 'E' && buffer[2] == 'L' && buffer[3] == 'F')
        return PG_EXEC_ELF;
    return PG_EXEC_NONE;
}

double pg_entropy_file(const char *path, long max_bytes) {
    FILE *f = fopen(path, "rb");
    if (!f) return -1.0;

    unsigned long long cuenta[256] = {0};
    unsigned long long total = 0;
    unsigned char buffer[65536];
    size_t leidos;

    while ((max_bytes <= 0 || (long)total < max_bytes) &&
           (leidos = fread(buffer, 1, sizeof(buffer), f)) > 0) {
        if (max_bytes > 0 && (long)(total + leidos) > max_bytes)
            leidos = (size_t)(max_bytes - (long)total);
        for (size_t i = 0; i < leidos; ++i) cuenta[buffer[i]]++;
        total += leidos;
    }
    fclose(f);

    if (total == 0) return 0.0;
    double h = 0.0;
    for (int i = 0; i < 256; ++i) {
        if (!cuenta[i]) continue;
        double p = (double)cuenta[i] / (double)total;
        h -= p * log2(p);
    }
    return h;
}

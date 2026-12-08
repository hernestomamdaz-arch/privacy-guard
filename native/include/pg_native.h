/* Interfaz C (ABI estable) de la biblioteca nativa de Privacy Guard.
 * La implementan native/c (C) y native/cpp (C++); la usa el motor en Rust
 * (engine/src/ffi.rs) y puede cargarse tambien desde Python con ctypes. */
#ifndef PG_NATIVE_H
#define PG_NATIVE_H

#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Tipos de ejecutable devueltos por pg_detect_exec */
#define PG_EXEC_ERROR  -1
#define PG_EXEC_NONE    0
#define PG_EXEC_PE      1
#define PG_EXEC_ELF     2

/* [C] Detecta si el archivo es un ejecutable PE (Windows) o ELF (Linux). */
int pg_detect_exec(const char *path);

/* [C] Entropia de Shannon (0-8 bits/byte) de los primeros max_bytes
 * (0 = todo el archivo). Devuelve -1.0 si no se puede leer. */
double pg_entropy_file(const char *path, long max_bytes);

/* [C++] Busca funciones de C inseguras (strcpy, gets...) como simbolos
 * completos en un ejecutable. Escribe sus nombres separados por comas en
 * out (terminado en '\0'). Devuelve cuantas encontro, o -1 si hay error. */
int pg_scan_dangerous(const char *path, char *out, size_t out_len);

#ifdef __cplusplus
}
#endif

#endif /* PG_NATIVE_H */

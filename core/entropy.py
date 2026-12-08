"""Entropia de Shannon (version Python del motor alternativo).

El motor principal (Rust) usa la implementacion en C de native/c/file_parser.c.
"""
import math
from collections import Counter

NATIVO_DISPONIBLE = False


def entropia_bytes(data):
    if not data:
        return 0.0
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in Counter(data).values())


def entropia_archivo(filepath, max_bytes=8 * 1024 * 1024):
    """Entropia (0-8) de los primeros max_bytes del archivo, o -1 si no se puede leer."""
    try:
        with open(filepath, "rb") as f:
            return entropia_bytes(f.read(max_bytes))
    except OSError:
        return -1.0

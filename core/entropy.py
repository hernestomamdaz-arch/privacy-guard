"""Calculo de entropia de Shannon, usando el motor C++ si esta compilado."""
import math
import os
import sys
from collections import Counter

from core.paths import BASE_DIR

sys.path.insert(0, os.path.join(BASE_DIR, "native_engine"))
try:
    import engine_core  # noqa: E402
    NATIVO_DISPONIBLE = True
except ImportError:
    engine_core = None
    NATIVO_DISPONIBLE = False


def entropia_bytes(data):
    if not data:
        return 0.0
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in Counter(data).values())


def entropia_archivo(filepath, max_bytes=8 * 1024 * 1024):
    """Entropia (0-8) de los primeros max_bytes del archivo, o -1 si no se puede leer."""
    if NATIVO_DISPONIBLE:
        return engine_core.entropia_archivo(filepath, max_bytes)
    try:
        with open(filepath, "rb") as f:
            return entropia_bytes(f.read(max_bytes))
    except OSError:
        return -1.0

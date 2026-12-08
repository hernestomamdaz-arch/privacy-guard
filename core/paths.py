"""Rutas compartidas por el motor, la API y las interfaces graficas.

Todas las rutas son absolutas para que el comportamiento no dependa del
directorio desde el que se lance el programa.
"""
import os
import platform

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _data_dir():
    if platform.system() == "Windows":
        root = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(root, "PrivacyGuard")
    root = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(root, "privacy_guard")


# Datos generados en tiempo de ejecucion: fuera del proyecto y de las
# carpetas vigiladas, para que el motor no se analice a si mismo.
DATA_DIR = _data_dir()
QUARANTINE_DIR = os.path.join(DATA_DIR, "quarantine")
LOGS_DIR = os.path.join(DATA_DIR, "logs")
WHITELIST_PATH = os.path.join(DATA_DIR, "whitelist.txt")

# Datos que forman parte del proyecto.
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
DB_PATH = os.environ.get("PRIVACY_GUARD_DB") or os.path.join(BASE_DIR, "privacy_guard.db")
HASH_DB_PATH = os.path.join(BASE_DIR, "data", "malicious_hashes.txt")
YARA_RULES_PATH = os.path.join(BASE_DIR, "yara_rules", "malware.yar")
PLUGINS_DIR = os.path.join(BASE_DIR, "plugins")


def _dentro_de(path, carpeta):
    try:
        return os.path.commonpath([os.path.realpath(path), os.path.realpath(carpeta)]) == os.path.realpath(carpeta)
    except ValueError:  # rutas en unidades distintas (Windows)
        return False


def es_ruta_propia(path):
    """True si la ruta pertenece a Privacy Guard (codigo, reglas, BD, cuarentena).

    Esos archivos nunca deben analizarse: las reglas YARA contienen las mismas
    cadenas que buscan y la base de datos cambia con cada evento.
    """
    return _dentro_de(path, BASE_DIR) or _dentro_de(path, DATA_DIR)

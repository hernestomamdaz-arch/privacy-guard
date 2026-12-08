"""Rutas compartidas por el motor, la API y las interfaces graficas.

Todas las rutas son absolutas para que el comportamiento no dependa del
directorio desde el que se lance el programa.
"""
import os
import platform
import sys

# Empaquetado con PyInstaller: los recursos (reglas, plugins) estan en la
# carpeta temporal _MEIPASS y no se puede escribir junto a ellos.
FROZEN = getattr(sys, "frozen", False)
if FROZEN:
    BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    APP_DIR = BASE_DIR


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

# Configuracion e historial: junto al proyecto, o en DATA_DIR si esta empaquetado.
_ESCRIBIBLE = DATA_DIR if FROZEN else BASE_DIR
CONFIG_PATH = os.path.join(_ESCRIBIBLE, "config.json")
DB_PATH = os.environ.get("PRIVACY_GUARD_DB") or os.path.join(_ESCRIBIBLE, "privacy_guard.db")

# Recursos de solo lectura que forman parte del proyecto.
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
    return any(_dentro_de(path, d) for d in (BASE_DIR, APP_DIR, DATA_DIR))

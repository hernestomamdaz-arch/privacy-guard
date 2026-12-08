"""Cliente minimo de la API local del motor (sin dependencias externas)."""
import json
import os
import urllib.error
import urllib.request

from core.paths import DATA_DIR

API_URL = "http://127.0.0.1:5000/api"
TOKEN_PATH = os.path.join(DATA_DIR, "api_token")


def _token():
    try:
        with open(TOKEN_PATH, "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def estado(timeout=2):
    """Devuelve {'active': bool, 'threats': int} o None si el motor no responde."""
    try:
        with urllib.request.urlopen(f"{API_URL}/status", timeout=timeout) as r:
            return json.load(r)
    except (urllib.error.URLError, OSError, ValueError):
        return None


def toggle(accion, timeout=10):
    """Envia 'start' o 'stop'. Devuelve True si el motor acepto la orden."""
    req = urllib.request.Request(
        f"{API_URL}/toggle",
        data=json.dumps({"action": accion}).encode(),
        headers={"Content-Type": "application/json", "X-PG-Token": _token()},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r).get("success", False)
    except (urllib.error.URLError, OSError, ValueError):
        return False

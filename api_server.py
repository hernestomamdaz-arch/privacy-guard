import hmac
import os
import platform
import secrets
import subprocess

from flask import Flask, jsonify, request

from core.database import obtener_eventos
from core.paths import DATA_DIR

app = Flask(__name__)

SERVICE = "privacy-guard"
TIPOS_AMENAZA = ("Amenaza", "Ransomware", "Proceso")
TOKEN_PATH = os.path.join(DATA_DIR, "api_token")


def cargar_o_crear_token():
    """Token compartido con la interfaz grafica.

    Se guarda en un archivo legible solo por el usuario: asi otros procesos
    o usuarios no pueden apagar el escudo con una simple peticion HTTP.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, "r", encoding="utf-8") as f:
            token = f.read().strip()
        if token:
            return token
    token = secrets.token_hex(32)
    fd = os.open(TOKEN_PATH, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(token)
    return token


API_TOKEN = cargar_o_crear_token()


def _servicio(*args):
    if platform.system() == "Windows":
        accion = {"restart": "/run", "stop": "/end"}.get(args[0])
        cmd = ["schtasks", accion, "/tn", "PrivacyGuard_Engine"]
    else:
        cmd = ["systemctl", "--user", *args, SERVICE]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=10)


@app.route('/api/logs', methods=['GET'])
def get_logs():
    return jsonify(obtener_eventos(50))


@app.route('/api/status', methods=['GET'])
def get_status():
    try:
        if platform.system() == "Windows":
            r = subprocess.run(["schtasks", "/query", "/tn", "PrivacyGuard_Engine", "/fo", "csv", "/nh"],
                               capture_output=True, text=True, timeout=5)
            activo = "Running" in r.stdout or "En ejecuc" in r.stdout
        else:
            activo = _servicio("is-active").stdout.strip() == "active"
    except (OSError, subprocess.SubprocessError):
        activo = False
    amenazas = sum(1 for e in obtener_eventos(50) if e["tipo"] in TIPOS_AMENAZA)
    return jsonify({"active": activo, "threats": amenazas})


@app.route('/api/toggle', methods=['POST'])
def toggle_service():
    token = request.headers.get("X-PG-Token", "")
    if not hmac.compare_digest(token, API_TOKEN):
        return jsonify({"success": False, "error": "token no valido"}), 401

    data = request.get_json(silent=True) or {}
    action = data.get("action")
    if action not in ("start", "stop"):
        return jsonify({"success": False, "error": "action debe ser 'start' o 'stop'"}), 400

    try:
        r = _servicio("restart" if action == "start" else "stop")
    except (OSError, subprocess.SubprocessError) as e:
        return jsonify({"success": False, "error": str(e)}), 500
    if r.returncode != 0:
        return jsonify({"success": False, "error": (r.stderr or r.stdout).strip()}), 500
    return jsonify({"success": True})


if __name__ == '__main__':
    # Solo accesible desde este ordenador.
    app.run(host='127.0.0.1', port=5000)

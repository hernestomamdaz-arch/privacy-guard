import argparse
import hmac
import os
import secrets

from flask import Flask, jsonify, request

from core.database import obtener_eventos
from core.engine import Engine
from core.paths import DATA_DIR

app = Flask(__name__)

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


# El motor de proteccion vive en este mismo proceso: detenerlo no apaga la API.
engine = Engine()


@app.route('/api/logs', methods=['GET'])
def get_logs():
    return jsonify(obtener_eventos(50))


@app.route('/api/status', methods=['GET'])
def get_status():
    amenazas = sum(1 for e in obtener_eventos(50) if e["tipo"] in TIPOS_AMENAZA)
    return jsonify({"active": engine.activo, "threats": amenazas})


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
        engine.start() if action == "start" else engine.stop()
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": True, "active": engine.activo})


def main():
    parser = argparse.ArgumentParser(description="Privacy Guard - motor + API local")
    parser.add_argument("--no-guard", action="store_true", help="No activar la proteccion al arrancar")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    if not args.no_guard:
        engine.start()
    # Solo accesible desde este ordenador.
    app.run(host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()

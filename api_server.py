import argparse
import hmac
import os
import secrets

from flask import Flask, jsonify, request

from core.database import obtener_eventos
from core.engine import Engine
from core.paths import DATA_DIR, QUARANTINE_DIR, YARA_RULES_PATH
from endpoint.quarantine import leer_meta, restaurar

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
    limite = min(request.args.get("limit", 50, type=int), 1000)
    return jsonify(obtener_eventos(limite))


def _archivo_cuarentena(nombre):
    """Valida que 'nombre' es un archivo de la cuarentena (sin rutas)."""
    if not nombre or "/" in nombre or "\\" in nombre or nombre == ".." or nombre.endswith(".meta"):
        return None
    ruta = os.path.join(QUARANTINE_DIR, nombre)
    return ruta if os.path.isfile(ruta) else None


def _autorizado():
    return hmac.compare_digest(request.headers.get("X-PG-Token", ""), API_TOKEN)


@app.route('/api/quarantine', methods=['GET'])
def get_quarantine():
    items = []
    if os.path.isdir(QUARANTINE_DIR):
        for f in sorted(os.listdir(QUARANTINE_DIR), reverse=True):
            if f.endswith(".meta") or not os.path.isfile(os.path.join(QUARANTINE_DIR, f)):
                continue
            m = leer_meta(os.path.join(QUARANTINE_DIR, f + ".meta"))
            items.append({"file": f, "original_path": m.get("original_path", ""),
                          "reason": m.get("reason", ""), "sha256": m.get("sha256", "")})
    return jsonify(items)


@app.route('/api/rules', methods=['GET'])
def get_rules():
    import re
    nombres = []
    carpeta = os.path.dirname(YARA_RULES_PATH)
    for f in sorted(os.listdir(carpeta)):
        if f.endswith((".yar", ".yara")):
            with open(os.path.join(carpeta, f), encoding="utf-8") as fh:
                nombres += re.findall(r"^\s*rule\s+(\w+)", fh.read(), re.M)
    return jsonify(nombres)


@app.route('/api/quarantine/restore', methods=['POST'])
def post_restore():
    if not _autorizado():
        return jsonify({"success": False, "error": "token no valido"}), 401
    ruta = _archivo_cuarentena((request.get_json(silent=True) or {}).get("file"))
    if not ruta:
        return jsonify({"success": False, "error": "archivo no encontrado en cuarentena"}), 404
    return jsonify({"success": True, "restored_to": restaurar(ruta)})


@app.route('/api/quarantine/delete', methods=['POST'])
def post_delete():
    if not _autorizado():
        return jsonify({"success": False, "error": "token no valido"}), 401
    ruta = _archivo_cuarentena((request.get_json(silent=True) or {}).get("file"))
    if not ruta:
        return jsonify({"success": False, "error": "archivo no encontrado en cuarentena"}), 404
    os.remove(ruta)
    if os.path.exists(ruta + ".meta"):
        os.remove(ruta + ".meta")
    return jsonify({"success": True})


@app.route('/api/status', methods=['GET'])
def get_status():
    amenazas = sum(1 for e in obtener_eventos(50) if e["tipo"] in TIPOS_AMENAZA)
    return jsonify({"active": engine.activo, "threats": amenazas, "engine": "python", "version": "0.5.0"})


@app.route('/api/toggle', methods=['POST'])
def toggle_service():
    if not _autorizado():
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

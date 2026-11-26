from flask import Flask, jsonify, request
from core.database import obtener_eventos, guardar_evento
import subprocess
import psutil

app = Flask(__name__)

# Ruta para obtener el historial (lo que C# leerá para llenar la tabla)
@app.route('/api/logs', methods=['GET'])
def get_logs():
    eventos = obtener_eventos(50)
    return jsonify(eventos)

# Ruta para obtener el estado del servicio
@app.route('/api/status', methods=['GET'])
def get_status():
    try:
        result = subprocess.run(["systemctl", "--user", "is-active", "privacy-guard"], capture_output=True, text=True)
        return jsonify({"active": result.stdout.strip() == "active"})
    except:
        return jsonify({"active": False})

# Ruta para iniciar/detener el escudo
@app.route('/api/toggle', methods=['POST'])
def toggle_service():
    action = request.json.get("action")
    try:
        if action == "start":
            subprocess.run(["systemctl", "--user", "restart", "privacy-guard"])
        elif action == "stop":
            subprocess.run(["systemctl", "--user", "stop", "privacy-guard"])
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

if __name__ == '__main__':
    # Iniciamos el servidor en el puerto 5000, solo accesible desde la PC local
    app.run(host='127.0.0.1', port=5000)

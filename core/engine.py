"""Motor de proteccion que se puede encender y apagar sin salir del proceso.

Lo usa api_server.py: asi la interfaz grafica puede detener y reanudar la
proteccion mientras la API sigue respondiendo.
"""
import json
import os
import subprocess
import threading

from core.paths import CONFIG_PATH, YARA_RULES_PATH


def cargar_rutas():
    """Carpetas a vigilar: las del usuario por defecto + las anadidas en la GUI."""
    home = os.path.expanduser("~")
    paths = []

    for key in ["DOWNLOAD", "DESKTOP", "DOCUMENTS"]:
        try:
            p = subprocess.check_output(["xdg-user-dir", key], text=True, stderr=subprocess.DEVNULL).strip()
            if p and os.path.isdir(p) and p != home and p not in paths:
                paths.append(p)
        except (FileNotFoundError, subprocess.CalledProcessError):
            pass

    if not paths:
        for name in ["Downloads", "Descargas", "Desktop", "Escritorio", "Documents", "Documentos"]:
            p = os.path.join(home, name)
            if os.path.isdir(p) and p not in paths:
                paths.append(p)

    if not paths:
        paths.append(home)

    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                for r in json.load(f).get("rutas_extra", []):
                    if os.path.isdir(r) and r not in paths:
                        paths.append(r)
        except Exception as e:
            print(f"[!] Error leyendo config.json: {e}")

    return paths


class Engine:
    def __init__(self, paths=None, yara_path=YARA_RULES_PATH):
        self.paths = paths
        self.yara_path = yara_path
        self._lock = threading.Lock()
        self._observer = None
        self._handler = None
        self._stop = None
        self._proc_thread = None

    @property
    def activo(self):
        return self._observer is not None and self._observer.is_alive()

    def start(self):
        # Importacion diferida: yara/watchdog solo se cargan si se usa el motor.
        from endpoint.file_guardian import crear_observer
        from endpoint.process_guardian import start_process_guardian

        with self._lock:
            if self.activo:
                return
            paths = self.paths or cargar_rutas()
            self._observer, self._handler = crear_observer(paths, self.yara_path)
            self._observer.start()
            self._stop = threading.Event()
            self._proc_thread = threading.Thread(target=start_process_guardian,
                                                 kwargs={"stop_event": self._stop}, daemon=True)
            self._proc_thread.start()
            print("[*] Motor de proteccion ACTIVADO.")

    def stop(self):
        with self._lock:
            if self._observer is None:
                return
            self._stop.set()
            self._observer.stop()
            self._observer.join(timeout=5)
            self._handler.pool.shutdown(wait=False)
            self._observer = self._handler = self._proc_thread = None
            print("[*] Motor de proteccion DETENIDO.")

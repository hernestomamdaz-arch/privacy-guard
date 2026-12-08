import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import yara
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from core.database import guardar_evento
from core.entropy import NATIVO_DISPONIBLE, entropia_archivo
from core.hashing import sha256_file
from core.notifier import Notifier
from core.paths import PLUGINS_DIR, es_ruta_propia
from core.plugin_loader import cargar_plugins
from core.whitelist import Whitelist
from endpoint.binary_analyzer import analyze_binary, tipo_ejecutable
from endpoint.hash_db import HashDB
from endpoint.quarantine import Quarantine
from endpoint.ransomware_guardian import RansomwareEventHandler

# Rutas del sistema criticas (FIM)
ARCHIVOS_CRITICOS = ["/etc/passwd", "/etc/hosts", "/etc/sudoers"]

# Un ejecutable con entropia mayor suele estar empaquetado o cifrado.
ENTROPIA_EMPAQUETADO = 7.2

# Numero de analisis simultaneos (evita crear un hilo por cada evento).
MAX_HILOS = 4


class MalwareEventHandler(FileSystemEventHandler):
    def __init__(self, yara_rules_path, on_detection=None):
        self.rules = None
        try:
            self.rules = yara.compile(filepath=yara_rules_path)
        except Exception as e:
            print(f"[!] Error cargando YARA: {e}")
        self.hash_db = HashDB()
        self.whitelist = Whitelist()
        self.quarantine = Quarantine()
        self.on_detection = on_detection

        self.plugins = cargar_plugins(PLUGINS_DIR)

        self.archivos_en_proceso = set()
        self.lock = threading.Lock()
        self.pool = ThreadPoolExecutor(max_workers=MAX_HILOS, thread_name_prefix="scan")

        # Hashes iniciales de archivos criticos. Si no se pueden leer (p. ej.
        # /etc/sudoers sin root) no se vigilan, en vez de guardar None.
        self.hashes_criticos = {}
        for archivo in ARCHIVOS_CRITICOS:
            h = sha256_file(archivo)
            if h:
                self.hashes_criticos[archivo] = h
            elif os.path.exists(archivo):
                print(f"[!] FIM: sin permiso de lectura para {archivo}, no se vigilara.")

        if NATIVO_DISPONIBLE:
            print("[*] Motor nativo C++ disponible.")

    def _analisis_nativo(self, filepath, tipo):
        entropia = entropia_archivo(filepath)
        if entropia >= ENTROPIA_EMPAQUETADO:
            nombre = os.path.basename(filepath)
            msg = f"Ejecutable {tipo} posiblemente empaquetado/cifrado: {nombre} (entropia {entropia:.2f}/8)"
            print(f"[Nativo] {msg}")
            guardar_evento("Nativo", "Ejecutable Empaquetado", msg, "#9D4EDD")

    def _scan_file(self, filepath, sha256):
        if self.hash_db.is_known_malicious(sha256=sha256):
            return {"malicious": True, "reason": "hash_malicioso_conocido"}

        if self.rules:
            try:
                matches = self.rules.match(filepath=filepath, timeout=10)
                if matches:
                    return {"malicious": True, "reason": f"yara:{matches[0].rule}"}
            except Exception as e:
                print(f"[!] Error YARA en {filepath}: {e}")

        for plugin in self.plugins:
            try:
                resultado = plugin.scan(filepath)
                if resultado:
                    return {"malicious": True, "reason": f"plugin:{plugin.__name__} - {resultado}"}
            except Exception as e:
                print(f"[!] Error en plugin {plugin.__name__}: {e}")

        return {"malicious": False, "reason": None}

    def _encolar(self, filepath):
        if es_ruta_propia(filepath):
            return
        with self.lock:
            if filepath in self.archivos_en_proceso:
                return
            self.archivos_en_proceso.add(filepath)
        self.pool.submit(self._handle, filepath)

    def on_modified(self, event):
        if event.is_directory:
            return
        if event.src_path in ARCHIVOS_CRITICOS:
            self._check_fim(event.src_path)
            return
        if os.path.dirname(event.src_path) == "/etc":
            return  # en /etc solo nos interesan los archivos criticos
        self._encolar(event.src_path)

    def on_created(self, event):
        if not event.is_directory and os.path.dirname(event.src_path) != "/etc":
            self._encolar(event.src_path)

    def on_moved(self, event):
        # Renombrar un archivo (p. ej. descarga .part -> .exe) tambien debe analizarse.
        if not event.is_directory and os.path.dirname(event.dest_path) != "/etc":
            self._encolar(event.dest_path)

    def _check_fim(self, path):
        if path not in self.hashes_criticos:
            return
        nuevo_hash = sha256_file(path)
        if nuevo_hash and nuevo_hash != self.hashes_criticos[path]:
            print(f"\n[ALERTA FIM] Archivo critico modificado: {path}")
            guardar_evento("FIM", "Archivo del Sistema Modificado", f"Se modifico {path}", "#DC2626")
            self.hashes_criticos[path] = nuevo_hash

    def _handle(self, filepath):
        try:
            time.sleep(0.5)  # dejar que termine la escritura
            if not os.path.isfile(filepath):
                return

            sha256 = sha256_file(filepath)
            if self.whitelist.contains(sha256):
                return  # restaurado por el usuario: es de confianza

            tipo = tipo_ejecutable(filepath)
            if tipo:
                self._analisis_nativo(filepath, tipo)
                dangers = analyze_binary(filepath)
                if dangers:
                    msg = f"{os.path.basename(filepath)} usa funciones inseguras: {', '.join(dangers)}"
                    print(f"[ALERTA BINARIO] {msg}")
                    guardar_evento("Binario", "Archivo Inseguro", msg, "#FFD166")

            verdict = self._scan_file(filepath, sha256)
            if verdict["malicious"]:
                print(f"[ALERTA] {filepath} -> {verdict['reason']}")
                qpath = self.quarantine.move_to_quarantine(filepath, reason=verdict["reason"], sha256=sha256)
                accion = "puesto en cuarentena" if qpath else "NO se pudo poner en cuarentena"
                guardar_evento("Amenaza", "Amenaza Detectada",
                               f"{verdict['reason']} (Archivo: {os.path.basename(filepath)}, {accion})", "#DC2626")
                if self.on_detection:
                    self.on_detection(filepath, verdict)
        except Exception as e:
            print(f"[!] Error analizando {filepath}: {e}")
        finally:
            with self.lock:
                self.archivos_en_proceso.discard(filepath)


def crear_observer(paths_to_watch, yara_rules_path, on_detection=None):
    """Prepara (sin arrancar) el observador de archivos. Devuelve (observer, handler)."""
    event_handler = MalwareEventHandler(yara_rules_path, on_detection)
    notifier = Notifier()

    def alert_ransomware(details):
        title = "ALERTA DE RANSOMWARE DETECTADO"
        reasons = "\n- ".join(details["reasons"])
        message = f"Archivo: {details['filepath']}\nRiesgo: {details['score']}/100\nMotivos:\n- {reasons}"
        print(f"\n[!!!] {title} [!!!]\n{message}\n")
        guardar_evento("Ransomware", "Posible Ransomware",
                       f"Actividad sospechosa en {details['filepath']} (riesgo {details['score']}/100)", "#DC2626")
        notifier.send_notification(title, message)

    ransomware_handler = RansomwareEventHandler(on_ransomware_detected=alert_ransomware)
    observer = Observer()

    for path in paths_to_watch:
        if not os.path.exists(path):
            continue
        if es_ruta_propia(path):
            print(f"[!] {path} contiene los archivos de Privacy Guard; se omiten del analisis.")
        observer.schedule(event_handler, path, recursive=True)
        observer.schedule(ransomware_handler, path, recursive=True)
        print(f"[*] Vigilando: {path}")
        guardar_evento("Sistema", "Proteccion Activa", f"Protegiendo la carpeta: {os.path.basename(path) or path}", "#059669")

    # FIM: watchdog vigila directorios, asi que vigilamos el directorio de cada archivo.
    for d in {os.path.dirname(a) for a in event_handler.hashes_criticos}:
        try:
            observer.schedule(event_handler, d, recursive=False)
            print(f"[*] FIM activo en: {d}")
        except Exception as e:
            print(f"[!] No se pudo vigilar {d}: {e}")

    return observer, event_handler


def start_file_guardian(paths_to_watch, yara_rules_path, on_detection=None):
    """Arranca la vigilancia y bloquea hasta Ctrl+C (modo linea de comandos)."""
    observer, handler = crear_observer(paths_to_watch, yara_rules_path, on_detection)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
    handler.pool.shutdown(wait=False)

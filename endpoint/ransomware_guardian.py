import os
import threading
import time
from collections import defaultdict, deque

from watchdog.events import FileSystemEventHandler

from core.entropy import entropia_bytes
from core.paths import es_ruta_propia

# Umbrales
BURST_THRESHOLD_COUNT = 15      # modificaciones en una misma carpeta...
BURST_THRESHOLD_WINDOW = 10     # ...dentro de esta ventana (segundos)
ENTROPY_THRESHOLD = 7.5
ALERT_SCORE = 50
ALERT_COOLDOWN = 30             # segundos entre alertas para una misma carpeta
SUSPICIOUS_EXTENSIONS = {'.locked', '.encrypted', '.crypto', '.crypt', '.enc'}
TEXT_EXTENSIONS = {'.txt', '.md', '.csv', '.json', '.log'}

# Palabras tipicas de notas de rescate. Por si solas NO bastan para alertar
# (un archivo llamado "recover_fotos.txt" es normal): suman puntos y solo
# alertan si se combinan con otra senal (rafaga, extension, entropia).
RANSOM_NOTE_KEYWORDS = ['decrypt', 'ransom', 'bitcoin', 'restore', 'recover']
NOTE_NAME_SCORE = 20

# Limpieza periodica de memoria
CLEANUP_INTERVAL = 60
PROCESSED_TTL = 60


class RansomwareEventHandler(FileSystemEventHandler):
    def __init__(self, on_ransomware_detected):
        self.on_ransomware_detected = on_ransomware_detected
        self.modification_events = defaultdict(deque)   # carpeta -> instantes
        self.processed_files = {}                       # archivo -> ultimo instante
        self.last_alert = {}                            # carpeta -> ultimo aviso
        self._last_cleanup = time.time()
        self._lock = threading.Lock()

    # Se mantiene por compatibilidad con codigo que la use directamente.
    def _shannon_entropy(self, data):
        return entropia_bytes(data)

    def _is_high_entropy(self, filepath):
        try:
            with open(filepath, 'rb') as f:
                chunk = f.read(1024)
        except OSError:
            return False
        return bool(chunk) and entropia_bytes(chunk) > ENTROPY_THRESHOLD

    def _cleanup(self, now):
        """Elimina entradas antiguas para que la memoria no crezca sin limite."""
        if now - self._last_cleanup < CLEANUP_INTERVAL:
            return
        self._last_cleanup = now
        self.processed_files = {f: t for f, t in self.processed_files.items() if now - t < PROCESSED_TTL}
        for d in list(self.modification_events):
            q = self.modification_events[d]
            while q and now - q[0] > BURST_THRESHOLD_WINDOW:
                q.popleft()
            if not q:
                del self.modification_events[d]
        self.last_alert = {d: t for d, t in self.last_alert.items() if now - t < ALERT_COOLDOWN}

    def evaluar(self, filepath, now=None):
        """Calcula la puntuacion de riesgo de un evento. Devuelve (score, reasons)."""
        now = now if now is not None else time.time()
        directory = os.path.dirname(filepath)

        q = self.modification_events[directory]
        q.append(now)
        while q and now - q[0] > BURST_THRESHOLD_WINDOW:
            q.popleft()

        score = 0
        reasons = []

        # 1. Rafaga de modificaciones en la misma carpeta
        if len(q) > BURST_THRESHOLD_COUNT:
            score += 40
            reasons.append(f"Rafaga de modificaciones: {len(q)} archivos en {BURST_THRESHOLD_WINDOW}s")

        filename, ext = os.path.splitext(filepath)
        ext_lower = ext.lower()

        # 2. Extension tipica de archivos cifrados
        if ext_lower in SUSPICIOUS_EXTENSIONS:
            score += 30
            reasons.append(f"Extension sospechosa: '{ext_lower}'")

        # 3. Nombre de posible nota de rescate (senal debil)
        base_lower = os.path.basename(filename).lower()
        for keyword in RANSOM_NOTE_KEYWORDS:
            if keyword in base_lower:
                score += NOTE_NAME_SCORE
                reasons.append(f"Posible nota de rescate: contiene '{keyword}'")
                break

        # 4. Archivo de texto con contenido de alta entropia (cifrado)
        if ext_lower in TEXT_EXTENSIONS and self._is_high_entropy(filepath):
            score += 40
            reasons.append(f"Entropia alta en: {os.path.basename(filepath)}")

        return score, reasons

    def _procesar(self, filepath):
        if es_ruta_propia(filepath):
            return
        now = time.time()
        with self._lock:
            self._cleanup(now)
            # Ignorar el mismo archivo si se modifico hace menos de 2 s (evita spam)
            if now - self.processed_files.get(filepath, 0) < 2:
                return
            self.processed_files[filepath] = now

            score, reasons = self.evaluar(filepath, now)
            if score < ALERT_SCORE:
                return
            directory = os.path.dirname(filepath)
            if now - self.last_alert.get(directory, 0) < ALERT_COOLDOWN:
                return  # ya avisamos de esta carpeta hace poco
            self.last_alert[directory] = now

        self.on_ransomware_detected({"filepath": filepath, "score": min(score, 100), "reasons": reasons})

    def on_modified(self, event):
        if not event.is_directory:
            self._procesar(event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            self._procesar(event.src_path)

    def on_moved(self, event):
        # El ransomware suele renombrar: documento.docx -> documento.docx.locked
        if not event.is_directory:
            self._procesar(event.dest_path)

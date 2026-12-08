"""Lista blanca de hashes SHA-256 (archivos restaurados por el usuario)."""
import os
import threading

from core.paths import WHITELIST_PATH


class Whitelist:
    def __init__(self, path=WHITELIST_PATH):
        self.path = path
        self._hashes = set()
        self._mtime = None
        self._lock = threading.Lock()

    def _recargar_si_cambio(self):
        try:
            mtime = os.path.getmtime(self.path)
        except OSError:
            self._hashes, self._mtime = set(), None
            return
        if mtime != self._mtime:
            with open(self.path, "r", encoding="utf-8") as f:
                self._hashes = {l.strip().lower() for l in f if len(l.strip()) == 64}
            self._mtime = mtime

    def contains(self, sha256):
        if not sha256:
            return False
        with self._lock:
            self._recargar_si_cambio()
            return sha256.lower() in self._hashes

    def add(self, sha256):
        if not sha256 or len(sha256) != 64:
            return
        with self._lock:
            self._recargar_si_cambio()
            if sha256.lower() in self._hashes:
                return
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(sha256.lower() + "\n")
            self._hashes.add(sha256.lower())

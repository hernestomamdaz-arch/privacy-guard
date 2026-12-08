import datetime
import os
import shutil
import stat

from core.hashing import sha256_file
from core.paths import BASE_DIR, QUARANTINE_DIR
from core.whitelist import Whitelist


def leer_meta(meta_path):
    meta = {}
    try:
        with open(meta_path, "r", encoding="utf-8") as m:
            for linea in m:
                if "=" in linea:
                    k, v = linea.rstrip("\n").split("=", 1)
                    meta[k] = v
    except OSError:
        pass
    return meta


# Ubicacion usada hasta la v0.4.0 (dentro del proyecto).
CUARENTENA_ANTIGUA = os.path.join(BASE_DIR, "quarantine")


def migrar_cuarentena_antigua(origen=CUARENTENA_ANTIGUA, destino=QUARANTINE_DIR):
    """Mueve los archivos de la cuarentena antigua a la nueva. Devuelve cuantos movio."""
    if not os.path.isdir(origen) or os.path.realpath(origen) == os.path.realpath(destino):
        return 0
    os.makedirs(destino, exist_ok=True)
    movidos = 0
    for nombre in os.listdir(origen):
        src = os.path.join(origen, nombre)
        if not os.path.isfile(src):
            continue
        dst = os.path.join(destino, nombre)
        if os.path.exists(dst):
            continue
        shutil.move(src, dst)
        if not nombre.endswith(".meta"):
            os.chmod(dst, 0o600)
            movidos += 1
    try:
        os.rmdir(origen)  # solo si quedo vacia
    except OSError:
        pass
    if movidos:
        print(f"[*] {movidos} archivo(s) movidos de la cuarentena antigua a {destino}")
    return movidos


class Quarantine:
    def __init__(self, quarantine_dir=QUARANTINE_DIR):
        os.makedirs(quarantine_dir, exist_ok=True)
        self.quarantine_dir = quarantine_dir
        if quarantine_dir == QUARANTINE_DIR:
            try:
                migrar_cuarentena_antigua()
            except OSError as e:
                print(f"[!] No se pudo migrar la cuarentena antigua: {e}")

    def move_to_quarantine(self, filepath, reason="malware_match", sha256=None):
        if not os.path.exists(filepath):
            return None
        base = os.path.basename(filepath)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        safe_reason = "".join(c if c.isalnum() or c in "-_" else "_" for c in reason)[:40]
        dest_path = os.path.join(self.quarantine_dir, f"{timestamp}_{safe_reason}_{base}")
        try:
            modo_original = stat.S_IMODE(os.stat(filepath).st_mode)
            shutil.move(filepath, dest_path)
            # Neutralizar: solo lectura/escritura para el propietario, sin ejecucion.
            os.chmod(dest_path, 0o600)
            sha = sha256 or sha256_file(dest_path)
            with open(dest_path + ".meta", "w", encoding="utf-8") as m:
                m.write(f"original_path={filepath}\nsha256={sha}\nreason={reason}\nmode={oct(modo_original)}\n")
            return dest_path
        except FileNotFoundError:
            # El archivo ya fue movido por otro hilo.
            return None
        except Exception as e:
            print(f"[!] No se pudo poner en cuarentena {filepath}: {e}")
            return None


def restaurar(filepath, whitelist=None):
    """Devuelve un archivo de la cuarentena a su ruta original.

    Antes de moverlo se anade su hash a la lista blanca; si no, el motor lo
    detectaria al reaparecer y lo volveria a poner en cuarentena.
    Devuelve la ruta final del archivo restaurado.
    """
    meta_path = filepath + ".meta"
    meta = leer_meta(meta_path)
    destino = meta.get("original_path") or os.path.expanduser(f"~/{os.path.basename(filepath)}")

    sha = meta.get("sha256") or sha256_file(filepath)
    if sha in (None, "None"):
        sha = sha256_file(filepath)
    (whitelist or Whitelist()).add(sha)

    # No sobrescribir un archivo que ya exista en el destino.
    if os.path.exists(destino):
        raiz, ext = os.path.splitext(destino)
        n = 1
        while os.path.exists(f"{raiz}.restaurado{n}{ext}"):
            n += 1
        destino = f"{raiz}.restaurado{n}{ext}"

    os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
    shutil.move(filepath, destino)
    try:
        os.chmod(destino, int(meta.get("mode", "0o644"), 8))
    except (ValueError, OSError):
        pass
    if os.path.exists(meta_path):
        os.remove(meta_path)
    return destino

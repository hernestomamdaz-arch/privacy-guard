import os
import stat

from core.paths import QUARANTINE_DIR, YARA_RULES_PATH, es_ruta_propia
from endpoint.file_guardian import MalwareEventHandler
from endpoint.quarantine import restaurar

NOTA = b"Your files have been encrypted. Send bitcoin to ..."


def _archivos_en_cuarentena():
    return [f for f in os.listdir(QUARANTINE_DIR) if not f.endswith(".meta")]


def test_restaurar_no_vuelve_a_cuarentena(tmp_path):
    handler = MalwareEventHandler(YARA_RULES_PATH)
    archivo = tmp_path / "nota.txt"
    archivo.write_bytes(NOTA)
    os.chmod(archivo, 0o755)

    handler._handle(str(archivo))
    assert not archivo.exists(), "la amenaza deberia ir a cuarentena"
    en_q = [f for f in _archivos_en_cuarentena() if f.endswith("nota.txt")]
    assert len(en_q) == 1
    qpath = os.path.join(QUARANTINE_DIR, en_q[0])
    assert stat.S_IMODE(os.stat(qpath).st_mode) == 0o600, "en cuarentena no debe ser ejecutable"

    destino = restaurar(qpath)
    assert destino == str(archivo) and archivo.exists()
    assert stat.S_IMODE(os.stat(archivo).st_mode) == 0o755, "se recuperan los permisos originales"

    # El motor ve el archivo "nuevo" y NO debe volver a ponerlo en cuarentena.
    handler._handle(str(archivo))
    assert archivo.exists()


def test_restaurar_no_sobrescribe(tmp_path):
    handler = MalwareEventHandler(YARA_RULES_PATH)
    archivo = tmp_path / "dup.txt"
    archivo.write_bytes(NOTA + b" (variante con otro hash)")
    handler._handle(str(archivo))
    qpath = os.path.join(QUARANTINE_DIR, [f for f in _archivos_en_cuarentena() if f.endswith("dup.txt")][0])
    archivo.write_text("archivo nuevo del usuario")
    destino = restaurar(qpath)
    assert destino != str(archivo)
    assert archivo.read_text() == "archivo nuevo del usuario"


def test_no_se_analiza_a_si_mismo():
    assert es_ruta_propia(YARA_RULES_PATH)
    handler = MalwareEventHandler(YARA_RULES_PATH)
    handler._encolar(YARA_RULES_PATH)
    assert YARA_RULES_PATH not in handler.archivos_en_proceso
    assert os.path.exists(YARA_RULES_PATH)


def test_migrar_cuarentena_antigua(tmp_path):
    from endpoint.quarantine import migrar_cuarentena_antigua
    vieja, nueva = tmp_path / "vieja", tmp_path / "nueva"
    vieja.mkdir()
    (vieja / "20250101_x_malo.sh").write_text("nc -e /bin/sh")
    (vieja / "20250101_x_malo.sh.meta").write_text("original_path=/home/u/malo.sh\n")
    assert migrar_cuarentena_antigua(str(vieja), str(nueva)) == 1
    assert not vieja.exists()
    assert sorted(os.listdir(nueva)) == ["20250101_x_malo.sh", "20250101_x_malo.sh.meta"]
    assert stat.S_IMODE(os.stat(nueva / "20250101_x_malo.sh").st_mode) == 0o600

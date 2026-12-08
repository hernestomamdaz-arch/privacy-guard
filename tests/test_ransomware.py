import os

from endpoint.ransomware_guardian import RansomwareEventHandler


class Evento:
    def __init__(self, path):
        self.src_path = path
        self.dest_path = path
        self.is_directory = False


def _handler():
    alertas = []
    return RansomwareEventHandler(alertas.append), alertas


def test_nombre_con_recover_no_alerta(tmp_path):
    h, alertas = _handler()
    f = tmp_path / "recover_fotos.txt"
    f.write_text("lista de fotos a recuperar")
    h.on_created(Evento(str(f)))
    assert alertas == []


def test_nota_cifrada_si_alerta(tmp_path):
    h, alertas = _handler()
    f = tmp_path / "decrypt_instructions.txt"
    f.write_bytes(os.urandom(1024))  # contenido de alta entropia
    h.on_created(Evento(str(f)))
    assert len(alertas) == 1 and alertas[0]["score"] >= 50


def test_rafaga_de_cifrado_alerta_una_vez(tmp_path):
    h, alertas = _handler()
    for i in range(30):
        f = tmp_path / f"doc{i}.docx.locked"
        f.write_bytes(os.urandom(512))
        h.on_modified(Evento(str(f)))
    assert len(alertas) == 1, "con cooldown no se inunda de notificaciones"


def test_memoria_se_limpia(tmp_path):
    h, _ = _handler()
    h.processed_files = {f"/x/{i}": 0 for i in range(1000)}
    h._last_cleanup = 0
    h._cleanup(10_000)
    assert h.processed_files == {}

import shutil
import subprocess

import pytest

from core.entropy import entropia_archivo, entropia_bytes
from endpoint.binary_analyzer import analyze_binary


def test_ignora_no_ejecutables(tmp_path):
    f = tmp_path / "texto.txt"
    f.write_text("strcpy gets scanf")
    assert analyze_binary(str(f)) == []


def test_no_confunde_subcadenas(tmp_path):
    f = tmp_path / "falso.bin"
    f.write_bytes(b"\x7fELF" + b"\x00getsockopt\x00sscanf\x00vsprintf_s\x00")
    assert analyze_binary(str(f)) == []


def test_detecta_simbolo_exacto(tmp_path):
    f = tmp_path / "real.bin"
    f.write_bytes(b"\x7fELF" + b"\x00strcpy\x00gets\x00")
    assert analyze_binary(str(f)) == ["gets", "strcpy"]


@pytest.mark.skipif(not shutil.which("gcc"), reason="gcc no disponible")
def test_lab_vulnerable(tmp_path):
    out = tmp_path / "vulnerable"
    subprocess.run(["gcc", "-w", "-o", str(out), "labs/buffer_overflow/vulnerable.c"], check=True)
    assert "strcpy" in analyze_binary(str(out)) or "gets" in analyze_binary(str(out))


def test_entropia(tmp_path):
    assert entropia_bytes(b"aaaa") == 0.0
    f = tmp_path / "x"
    f.write_bytes(bytes(range(256)) * 4)
    assert abs(entropia_archivo(str(f)) - 8.0) < 1e-9

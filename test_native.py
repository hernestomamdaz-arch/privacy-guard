"""Prueba manual de los motores nativos (compilalos antes con platforms/linux/install.sh)."""
import ctypes
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "native_engine"))

print("--- Probando C++ (pybind11) ---")
try:
    import engine_core
    print(f"Entropia de /bin/ls: {engine_core.entropia_archivo('/bin/ls'):.3f} bits/byte")
except Exception as e:
    print(f"Error en C++: {e}")

print("\n--- Probando C (ctypes) ---")
try:
    lib = ctypes.CDLL(os.path.join(BASE, "native_engine", "libparser.so"))
    print(f"El archivo /bin/ls es de tipo: {lib.verificar_cabecera_segura(b'/bin/ls')} (2 = Ejecutable Linux)")
except Exception as e:
    print(f"Error en C: {e}")

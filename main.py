import argparse
import sys
import threading
import os
import platform
from endpoint.file_guardian import start_file_guardian
from endpoint.process_guardian import start_process_guardian

from core.engine import cargar_rutas
from core.paths import BASE_DIR as DIRECTORIO_ACTUAL

def main():
    parser = argparse.ArgumentParser(description="Privacy Guard - Endpoint Agent")
    parser.add_argument("--guard", action="store_true", help="Activa el agente de archivos y procesos")
    parser.add_argument("--paths", nargs="+", default=None, help="Carpetas a vigilar (sobrescribe la config)")
    parser.add_argument("--yara", default="yara_rules/malware.yar", help="Ruta al archivo de reglas YARA")
    args = parser.parse_args()

    if not args.guard:
        parser.print_help()
        return

    paths = args.paths or cargar_rutas()
    yara_path = os.path.join(DIRECTORIO_ACTUAL, args.yara)

    print(f"[*] Sistema: {platform.system()} {platform.release()}")
    print(f"[*] Reglas YARA: {yara_path}")

    t1 = threading.Thread(target=start_file_guardian, args=(paths, yara_path), daemon=True)
    t2 = threading.Thread(target=start_process_guardian, daemon=True)
    t1.start()
    t2.start()
    print("[*] Agente endpoint activo. Ctrl+C para salir.")
    try:
        while True:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        print("\n[*] Saliendo...")

if __name__ == "__main__":
    main()

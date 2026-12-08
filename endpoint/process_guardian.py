import os
import time

import psutil

from core.database import guardar_evento
from core.paths import es_ruta_propia

SUSPICIOUS_PATHS = ["/tmp/", "/var/tmp/", "/dev/shm/"]
OFFICE_PARENTS = ("winword.exe", "excel.exe", "powerpnt.exe")
SCRIPT_CHILDREN = ("powershell.exe", "cmd.exe", "wscript.exe")


def is_suspicious_process(proc):
    try:
        if proc.pid in (os.getpid(), os.getppid()):
            return False, None  # el propio Privacy Guard
        exe = proc.exe()
        if not exe or es_ruta_propia(exe):
            return False, None
        exe_lower = exe.lower()
        for sp in SUSPICIOUS_PATHS:
            if exe_lower.startswith(sp):
                return True, f"ejecutable en ruta temporal: {exe}"
        parent = proc.parent()
        if parent:
            pname = parent.name().lower()
            cname = proc.name().lower()
            if pname in OFFICE_PARENTS and cname in SCRIPT_CHILDREN:
                return True, f"proceso hijo sospechoso: {pname} -> {cname}"
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        pass
    return False, None


def scan_processes_once():
    findings = []
    for proc in psutil.process_iter(["pid", "name", "exe", "create_time"]):
        suspicious, reason = is_suspicious_process(proc)
        if suspicious:
            findings.append({
                "pid": proc.pid,
                "name": proc.info.get("name") or "?",
                "exe": proc.info.get("exe") or "N/A",
                "create_time": proc.info.get("create_time"),
                "reason": reason,
            })
    return findings


def start_process_guardian(interval_seconds=30, stop_event=None):
    print("[*] Monitor de procesos iniciado (solo alerta, no bloquea).")
    seen = set()
    while stop_event is None or not stop_event.is_set():
        findings = scan_processes_once()
        for f in findings:
            # (pid, instante de creacion) identifica el proceso aunque el PID se reutilice
            key = (f["pid"], f["create_time"], f["reason"])
            if key not in seen:
                seen.add(key)
                print(f"[ALERTA PROCESO] PID {f['pid']} ({f['name']}) -> {f['reason']}")
                guardar_evento("Proceso", "Proceso Sospechoso",
                               f"{f['name']} (PID {f['pid']}): {f['reason']}", "#F97316", pid=f["pid"])
        # Olvidar procesos que ya terminaron para que 'seen' no crezca sin limite.
        vivos = {(f["pid"], f["create_time"], f["reason"]) for f in findings}
        seen &= vivos
        if stop_event is not None:
            stop_event.wait(interval_seconds)
        else:
            time.sleep(interval_seconds)

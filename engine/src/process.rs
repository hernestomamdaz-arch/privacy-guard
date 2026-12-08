//! Monitor de procesos: ejecutables lanzados desde carpetas temporales.
use crate::paths::Paths;
use std::collections::HashSet;
use sysinfo::{ProcessesToUpdate, System};

const RUTAS_SOSPECHOSAS: [&str; 3] = ["/tmp/", "/var/tmp/", "/dev/shm/"];
const PADRES_OFFICE: [&str; 3] = ["winword.exe", "excel.exe", "powerpnt.exe"];
const HIJOS_SCRIPT: [&str; 3] = ["powershell.exe", "cmd.exe", "wscript.exe"];

#[derive(Debug, Clone)]
pub struct Hallazgo {
    pub pid: u32,
    pub nombre: String,
    pub motivo: String,
    pub inicio: u64,
}

pub struct Monitor {
    sys: System,
    vistos: HashSet<(u32, u64)>,
}

impl Monitor {
    pub fn new() -> Self {
        Monitor { sys: System::new(), vistos: HashSet::new() }
    }

    pub fn escanear(&mut self, paths: &Paths) -> Vec<Hallazgo> {
        self.sys.refresh_processes(ProcessesToUpdate::All, true);
        let propio = std::process::id();
        let mut res = vec![];
        for (pid, p) in self.sys.processes() {
            let pid_u = pid.as_u32();
            if pid_u == propio {
                continue;
            }
            let nombre = p.name().to_string_lossy().to_lowercase();
            let mut motivo = None;
            if let Some(exe) = p.exe() {
                let s = exe.to_string_lossy().to_lowercase();
                if !paths.es_propia(exe) && RUTAS_SOSPECHOSAS.iter().any(|r| s.starts_with(r)) {
                    motivo = Some(format!("ejecutable en ruta temporal: {}", exe.display()));
                }
            }
            if motivo.is_none() && HIJOS_SCRIPT.contains(&nombre.as_str()) {
                let padre = p.parent().and_then(|pp| self.sys.process(pp));
                if let Some(padre) = padre {
                    let pn = padre.name().to_string_lossy().to_lowercase();
                    if PADRES_OFFICE.contains(&pn.as_str()) {
                        motivo = Some(format!("proceso hijo sospechoso: {pn} -> {nombre}"));
                    }
                }
            }
            if let Some(motivo) = motivo {
                res.push(Hallazgo { pid: pid_u, nombre, motivo, inicio: p.start_time() });
            }
        }
        res
    }

    /// Solo hallazgos nuevos (cada proceso se avisa una vez).
    pub fn nuevos(&mut self, paths: &Paths) -> Vec<Hallazgo> {
        let todos = self.escanear(paths);
        let vivos: HashSet<_> = todos.iter().map(|h| (h.pid, h.inicio)).collect();
        self.vistos.retain(|k| vivos.contains(k));
        todos.into_iter().filter(|h| self.vistos.insert((h.pid, h.inicio))).collect()
    }
}

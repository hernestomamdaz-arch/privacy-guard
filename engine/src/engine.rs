//! Motor de proteccion en tiempo real: se enciende y apaga sin salir del proceso.
use crate::db::Db;
use crate::ffi;
use crate::paths::{home, Paths};
use crate::process::Monitor;
use crate::quarantine::Quarantine;
use crate::ransomware;
use crate::scanner::Detector;
use crate::whitelist::{sha256_file, Whitelist};
use notify::{EventKind, RecursiveMode, Watcher};
use std::collections::{HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::{self, Receiver, SyncSender};
use std::sync::{Arc, Mutex};
use std::thread::{self, JoinHandle};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

pub const ARCHIVOS_CRITICOS: [&str; 3] = ["/etc/passwd", "/etc/hosts", "/etc/sudoers"];
const ENTROPIA_EMPAQUETADO: f64 = 7.2;
const MAX_HILOS: usize = 4;

/// Todo lo que comparten el motor, la API y los hilos de analisis.
pub struct Ctx {
    pub paths: Paths,
    pub db: Db,
    pub detector: Detector,
    pub whitelist: Whitelist,
    pub quarantine: Quarantine,
    pub notificar: bool,
}

impl Ctx {
    pub fn new(paths: Paths) -> Self {
        let db = Db::open(&paths.db).expect("no se pudo abrir la base de datos");
        let quarantine = Quarantine::new(paths.quarantine.clone());
        let n = quarantine.migrar(&paths.resources.join("quarantine"));
        if n > 0 {
            println!("[*] {n} archivo(s) migrados de la cuarentena antigua");
        }
        Ctx {
            detector: Detector::cargar(&paths.rules_dir(), &paths.hash_db()),
            whitelist: Whitelist::new(paths.whitelist.clone()),
            quarantine,
            db,
            paths,
            notificar: true,
        }
    }

    /// Analiza un archivo. Devuelve el motivo si es una amenaza (ya en cuarentena).
    pub fn analizar(&self, path: &Path) -> Option<String> {
        if !path.is_file() || self.paths.es_propia(path) {
            return None;
        }
        let sha = sha256_file(path);
        if sha.as_deref().is_some_and(|s| self.whitelist.contains(s)) {
            return None; // restaurado por el usuario
        }
        let nombre = path.file_name().unwrap_or_default().to_string_lossy().to_string();

        if let Some(tipo) = ffi::detect_exec(path) {
            if let Some(h) = ffi::entropy_file(path, 8 * 1024 * 1024) {
                if h >= ENTROPIA_EMPAQUETADO {
                    let msg = format!("Ejecutable {} posiblemente empaquetado/cifrado: {nombre} (entropia {h:.2}/8)", tipo.nombre());
                    println!("[Nativo] {msg}");
                    self.db.guardar("Nativo", "Ejecutable Empaquetado", &msg, "#9D4EDD", 0);
                }
            }
            let peligrosas = ffi::scan_dangerous(path);
            if !peligrosas.is_empty() {
                let msg = format!("{nombre} usa funciones inseguras: {}", peligrosas.join(", "));
                println!("[ALERTA BINARIO] {msg}");
                self.db.guardar("Binario", "Archivo Inseguro", &msg, "#FFD166", 0);
            }
        }

        let v = self.detector.analizar(path, sha.as_deref())?;
        println!("[ALERTA] {} -> {}", path.display(), v.motivo);
        let q = self.quarantine.mover_a_cuarentena(path, &v.motivo, sha.as_deref());
        let accion = if q.is_some() { "puesto en cuarentena" } else { "NO se pudo poner en cuarentena" };
        self.db.guardar("Amenaza", "Amenaza Detectada", &format!("{} (Archivo: {nombre}, {accion})", v.motivo), "#DC2626", 0);
        self.notificar("Amenaza detectada", &format!("{nombre}: {}", v.motivo));
        Some(v.motivo)
    }

    pub fn notificar(&self, titulo: &str, msg: &str) {
        if self.notificar && cfg!(target_os = "linux") {
            let _ = std::process::Command::new("notify-send")
                .args(["-u", "critical", "-a", "Privacy Guard", titulo, msg])
                .spawn();
        }
    }
}

fn ahora() -> f64 {
    SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_secs_f64()).unwrap_or(0.0)
}

/// Carpetas a vigilar: Descargas/Escritorio/Documentos + rutas_extra de config.json.
pub fn cargar_rutas(paths: &Paths) -> Vec<PathBuf> {
    let h = home();
    let mut v: Vec<PathBuf> = vec![];
    for key in ["DOWNLOAD", "DESKTOP", "DOCUMENTS"] {
        if let Ok(o) = std::process::Command::new("xdg-user-dir").arg(key).output() {
            let p = PathBuf::from(String::from_utf8_lossy(&o.stdout).trim());
            if p.is_dir() && p != h && !v.contains(&p) {
                v.push(p);
            }
        }
    }
    if v.is_empty() {
        for n in ["Downloads", "Descargas", "Desktop", "Escritorio", "Documents", "Documentos"] {
            let p = h.join(n);
            if p.is_dir() && !v.contains(&p) {
                v.push(p);
            }
        }
    }
    if v.is_empty() {
        v.push(h);
    }
    if let Ok(s) = std::fs::read_to_string(&paths.config) {
        if let Ok(cfg) = serde_json::from_str::<serde_json::Value>(&s) {
            for r in cfg["rutas_extra"].as_array().into_iter().flatten().filter_map(|x| x.as_str()) {
                let p = PathBuf::from(r);
                if p.is_dir() && !v.contains(&p) {
                    v.push(p);
                }
            }
        }
    }
    v
}

struct EnMarcha {
    _watcher: notify::RecommendedWatcher,
    parar: Arc<AtomicBool>,
    hilos: Vec<JoinHandle<()>>,
}

pub struct Engine {
    pub ctx: Arc<Ctx>,
    rutas: Option<Vec<PathBuf>>,
    estado: Mutex<Option<EnMarcha>>,
}

impl Engine {
    pub fn new(ctx: Arc<Ctx>, rutas: Option<Vec<PathBuf>>) -> Self {
        Engine { ctx, rutas, estado: Mutex::new(None) }
    }

    pub fn activo(&self) -> bool {
        self.estado.lock().unwrap().is_some()
    }

    pub fn start(&self) -> notify::Result<()> {
        let mut estado = self.estado.lock().unwrap();
        if estado.is_some() {
            return Ok(());
        }
        let ctx = self.ctx.clone();
        let rutas = self.rutas.clone().unwrap_or_else(|| cargar_rutas(&ctx.paths));
        let parar = Arc::new(AtomicBool::new(false));

        // Eventos del sistema de archivos -> despachador
        let (tx_ev, rx_ev) = mpsc::channel::<notify::Result<notify::Event>>();
        let mut watcher = notify::recommended_watcher(tx_ev)?;
        for r in &rutas {
            if ctx.paths.es_propia(r) {
                println!("[!] {} contiene archivos de Privacy Guard; se omiten del analisis.", r.display());
            }
            match watcher.watch(r, RecursiveMode::Recursive) {
                Ok(_) => {
                    println!("[*] Vigilando: {}", r.display());
                    let nombre = r.file_name().map(|n| n.to_string_lossy().to_string()).unwrap_or_else(|| r.display().to_string());
                    ctx.db.guardar("Sistema", "Proteccion Activa", &format!("Protegiendo la carpeta: {nombre}"), "#059669", 0);
                }
                Err(e) => eprintln!("[!] No se pudo vigilar {}: {e}", r.display()),
            }
        }
        // FIM: hashes iniciales de archivos criticos legibles
        let mut fim: HashMap<PathBuf, String> = HashMap::new();
        for a in ARCHIVOS_CRITICOS {
            let p = PathBuf::from(a);
            if let Some(h) = sha256_file(&p) {
                fim.insert(p, h);
            }
        }
        if !fim.is_empty() && watcher.watch(Path::new("/etc"), RecursiveMode::NonRecursive).is_ok() {
            println!("[*] FIM activo en /etc");
        }

        // Cola de trabajos -> pool de hilos de analisis
        let (tx_job, rx_job) = mpsc::sync_channel::<PathBuf>(10_000);
        let rx_job = Arc::new(Mutex::new(rx_job));
        let en_proceso = Arc::new(Mutex::new(HashSet::<PathBuf>::new()));
        let mut hilos = vec![];
        for _ in 0..MAX_HILOS {
            let (rx, ctx, enp) = (rx_job.clone(), ctx.clone(), en_proceso.clone());
            hilos.push(thread::spawn(move || loop {
                let job = rx.lock().unwrap().recv();
                let Ok(path) = job else { break };
                thread::sleep(Duration::from_millis(500)); // dejar terminar la escritura
                ctx.analizar(&path);
                enp.lock().unwrap().remove(&path);
            }));
        }
        {
            let ctx = ctx.clone();
            hilos.push(thread::spawn(move || despachar(ctx, rx_ev, tx_job, en_proceso, fim)));
        }
        {
            let (ctx, parar) = (ctx.clone(), parar.clone());
            hilos.push(thread::spawn(move || vigilar_procesos(ctx, parar)));
        }
        println!("[*] Motor de proteccion ACTIVADO.");
        *estado = Some(EnMarcha { _watcher: watcher, parar, hilos });
        Ok(())
    }

    pub fn stop(&self) {
        let en_marcha = self.estado.lock().unwrap().take();
        if let Some(m) = en_marcha {
            m.parar.store(true, Ordering::SeqCst);
            drop(m._watcher); // cierra el canal de eventos -> terminan despachador y pool
            for h in m.hilos {
                let _ = h.join();
            }
            println!("[*] Motor de proteccion DETENIDO.");
        }
    }
}

fn despachar(
    ctx: Arc<Ctx>,
    rx: Receiver<notify::Result<notify::Event>>,
    tx_job: SyncSender<PathBuf>,
    en_proceso: Arc<Mutex<HashSet<PathBuf>>>,
    mut fim: HashMap<PathBuf, String>,
) {
    let mut ransom = ransomware::Detector::default();
    for ev in rx {
        let Ok(ev) = ev else { continue };
        let relevante = matches!(
            ev.kind,
            EventKind::Create(_) | EventKind::Modify(notify::event::ModifyKind::Data(_))
                | EventKind::Modify(notify::event::ModifyKind::Name(_)) | EventKind::Modify(notify::event::ModifyKind::Any)
        );
        if !relevante {
            continue;
        }
        for path in ev.paths {
            if path.parent() == Some(Path::new("/etc")) {
                if let Some(viejo) = fim.get(&path) {
                    if let Some(nuevo) = sha256_file(&path).filter(|n| n != viejo) {
                        println!("[ALERTA FIM] Archivo critico modificado: {}", path.display());
                        ctx.db.guardar("FIM", "Archivo del Sistema Modificado", &format!("Se modifico {}", path.display()), "#DC2626", 0);
                        fim.insert(path, nuevo);
                    }
                }
                continue;
            }
            if !path.is_file() || ctx.paths.es_propia(&path) {
                continue;
            }
            if let Some(a) = ransom.procesar(&path, ahora()) {
                let msg = format!("Archivo: {}\nRiesgo: {}/100\nMotivos:\n- {}", a.path.display(), a.score, a.motivos.join("\n- "));
                println!("\n[!!!] ALERTA DE RANSOMWARE [!!!]\n{msg}\n");
                ctx.db.guardar("Ransomware", "Posible Ransomware",
                    &format!("Actividad sospechosa en {} (riesgo {}/100)", a.path.display(), a.score), "#DC2626", 0);
                ctx.notificar("ALERTA DE RANSOMWARE DETECTADO", &msg);
            }
            if en_proceso.lock().unwrap().insert(path.clone()) && tx_job.try_send(path.clone()).is_err() {
                en_proceso.lock().unwrap().remove(&path); // cola llena
            }
        }
    }
}

fn vigilar_procesos(ctx: Arc<Ctx>, parar: Arc<AtomicBool>) {
    let mut mon = Monitor::new();
    println!("[*] Monitor de procesos iniciado (solo alerta, no bloquea).");
    while !parar.load(Ordering::SeqCst) {
        for h in mon.nuevos(&ctx.paths) {
            println!("[ALERTA PROCESO] PID {} ({}) -> {}", h.pid, h.nombre, h.motivo);
            ctx.db.guardar("Proceso", "Proceso Sospechoso", &format!("{} (PID {}): {}", h.nombre, h.pid, h.motivo), "#F97316", h.pid);
        }
        for _ in 0..60 {
            if parar.load(Ordering::SeqCst) {
                return;
            }
            thread::sleep(Duration::from_millis(500));
        }
    }
}

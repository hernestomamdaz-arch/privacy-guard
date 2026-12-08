//! Heuristica anti-ransomware (misma logica que endpoint/ransomware_guardian.py).
use crate::ffi::entropy_bytes;
use std::collections::{HashMap, VecDeque};
use std::fs::File;
use std::io::Read;
use std::path::{Path, PathBuf};

pub const BURST_COUNT: usize = 15;
pub const BURST_WINDOW: f64 = 10.0;
pub const ENTROPY_THRESHOLD: f64 = 7.5;
pub const ALERT_SCORE: u32 = 50;
pub const ALERT_COOLDOWN: f64 = 30.0;
const EXT_SOSPECHOSAS: [&str; 5] = ["locked", "encrypted", "crypto", "crypt", "enc"];
const EXT_TEXTO: [&str; 5] = ["txt", "md", "csv", "json", "log"];
const PALABRAS_NOTA: [&str; 5] = ["decrypt", "ransom", "bitcoin", "restore", "recover"];

#[derive(Debug, Clone)]
pub struct Alerta {
    pub path: PathBuf,
    pub score: u32,
    pub motivos: Vec<String>,
}

#[derive(Default)]
pub struct Detector {
    eventos: HashMap<PathBuf, VecDeque<f64>>,
    procesados: HashMap<PathBuf, f64>,
    ultima_alerta: HashMap<PathBuf, f64>,
    ultima_limpieza: f64,
}

fn alta_entropia(path: &Path) -> bool {
    let mut buf = [0u8; 1024];
    let n = File::open(path).and_then(|mut f| f.read(&mut buf)).unwrap_or(0);
    n > 0 && entropy_bytes(&buf[..n]) > ENTROPY_THRESHOLD
}

impl Detector {
    fn limpiar(&mut self, now: f64) {
        if now - self.ultima_limpieza < 60.0 {
            return;
        }
        self.ultima_limpieza = now;
        self.procesados.retain(|_, t| now - *t < 60.0);
        self.ultima_alerta.retain(|_, t| now - *t < ALERT_COOLDOWN);
        self.eventos.retain(|_, q| {
            while q.front().is_some_and(|t| now - t > BURST_WINDOW) {
                q.pop_front();
            }
            !q.is_empty()
        });
    }

    pub fn evaluar(&mut self, path: &Path, now: f64) -> (u32, Vec<String>) {
        let dir = path.parent().map(Path::to_path_buf).unwrap_or_default();
        let q = self.eventos.entry(dir).or_default();
        q.push_back(now);
        while q.front().is_some_and(|t| now - t > BURST_WINDOW) {
            q.pop_front();
        }
        let (mut score, mut motivos) = (0, vec![]);
        if q.len() > BURST_COUNT {
            score += 40;
            motivos.push(format!("Rafaga de modificaciones: {} archivos en {BURST_WINDOW}s", q.len()));
        }
        let ext = path.extension().map(|e| e.to_string_lossy().to_lowercase()).unwrap_or_default();
        if EXT_SOSPECHOSAS.contains(&ext.as_str()) {
            score += 30;
            motivos.push(format!("Extension sospechosa: '.{ext}'"));
        }
        let stem = path.file_stem().map(|s| s.to_string_lossy().to_lowercase()).unwrap_or_default();
        if let Some(k) = PALABRAS_NOTA.iter().find(|k| stem.contains(*k)) {
            score += 20; // senal debil: sola no basta
            motivos.push(format!("Posible nota de rescate: contiene '{k}'"));
        }
        if EXT_TEXTO.contains(&ext.as_str()) && alta_entropia(path) {
            score += 40;
            motivos.push("Entropia alta (contenido cifrado)".into());
        }
        (score, motivos)
    }

    /// Procesa un evento de archivo; devuelve una alerta si hay que avisar.
    pub fn procesar(&mut self, path: &Path, now: f64) -> Option<Alerta> {
        self.limpiar(now);
        if self.procesados.get(path).is_some_and(|t| now - t < 2.0) {
            return None;
        }
        self.procesados.insert(path.to_path_buf(), now);
        let (score, motivos) = self.evaluar(path, now);
        if score < ALERT_SCORE {
            return None;
        }
        let dir = path.parent().map(Path::to_path_buf).unwrap_or_default();
        if self.ultima_alerta.get(&dir).is_some_and(|t| now - t < ALERT_COOLDOWN) {
            return None;
        }
        self.ultima_alerta.insert(dir, now);
        Some(Alerta { path: path.to_path_buf(), score: score.min(100), motivos })
    }
}

//! Lista blanca de SHA-256 (archivos restaurados). Compatible con core/whitelist.py.
use sha2::{Digest, Sha256};
use std::collections::HashSet;
use std::fs::{self, OpenOptions};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::time::SystemTime;

pub fn sha256_file(path: &Path) -> Option<String> {
    let mut f = fs::File::open(path).ok()?;
    let mut h = Sha256::new();
    let mut buf = vec![0u8; 65536];
    loop {
        let n = f.read(&mut buf).ok()?;
        if n == 0 {
            break;
        }
        h.update(&buf[..n]);
    }
    Some(h.finalize().iter().map(|b| format!("{b:02x}")).collect())
}

pub fn leer_hashes(path: &Path) -> HashSet<String> {
    fs::read_to_string(path)
        .map(|s| {
            s.lines()
                .map(|l| l.trim().to_lowercase())
                .filter(|l| l.len() == 64)
                .collect()
        })
        .unwrap_or_default()
}

pub struct Whitelist {
    path: PathBuf,
    estado: Mutex<(HashSet<String>, Option<SystemTime>)>,
}

impl Whitelist {
    pub fn new(path: PathBuf) -> Self {
        Whitelist { path, estado: Mutex::new((HashSet::new(), None)) }
    }

    fn recargar(&self, e: &mut (HashSet<String>, Option<SystemTime>)) {
        let mtime = fs::metadata(&self.path).and_then(|m| m.modified()).ok();
        if mtime != e.1 {
            e.0 = leer_hashes(&self.path);
            e.1 = mtime;
        }
    }

    pub fn contains(&self, sha: &str) -> bool {
        let mut e = self.estado.lock().unwrap();
        self.recargar(&mut e);
        e.0.contains(&sha.to_lowercase())
    }

    pub fn add(&self, sha: &str) -> std::io::Result<()> {
        if sha.len() != 64 {
            return Ok(());
        }
        let sha = sha.to_lowercase();
        let mut e = self.estado.lock().unwrap();
        self.recargar(&mut e);
        if e.0.contains(&sha) {
            return Ok(());
        }
        if let Some(d) = self.path.parent() {
            fs::create_dir_all(d)?;
        }
        let mut f = OpenOptions::new().create(true).append(true).open(&self.path)?;
        writeln!(f, "{sha}")?;
        e.0.insert(sha);
        e.1 = fs::metadata(&self.path).and_then(|m| m.modified()).ok();
        Ok(())
    }
}

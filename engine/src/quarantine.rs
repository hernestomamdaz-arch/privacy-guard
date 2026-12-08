//! Cuarentena. Formato .meta compatible con endpoint/quarantine.py.
use crate::whitelist::{sha256_file, Whitelist};
use serde::Serialize;
use std::collections::HashMap;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};

#[derive(Serialize, Debug, Clone)]
pub struct Item {
    pub file: String,
    pub original_path: String,
    pub reason: String,
    pub sha256: String,
}

pub struct Quarantine {
    pub dir: PathBuf,
}

fn leer_meta(path: &Path) -> HashMap<String, String> {
    fs::read_to_string(path)
        .unwrap_or_default()
        .lines()
        .filter_map(|l| l.split_once('=').map(|(k, v)| (k.to_string(), v.to_string())))
        .collect()
}

fn meta_de(p: &Path) -> PathBuf {
    let mut s = p.as_os_str().to_owned();
    s.push(".meta");
    PathBuf::from(s)
}

fn mover(src: &Path, dst: &Path) -> io::Result<()> {
    if fs::rename(src, dst).is_err() {
        // distinto sistema de archivos: copiar y borrar
        fs::copy(src, dst)?;
        fs::remove_file(src)?;
    }
    Ok(())
}

#[cfg(unix)]
fn modo(p: &Path) -> u32 {
    use std::os::unix::fs::PermissionsExt;
    fs::metadata(p).map(|m| m.permissions().mode() & 0o7777).unwrap_or(0o644)
}
#[cfg(not(unix))]
fn modo(_: &Path) -> u32 { 0o644 }

#[cfg(unix)]
fn set_modo(p: &Path, m: u32) {
    use std::os::unix::fs::PermissionsExt;
    let _ = fs::set_permissions(p, fs::Permissions::from_mode(m));
}
#[cfg(not(unix))]
fn set_modo(_: &Path, _: u32) {}

impl Quarantine {
    pub fn new(dir: PathBuf) -> Self {
        let _ = fs::create_dir_all(&dir);
        Quarantine { dir }
    }

    pub fn mover_a_cuarentena(&self, path: &Path, motivo: &str, sha: Option<&str>) -> Option<PathBuf> {
        let base = path.file_name()?.to_string_lossy().to_string();
        let ts = chrono::Local::now().format("%Y%m%d_%H%M%S_%6f");
        let motivo_seguro: String = motivo
            .chars()
            .map(|c| if c.is_ascii_alphanumeric() || c == '-' || c == '_' { c } else { '_' })
            .take(40)
            .collect();
        let dest = self.dir.join(format!("{ts}_{motivo_seguro}_{base}"));
        let modo_original = modo(path);
        if let Err(e) = mover(path, &dest) {
            if e.kind() != io::ErrorKind::NotFound {
                eprintln!("[!] No se pudo poner en cuarentena {}: {e}", path.display());
            }
            return None;
        }
        set_modo(&dest, 0o600); // sin permisos de ejecucion
        let sha = sha.map(str::to_owned).or_else(|| sha256_file(&dest)).unwrap_or_default();
        let meta = format!(
            "original_path={}\nsha256={sha}\nreason={motivo}\nmode=0o{modo_original:o}\n",
            path.display()
        );
        let _ = fs::write(meta_de(&dest), meta);
        Some(dest)
    }

    /// Valida que 'file' es un nombre (sin rutas) de un archivo en cuarentena.
    fn resolver(&self, file: &str) -> io::Result<PathBuf> {
        let ok = !file.is_empty() && !file.contains(['/', '\\']) && file != ".." && !file.ends_with(".meta");
        let p = self.dir.join(file);
        if !ok || !p.is_file() {
            return Err(io::Error::new(io::ErrorKind::NotFound, "archivo no encontrado en cuarentena"));
        }
        Ok(p)
    }

    pub fn listar(&self) -> Vec<Item> {
        let mut items: Vec<Item> = fs::read_dir(&self.dir)
            .into_iter()
            .flatten()
            .flatten()
            .filter(|e| e.path().is_file())
            .filter_map(|e| {
                let file = e.file_name().to_string_lossy().to_string();
                if file.ends_with(".meta") {
                    return None;
                }
                let m = leer_meta(&meta_de(&e.path()));
                Some(Item {
                    original_path: m.get("original_path").cloned().unwrap_or_default(),
                    reason: m.get("reason").cloned().unwrap_or_default(),
                    sha256: m.get("sha256").cloned().unwrap_or_default(),
                    file,
                })
            })
            .collect();
        items.sort_by(|a, b| b.file.cmp(&a.file));
        items
    }

    /// Devuelve el archivo a su ruta original y lo anade a la lista blanca.
    pub fn restaurar(&self, file: &str, whitelist: &Whitelist) -> io::Result<PathBuf> {
        let src = self.resolver(file)?;
        let meta_path = meta_de(&src);
        let m = leer_meta(&meta_path);

        let sha = m.get("sha256").filter(|s| s.len() == 64).cloned().or_else(|| sha256_file(&src));
        if let Some(sha) = sha {
            whitelist.add(&sha)?; // ANTES de mover: si no, el motor lo volveria a bloquear
        }

        let mut destino = m
            .get("original_path")
            .filter(|s| !s.is_empty())
            .map(PathBuf::from)
            .unwrap_or_else(|| crate::paths::home().join(src.file_name().unwrap()));
        if destino.exists() {
            let stem = destino.file_stem().unwrap_or_default().to_string_lossy().to_string();
            let ext = destino.extension().map(|e| format!(".{}", e.to_string_lossy())).unwrap_or_default();
            let padre = destino.parent().map(Path::to_path_buf).unwrap_or_default();
            let mut n = 1;
            while padre.join(format!("{stem}.restaurado{n}{ext}")).exists() {
                n += 1;
            }
            destino = padre.join(format!("{stem}.restaurado{n}{ext}"));
        }
        if let Some(d) = destino.parent() {
            fs::create_dir_all(d)?;
        }
        mover(&src, &destino)?;
        let modo = m
            .get("mode")
            .and_then(|s| u32::from_str_radix(s.trim_start_matches("0o"), 8).ok())
            .unwrap_or(0o644);
        set_modo(&destino, modo);
        let _ = fs::remove_file(meta_path);
        Ok(destino)
    }

    pub fn borrar(&self, file: &str) -> io::Result<()> {
        let p = self.resolver(file)?;
        fs::remove_file(&p)?;
        let _ = fs::remove_file(meta_de(&p));
        Ok(())
    }

    /// Mueve la cuarentena antigua (<proyecto>/quarantine) a la nueva.
    pub fn migrar(&self, antigua: &Path) -> usize {
        if !antigua.is_dir() || antigua.canonicalize().ok() == self.dir.canonicalize().ok() {
            return 0;
        }
        let mut n = 0;
        for e in fs::read_dir(antigua).into_iter().flatten().flatten() {
            let dst = self.dir.join(e.file_name());
            if e.path().is_file() && !dst.exists() && mover(&e.path(), &dst).is_ok() {
                if !e.file_name().to_string_lossy().ends_with(".meta") {
                    set_modo(&dst, 0o600);
                    n += 1;
                }
            }
        }
        let _ = fs::remove_dir(antigua);
        n
    }
}

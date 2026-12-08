//! Rutas compartidas con la interfaz C# y el motor Python (mismos archivos).
use std::env;
use std::path::{Path, PathBuf};

#[derive(Clone, Debug)]
pub struct Paths {
    pub data_dir: PathBuf,
    pub quarantine: PathBuf,
    pub whitelist: PathBuf,
    pub token: PathBuf,
    pub db: PathBuf,
    pub config: PathBuf,
    /// Carpeta con yara_rules/ y data/ (solo lectura).
    pub resources: PathBuf,
    /// Carpeta del ejecutable.
    pub exe_dir: PathBuf,
}

fn default_data_dir() -> PathBuf {
    if let Some(d) = env::var_os("PG_DATA_DIR") {
        return PathBuf::from(d);
    }
    if cfg!(windows) {
        let root = env::var_os("LOCALAPPDATA").map(PathBuf::from).unwrap_or_else(home);
        return root.join("PrivacyGuard");
    }
    let root = env::var_os("XDG_DATA_HOME")
        .map(PathBuf::from)
        .unwrap_or_else(|| home().join(".local/share"));
    root.join("privacy_guard")
}

pub fn home() -> PathBuf {
    env::var_os("HOME")
        .or_else(|| env::var_os("USERPROFILE"))
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("."))
}

fn default_resources(exe_dir: &Path) -> PathBuf {
    if let Some(r) = env::var_os("PG_RESOURCES") {
        return PathBuf::from(r);
    }
    // Instalado: yara_rules/ junto al ejecutable. Desarrollo: raiz del repositorio.
    for cand in [exe_dir.to_path_buf(), exe_dir.join("..")] {
        if cand.join("yara_rules").is_dir() {
            return cand;
        }
    }
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("..")
}

impl Paths {
    pub fn detect() -> Self {
        let exe_dir = env::current_exe()
            .ok()
            .and_then(|p| p.parent().map(Path::to_path_buf))
            .unwrap_or_else(|| PathBuf::from("."));
        Self::with_dirs(default_data_dir(), default_resources(&exe_dir), exe_dir)
    }

    pub fn with_dirs(data_dir: PathBuf, resources: PathBuf, exe_dir: PathBuf) -> Self {
        let resources = resources.canonicalize().unwrap_or(resources);
        let db = env::var_os("PRIVACY_GUARD_DB")
            .map(PathBuf::from)
            .unwrap_or_else(|| data_dir.join("privacy_guard.db"));
        Paths {
            quarantine: data_dir.join("quarantine"),
            whitelist: data_dir.join("whitelist.txt"),
            token: data_dir.join("api_token"),
            config: data_dir.join("config.json"),
            db,
            data_dir,
            resources,
            exe_dir,
        }
    }

    pub fn rules_dir(&self) -> PathBuf {
        self.resources.join("yara_rules")
    }

    pub fn hash_db(&self) -> PathBuf {
        self.resources.join("data").join("malicious_hashes.txt")
    }

    /// true si la ruta pertenece a Privacy Guard: nunca se analiza.
    pub fn es_propia(&self, path: &Path) -> bool {
        let p = path.canonicalize().unwrap_or_else(|_| path.to_path_buf());
        [&self.data_dir, &self.resources, &self.exe_dir].iter().any(|d| {
            let d = d.canonicalize().unwrap_or_else(|_| d.to_path_buf());
            p.starts_with(d)
        })
    }
}

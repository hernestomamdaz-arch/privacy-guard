//! Rutas estándar (XDG) que usa Kairo.

use std::path::PathBuf;

fn home() -> PathBuf {
    dirs::home_dir().unwrap_or_else(|| PathBuf::from("."))
}

/// ~/.config/kairo
pub fn config_dir() -> PathBuf {
    dirs::config_dir().unwrap_or_else(|| home().join(".config")).join("kairo")
}

/// ~/.config/kairo/kairo.toml (se puede cambiar con KAIRO_CONFIG)
pub fn config_file() -> PathBuf {
    std::env::var_os("KAIRO_CONFIG")
        .map(PathBuf::from)
        .unwrap_or_else(|| config_dir().join("kairo.toml"))
}

/// ~/.config/kairo/plugins
pub fn plugins_dir() -> PathBuf {
    config_dir().join("plugins")
}

/// ~/.local/state/kairo — aquí se escribe lo que lee la interfaz QML.
pub fn state_dir() -> PathBuf {
    dirs::state_dir().unwrap_or_else(|| home().join(".local/state")).join("kairo")
}

/// Archivo que la interfaz (QML) vigila: configuración + colores + plugins.
pub fn runtime_file() -> PathBuf {
    state_dir().join("runtime.json")
}

/// ~/.config/hypr
pub fn hypr_dir() -> PathBuf {
    dirs::config_dir().unwrap_or_else(|| home().join(".config")).join("hypr")
}

/// Expande "~/" al inicio de una ruta.
pub fn expand(path: &str) -> PathBuf {
    match path.strip_prefix("~/") {
        Some(rest) => home().join(rest),
        None if path == "~" => home(),
        None => PathBuf::from(path),
    }
}

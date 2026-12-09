//! Plugins: una carpeta con `plugin.toml` + un archivo QML.
//!
//!   ~/.config/kairo/plugins/<nombre>/plugin.toml
//!   ~/.config/kairo/plugins/<nombre>/Widget.qml

use anyhow::{bail, Context, Result};
use serde::{Deserialize, Serialize};
use std::fs;
use std::path::{Path, PathBuf};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Manifest {
    pub nombre: String,
    #[serde(default)]
    pub descripcion: String,
    #[serde(default)]
    pub autor: String,
    #[serde(default = "default_version")]
    pub version: String,
    /// "barra" (aparece como módulo) o "panel" (tarjeta en el panel lateral)
    #[serde(default = "default_lugar")]
    pub lugar: String,
    #[serde(default = "default_archivo")]
    pub archivo: String,
}

fn default_version() -> String {
    "0.1.0".into()
}
fn default_lugar() -> String {
    "barra".into()
}
fn default_archivo() -> String {
    "Widget.qml".into()
}

/// Lo que recibe la interfaz QML por cada plugin activo.
#[derive(Debug, Clone, Serialize)]
pub struct Loaded {
    pub nombre: String,
    pub lugar: String,
    pub ruta: String,
}

pub fn read_manifest(dir: &Path) -> Result<Manifest> {
    let file = dir.join("plugin.toml");
    let text = fs::read_to_string(&file).with_context(|| format!("falta {}", file.display()))?;
    let m: Manifest =
        toml::from_str(&text).with_context(|| format!("error de formato en {}", file.display()))?;
    if m.lugar != "barra" && m.lugar != "panel" {
        bail!("{}: lugar debe ser \"barra\" o \"panel\"", file.display());
    }
    Ok(m)
}

/// Todos los plugins instalados: (carpeta, manifiesto o error).
pub fn installed(root: &Path) -> Vec<(PathBuf, Result<Manifest>)> {
    let mut out = Vec::new();
    if let Ok(entries) = fs::read_dir(root) {
        for e in entries.flatten() {
            let p = e.path();
            if p.is_dir() {
                let m = read_manifest(&p);
                out.push((p, m));
            }
        }
    }
    out.sort_by(|a, b| a.0.cmp(&b.0));
    out
}

/// Plugins activos que existen y son válidos; los demás se avisan, no rompen.
pub fn resolve_active(root: &Path, active: &[String]) -> Vec<Loaded> {
    let mut out = Vec::new();
    for name in active {
        let dir = root.join(name);
        match read_manifest(&dir) {
            Ok(m) => {
                let file = dir.join(&m.archivo);
                if file.exists() {
                    out.push(Loaded {
                        nombre: name.clone(),
                        lugar: m.lugar,
                        ruta: format!("file://{}", file.display()),
                    });
                } else {
                    eprintln!("aviso: el plugin \"{name}\" no tiene {}", m.archivo);
                }
            }
            Err(e) => eprintln!("aviso: plugin \"{name}\" ignorado: {e:#}"),
        }
    }
    out
}

pub fn valid_name(name: &str) -> bool {
    !name.is_empty()
        && name.len() <= 40
        && name.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-')
}

const TEMPLATE_QML: &str = r#"// Plugin de Kairo Shell
//
// Kairo rellena la propiedad `kairo` con:
//   kairo.colores   -> colores del tema (fondo, texto, primario, …)
//   kairo.config    -> toda tu configuración (kairo.toml)
//   kairo.ejecutar(["comando", "arg"])  -> lanza un programa
//
// Guarda el archivo y ejecuta `kairo apply` para ver los cambios.
import QtQuick

Item {
    id: root
    property var kairo

    implicitWidth: etiqueta.implicitWidth + 16
    implicitHeight: 24

    Text {
        id: etiqueta
        anchors.centerIn: parent
        text: "¡Hola desde __NOMBRE__!"
        color: root.kairo ? root.kairo.colores.primario : "white"
        font.pixelSize: 13
    }

    MouseArea {
        anchors.fill: parent
        onClicked: root.kairo.ejecutar(["notify-send", "__NOMBRE__", "Has hecho clic en el plugin"])
    }
}
"#;

/// `kairo plugin new <nombre>`
pub fn scaffold(root: &Path, name: &str, lugar: &str) -> Result<PathBuf> {
    if !valid_name(name) {
        bail!("usa solo minúsculas, números y guiones para el nombre (p. ej. \"mi-reloj\")");
    }
    if lugar != "barra" && lugar != "panel" {
        bail!("el lugar debe ser \"barra\" o \"panel\"");
    }
    let dir = root.join(name);
    if dir.exists() {
        bail!("ya existe un plugin llamado \"{name}\" en {}", dir.display());
    }
    fs::create_dir_all(&dir)?;
    let manifest = Manifest {
        nombre: name.into(),
        descripcion: "Describe aquí lo que hace tu plugin".into(),
        autor: String::new(),
        version: default_version(),
        lugar: lugar.into(),
        archivo: default_archivo(),
    };
    fs::write(dir.join("plugin.toml"), toml::to_string_pretty(&manifest)?)?;
    fs::write(dir.join("Widget.qml"), TEMPLATE_QML.replace("__NOMBRE__", name))?;
    Ok(dir)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn scaffold_then_resolve() {
        let root = std::env::temp_dir().join(format!("kairo-plug-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        scaffold(&root, "mi-reloj", "barra").unwrap();
        assert!(scaffold(&root, "mi-reloj", "barra").is_err());
        assert!(scaffold(&root, "Mal Nombre", "barra").is_err());
        let loaded = resolve_active(&root, &["mi-reloj".into(), "no-existe".into()]);
        assert_eq!(loaded.len(), 1);
        assert_eq!(loaded[0].lugar, "barra");
        assert!(loaded[0].ruta.ends_with("mi-reloj/Widget.qml"));
    }

    #[test]
    fn example_plugin_manifest_is_valid() {
        let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("../examples/plugins/clima");
        let m = read_manifest(&dir).unwrap();
        assert_eq!(m.nombre, "clima");
        assert!(dir.join(&m.archivo).exists());
    }
}

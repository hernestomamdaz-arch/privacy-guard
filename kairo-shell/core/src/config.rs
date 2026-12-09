//! Lectura y edición de kairo.toml.
//!
//! - Lectura tipada con serde: cualquier clave que falte toma su valor por
//!   defecto, así un archivo casi vacío sigue funcionando.
//! - Edición con toml_edit: `kairo config set` conserva los comentarios y el
//!   orden del archivo del usuario.

use anyhow::{bail, Context, Result};
use serde::{Deserialize, Serialize};
use std::fs;
use std::path::Path;

pub const DEFAULT_CONFIG: &str = include_str!("../../config/kairo.toml");

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct General {
    pub idioma: String,
    pub terminal: String,
    pub archivos: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct Apariencia {
    pub modo: String,
    pub fondo: String,
    pub colores_del_fondo: bool,
    pub acento: String,
    pub redondeo: u32,
    pub fuente: String,
    pub tamano_fuente: u32,
    pub opacidad: f64,
    pub animaciones: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct Barra {
    pub posicion: String,
    pub altura: u32,
    pub espacios_de_trabajo: u32,
    pub formato_reloj: String,
    pub izquierda: Vec<String>,
    pub centro: Vec<String>,
    pub derecha: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct Lanzador {
    pub max_resultados: u32,
    pub mostrar_iconos: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct Notificaciones {
    pub posicion: String,
    pub duracion: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(default)]
pub struct Atajos {
    pub lanzador: String,
    pub panel: String,
    pub sesion: String,
    pub terminal: String,
    pub archivos: String,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Plugins {
    pub activos: Vec<String>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Config {
    pub general: General,
    pub apariencia: Apariencia,
    pub barra: Barra,
    pub lanzador: Lanzador,
    pub notificaciones: Notificaciones,
    pub atajos: Atajos,
    pub plugins: Plugins,
}

impl Default for General {
    fn default() -> Self {
        Self { idioma: "es".into(), terminal: "kitty".into(), archivos: "nautilus".into() }
    }
}

impl Default for Apariencia {
    fn default() -> Self {
        Self {
            modo: "oscuro".into(),
            fondo: String::new(),
            colores_del_fondo: true,
            acento: "#7aa2f7".into(),
            redondeo: 14,
            fuente: "Inter".into(),
            tamano_fuente: 11,
            opacidad: 0.92,
            animaciones: true,
        }
    }
}

impl Default for Barra {
    fn default() -> Self {
        Self {
            posicion: "arriba".into(),
            altura: 36,
            espacios_de_trabajo: 8,
            formato_reloj: "HH:mm".into(),
            izquierda: vec!["workspaces".into(), "ventana".into()],
            centro: vec!["reloj".into()],
            derecha: vec!["bandeja".into(), "audio".into(), "bateria".into(), "sesion".into()],
        }
    }
}

impl Default for Lanzador {
    fn default() -> Self {
        Self { max_resultados: 8, mostrar_iconos: true }
    }
}

impl Default for Notificaciones {
    fn default() -> Self {
        Self { posicion: "arriba-derecha".into(), duracion: 5 }
    }
}

impl Default for Atajos {
    fn default() -> Self {
        Self {
            lanzador: "SUPER, D".into(),
            panel: "SUPER, A".into(),
            sesion: "SUPER, ESCAPE".into(),
            terminal: "SUPER, RETURN".into(),
            archivos: "SUPER, E".into(),
        }
    }
}

impl Config {
    /// Lee la configuración. Si el archivo no existe, usa los valores por defecto.
    pub fn load(path: &Path) -> Result<Self> {
        if !path.exists() {
            return Ok(Self::default());
        }
        let text = fs::read_to_string(path)
            .with_context(|| format!("no se pudo leer {}", path.display()))?;
        let cfg: Config = toml::from_str(&text).with_context(|| {
            format!("hay un error de formato en {} (revisa comillas y corchetes)", path.display())
        })?;
        cfg.validate()?;
        Ok(cfg)
    }

    /// Mensajes de error claros en lugar de fallos misteriosos en la interfaz.
    pub fn validate(&self) -> Result<()> {
        let a = &self.apariencia;
        if a.modo != "oscuro" && a.modo != "claro" {
            bail!("apariencia.modo debe ser \"oscuro\" o \"claro\" (tienes \"{}\")", a.modo);
        }
        if !(0.0..=1.0).contains(&a.opacidad) {
            bail!("apariencia.opacidad debe estar entre 0.0 y 1.0 (tienes {})", a.opacidad);
        }
        if crate::theme::parse_hex(&a.acento).is_none() {
            bail!("apariencia.acento debe ser un color como \"#7aa2f7\" (tienes \"{}\")", a.acento);
        }
        if self.barra.posicion != "arriba" && self.barra.posicion != "abajo" {
            bail!("barra.posicion debe ser \"arriba\" o \"abajo\"");
        }
        Ok(())
    }
}

/// Crea el archivo de configuración con los valores por defecto si no existe.
pub fn ensure_exists(path: &Path) -> Result<bool> {
    if path.exists() {
        return Ok(false);
    }
    if let Some(dir) = path.parent() {
        fs::create_dir_all(dir)?;
    }
    fs::write(path, DEFAULT_CONFIG)?;
    Ok(true)
}

fn load_doc(path: &Path) -> Result<toml_edit::DocumentMut> {
    let text = if path.exists() { fs::read_to_string(path)? } else { DEFAULT_CONFIG.to_string() };
    text.parse::<toml_edit::DocumentMut>()
        .with_context(|| format!("hay un error de formato en {}", path.display()))
}

fn split_key(key: &str) -> Result<(&str, &str)> {
    key.split_once('.')
        .filter(|(s, k)| !s.is_empty() && !k.is_empty())
        .with_context(|| format!("la clave debe tener la forma seccion.clave (p. ej. apariencia.modo), no \"{key}\""))
}

/// Interpreta el texto como valor TOML (número, booleano, lista…);
/// si no lo es, lo guarda como texto. Así `set apariencia.modo claro` funciona sin comillas.
fn parse_value(raw: &str) -> toml_edit::Value {
    raw.parse::<toml_edit::Value>().unwrap_or_else(|_| toml_edit::Value::from(raw))
}

/// `kairo config get seccion.clave`
pub fn get(path: &Path, key: &str) -> Result<String> {
    let (section, name) = split_key(key)?;
    // Se resuelve sobre la configuración efectiva (con valores por defecto).
    let cfg = Config::load(path)?;
    let json = serde_json::to_value(&cfg)?;
    let value = json
        .get(section)
        .and_then(|s| s.get(name))
        .with_context(|| format!("la clave \"{key}\" no existe"))?;
    Ok(match value {
        serde_json::Value::String(s) => s.clone(),
        other => other.to_string(),
    })
}

/// `kairo config set seccion.clave valor` — conserva comentarios del archivo.
pub fn set(path: &Path, key: &str, raw: &str) -> Result<()> {
    let (section, name) = split_key(key)?;
    let mut doc = load_doc(path)?;
    if doc.get(section).is_none() {
        doc[section] = toml_edit::table();
    }
    let table = doc[section]
        .as_table_like_mut()
        .with_context(|| format!("\"{section}\" no es una sección"))?;
    // Conserva el comentario al final de la línea si ya existía.
    let new_value = match table.get(name).and_then(|i| i.as_value()) {
        Some(old) => {
            let mut v = parse_value(raw);
            *v.decor_mut() = old.decor().clone();
            v
        }
        None => parse_value(raw),
    };
    table.insert(name, toml_edit::Item::Value(new_value));

    let text = doc.to_string();
    // Validar antes de guardar: nunca dejamos un archivo roto.
    let cfg: Config = toml::from_str(&text)
        .with_context(|| format!("el valor \"{raw}\" no es válido para {key}"))?;
    cfg.validate()?;

    if let Some(dir) = path.parent() {
        fs::create_dir_all(dir)?;
    }
    fs::write(path, text)?;
    Ok(())
}

/// Añade o quita un nombre de una lista (p. ej. plugins.activos).
pub fn list_toggle(path: &Path, section: &str, key: &str, item: &str, add: bool) -> Result<()> {
    let mut doc = load_doc(path)?;
    if doc.get(section).is_none() {
        doc[section] = toml_edit::table();
    }
    let entry = &mut doc[section][key];
    if entry.is_none() {
        *entry = toml_edit::value(toml_edit::Array::new());
    }
    let arr = entry
        .as_array_mut()
        .with_context(|| format!("{section}.{key} debe ser una lista"))?;
    let pos = arr.iter().position(|v| v.as_str() == Some(item));
    match (add, pos) {
        (true, None) => arr.push(item),
        (false, Some(i)) => {
            arr.remove(i);
        }
        _ => {}
    }
    fs::write(path, doc.to_string())?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tmp(name: &str) -> std::path::PathBuf {
        let dir = std::env::temp_dir().join(format!("kairo-test-{}-{name}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        dir.join("kairo.toml")
    }

    #[test]
    fn default_config_parses_and_matches_defaults() {
        let parsed: Config = toml::from_str(DEFAULT_CONFIG).unwrap();
        parsed.validate().unwrap();
        let def = Config::default();
        assert_eq!(parsed.apariencia.modo, def.apariencia.modo);
        assert_eq!(parsed.barra.derecha, def.barra.derecha);
        assert_eq!(parsed.atajos.lanzador, def.atajos.lanzador);
    }

    #[test]
    fn empty_file_uses_defaults() {
        let cfg: Config = toml::from_str("").unwrap();
        assert_eq!(cfg.barra.altura, 36);
    }

    #[test]
    fn set_keeps_comments_and_validates() {
        let p = tmp("set");
        ensure_exists(&p).unwrap();
        set(&p, "apariencia.modo", "claro").unwrap();
        set(&p, "barra.altura", "40").unwrap();
        let text = fs::read_to_string(&p).unwrap();
        assert!(text.contains("modo = \"claro\""));
        assert!(text.contains("# oscuro | claro"), "se perdió el comentario");
        assert_eq!(get(&p, "barra.altura").unwrap(), "40");
        assert!(set(&p, "apariencia.modo", "morado").is_err());
        assert_eq!(get(&p, "apariencia.modo").unwrap(), "claro", "no debe guardar valores inválidos");
    }

    #[test]
    fn plugin_list_toggle() {
        let p = tmp("list");
        ensure_exists(&p).unwrap();
        list_toggle(&p, "plugins", "activos", "clima", true).unwrap();
        list_toggle(&p, "plugins", "activos", "clima", true).unwrap();
        assert_eq!(Config::load(&p).unwrap().plugins.activos, vec!["clima"]);
        list_toggle(&p, "plugins", "activos", "clima", false).unwrap();
        assert!(Config::load(&p).unwrap().plugins.activos.is_empty());
    }
}

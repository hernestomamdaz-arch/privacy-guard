//! Colores: puente FFI con la biblioteca C++ (native/) y aplicación del fondo.

use anyhow::{Context, Result};
use serde::Serialize;
use std::path::Path;
use std::process::Command;

#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
struct KairoScheme {
    background: u32,
    surface: u32,
    surface_high: u32,
    outline: u32,
    on_background: u32,
    on_surface_variant: u32,
    primary: u32,
    on_primary: u32,
    primary_container: u32,
    secondary: u32,
    tertiary: u32,
    error: u32,
}

extern "C" {
    fn kairo_extract_palette(
        rgba: *const u8,
        width: usize,
        height: usize,
        out: *mut u32,
        max_colors: usize,
    ) -> usize;
    fn kairo_pick_seed(palette: *const u32, count: usize) -> u32;
    fn kairo_scheme_from_seed(seed: u32, dark: i32) -> KairoScheme;
}

/// Esquema en formato "#rrggbb", listo para QML y Hyprland.
#[derive(Debug, Clone, Serialize)]
pub struct Colors {
    pub fondo: String,
    pub superficie: String,
    pub superficie_alta: String,
    pub borde: String,
    pub texto: String,
    pub texto_suave: String,
    pub primario: String,
    pub sobre_primario: String,
    pub contenedor_primario: String,
    pub secundario: String,
    pub terciario: String,
    pub error: String,
}

pub fn hex(c: u32) -> String {
    format!("#{:06x}", c & 0xFF_FFFF)
}

pub fn parse_hex(s: &str) -> Option<u32> {
    let s = s.trim().strip_prefix('#')?;
    if s.len() != 6 {
        return None;
    }
    u32::from_str_radix(s, 16).ok()
}

/// Colores dominantes de una imagen (los usa también `kairo colores`).
pub fn palette_from_image(path: &Path, max: usize) -> Result<Vec<u32>> {
    let img = image::open(path)
        .with_context(|| format!("no se pudo abrir la imagen {}", path.display()))?
        .thumbnail(256, 256)
        .to_rgba8();
    let (w, h) = img.dimensions();
    let mut out = vec![0u32; max];
    // SAFETY: `img` contiene w*h*4 bytes RGBA y `out` tiene `max` elementos.
    let n = unsafe {
        kairo_extract_palette(img.as_raw().as_ptr(), w as usize, h as usize, out.as_mut_ptr(), max)
    };
    out.truncate(n);
    Ok(out)
}

pub fn pick_seed(palette: &[u32]) -> u32 {
    // SAFETY: puntero y longitud provienen del mismo slice.
    unsafe { kairo_pick_seed(palette.as_ptr(), palette.len()) }
}

pub fn scheme(seed: u32, dark: bool) -> Colors {
    // SAFETY: función pura sin punteros.
    let k = unsafe { kairo_scheme_from_seed(seed, dark as i32) };
    Colors {
        fondo: hex(k.background),
        superficie: hex(k.surface),
        superficie_alta: hex(k.surface_high),
        borde: hex(k.outline),
        texto: hex(k.on_background),
        texto_suave: hex(k.on_surface_variant),
        primario: hex(k.primary),
        sobre_primario: hex(k.on_primary),
        contenedor_primario: hex(k.primary_container),
        secundario: hex(k.secondary),
        terciario: hex(k.tertiary),
        error: hex(k.error),
    }
}

/// Calcula los colores según la configuración. Si el fondo no se puede leer,
/// avisa y vuelve al color de acento en lugar de fallar.
pub fn colors_for(cfg: &crate::config::Config) -> Colors {
    let a = &cfg.apariencia;
    let dark = a.modo != "claro";
    let mut seed = parse_hex(&a.acento).unwrap_or(0x7aa2f7);
    if a.colores_del_fondo && !a.fondo.is_empty() {
        let path = crate::paths::expand(&a.fondo);
        match palette_from_image(&path, 6) {
            Ok(p) if !p.is_empty() => seed = pick_seed(&p),
            Ok(_) => {}
            Err(e) => eprintln!("aviso: {e:#}. Se usa el color de acento."),
        }
    }
    scheme(seed, dark)
}

fn has(bin: &str) -> bool {
    Command::new("sh")
        .args(["-c", &format!("command -v {bin} >/dev/null 2>&1")])
        .status()
        .map(|s| s.success())
        .unwrap_or(false)
}

/// Pone el fondo con el primer programa disponible (awww/swww o hyprpaper).
pub fn set_wallpaper(path: &Path) -> Result<()> {
    let p = path.to_string_lossy();
    for bin in ["awww", "swww"] {
        if has(bin) {
            // Arranca el demonio si no estaba corriendo (ignora si ya lo está).
            let _ = Command::new(format!("{bin}-daemon")).spawn();
            std::thread::sleep(std::time::Duration::from_millis(300));
            let ok = Command::new(bin)
                .args(["img", &p, "--transition-type", "grow", "--transition-duration", "1"])
                .status()?
                .success();
            if ok {
                return Ok(());
            }
        }
    }
    if has("hyprctl") {
        let _ = Command::new("hyprctl").args(["hyprpaper", "preload", &p]).status();
        let ok = Command::new("hyprctl")
            .args(["hyprpaper", "wallpaper", &format!(",{p}")])
            .status()?
            .success();
        if ok {
            return Ok(());
        }
    }
    anyhow::bail!("no se encontró awww, swww ni hyprpaper para poner el fondo (instala uno con tu gestor de paquetes)")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn hex_roundtrip() {
        assert_eq!(parse_hex("#7aa2f7"), Some(0x7aa2f7));
        assert_eq!(hex(0x7aa2f7), "#7aa2f7");
        assert_eq!(parse_hex("7aa2f7"), None);
        assert_eq!(parse_hex("#zzz"), None);
    }

    #[test]
    fn ffi_scheme_is_readable() {
        let dark = scheme(0x1e3cc8, true);
        let light = scheme(0x1e3cc8, false);
        let lum = |s: &str| {
            let c = parse_hex(s).unwrap();
            ((c >> 16) & 0xff) + ((c >> 8) & 0xff) + (c & 0xff)
        };
        assert!(lum(&dark.texto) > lum(&dark.fondo) + 400);
        assert!(lum(&light.fondo) > lum(&light.texto) + 400);
    }

    #[test]
    fn palette_from_png() {
        let dir = std::env::temp_dir().join(format!("kairo-img-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("rojo.png");
        image::RgbaImage::from_pixel(32, 32, image::Rgba([200, 30, 40, 255])).save(&path).unwrap();
        let p = palette_from_image(&path, 4).unwrap();
        assert_eq!(p[0], 0xc81e28);
    }
}

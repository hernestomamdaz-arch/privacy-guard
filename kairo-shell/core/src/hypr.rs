//! Integración con Hyprland: genera ~/.config/hypr/kairo.conf (colores,
//! redondeo y atajos) y lo enlaza desde hyprland.conf una sola vez.

use anyhow::Result;
use std::fs;
use std::path::Path;
use std::process::Command;

use crate::config::Config;
use crate::theme::Colors;

const SOURCE_LINE: &str = "source = ~/.config/hypr/kairo.conf";

fn rgb(hex: &str) -> String {
    format!("rgb({})", hex.trim_start_matches('#'))
}

pub fn render(cfg: &Config, c: &Colors) -> String {
    let a = &cfg.atajos;
    let g = &cfg.general;
    let mut out = String::new();
    out.push_str("# ─── Generado por Kairo Shell. No lo edites: se reescribe con `kairo apply`.\n");
    out.push_str("# ─── Cambia los valores en ~/.config/kairo/kairo.toml o en Kairo Ajustes.\n\n");
    out.push_str(&format!(
        "general {{\n    col.active_border = {} {} 45deg\n    col.inactive_border = {}\n}}\n\n",
        rgb(&c.primario),
        rgb(&c.terciario),
        rgb(&c.borde)
    ));
    out.push_str(&format!(
        "decoration {{\n    rounding = {}\n}}\n\n",
        cfg.apariencia.redondeo
    ));
    out.push_str("# Atajos de Kairo\n");
    let binds = [
        (&a.lanzador, "kairo toggle lanzador".to_string()),
        (&a.panel, "kairo toggle panel".to_string()),
        (&a.sesion, "kairo toggle sesion".to_string()),
        (&a.terminal, g.terminal.clone()),
        (&a.archivos, g.archivos.clone()),
    ];
    for (keys, cmd) in binds {
        if !keys.trim().is_empty() && !cmd.trim().is_empty() {
            out.push_str(&format!("bind = {keys}, exec, {cmd}\n"));
        }
    }
    out.push_str("\n# Teclas multimedia (muestran el indicador de volumen/brillo de Kairo)\n");
    out.push_str("bindel = , XF86AudioRaiseVolume, exec, wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+\n");
    out.push_str("bindel = , XF86AudioLowerVolume, exec, wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-\n");
    out.push_str("bindl  = , XF86AudioMute, exec, wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle\n");
    out.push_str("bindel = , XF86MonBrightnessUp, exec, brightnessctl set 5%+\n");
    out.push_str("bindel = , XF86MonBrightnessDown, exec, brightnessctl set 5%-\n");
    out.push_str("\n# Arranque de la shell\nexec-once = kairo start\n");
    out.push_str(
        "\n# Desenfoque detrás de los paneles de Kairo. La sintaxis de layerrule cambia\n\
         # entre versiones de Hyprland: descomenta la que corresponda a la tuya.\n\
         # layerrule = blur, kairo-.*\n",
    );
    out
}

pub fn write(cfg: &Config, c: &Colors) -> Result<()> {
    let dir = crate::paths::hypr_dir();
    fs::create_dir_all(&dir)?;
    fs::write(dir.join("kairo.conf"), render(cfg, c))?;
    Ok(())
}

/// Añade `source = …kairo.conf` a hyprland.conf si falta (con copia de seguridad).
pub fn link_into(hyprland_conf: &Path) -> Result<bool> {
    let existing = fs::read_to_string(hyprland_conf).unwrap_or_default();
    if existing.lines().any(|l| l.trim() == SOURCE_LINE) {
        return Ok(false);
    }
    if hyprland_conf.exists() {
        fs::copy(hyprland_conf, hyprland_conf.with_extension("conf.antes-de-kairo"))?;
    } else if let Some(dir) = hyprland_conf.parent() {
        fs::create_dir_all(dir)?;
    }
    let mut text = existing;
    if !text.is_empty() && !text.ends_with('\n') {
        text.push('\n');
    }
    text.push_str("\n# Kairo Shell\n");
    text.push_str(SOURCE_LINE);
    text.push('\n');
    fs::write(hyprland_conf, text)?;
    Ok(true)
}

/// Pide a Hyprland que recargue (silencioso si no está corriendo).
pub fn reload() {
    if std::env::var_os("HYPRLAND_INSTANCE_SIGNATURE").is_some() {
        let _ = Command::new("hyprctl").arg("reload").output();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn renders_binds_and_colors() {
        let cfg = Config::default();
        let c = crate::theme::scheme(0x7aa2f7, true);
        let text = render(&cfg, &c);
        assert!(text.contains("bind = SUPER, D, exec, kairo toggle lanzador"));
        assert!(text.contains("bind = SUPER, RETURN, exec, kitty"));
        assert!(text.contains(&format!("col.active_border = rgb({})", &c.primario[1..])));
    }

    #[test]
    fn link_is_idempotent_and_backs_up() {
        let dir = std::env::temp_dir().join(format!("kairo-hypr-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let conf = dir.join("hyprland.conf");
        fs::write(&conf, "monitor = ,preferred,auto,1").unwrap();
        assert!(link_into(&conf).unwrap());
        assert!(!link_into(&conf).unwrap());
        let text = fs::read_to_string(&conf).unwrap();
        assert_eq!(text.matches(SOURCE_LINE).count(), 1);
        assert!(dir.join("hyprland.conf.antes-de-kairo").exists());
    }
}

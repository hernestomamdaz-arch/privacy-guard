//! `kairo` — la herramienta de línea de comandos de Kairo Shell.
//!
//! Todos los comandos tienen un alias en español (p. ej. `kairo aplicar`).

mod config;
mod hypr;
mod paths;
mod plugin;
mod theme;

use anyhow::{bail, Context, Result};
use clap::{Parser, Subcommand};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, SystemTime};

/// Nombre de la configuración de Quickshell (~/.config/quickshell/kairo).
const QS_CONFIG: &str = "kairo";

#[derive(Parser)]
#[command(name = "kairo", version, about = "Kairo Shell: una shell para Hyprland fácil de usar")]
struct Cli {
    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    /// Primera configuración: crea kairo.toml y lo enlaza con Hyprland
    #[command(visible_alias = "iniciar")]
    Init,
    /// Aplica la configuración y los colores (después de editar kairo.toml)
    #[command(visible_alias = "aplicar")]
    Apply,
    /// Arranca la shell (lo hace Hyprland al iniciar sesión)
    #[command(visible_alias = "arrancar")]
    Start,
    /// Muestra u oculta un panel: lanzador, panel o sesion
    #[command(visible_alias = "alternar")]
    Toggle { panel: String },
    /// Cambia el fondo de pantalla y regenera los colores
    #[command(visible_alias = "fondo")]
    Wallpaper { imagen: PathBuf },
    /// Muestra los colores dominantes de una imagen
    #[command(visible_alias = "colores")]
    Palette { imagen: PathBuf },
    /// Lee o cambia valores de la configuración sin abrir el archivo
    Config {
        #[command(subcommand)]
        accion: ConfigCmd,
    },
    /// Crea, activa y lista plugins
    Plugin {
        #[command(subcommand)]
        accion: PluginCmd,
    },
    /// Comprueba que tienes todo lo necesario instalado
    #[command(visible_alias = "revisar")]
    Doctor,
    /// Vigila kairo.toml y aplica los cambios al guardar
    #[command(visible_alias = "vigilar")]
    Watch,
}

#[derive(Subcommand)]
enum ConfigCmd {
    /// kairo config get apariencia.modo
    #[command(visible_alias = "ver")]
    Get { clave: String },
    /// kairo config set apariencia.modo claro
    #[command(visible_alias = "poner")]
    Set { clave: String, valor: String },
    /// Imprime la configuración completa en JSON (la usa Kairo Ajustes)
    Json,
    /// Muestra la ruta del archivo de configuración
    #[command(visible_alias = "ruta")]
    Path,
}

#[derive(Subcommand)]
enum PluginCmd {
    /// Crea un plugin nuevo a partir de una plantilla
    #[command(visible_alias = "nuevo")]
    New {
        nombre: String,
        /// barra | panel
        #[arg(long, default_value = "barra")]
        lugar: String,
    },
    /// Lista los plugins instalados
    #[command(visible_alias = "lista")]
    List {
        /// Salida en JSON (la usa Kairo Ajustes)
        #[arg(long)]
        json: bool,
    },
    #[command(visible_alias = "activar")]
    Enable { nombre: String },
    #[command(visible_alias = "desactivar")]
    Disable { nombre: String },
}

fn main() {
    if let Err(e) = run(Cli::parse()) {
        eprintln!("error: {e:#}");
        std::process::exit(1);
    }
}

fn run(cli: Cli) -> Result<()> {
    let cfg_path = paths::config_file();
    match cli.cmd {
        Cmd::Init => init(&cfg_path),
        Cmd::Apply => apply(&cfg_path).map(|_| println!("✔ Configuración aplicada")),
        Cmd::Start => start(&cfg_path),
        Cmd::Toggle { panel } => toggle(&panel),
        Cmd::Wallpaper { imagen } => wallpaper(&cfg_path, &imagen),
        Cmd::Palette { imagen } => {
            let pal = theme::palette_from_image(&imagen, 6)?;
            let seed = theme::pick_seed(&pal);
            for c in &pal {
                let mark = if *c == seed { "  ← semilla" } else { "" };
                println!("{}{}", theme::hex(*c), mark);
            }
            Ok(())
        }
        Cmd::Config { accion } => match accion {
            ConfigCmd::Get { clave } => {
                println!("{}", config::get(&cfg_path, &clave)?);
                Ok(())
            }
            ConfigCmd::Set { clave, valor } => {
                config::set(&cfg_path, &clave, &valor)?;
                apply(&cfg_path)?;
                println!("✔ {clave} = {valor}");
                Ok(())
            }
            ConfigCmd::Json => {
                let cfg = config::Config::load(&cfg_path)?;
                println!("{}", serde_json::to_string_pretty(&cfg)?);
                Ok(())
            }
            ConfigCmd::Path => {
                println!("{}", cfg_path.display());
                Ok(())
            }
        },
        Cmd::Plugin { accion } => plugin_cmd(&cfg_path, accion),
        Cmd::Doctor => doctor(&cfg_path),
        Cmd::Watch => watch(&cfg_path),
    }
}

fn init(cfg_path: &Path) -> Result<()> {
    if config::ensure_exists(cfg_path)? {
        println!("✔ Creado {}", cfg_path.display());
    } else {
        println!("• Ya existía {} (no se ha tocado)", cfg_path.display());
    }
    fs::create_dir_all(paths::plugins_dir())?;
    apply(cfg_path)?;
    let hconf = paths::hypr_dir().join("hyprland.conf");
    if hypr::link_into(&hconf)? {
        println!("✔ Añadido `source = ~/.config/hypr/kairo.conf` a {}", hconf.display());
        println!("  (copia de seguridad: hyprland.conf.antes-de-kairo)");
    }
    hypr::reload();
    println!("\nListo. Cierra sesión y vuelve a entrar, o ejecuta: kairo start");
    println!("Para cambiar opciones de forma visual abre «Kairo Ajustes».");
    Ok(())
}

/// Escribe runtime.json (lo lee la interfaz) y kairo.conf (lo lee Hyprland).
fn apply(cfg_path: &Path) -> Result<()> {
    let cfg = config::Config::load(cfg_path)?;
    let colors = theme::colors_for(&cfg);
    let plugins = plugin::resolve_active(&paths::plugins_dir(), &cfg.plugins.activos);

    let runtime = serde_json::json!({
        "version": env!("CARGO_PKG_VERSION"),
        "config": cfg,
        "colores": colors,
        "plugins": plugins,
    });
    let state = paths::state_dir();
    fs::create_dir_all(&state)?;
    // Escritura atómica: la interfaz nunca lee un archivo a medias.
    let tmp = state.join("runtime.json.tmp");
    fs::write(&tmp, serde_json::to_string_pretty(&runtime)?)?;
    fs::rename(&tmp, paths::runtime_file())?;

    hypr::write(&cfg, &colors)?;
    hypr::reload();
    // Aviso a la shell si está corriendo (si no, no pasa nada).
    let _ = Command::new("qs")
        .args(["-c", QS_CONFIG, "ipc", "call", "kairo", "recargar"])
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status();
    Ok(())
}

fn start(cfg_path: &Path) -> Result<()> {
    config::ensure_exists(cfg_path)?;
    apply(cfg_path)?;
    let cfg = config::Config::load(cfg_path)?;
    if !cfg.apariencia.fondo.is_empty() {
        if let Err(e) = theme::set_wallpaper(&paths::expand(&cfg.apariencia.fondo)) {
            eprintln!("aviso: {e:#}");
        }
    }
    Command::new("qs")
        .args(["-c", QS_CONFIG, "--no-duplicate"])
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .context("no se pudo iniciar Quickshell (`qs`). ¿Está instalado? Prueba `kairo doctor`")?;
    Ok(())
}

fn toggle(panel: &str) -> Result<()> {
    const PANELS: [&str; 3] = ["lanzador", "panel", "sesion"];
    if !PANELS.contains(&panel) {
        bail!("panel desconocido \"{panel}\". Opciones: {}", PANELS.join(", "));
    }
    let status = Command::new("qs")
        .args(["-c", QS_CONFIG, "ipc", "call", panel, "toggle"])
        .status()
        .context("no se pudo ejecutar `qs`")?;
    if !status.success() {
        bail!("la shell no respondió. ¿Está corriendo? Arráncala con `kairo start`");
    }
    Ok(())
}

fn wallpaper(cfg_path: &Path, img: &Path) -> Result<()> {
    let img = fs::canonicalize(img).with_context(|| format!("no existe {}", img.display()))?;
    // Validamos la imagen antes de tocar nada.
    theme::palette_from_image(&img, 1)?;
    config::ensure_exists(cfg_path)?;
    config::set(cfg_path, "apariencia.fondo", &img.to_string_lossy())?;
    if let Err(e) = theme::set_wallpaper(&img) {
        eprintln!("aviso: {e:#}");
    }
    apply(cfg_path)?;
    println!("✔ Fondo cambiado y colores actualizados");
    Ok(())
}

fn plugin_cmd(cfg_path: &Path, accion: PluginCmd) -> Result<()> {
    let root = paths::plugins_dir();
    match accion {
        PluginCmd::New { nombre, lugar } => {
            let dir = plugin::scaffold(&root, &nombre, &lugar)?;
            println!("✔ Plugin creado en {}", dir.display());
            println!("  1. Edita {}/Widget.qml", dir.display());
            println!("  2. Actívalo:  kairo plugin activar {nombre}");
            if lugar == "barra" {
                println!("  3. Añade \"{nombre}\" a barra.izquierda/centro/derecha en kairo.toml");
            }
        }
        PluginCmd::List { json } => {
            let active = config::Config::load(cfg_path)?.plugins.activos;
            let list = plugin::installed(&root);
            if json {
                let items: Vec<_> = list
                    .iter()
                    .map(|(dir, m)| {
                        let name = dir.file_name().unwrap_or_default().to_string_lossy().to_string();
                        serde_json::json!({
                            "nombre": name,
                            "activo": active.contains(&name),
                            "descripcion": m.as_ref().map(|m| m.descripcion.clone()).unwrap_or_default(),
                            "lugar": m.as_ref().map(|m| m.lugar.clone()).unwrap_or_default(),
                            "error": m.as_ref().err().map(|e| format!("{e:#}")),
                        })
                    })
                    .collect();
                println!("{}", serde_json::to_string_pretty(&items)?);
                return Ok(());
            }
            if list.is_empty() {
                println!("No hay plugins en {}. Crea uno con: kairo plugin nuevo mi-plugin", root.display());
            }
            for (dir, m) in list {
                let name = dir.file_name().unwrap_or_default().to_string_lossy().to_string();
                match m {
                    Ok(m) => {
                        let on = if active.contains(&name) { "●" } else { "○" };
                        println!("{on} {name:<20} [{}] {}", m.lugar, m.descripcion);
                    }
                    Err(e) => println!("✗ {name:<20} {e:#}"),
                }
            }
        }
        PluginCmd::Enable { nombre } => {
            plugin::read_manifest(&root.join(&nombre))?;
            config::ensure_exists(cfg_path)?;
            config::list_toggle(cfg_path, "plugins", "activos", &nombre, true)?;
            apply(cfg_path)?;
            println!("✔ Plugin \"{nombre}\" activado");
        }
        PluginCmd::Disable { nombre } => {
            config::list_toggle(cfg_path, "plugins", "activos", &nombre, false)?;
            apply(cfg_path)?;
            println!("✔ Plugin \"{nombre}\" desactivado");
        }
    }
    Ok(())
}

fn has(bin: &str) -> bool {
    Command::new("sh")
        .args(["-c", &format!("command -v {bin} >/dev/null 2>&1")])
        .status()
        .map(|s| s.success())
        .unwrap_or(false)
}

fn doctor(cfg_path: &Path) -> Result<()> {
    println!("Kairo Shell {} — revisión del sistema\n", env!("CARGO_PKG_VERSION"));
    let checks: [(&str, &[&str], bool, &str); 8] = [
        ("Hyprland", &["Hyprland", "hyprland"], true, "el gestor de ventanas"),
        ("Quickshell", &["qs", "quickshell"], true, "dibuja la barra y los paneles"),
        ("PipeWire (wpctl)", &["wpctl"], false, "control de volumen"),
        ("brightnessctl", &["brightnessctl"], false, "control de brillo"),
        ("Fondo (awww/swww/hyprpaper)", &["awww", "swww", "hyprpaper"], false, "fondo de pantalla"),
        ("notify-send", &["notify-send"], false, "notificaciones de prueba"),
        ("Kairo Ajustes", &["kairo-settings"], false, "app gráfica de configuración"),
        ("Fuente Material Symbols", &[], false, "iconos de la barra"),
    ];
    let mut missing_required = false;
    for (name, bins, required, why) in checks {
        let ok = if bins.is_empty() {
            Command::new("sh")
                .args(["-c", "fc-list 2>/dev/null | grep -qi 'Material Symbols'"])
                .status()
                .map(|s| s.success())
                .unwrap_or(false)
        } else {
            bins.iter().any(|b| has(b))
        };
        let mark = match (ok, required) {
            (true, _) => "✔",
            (false, true) => {
                missing_required = true;
                "✗"
            }
            (false, false) => "•",
        };
        println!("{mark} {name:<30} {why}");
    }
    println!();
    match config::Config::load(cfg_path) {
        Ok(_) if cfg_path.exists() => println!("✔ Configuración válida: {}", cfg_path.display()),
        Ok(_) => println!("• No hay configuración todavía. Ejecuta: kairo init"),
        Err(e) => println!("✗ {e:#}"),
    }
    // Instalación de usuario (install.sh) o de sistema (paquete AUR).
    let user_shell = dirs::config_dir().unwrap_or_default().join("quickshell").join(QS_CONFIG).join("shell.qml");
    let system_shell = PathBuf::from("/etc/xdg/quickshell").join(QS_CONFIG).join("shell.qml");
    match [&user_shell, &system_shell].into_iter().find(|p| p.exists()) {
        Some(p) => println!("✔ Interfaz instalada: {}", p.display()),
        None => println!("✗ Falta la interfaz en {} (vuelve a ejecutar install.sh)", user_shell.display()),
    }
    println!("\n✔ = correcto   • = opcional   ✗ = necesario");
    if missing_required {
        bail!("faltan componentes necesarios");
    }
    Ok(())
}

fn watch(cfg_path: &Path) -> Result<()> {
    println!("Vigilando {} (Ctrl+C para salir)…", cfg_path.display());
    let mtime = |p: &Path| fs::metadata(p).and_then(|m| m.modified()).ok();
    let mut last: Option<SystemTime> = mtime(cfg_path);
    loop {
        std::thread::sleep(Duration::from_millis(700));
        let now = mtime(cfg_path);
        if now != last {
            last = now;
            match apply(cfg_path) {
                Ok(()) => println!("✔ Cambios aplicados"),
                Err(e) => eprintln!("✗ {e:#} (corrige el archivo y guarda de nuevo)"),
            }
        }
    }
}

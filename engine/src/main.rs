use privacy_guard_engine::api::{cargar_o_crear_token, Api};
use privacy_guard_engine::engine::{Ctx, Engine};
use privacy_guard_engine::paths::Paths;
use std::path::PathBuf;
use std::sync::Arc;

const AYUDA: &str = "Privacy Guard (motor Rust + nativo C/C++)

Uso: privacy_guard_engine [opciones]
  --port N          Puerto de la API local (por defecto 5000)
  --no-guard        Arrancar con la proteccion detenida
  --paths A B ...   Carpetas a vigilar (sustituye a las de config.json)
  --scan ARCHIVO    Analizar un archivo y salir (codigo 1 si es amenaza)
  --version         Mostrar la version";

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let (mut puerto, mut guard, mut rutas, mut scan) = (5000u16, true, None::<Vec<PathBuf>>, None::<PathBuf>);
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--port" => {
                i += 1;
                puerto = args.get(i).and_then(|p| p.parse().ok()).unwrap_or_else(|| salir("--port necesita un numero"));
            }
            "--no-guard" => guard = false,
            "--paths" => {
                let mut v = vec![];
                while i + 1 < args.len() && !args[i + 1].starts_with("--") {
                    i += 1;
                    v.push(PathBuf::from(&args[i]));
                }
                rutas = Some(v);
            }
            "--scan" => {
                i += 1;
                scan = Some(PathBuf::from(args.get(i).unwrap_or_else(|| salir("--scan necesita un archivo"))));
            }
            "--version" => {
                println!("privacy_guard_engine {}", privacy_guard_engine::VERSION);
                return;
            }
            "-h" | "--help" => {
                println!("{AYUDA}");
                return;
            }
            otro => salir(&format!("opcion desconocida: {otro}\n\n{AYUDA}")),
        }
        i += 1;
    }

    let paths = Paths::detect();
    let mut ctx = Ctx::new(paths.clone());

    if let Some(archivo) = scan {
        ctx.notificar = false;
        match ctx.analizar(&archivo) {
            Some(motivo) => {
                println!("AMENAZA: {motivo}");
                std::process::exit(1);
            }
            None => println!("LIMPIO"),
        }
        return;
    }

    let token = cargar_o_crear_token(&paths.token).unwrap_or_else(|e| salir(&format!("no se pudo crear el token: {e}")));
    let engine = Engine::new(Arc::new(ctx), rutas);
    if guard {
        if let Err(e) = engine.start() {
            eprintln!("[!] No se pudo activar la proteccion: {e}");
        }
    }
    let api = Api { engine, token };
    if let Err(e) = api.servir(puerto) {
        salir(&format!("no se pudo abrir el puerto {puerto}: {e}"));
    }
}

fn salir(msg: &str) -> ! {
    eprintln!("Error: {msg}");
    std::process::exit(2);
}

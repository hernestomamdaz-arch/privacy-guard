//! API HTTP local (127.0.0.1). Contrato compartido con la interfaz C#: docs/API.md
use crate::db::TIPOS_AMENAZA;
use crate::engine::Engine;
use serde_json::{json, Value};
use std::fs;
use std::io::{Read, Write};
use std::path::Path;
use tiny_http::{Header, Method, Request, Response, Server};

pub fn cargar_o_crear_token(path: &Path) -> std::io::Result<String> {
    if let Ok(t) = fs::read_to_string(path) {
        let t = t.trim().to_string();
        if !t.is_empty() {
            return Ok(t);
        }
    }
    let mut bytes = [0u8; 32];
    getrandom::getrandom(&mut bytes).map_err(|e| std::io::Error::other(e.to_string()))?;
    let token: String = bytes.iter().map(|b| format!("{b:02x}")).collect();
    if let Some(d) = path.parent() {
        fs::create_dir_all(d)?;
    }
    let mut opts = fs::OpenOptions::new();
    opts.write(true).create(true).truncate(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        opts.mode(0o600); // solo el usuario puede leerlo
    }
    opts.open(path)?.write_all(token.as_bytes())?;
    Ok(token)
}

fn iguales(a: &str, b: &str) -> bool {
    a.len() == b.len() && a.bytes().zip(b.bytes()).fold(0u8, |acc, (x, y)| acc | (x ^ y)) == 0
}

pub struct Api {
    pub engine: Engine,
    pub token: String,
}

type Resp = (u16, Value);

impl Api {
    /// Atiende una peticion (separado del servidor para poder probarlo).
    pub fn manejar(&self, metodo: &str, url: &str, token: Option<&str>, cuerpo: &str) -> Resp {
        let (ruta, query) = url.split_once('?').unwrap_or((url, ""));
        let ctx = &self.engine.ctx;
        let autorizado = token.is_some_and(|t| iguales(t, &self.token));
        let datos: Value = serde_json::from_str(cuerpo).unwrap_or(Value::Null);
        let campo = |k: &str| datos.get(k).and_then(Value::as_str).unwrap_or("").to_string();

        match (metodo, ruta) {
            ("GET", "/api/status") => {
                let amenazas = ctx.db.obtener(50).iter().filter(|e| TIPOS_AMENAZA.contains(&e.tipo.as_str())).count();
                (200, json!({"active": self.engine.activo(), "threats": amenazas, "engine": "rust", "version": crate::VERSION}))
            }
            ("GET", "/api/logs") => {
                let limite = query.split('&').find_map(|kv| kv.strip_prefix("limit=")).and_then(|v| v.parse().ok()).unwrap_or(50u32).min(1000);
                (200, json!(ctx.db.obtener(limite)))
            }
            ("GET", "/api/quarantine") => (200, json!(ctx.quarantine.listar())),
            ("GET", "/api/rules") => (200, json!(ctx.detector.nombres_reglas())),
            ("POST", _) if !autorizado => (401, json!({"success": false, "error": "token no valido"})),
            ("POST", "/api/toggle") => match campo("action").as_str() {
                "start" => match self.engine.start() {
                    Ok(_) => (200, json!({"success": true, "active": self.engine.activo()})),
                    Err(e) => (500, json!({"success": false, "error": e.to_string()})),
                },
                "stop" => {
                    self.engine.stop();
                    (200, json!({"success": true, "active": self.engine.activo()}))
                }
                _ => (400, json!({"success": false, "error": "action debe ser 'start' o 'stop'"})),
            },
            ("POST", "/api/quarantine/restore") => match ctx.quarantine.restaurar(&campo("file"), &ctx.whitelist) {
                Ok(p) => (200, json!({"success": true, "restored_to": p.display().to_string()})),
                Err(e) => (404, json!({"success": false, "error": e.to_string()})),
            },
            ("POST", "/api/quarantine/delete") => match ctx.quarantine.borrar(&campo("file")) {
                Ok(_) => (200, json!({"success": true})),
                Err(e) => (404, json!({"success": false, "error": e.to_string()})),
            },
            _ => (404, json!({"success": false, "error": "ruta no encontrada"})),
        }
    }

    fn responder(&self, mut req: Request) {
        let metodo = match req.method() {
            Method::Get => "GET",
            Method::Post => "POST",
            _ => "OTRO",
        };
        let url = req.url().to_string();
        let token = req.headers().iter().find(|h| h.field.equiv("X-PG-Token")).map(|h| h.value.as_str().to_string());
        let mut cuerpo = String::new();
        let _ = req.as_reader().take(1 << 20).read_to_string(&mut cuerpo);
        let (codigo, valor) = self.manejar(metodo, &url, token.as_deref(), &cuerpo);
        let resp = Response::from_string(valor.to_string())
            .with_status_code(codigo)
            .with_header(Header::from_bytes("Content-Type", "application/json; charset=utf-8").unwrap());
        let _ = req.respond(resp);
    }

    pub fn servir(&self, puerto: u16) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
        let server = Server::http(("127.0.0.1", puerto))?;
        println!("[*] API local en http://127.0.0.1:{puerto}/api");
        for req in server.incoming_requests() {
            self.responder(req);
        }
        Ok(())
    }
}

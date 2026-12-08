//! Historial de eventos en SQLite (mismo esquema que la version Python).
use rusqlite::{params, Connection};
use serde::Serialize;
use std::path::{Path, PathBuf};
use std::time::Duration;

#[derive(Serialize, Clone, Debug)]
pub struct Evento {
    pub fecha: String,
    pub tipo: String,
    pub titulo: String,
    pub detalle: String,
    pub color: String,
    pub pid: String,
}

#[derive(Clone)]
pub struct Db {
    path: PathBuf,
}

impl Db {
    pub fn open(path: &Path) -> rusqlite::Result<Self> {
        if let Some(dir) = path.parent() {
            let _ = std::fs::create_dir_all(dir);
        }
        let db = Db { path: path.to_path_buf() };
        db.conn()?.execute_batch(
            "CREATE TABLE IF NOT EXISTS eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT, tipo TEXT, titulo TEXT, detalle TEXT, color TEXT, pid TEXT)",
        )?;
        Ok(db)
    }

    fn conn(&self) -> rusqlite::Result<Connection> {
        let c = Connection::open(&self.path)?;
        c.busy_timeout(Duration::from_secs(10))?;
        Ok(c)
    }

    pub fn guardar(&self, tipo: &str, titulo: &str, detalle: &str, color: &str, pid: u32) {
        let fecha = chrono::Local::now().format("%Y-%m-%d %H:%M:%S").to_string();
        let r = self.conn().and_then(|c| {
            c.execute(
                "INSERT INTO eventos (fecha, tipo, titulo, detalle, color, pid) VALUES (?1,?2,?3,?4,?5,?6)",
                params![fecha, tipo, titulo, detalle, color, pid.to_string()],
            )
        });
        if let Err(e) = r {
            eprintln!("[!] Error guardando evento: {e}");
        }
    }

    pub fn obtener(&self, limite: u32) -> Vec<Evento> {
        let leer = || -> rusqlite::Result<Vec<Evento>> {
            let c = self.conn()?;
            let mut st = c.prepare(
                "SELECT fecha, tipo, titulo, detalle, color, pid FROM eventos ORDER BY id DESC LIMIT ?1",
            )?;
            let filas = st.query_map([limite], |r| {
                Ok(Evento {
                    fecha: r.get::<_, Option<String>>(0)?.unwrap_or_default(),
                    tipo: r.get::<_, Option<String>>(1)?.unwrap_or_default(),
                    titulo: r.get::<_, Option<String>>(2)?.unwrap_or_default(),
                    detalle: r.get::<_, Option<String>>(3)?.unwrap_or_default(),
                    color: r.get::<_, Option<String>>(4)?.unwrap_or_default(),
                    pid: r.get::<_, Option<String>>(5)?.unwrap_or_else(|| "0".into()),
                })
            })?;
            filas.collect()
        };
        leer().unwrap_or_else(|e| {
            eprintln!("[!] Error leyendo eventos: {e}");
            vec![]
        })
    }
}

pub const TIPOS_AMENAZA: [&str; 3] = ["Amenaza", "Ransomware", "Proceso"];

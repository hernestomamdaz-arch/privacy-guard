//! Privacy Guard: motor en Rust que enlaza la biblioteca nativa C/C++ y
//! sirve la API local que usa la interfaz C#. Contrato: docs/API.md
pub mod api;
pub mod db;
pub mod engine;
pub mod ffi;
pub mod paths;
pub mod process;
pub mod quarantine;
pub mod ransomware;
pub mod scanner;
pub mod whitelist;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");

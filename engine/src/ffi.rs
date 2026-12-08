//! Envoltorios seguros de la biblioteca nativa C/C++ (native/include/pg_native.h).
use std::ffi::{c_char, c_int, c_long, CStr, CString};
use std::path::Path;

extern "C" {
    fn pg_detect_exec(path: *const c_char) -> c_int;
    fn pg_entropy_file(path: *const c_char, max_bytes: c_long) -> f64;
    fn pg_scan_dangerous(path: *const c_char, out: *mut c_char, out_len: usize) -> c_int;
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ExecKind {
    Pe,
    Elf,
}

impl ExecKind {
    pub fn nombre(self) -> &'static str {
        match self {
            ExecKind::Pe => "Windows PE",
            ExecKind::Elf => "Linux ELF",
        }
    }
}

fn c_path(path: &Path) -> Option<CString> {
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        CString::new(path.as_os_str().as_bytes()).ok()
    }
    #[cfg(not(unix))]
    {
        CString::new(path.to_string_lossy().as_bytes()).ok()
    }
}

/// [C] Tipo de ejecutable segun la cabecera.
pub fn detect_exec(path: &Path) -> Option<ExecKind> {
    let p = c_path(path)?;
    match unsafe { pg_detect_exec(p.as_ptr()) } {
        1 => Some(ExecKind::Pe),
        2 => Some(ExecKind::Elf),
        _ => None,
    }
}

/// [C] Entropia de Shannon (0-8). None si no se puede leer.
pub fn entropy_file(path: &Path, max_bytes: i64) -> Option<f64> {
    let p = c_path(path)?;
    let h = unsafe { pg_entropy_file(p.as_ptr(), max_bytes as c_long) };
    (h >= 0.0).then_some(h)
}

/// [C++] Funciones de C inseguras encontradas en un ejecutable.
pub fn scan_dangerous(path: &Path) -> Vec<String> {
    let Some(p) = c_path(path) else { return vec![] };
    let mut buf = vec![0 as c_char; 256];
    let n = unsafe { pg_scan_dangerous(p.as_ptr(), buf.as_mut_ptr(), buf.len()) };
    if n <= 0 {
        return vec![];
    }
    let s = unsafe { CStr::from_ptr(buf.as_ptr()) }.to_string_lossy();
    s.split(',').filter(|x| !x.is_empty()).map(str::to_owned).collect()
}

/// Entropia de un bloque en memoria (para el detector de ransomware).
pub fn entropy_bytes(data: &[u8]) -> f64 {
    if data.is_empty() {
        return 0.0;
    }
    let mut cuenta = [0usize; 256];
    for &b in data {
        cuenta[b as usize] += 1;
    }
    let n = data.len() as f64;
    cuenta.iter().filter(|&&c| c > 0).map(|&c| {
        let p = c as f64 / n;
        -p * p.log2()
    }).sum()
}

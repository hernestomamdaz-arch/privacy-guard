//! Deteccion: hashes maliciosos conocidos + reglas YARA (yara-x).
use std::collections::HashSet;
use std::fs;
use std::path::Path;
use std::time::Duration;

pub struct Detector {
    rules: Option<yara_x::Rules>,
    hashes: HashSet<String>,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Veredicto {
    pub motivo: String,
}

impl Detector {
    pub fn cargar(rules_dir: &Path, hash_db: &Path) -> Self {
        let mut compiler = yara_x::Compiler::new();
        let mut n = 0;
        let mut archivos: Vec<_> = fs::read_dir(rules_dir)
            .into_iter()
            .flatten()
            .flatten()
            .map(|e| e.path())
            .filter(|p| matches!(p.extension().and_then(|e| e.to_str()), Some("yar" | "yara")))
            .collect();
        archivos.sort();
        for p in archivos {
            match fs::read_to_string(&p) {
                Ok(src) => match compiler.add_source(src.as_str()) {
                    Ok(_) => n += 1,
                    Err(e) => eprintln!("[!] Error en reglas {}: {e}", p.display()),
                },
                Err(e) => eprintln!("[!] No se pudo leer {}: {e}", p.display()),
            }
        }
        let rules = (n > 0).then(|| compiler.build());
        if rules.is_none() {
            eprintln!("[!] No hay reglas YARA en {}", rules_dir.display());
        }
        Detector { rules, hashes: crate::whitelist::leer_hashes(hash_db) }
    }

    pub fn nombres_reglas(&self) -> Vec<String> {
        self.rules
            .as_ref()
            .map(|r| r.iter().map(|x| x.identifier().to_string()).collect())
            .unwrap_or_default()
    }

    pub fn analizar(&self, path: &Path, sha: Option<&str>) -> Option<Veredicto> {
        if sha.is_some_and(|s| self.hashes.contains(s)) {
            return Some(Veredicto { motivo: "hash_malicioso_conocido".into() });
        }
        let rules = self.rules.as_ref()?;
        let mut sc = yara_x::Scanner::new(rules);
        sc.set_timeout(Duration::from_secs(10));
        match sc.scan_file(path) {
            Ok(res) => res
                .matching_rules()
                .next()
                .map(|r| Veredicto { motivo: format!("yara:{}", r.identifier()) }),
            Err(e) => {
                eprintln!("[!] Error YARA en {}: {e}", path.display());
                None
            }
        }
    }
}

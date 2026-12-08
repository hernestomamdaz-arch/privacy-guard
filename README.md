# 🛡 Privacy Guard (v0.5.0)

Agente de seguridad (EDR ligero) de código abierto. Diseñado para proteger tu ordenador (Linux y Windows) sin enviar datos a la nube. Proyecto en fase Alpha.

## ✨ Características Principales
- **Interfaz Gráfica Moderna:** Panel de control con diseño Cyberpunk y temas Claro/Oscuro.
- **Soporte Multi-idioma:** Español (LatAm/España), Inglés (US/UK), Portugués (Brasil) y Ruso.
- **Escaneo de Malware:** Detección por firmas (YARA) y hashes SHA-256.
- **Anti-Ransomware (Heurístico):** Detección de ráfagas de cifrado y entropía alta.
- **Análisis de Binarios:** Detecta ejecutables con funciones inseguras en C/C++ (ej. strcpy).
- **Gestión de Cuarentena:** Aísla amenazas (sin permisos de ejecución) y permite restaurar falsos positivos desde la interfaz. Los archivos restaurados pasan a una lista blanca y no se vuelven a bloquear.
- **Detección de empaquetado:** La biblioteca nativa en C calcula la entropía de los ejecutables para detectar binarios empaquetados o cifrados.
- **Monitor de procesos:** Alerta de programas que se ejecutan desde carpetas temporales.

---

## 🚀 Instalación Fácil en Linux (Fedora, Ubuntu, Debian, Arch)

### Opción 1: Instalación Visual (Recomendada para principiantes)
1. Ve a la parte superior de esta página y haz clic en el botón verde **"Code"** -> **"Download ZIP"**.
2. Descomprime el archivo ZIP que se descargó.
3. Abre la carpeta descomprimida, entra a `platforms/linux/` y haz **doble clic** en el archivo `install.sh`.
4. Si tu sistema te pregunta si quieres "Ejecutar" o "Ejecutar en Terminal", acepta. (Si no pasa nada, haz clic derecho sobre `install.sh` -> "Ejecutar como programa").
5. ¡Listo! Busca "Privacy Guard" en tu menú de aplicaciones.

### Opción 2: Instalación por Terminal (Rápida)
Abre tu terminal y copia y pega este comando. Él solo descargará el proyecto, instalará las dependencias y configurará la interfaz en tu menú:
```bash
git clone https://github.com/hernestomamdaz-arch/privacy-guard.git && cd privacy-guard && ./platforms/linux/install.sh
```

---

## 📂 Dónde se guardan los datos
- Cuarentena, lista blanca y token de la API: `~/.local/share/privacy_guard/` (Windows: `%LOCALAPPDATA%\PrivacyGuard\`).
- Configuración (`config.json`) e historial (`privacy_guard.db`): en esa misma carpeta.

Privacy Guard nunca analiza sus propios archivos ni esa carpeta de datos.

## 🧱 Arquitectura
| Parte | Lenguaje | Carpeta |
|---|---|---|
| Motor (vigilancia, YARA, cuarentena, ransomware, procesos, API) | **Rust** | `engine/` |
| Biblioteca nativa (cabeceras, entropía / análisis de binarios) | **C** / **C++** | `native/` (enlazada en el motor con `engine/build.rs`) |
| Interfaz gráfica | **C#** (Avalonia) | `csharp_ui/` |
| Motor e interfaz alternativos (respaldo) | Python | raíz (`api_server.py`, `gui.py`) |

Las partes se comunican mediante un contrato único: [`docs/API.md`](docs/API.md) (API local + archivos compartidos). Rust y Python usan los mismos archivos de datos, así que puedes cambiar de motor sin perder historial ni cuarentena.

## 🧑‍💻 Desarrollo
```bash
cargo test --release --manifest-path engine/Cargo.toml          # motor + C/C++
dotnet build csharp_ui/csharp_ui/PrivacyGuardUI/PrivacyGuardUI.csproj
cargo run --release --manifest-path engine/Cargo.toml -- --help  # opciones del motor
```
Motor Python (opcional): `pip install -r requirements.txt pytest && python -m pytest -q tests`.

## 🧪 Laboratorio Educativo
Incluye una carpeta labs/ con código en C (vulnerable.c y seguro.c) para aprender sobre vulnerabilidades de Buffer Overflow y cómo mitigarlas.

## 📜 Licencia
Licencia MIT. Libre para usar, modificar y compartir.

# Contrato de la API local (v0.5)

Lo implementan **engine/** (Rust, motor principal) y **api_server.py** (Python, alternativo).
Lo consume **csharp_ui/** (`ApiClient.cs`). Si cambias algo aquí, cambia los tres y sus tests:
`engine/tests/integracion.rs::contrato_api` y `tests/test_api.py::test_contrato_igual_que_rust`.

- Base: `http://127.0.0.1:5000/api` (solo local). JSON en UTF-8, claves en minúsculas.
- Los `POST` requieren la cabecera `X-PG-Token` con el contenido de `<datos>/api_token`
  (lo crea el motor con permisos 600). Sin token: `401`.
- `<datos>` = `~/.local/share/privacy_guard` (Linux) o `%LOCALAPPDATA%\PrivacyGuard` (Windows).

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| GET | `/status` | – | `{"active": bool, "threats": int, "engine": "rust"\|"python", "version": str}` |
| GET | `/logs?limit=N` | – | `[{"fecha","tipo","titulo","detalle","color","pid"}]` (todo strings, más reciente primero) |
| GET | `/quarantine` | – | `[{"file","original_path","reason","sha256"}]` |
| GET | `/rules` | – | `["NombreRegla", ...]` |
| POST | `/toggle` | `{"action": "start"\|"stop"}` | `{"success": true, "active": bool}` · `400` si action no es válida |
| POST | `/quarantine/restore` | `{"file": str}` | `{"success": true, "restored_to": str}` · `404` |
| POST | `/quarantine/delete` | `{"file": str}` | `{"success": true}` · `404` |

`tipo` de evento: `Sistema`, `Amenaza`, `Ransomware`, `Proceso`, `FIM`, `Binario`, `Nativo`.
`threats` cuenta `Amenaza` + `Ransomware` + `Proceso` en los últimos 50 eventos.
`file` es solo el nombre dentro de la cuarentena: cualquier ruta (`/`, `..`) se rechaza con `404`.

## Archivos compartidos (en `<datos>`)
`privacy_guard.db` (SQLite, tabla `eventos`), `config.json` (`rutas_extra`), `quarantine/`
(cada archivo + `.meta` con `original_path`, `sha256`, `reason`, `mode`), `whitelist.txt`, `api_token`.

## Biblioteca nativa (C/C++)
`native/include/pg_native.h` — ABI C estable que el motor Rust enlaza estáticamente (`engine/build.rs`):
`pg_detect_exec` y `pg_entropy_file` (C), `pg_scan_dangerous` (C++).

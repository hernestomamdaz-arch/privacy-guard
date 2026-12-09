# Arquitectura de Kairo Shell

```text
                 ┌──────────────────────┐
  usuario ──────▶│  Kairo Ajustes (C#)  │── llama a ──┐
                 └──────────────────────┘             │
  usuario ──────▶ terminal: `kairo …` ────────────────┤
                                                      ▼
                              ┌────────────────────────────────────┐
  ~/.config/kairo/kairo.toml ◀│        kairo  (Rust, core/)        │
                              │  · lee y valida la configuración   │
                              │  · motor de color (C++, native/) ◀─┼── fondo de pantalla
                              └──────┬───────────────┬─────────────┘
                                     │ escribe       │ escribe
                                     ▼               ▼
              ~/.local/state/kairo/runtime.json   ~/.config/hypr/kairo.conf
                                     │               │
                       vigila + IPC  ▼               ▼  hyprctl reload
                     ┌──────────────────────┐   ┌──────────┐
                     │ Interfaz QML         │   │ Hyprland │
                     │ (Quickshell, shell/) │   └──────────┘
                     └──────────────────────┘
```

## Una única fuente de verdad

- **`kairo.toml`** es lo único que edita el usuario, directamente o mediante la app o la terminal.
- Solo el núcleo Rust escribe en él. La app C# llama a `kairo config set`. Así:
  - los comentarios del archivo se conservan (se edita con `toml_edit`),
  - cada valor se valida antes de guardarse, y un archivo roto no llega nunca a la interfaz.
- QML no sabe leer TOML, así que Rust genera **`runtime.json`** con la configuración completa (incluidos los valores por defecto), los colores calculados y la lista de plugins activos. Se escribe de forma atómica (archivo temporal + `rename`).
- Tras cada `apply`, Rust avisa a la interfaz por IPC (`qs ipc call kairo recargar`) para que recargue al instante.

## Componentes

### `native/` (C++17)
API en C pura (`kairo_color.h`) para poder llamarla por FFI desde cualquier lenguaje.
- `kairo_extract_palette`: k-means determinista sobre unos 16 000 píxeles de muestra.
- `kairo_pick_seed`: elige el color semilla combinando lo dominante que es un color con su saturación, para evitar grises y negros.
- `kairo_scheme_from_seed`: genera 12 roles de color en HSL, con luminosidades fijas por rol para que el contraste sea siempre legible.

Se compila dentro del binario de Rust con el crate `cc` (`core/build.rs`). `native/CMakeLists.txt` sirve para compilarlo y probarlo por separado.

### `core/` (Rust)
| Módulo | Responsabilidad |
|---|---|
| `config.rs` | Tipos de la configuración, valores por defecto, validación, `get`/`set` |
| `theme.rs` | FFI con C++, lectura de imágenes, aplicación del fondo (awww/swww/hyprpaper) |
| `hypr.rs` | Genera `kairo.conf` (colores, redondeo y atajos) y lo enlaza desde `hyprland.conf` |
| `plugin.rs` | Manifiestos, plantilla y resolución de plugins activos |
| `main.rs` | Comandos de la CLI (con alias en español) |

### `settings/` (C# · Avalonia 11)
App de escritorio multiplataforma. No contiene lógica de configuración: todo pasa por `kairo` (`KairoCli.cs`). `Tienda.cs` carga el catálogo local del apartado «Apoyar».

### `shell/` (QML · Quickshell)
| Carpeta | Contenido |
|---|---|
| `services/` | Singletons: `Kairo` (estado, colores, configuración) y `Notificaciones` |
| `widgets/` | Piezas reutilizables y módulos de la barra |
| `modules/` | Ventanas: `Barra`, `Lanzador`, `Panel`, `MenuSesion`, `Emergentes`, `Osd` |
| `shell.qml` | Punto de entrada y manejadores de IPC (`lanzador`, `panel`, `sesion`, `kairo`) |

## Rutas

| Ruta | Qué es |
|---|---|
| `~/.config/kairo/kairo.toml` | Configuración del usuario |
| `~/.config/kairo/plugins/` | Plugins |
| `~/.local/state/kairo/runtime.json` | Estado generado para la interfaz |
| `~/.config/hypr/kairo.conf` | Fragmento generado para Hyprland |
| `~/.config/quickshell/kairo/` | Interfaz (instalación de usuario) |
| `/etc/xdg/quickshell/kairo/` | Interfaz (paquete del sistema) |
| `~/.local/share/kairo/catalog.json` | Catálogo del apartado «Apoyar» |

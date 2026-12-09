# Kairo Shell

**Una shell para Hyprland bonita y completa, sin tener que aprender a programar para configurarla.**

Kairo toma la idea de shells como [Caelestia](https://github.com/caelestia-dots/shell) (barra, lanzador, panel lateral, notificaciones y colores que salen de tu fondo de pantalla) y la hace fácil: un archivo de configuración corto y en español, una app gráfica para cambiarlo todo y un instalador de un solo comando.

> Estado: **alfa (v0.1)**. El núcleo (Rust + C++) y la app de ajustes (C#) compilan y tienen pruebas. La interfaz QML todavía no se ha probado en un Hyprland real: lee [Estado y próximos pasos](#estado-y-próximos-pasos).

---

## ✨ Qué incluye

| Función | Cómo se usa |
|---|---|
| **Barra** por monitor: workspaces animados, ventana activa, reloj, bandeja, volumen, batería, Wi-Fi | Siempre visible. Eliges qué módulos van a cada lado |
| **Lanzador** de apps con búsqueda, calculadora (`=2+2`) y comandos (`>htop`) | `SUPER + D` |
| **Panel lateral**: hora, Wi-Fi, Bluetooth, No molestar, volumen, brillo, música e historial de notificaciones | `SUPER + A` o clic en el reloj |
| **Menú de sesión**: bloquear, suspender, salir, reiniciar, apagar (se maneja con teclado) | `SUPER + ESC` |
| **Notificaciones** con acciones, imágenes y modo No molestar | Automático |
| **Indicador de volumen** en pantalla | Teclas multimedia |
| **Colores automáticos** sacados del fondo de pantalla (claro u oscuro) | `kairo fondo imagen.jpg` |
| **Bordes y redondeo de Hyprland** a juego con el tema | Automático |
| **Plugins** en QML con plantilla lista para editar | `kairo plugin nuevo mi-plugin` |
| **Kairo Ajustes**: app gráfica para configurarlo todo | Menú de aplicaciones |

## 🆚 ¿Por qué no usar Caelestia directamente?

Caelestia es un proyecto excelente y la inspiración de Kairo. La diferencia está en cuánto hay que aprender para configurarlo:

| | Caelestia | Kairo |
|---|---|---|
| Configuración | JSON extenso y QML | **Un TOML corto, comentado y en español** |
| Sin tocar archivos | — | **App gráfica (Kairo Ajustes)** y `kairo config set` |
| Errores de configuración | Pueden romper la interfaz | **Se validan antes de guardar**, con mensajes claros |
| Diagnóstico | Manual | **`kairo doctor`** te dice qué falta |
| Crear un widget | Leer el código de la shell | **`kairo plugin nuevo`** crea una plantilla comentada |
| Atajos de Hyprland | Los añades tú | **Se generan solos** desde la configuración |

Kairo no copia código de Caelestia: es una implementación propia con un diseño parecido.

---

## 🚀 Instalación

**Arch Linux, EndeavourOS, CachyOS, Manjaro y Fedora**: copia esto en una terminal.

```bash
git clone https://github.com/TU-USUARIO/kairo-shell.git && cd kairo-shell && ./install.sh
```

El instalador:
1. instala las dependencias (Hyprland, Quickshell, Rust, .NET…) con tu gestor de paquetes,
2. compila Kairo,
3. lo instala en tu usuario (`~/.local`), sin tocar el sistema,
4. crea tu configuración y la conecta con Hyprland. Antes guarda una copia de seguridad de `hyprland.conf`.

Cierra sesión, entra en Hyprland y la barra aparece sola.

```bash
./install.sh --sin-dependencias   # si ya tienes todo instalado
./install.sh --desinstalar        # quita Kairo (tu configuración se conserva)
```

En Arch también se puede empaquetar con `packaging/arch/PKGBUILD` (para publicarlo en AUR).

## 🎛️ Uso diario

```bash
kairo fondo ~/Imágenes/playa.jpg           # cambia el fondo y regenera los colores
kairo config set apariencia.modo claro     # cambia cualquier opción sin abrir el archivo
kairo config set barra.posicion abajo
kairo doctor                               # comprueba que todo está bien instalado
```

O abre **Kairo Ajustes** desde el menú de aplicaciones o con el botón ⚙ del panel lateral.

Todos los comandos tienen nombre en español y en inglés: `kairo aplicar` = `kairo apply`, `kairo fondo` = `kairo wallpaper`, etc. Usa `kairo --help` para ver la lista.

### Configuración

Está en `~/.config/kairo/kairo.toml`. Es corta y cada opción lleva un comentario:

```toml
[apariencia]
modo = "oscuro"               # oscuro | claro
fondo = "~/Imágenes/playa.jpg"
colores_del_fondo = true      # los colores salen del fondo automáticamente
redondeo = 14

[barra]
posicion = "arriba"
izquierda = ["workspaces", "ventana"]
centro = ["reloj"]
derecha = ["bandeja", "audio", "bateria", "sesion"]

[atajos]
lanzador = "SUPER, D"
```

Si escribes un valor no válido, Kairo no lo guarda y te dice qué está mal:

```text
$ kairo config set apariencia.opacidad 3
error: apariencia.opacidad debe estar entre 0.0 y 1.0 (tienes 3)
```

## 🧩 Plugins

```bash
kairo plugin nuevo mi-reloj         # crea ~/.config/kairo/plugins/mi-reloj/
kairo plugin activar mi-reloj
kairo config set barra.derecha '["mi-reloj", "audio", "sesion"]'
```

Un plugin es un archivo QML que recibe los colores y la configuración del tema. Hay un ejemplo completo en [`examples/plugins/clima`](examples/plugins/clima) y una guía en [`docs/PLUGINS.md`](docs/PLUGINS.md).

## 🧱 Arquitectura

| Parte | Lenguaje | Carpeta | Qué hace |
|---|---|---|---|
| Núcleo `kairo` | **Rust** | `core/` | Comandos, configuración, validación, atajos de Hyprland, plugins |
| Motor de color | **C++** | `native/` | Extrae la paleta del fondo (k-means) y genera el esquema claro/oscuro |
| Kairo Ajustes | **C#** (Avalonia) | `settings/` | App gráfica de configuración y apartado «Apoyar» |
| Interfaz | QML (Quickshell) | `shell/` | Barra, lanzador, panel, notificaciones, OSD |

Más detalle en [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).

## 💜 Software libre y sostenible

Kairo es **software libre (GPL-3.0)**: todas las funciones son gratis y lo seguirán siendo. Para que el proyecto se pueda mantener hay un apartado opcional, **«Apoyar»**, en Kairo Ajustes, con patrocinio, donaciones y packs premium de temas y fondos. Kairo no muestra anuncios, no recoge datos y no se conecta a internet por su cuenta. Detalles en [`docs/MONETIZACION.md`](docs/MONETIZACION.md).

## 🛠️ Desarrollo

```bash
cargo test --manifest-path core/Cargo.toml                  # núcleo (incluye el motor C++)
cmake -S native -B native/build && cmake --build native/build && ctest --test-dir native/build
dotnet run --project settings                               # abrir Kairo Ajustes
qs -p shell                                                 # probar la interfaz sin instalarla
```

## Estado y próximos pasos

- [x] Núcleo Rust con 11 pruebas, motor de color C++ con pruebas propias
- [x] App de ajustes C# (compila y carga la configuración real)
- [x] Instalador probado (instalar y desinstalar)
- [ ] **Probar la interfaz QML en Hyprland real** y ajustar a la versión de Quickshell que uses
- [ ] Capturas de pantalla y vídeo para este README
- [ ] Pantalla de bloqueo propia (hoy usa `hyprlock`)
- [ ] Selector de fondos con miniaturas en el panel
- [ ] Traducción al inglés de la interfaz
- [ ] Publicar en AUR

## Licencia

[GPL-3.0-or-later](LICENSE). Los packs premium (fondos, temas) pueden tener su propia licencia de uso: consulta [`docs/MONETIZACION.md`](docs/MONETIZACION.md).

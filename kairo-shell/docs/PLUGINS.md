# Crear plugins para Kairo

Un plugin es una carpeta con dos archivos:

```text
~/.config/kairo/plugins/mi-plugin/
├── plugin.toml     # nombre, descripción y dónde aparece
└── Widget.qml      # lo que se dibuja
```

## En 3 pasos

```bash
kairo plugin nuevo mi-plugin          # 1. crea la plantilla
#                                       2. edita ~/.config/kairo/plugins/mi-plugin/Widget.qml
kairo plugin activar mi-plugin        # 3. actívalo
```

Si el plugin es de **barra**, añade su nombre a uno de los lados:

```bash
kairo config set barra.derecha '["mi-plugin", "audio", "sesion"]'
```

Los de tipo **panel** aparecen solos en el panel lateral (`SUPER + A`). Para crear uno así usa `kairo plugin nuevo mi-tarjeta --lugar panel`.

También se puede hacer todo desde la pestaña **Plugins** de Kairo Ajustes.

## `plugin.toml`

```toml
nombre = "mi-plugin"
descripcion = "Qué hace mi plugin"
autor = "Tu nombre"
version = "0.1.0"
lugar = "barra"        # barra | panel
archivo = "Widget.qml"
```

## El objeto `kairo`

Kairo rellena la propiedad `kairo` de tu widget. Declárala así:

```qml
property var kairo
```

| Propiedad | Ejemplo |
|---|---|
| `kairo.colores` | `kairo.colores.primario`, `.texto`, `.fondo`, `.superficie`, `.texto_suave`, `.error`… |
| `kairo.config` | `kairo.config.apariencia.redondeo`, `kairo.config.general.terminal`… |
| `kairo.fuente`, `kairo.tamano`, `kairo.redondeo` | Atajos de estilo |
| `kairo.ejecutar([...])` | `kairo.ejecutar(["notify-send", "Hola"])` |
| `kairo.alternar("panel")` | Abre o cierra `lanzador`, `panel` o `sesion` |

Hasta que Kairo la rellena, `kairo` vale `null`. Usa siempre una comprobación del tipo `root.kairo ? root.kairo.colores.texto : "white"`.

## Usar Quickshell directamente

Puedes importar cualquier módulo de Quickshell: `Quickshell.Io` para ejecutar procesos y leer archivos, `Quickshell.Hyprland`, `Quickshell.Services.Mpris`, etc. El plugin de ejemplo [`examples/plugins/clima`](../examples/plugins/clima) usa `Process` para consultar el tiempo cada 30 minutos.

## Consejos

- Tamaño: en la barra usa `implicitHeight: 24` y un `implicitWidth` que se ajuste al contenido.
- Si algo falla, arranca la shell desde una terminal con `qs -c kairo`: los errores de tu QML aparecen ahí.
- Un plugin con errores no rompe la shell: se ignora y se muestra un aviso.
- ¿Quieres compartirlo? Publica la carpeta en GitHub. Otros solo tienen que copiarla en `~/.config/kairo/plugins/`.

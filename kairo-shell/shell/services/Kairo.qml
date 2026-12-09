pragma Singleton

// Estado global de la shell. Lee ~/.local/state/kairo/runtime.json, que
// genera `kairo apply` (Rust) a partir de kairo.toml + colores del fondo.
//
// Los plugins reciben este mismo objeto en su propiedad `kairo`.
import QtQuick
import Quickshell
import Quickshell.Io

Singleton {
    id: root

    readonly property string rutaRuntime: (Quickshell.env("XDG_STATE_HOME") || (Quickshell.env("HOME") + "/.local/state")) + "/kairo/runtime.json"

    property var datos: ({})

    // Valores de reserva: la shell se ve bien aunque runtime.json no exista aún.
    readonly property var colores: datos.colores ?? ({
        fondo: "#11131a", superficie: "#1a1d26", superficie_alta: "#252937",
        borde: "#5a6178", texto: "#e6e8f0", texto_suave: "#b8bdcc",
        primario: "#a9c4ff", sobre_primario: "#0f2a5c", contenedor_primario: "#27406f",
        secundario: "#b9c6e8", terciario: "#d6b8f0", error: "#f2b8b5"
    })
    readonly property var config: datos.config ?? ({
        general: { idioma: "es", terminal: "kitty", archivos: "nautilus" },
        apariencia: { modo: "oscuro", redondeo: 14, fuente: "Inter", tamano_fuente: 11, opacidad: 0.92, animaciones: true },
        barra: { posicion: "arriba", altura: 36, espacios_de_trabajo: 8, formato_reloj: "HH:mm",
                 izquierda: ["workspaces", "ventana"], centro: ["reloj"], derecha: ["bandeja", "audio", "bateria", "sesion"] },
        lanzador: { max_resultados: 8, mostrar_iconos: true },
        notificaciones: { posicion: "arriba-derecha", duracion: 5 },
        plugins: { activos: [] }
    })
    readonly property var plugins: datos.plugins ?? []

    // Atajos de uso frecuente
    readonly property int redondeo: config.apariencia.redondeo
    readonly property string fuente: config.apariencia.fuente
    readonly property int tamano: Math.round(config.apariencia.tamano_fuente * 1.3)
    readonly property int duracionAnim: config.apariencia.animaciones ? 200 : 0

    // Paneles: solo uno abierto a la vez.
    property bool lanzadorVisible: false
    property bool panelVisible: false
    property bool sesionVisible: false

    function alternar(nombre) {
        const abrir = !root[nombre + "Visible"];
        lanzadorVisible = false;
        panelVisible = false;
        sesionVisible = false;
        root[nombre + "Visible"] = abrir;
    }

    function cerrarTodo() {
        lanzadorVisible = false;
        panelVisible = false;
        sesionVisible = false;
    }

    function conAlfa(hex, alfa) {
        const c = Qt.darker(hex, 1.0);
        return Qt.rgba(c.r, c.g, c.b, alfa);
    }

    function ejecutar(comando) {
        Quickshell.execDetached(comando);
    }

    function plugin(nombre) {
        return plugins.find(p => p.nombre === nombre) ?? null;
    }

    function recargar() {
        archivo.reload();
    }

    FileView {
        id: archivo
        path: root.rutaRuntime
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            try {
                root.datos = JSON.parse(text());
            } catch (e) {
                console.warn("Kairo: runtime.json no es válido:", e);
            }
        }
        onLoadFailed: console.info("Kairo: aún no hay runtime.json; ejecuta `kairo apply`")
    }
}

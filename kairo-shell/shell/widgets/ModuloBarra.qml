// Carga un módulo de la barra por su nombre (los de kairo.toml).
// Si el nombre no es un módulo integrado, busca un plugin activo con ese nombre.
import QtQuick
import qs.services

Loader {
    id: modulo
    required property string modelData
    readonly property string nombre: modelData
    readonly property var integrados: ({
        "workspaces": cWorkspaces,
        "ventana": cVentana,
        "reloj": cReloj,
        "bandeja": cBandeja,
        "audio": cAudio,
        "bateria": cBateria,
        "red": cRed,
        "sesion": cSesion
    })
    readonly property var datosPlugin: integrados[nombre] ? null : Kairo.plugin(nombre)

    sourceComponent: integrados[nombre] ?? (datosPlugin ? cPlugin : null)
    visible: status === Loader.Ready

    Component.onCompleted: {
        if (!integrados[nombre] && !datosPlugin)
            console.warn("Kairo: módulo desconocido o plugin no activo:", nombre);
    }

    // Los plugins se cargan desde su archivo y reciben el objeto `kairo`.
    Component {
        id: cPlugin
        Loader {
            source: modulo.datosPlugin?.ruta ?? ""
            onLoaded: {
                if ("kairo" in item)
                    item.kairo = Kairo;
            }
            onStatusChanged: {
                if (status === Loader.Error)
                    console.warn("Kairo: error al cargar el plugin", modulo.nombre);
            }
        }
    }

    Component { id: cWorkspaces; Workspaces {} }
    Component { id: cVentana; VentanaActiva {} }
    Component { id: cReloj; Reloj {} }
    Component { id: cBandeja; Bandeja {} }
    Component { id: cAudio; Audio {} }
    Component { id: cBateria; Bateria {} }
    Component { id: cRed; Red {} }
    Component { id: cSesion; BotonIcono { icono: "power_settings_new"; onClic: Kairo.alternar("sesion") } }
}

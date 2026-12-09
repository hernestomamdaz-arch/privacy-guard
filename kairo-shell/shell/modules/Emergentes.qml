// Notificaciones emergentes (desaparecen solas tras `notificaciones.duracion`).
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Wayland
import qs.services
import qs.widgets

PanelWindow {
    id: ventana
    readonly property string posicion: Kairo.config.notificaciones.posicion

    visible: Notificaciones.emergentes.length > 0
    screen: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name) ?? null
    WlrLayershell.namespace: "kairo-notificaciones"
    WlrLayershell.layer: WlrLayer.Overlay
    exclusionMode: ExclusionMode.Normal
    anchors {
        top: !posicion.startsWith("abajo")
        bottom: posicion.startsWith("abajo")
        right: posicion.endsWith("derecha")
        left: posicion.endsWith("izquierda")
    }
    margins {
        top: 8
        bottom: 8
        right: 8
        left: 8
    }
    implicitWidth: 380
    implicitHeight: lista.implicitHeight
    color: "transparent"

    Column {
        id: lista
        width: parent.width
        spacing: 8

        Repeater {
            model: Notificaciones.emergentes

            TarjetaNotificacion {
                id: emergente
                required property var modelData
                width: lista.width
                notificacion: modelData
                color: Kairo.conAlfa(Kairo.colores.superficie, 0.97)

                // Aparición suave
                opacity: 0
                Component.onCompleted: opacity = 1
                Behavior on opacity { NumberAnimation { duration: Kairo.duracionAnim } }

                Timer {
                    // Las urgentes se quedan hasta que el usuario las cierre.
                    running: !emergente.urgente && !raton.containsMouse
                    interval: (emergente.modelData.expireTimeout > 0 ? emergente.modelData.expireTimeout : Kairo.config.notificaciones.duracion * 1000)
                    onTriggered: Notificaciones.ocultar(emergente.modelData)
                }

                MouseArea {
                    id: raton
                    anchors.fill: parent
                    hoverEnabled: true
                    acceptedButtons: Qt.NoButton
                }
            }
        }
    }
}

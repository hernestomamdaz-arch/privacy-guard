import QtQuick
import Quickshell.Hyprland
import qs.services

Row {
    spacing: 6

    Repeater {
        model: Kairo.config.barra.espacios_de_trabajo

        Rectangle {
            id: punto
            required property int index
            readonly property int numero: index + 1
            readonly property bool activo: Hyprland.focusedMonitor?.activeWorkspace?.id === numero
            readonly property bool ocupado: Hyprland.workspaces.values.some(w => w.id === numero)

            anchors.verticalCenter: parent.verticalCenter
            width: activo ? 28 : 10
            height: 10
            radius: 5
            color: activo ? Kairo.colores.primario : (ocupado ? Kairo.colores.texto_suave : Kairo.colores.borde)
            Behavior on width { NumberAnimation { duration: Kairo.duracionAnim; easing.type: Easing.OutCubic } }
            Behavior on color { ColorAnimation { duration: Kairo.duracionAnim } }

            MouseArea {
                anchors.fill: parent
                anchors.margins: -4
                cursorShape: Qt.PointingHandCursor
                onClicked: Hyprland.dispatch("workspace " + punto.numero)
            }
        }
    }

    // Rueda del ratón sobre los puntos = cambiar de workspace
    WheelHandler {
        onWheel: e => Hyprland.dispatch(e.angleDelta.y > 0 ? "workspace e-1" : "workspace e+1")
    }
}

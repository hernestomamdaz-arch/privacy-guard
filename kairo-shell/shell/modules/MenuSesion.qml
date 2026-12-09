// Menú de sesión (SUPER + ESC): bloquear, suspender, salir, reiniciar, apagar.
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Wayland
import qs.services
import qs.widgets

PanelWindow {
    id: menu

    visible: Kairo.sesionVisible
    screen: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name) ?? null
    WlrLayershell.namespace: "kairo-sesion"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
    exclusionMode: ExclusionMode.Ignore
    anchors {
        top: true
        bottom: true
        left: true
        right: true
    }
    color: Kairo.conAlfa(Kairo.colores.fondo, 0.6)

    readonly property var acciones: [
        { icono: "lock", texto: "Bloquear", cmd: ["sh", "-c", "hyprlock || loginctl lock-session"] },
        { icono: "bedtime", texto: "Suspender", cmd: ["systemctl", "suspend"] },
        { icono: "logout", texto: "Salir", cmd: ["hyprctl", "dispatch", "exit"] },
        { icono: "restart_alt", texto: "Reiniciar", cmd: ["systemctl", "reboot"] },
        { icono: "power_settings_new", texto: "Apagar", cmd: ["systemctl", "poweroff"] }
    ]
    property int seleccion: 0

    onVisibleChanged: if (visible) { seleccion = 0; fila.forceActiveFocus(); }

    function ejecutar(i) {
        Kairo.sesionVisible = false;
        Kairo.ejecutar(acciones[i].cmd);
    }

    MouseArea {
        anchors.fill: parent
        onClicked: Kairo.sesionVisible = false
    }

    Row {
        id: fila
        anchors.centerIn: parent
        spacing: 18
        focus: true
        Keys.onEscapePressed: Kairo.sesionVisible = false
        Keys.onLeftPressed: menu.seleccion = (menu.seleccion + menu.acciones.length - 1) % menu.acciones.length
        Keys.onRightPressed: menu.seleccion = (menu.seleccion + 1) % menu.acciones.length
        Keys.onReturnPressed: menu.ejecutar(menu.seleccion)

        Repeater {
            model: menu.acciones

            Rectangle {
                id: opcion
                required property var modelData
                required property int index
                readonly property bool elegida: menu.seleccion === index

                width: 120
                height: 130
                radius: Kairo.redondeo + 6
                color: elegida ? Kairo.colores.primario : Kairo.colores.superficie
                scale: elegida ? 1.06 : 1.0
                Behavior on scale { NumberAnimation { duration: Kairo.duracionAnim } }
                Behavior on color { ColorAnimation { duration: Kairo.duracionAnim } }

                Column {
                    anchors.centerIn: parent
                    spacing: 10
                    Icono {
                        anchors.horizontalCenter: parent.horizontalCenter
                        nombre: opcion.modelData.icono
                        tamano: 42
                        color: opcion.elegida ? Kairo.colores.sobre_primario : Kairo.colores.texto
                    }
                    Texto {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: opcion.modelData.texto
                        color: opcion.elegida ? Kairo.colores.sobre_primario : Kairo.colores.texto
                    }
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onEntered: menu.seleccion = opcion.index
                    onClicked: menu.ejecutar(opcion.index)
                }
            }
        }
    }
}

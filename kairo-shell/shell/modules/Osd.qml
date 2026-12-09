// Indicador en pantalla al cambiar el volumen.
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Services.Pipewire
import Quickshell.Wayland
import qs.services
import qs.widgets

PanelWindow {
    id: osd
    readonly property var salida: Pipewire.defaultAudioSink
    readonly property real volumen: salida?.audio?.volume ?? 0
    readonly property bool silenciado: salida?.audio?.muted ?? false
    property bool mostrar: false
    property bool listo: false   // evita mostrarlo al arrancar

    visible: mostrar
    screen: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name) ?? null
    WlrLayershell.namespace: "kairo-osd"
    WlrLayershell.layer: WlrLayer.Overlay
    exclusionMode: ExclusionMode.Ignore
    anchors.bottom: true
    margins.bottom: 80
    implicitWidth: 300
    implicitHeight: 56
    color: "transparent"

    PwObjectTracker { objects: [osd.salida] }

    function aparecer() {
        if (!listo) return;
        mostrar = true;
        temporizador.restart();
    }

    onVolumenChanged: aparecer()
    onSilenciadoChanged: aparecer()
    Component.onCompleted: Qt.callLater(() => listo = true)

    Timer {
        id: temporizador
        interval: 1500
        onTriggered: osd.mostrar = false
    }

    Rectangle {
        anchors.fill: parent
        radius: height / 2
        color: Kairo.conAlfa(Kairo.colores.fondo, 0.95)
        border.color: Kairo.colores.borde

        Row {
            anchors.fill: parent
            anchors.margins: 14
            spacing: 12
            Icono {
                anchors.verticalCenter: parent.verticalCenter
                nombre: osd.silenciado ? "volume_off" : "volume_up"
                color: Kairo.colores.primario
                tamano: 22
            }
            Rectangle {
                anchors.verticalCenter: parent.verticalCenter
                width: parent.width - 90
                height: 8
                radius: 4
                color: Kairo.colores.superficie_alta
                Rectangle {
                    width: parent.width * (osd.silenciado ? 0 : Math.min(1, osd.volumen))
                    height: parent.height
                    radius: 4
                    color: Kairo.colores.primario
                    Behavior on width { NumberAnimation { duration: 120 } }
                }
            }
            Texto {
                anchors.verticalCenter: parent.verticalCenter
                text: Math.round(osd.volumen * 100)
                font.weight: Font.DemiBold
            }
        }
    }
}

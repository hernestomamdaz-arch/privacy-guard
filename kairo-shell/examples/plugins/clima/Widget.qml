// Plugin de ejemplo: temperatura actual en la barra.
// Instalar:  cp -r examples/plugins/clima ~/.config/kairo/plugins/
//            kairo plugin activar clima
//            y añade "clima" a barra.derecha en kairo.toml
import QtQuick
import Quickshell.Io

Item {
    id: root
    property var kairo
    property string temperatura: "…"

    implicitWidth: fila.implicitWidth + 12
    implicitHeight: 24

    Row {
        id: fila
        anchors.centerIn: parent
        spacing: 4
        Text {
            text: "partly_cloudy_day"
            font.family: "Material Symbols Rounded"
            font.pixelSize: 16
            color: root.kairo ? root.kairo.colores.primario : "white"
        }
        Text {
            text: root.temperatura
            font.pixelSize: 13
            color: root.kairo ? root.kairo.colores.texto : "white"
        }
    }

    Process {
        id: consulta
        command: ["curl", "-s", "--max-time", "10", "https://wttr.in/?format=%t"]
        stdout: StdioCollector {
            onStreamFinished: root.temperatura = this.text.trim() || "?"
        }
    }

    Timer {
        interval: 30 * 60 * 1000   // cada 30 minutos
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: consulta.running = true
    }
}

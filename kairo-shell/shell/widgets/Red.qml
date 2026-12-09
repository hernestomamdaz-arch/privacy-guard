// Red Wi-Fi actual (usa nmcli de NetworkManager).
import QtQuick
import Quickshell.Io
import qs.services

Row {
    id: red
    property string ssid: ""
    spacing: 4

    Icono {
        anchors.verticalCenter: parent.verticalCenter
        nombre: red.ssid ? "wifi" : "wifi_off"
    }
    Texto {
        anchors.verticalCenter: parent.verticalCenter
        text: red.ssid
        color: Kairo.colores.texto_suave
        width: Math.min(implicitWidth, 120)
    }

    Process {
        id: consulta
        command: ["nmcli", "-t", "-f", "ACTIVE,SSID", "device", "wifi"]
        stdout: StdioCollector {
            onStreamFinished: {
                const linea = this.text.split("\n").find(l => l.startsWith("yes:") || l.startsWith("sí:"));
                red.ssid = linea ? linea.substring(linea.indexOf(":") + 1) : "";
            }
        }
    }

    Timer {
        interval: 10000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: consulta.running = true
    }
}

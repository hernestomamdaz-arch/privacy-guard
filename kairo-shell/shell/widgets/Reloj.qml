import QtQuick
import Quickshell
import qs.services

Rectangle {
    implicitWidth: etiqueta.implicitWidth + 20
    implicitHeight: 28
    radius: height / 2
    color: raton.containsMouse ? Kairo.colores.superficie_alta : "transparent"

    SystemClock {
        id: reloj
        precision: SystemClock.Minutes
    }

    Texto {
        id: etiqueta
        anchors.centerIn: parent
        text: Qt.formatDateTime(reloj.date, Kairo.config.barra.formato_reloj)
        font.weight: Font.DemiBold
    }

    MouseArea {
        id: raton
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: Kairo.alternar("panel")
    }
}

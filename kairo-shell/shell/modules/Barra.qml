// Barra superior (o inferior), una por monitor.
import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Wayland
import qs.services
import qs.widgets

Scope {
    Variants {
        model: Quickshell.screens

        PanelWindow {
            id: barra
            required property var modelData
            readonly property bool abajo: Kairo.config.barra.posicion === "abajo"

            screen: modelData
            WlrLayershell.namespace: "kairo-barra"
            anchors {
                top: !barra.abajo
                bottom: barra.abajo
                left: true
                right: true
            }
            implicitHeight: Kairo.config.barra.altura
            color: Kairo.conAlfa(Kairo.colores.fondo, Kairo.config.apariencia.opacidad)

            RowLayout {
                anchors.left: parent.left
                anchors.leftMargin: 12
                anchors.verticalCenter: parent.verticalCenter
                spacing: 12
                Repeater {
                    model: Kairo.config.barra.izquierda
                    ModuloBarra { Layout.alignment: Qt.AlignVCenter }
                }
            }

            RowLayout {
                anchors.centerIn: parent
                spacing: 12
                Repeater {
                    model: Kairo.config.barra.centro
                    ModuloBarra { Layout.alignment: Qt.AlignVCenter }
                }
            }

            RowLayout {
                anchors.right: parent.right
                anchors.rightMargin: 12
                anchors.verticalCenter: parent.verticalCenter
                spacing: 12
                Repeater {
                    model: Kairo.config.barra.derecha
                    ModuloBarra { Layout.alignment: Qt.AlignVCenter }
                }
            }
        }
    }
}

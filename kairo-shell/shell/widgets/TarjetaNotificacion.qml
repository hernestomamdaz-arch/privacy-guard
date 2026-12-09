// Una notificación (se usa en las emergentes y en el historial del panel).
import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Widgets
import qs.services

Rectangle {
    id: tarjeta
    property var notificacion
    readonly property bool urgente: notificacion?.urgency === 2

    implicitHeight: contenido.implicitHeight + 24
    radius: Kairo.redondeo
    color: Kairo.colores.superficie
    border.color: urgente ? Kairo.colores.error : "transparent"
    border.width: urgente ? 1 : 0

    RowLayout {
        id: contenido
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 12
        spacing: 12

        IconImage {
            Layout.alignment: Qt.AlignTop
            implicitSize: 36
            visible: source.toString() !== ""
            source: tarjeta.notificacion?.image || (tarjeta.notificacion?.appIcon ? Quickshell.iconPath(tarjeta.notificacion.appIcon, true) : "")
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 2
            Texto {
                Layout.fillWidth: true
                text: tarjeta.notificacion?.appName ?? ""
                color: Kairo.colores.texto_suave
                font.pixelSize: Kairo.tamano - 3
            }
            Texto {
                Layout.fillWidth: true
                text: tarjeta.notificacion?.summary ?? ""
                font.weight: Font.DemiBold
            }
            Texto {
                Layout.fillWidth: true
                visible: text !== ""
                text: tarjeta.notificacion?.body ?? ""
                color: Kairo.colores.texto_suave
                wrapMode: Text.Wrap
                maximumLineCount: 4
                textFormat: Text.PlainText
            }
            Flow {
                Layout.fillWidth: true
                Layout.topMargin: 6
                spacing: 6
                visible: (tarjeta.notificacion?.actions?.length ?? 0) > 0
                Repeater {
                    model: tarjeta.notificacion?.actions ?? []
                    Rectangle {
                        required property var modelData
                        implicitWidth: etiqueta.implicitWidth + 20
                        implicitHeight: 28
                        radius: 14
                        color: Kairo.colores.contenedor_primario
                        Texto { id: etiqueta; anchors.centerIn: parent; text: parent.modelData.text }
                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            onClicked: parent.modelData.invoke()
                        }
                    }
                }
            }
        }

        BotonIcono {
            Layout.alignment: Qt.AlignTop
            icono: "close"
            tamanoIcono: 16
            implicitWidth: 24
            implicitHeight: 24
            onClic: tarjeta.notificacion.dismiss()
        }
    }
}

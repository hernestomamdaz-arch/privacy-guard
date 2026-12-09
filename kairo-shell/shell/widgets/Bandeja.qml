// Bandeja del sistema (iconos de Discord, Steam, etc.)
import QtQuick
import Quickshell
import Quickshell.Services.SystemTray
import Quickshell.Widgets

Row {
    spacing: 4

    Repeater {
        model: SystemTray.items

        MouseArea {
            id: elemento
            required property SystemTrayItem modelData
            width: 22
            height: 22
            anchors.verticalCenter: parent.verticalCenter
            acceptedButtons: Qt.LeftButton | Qt.RightButton
            cursorShape: Qt.PointingHandCursor

            onClicked: e => {
                if (e.button === Qt.LeftButton && !modelData.onlyMenu) {
                    modelData.activate();
                } else if (modelData.hasMenu) {
                    const p = elemento.mapToItem(null, 0, elemento.height);
                    modelData.display(QsWindow.window, p.x, p.y);
                }
            }

            IconImage {
                anchors.fill: parent
                source: elemento.modelData.icon
            }
        }
    }
}

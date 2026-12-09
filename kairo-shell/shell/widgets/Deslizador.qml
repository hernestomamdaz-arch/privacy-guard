// Deslizador con icono (volumen, brillo…). `valor` va de 0 a 1.
import QtQuick
import qs.services

Item {
    id: raiz
    property string icono
    property real valor: 0
    signal movido(real v)

    implicitHeight: 40

    Rectangle {
        id: pista
        anchors.fill: parent
        radius: height / 2
        color: Kairo.colores.superficie

        Rectangle {
            width: Math.max(height, pista.width * Math.max(0, Math.min(1, raiz.valor)))
            height: parent.height
            radius: height / 2
            color: Kairo.colores.primario
            Behavior on width { NumberAnimation { duration: raton.pressed ? 0 : Kairo.duracionAnim } }
        }

        Icono {
            anchors.left: parent.left
            anchors.leftMargin: 12
            anchors.verticalCenter: parent.verticalCenter
            nombre: raiz.icono
            color: Kairo.colores.sobre_primario
        }

        MouseArea {
            id: raton
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            function mover(x) { raiz.movido(Math.max(0, Math.min(1, x / width))); }
            onPressed: e => mover(e.x)
            onPositionChanged: e => { if (pressed) mover(e.x); }
            onWheel: e => raiz.movido(Math.max(0, Math.min(1, raiz.valor + (e.angleDelta.y > 0 ? 0.05 : -0.05))))
        }
    }
}

// Botón redondo con icono y efecto al pasar el ratón.
import QtQuick
import qs.services

Rectangle {
    id: boton
    property string icono
    property real tamanoIcono: 18
    property bool activo: false
    signal clic
    signal clicDerecho
    signal rueda(int delta)

    implicitWidth: 30
    implicitHeight: 30
    radius: height / 2
    color: activo ? Kairo.colores.primario : (raton.containsMouse ? Kairo.colores.superficie_alta : "transparent")
    Behavior on color { ColorAnimation { duration: Kairo.duracionAnim } }

    Icono {
        anchors.centerIn: parent
        nombre: boton.icono
        tamano: boton.tamanoIcono
        color: boton.activo ? Kairo.colores.sobre_primario : Kairo.colores.texto
    }

    MouseArea {
        id: raton
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        onClicked: e => e.button === Qt.RightButton ? boton.clicDerecho() : boton.clic()
        onWheel: e => boton.rueda(e.angleDelta.y)
    }
}

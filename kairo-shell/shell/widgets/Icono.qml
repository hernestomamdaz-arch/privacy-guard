// Icono de la fuente Material Symbols Rounded.
// Lista de nombres: https://fonts.google.com/icons
import QtQuick
import qs.services

Text {
    property string nombre
    property real tamano: 18

    text: nombre
    font.family: "Material Symbols Rounded"
    font.pixelSize: tamano
    color: Kairo.colores.texto
    verticalAlignment: Text.AlignVCenter
    horizontalAlignment: Text.AlignHCenter
}

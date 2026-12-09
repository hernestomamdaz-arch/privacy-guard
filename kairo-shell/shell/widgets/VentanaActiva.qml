import QtQuick
import Quickshell.Wayland
import qs.services

Texto {
    text: ToplevelManager.activeToplevel?.title ?? ""
    color: Kairo.colores.texto_suave
    width: Math.min(implicitWidth, 320)
}

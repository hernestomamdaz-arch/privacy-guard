// Batería (se oculta sola en equipos de sobremesa).
import QtQuick
import Quickshell.Services.UPower
import qs.services

Row {
    id: bateria
    readonly property var dispositivo: UPower.displayDevice
    readonly property real nivel: dispositivo?.percentage ?? 0
    readonly property bool cargando: dispositivo?.state === UPowerDeviceState.Charging

    visible: dispositivo?.isLaptopBattery ?? false
    spacing: 2

    Icono {
        anchors.verticalCenter: parent.verticalCenter
        nombre: bateria.cargando ? "battery_charging_full"
              : bateria.nivel > 0.9 ? "battery_full"
              : bateria.nivel > 0.6 ? "battery_5_bar"
              : bateria.nivel > 0.3 ? "battery_3_bar"
              : bateria.nivel > 0.15 ? "battery_1_bar" : "battery_alert"
        color: bateria.nivel <= 0.15 && !bateria.cargando ? Kairo.colores.error : Kairo.colores.texto
    }

    Texto {
        anchors.verticalCenter: parent.verticalCenter
        text: Math.round(bateria.nivel * 100) + "%"
        color: Kairo.colores.texto_suave
    }
}

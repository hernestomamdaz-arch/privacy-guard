// Panel lateral (SUPER + A): reloj, controles rápidos, música,
// notificaciones y plugins de tipo "panel".
import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io
import Quickshell.Services.Mpris
import Quickshell.Services.Pipewire
import Quickshell.Wayland
import qs.services
import qs.widgets

PanelWindow {
    id: panel

    visible: Kairo.panelVisible
    screen: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name) ?? null
    WlrLayershell.namespace: "kairo-panel"
    WlrLayershell.layer: WlrLayer.Top
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand
    exclusionMode: ExclusionMode.Normal
    anchors {
        top: true
        right: true
        bottom: true
    }
    margins {
        top: 8
        right: 8
        bottom: 8
    }
    implicitWidth: 400
    color: "transparent"

    readonly property var salida: Pipewire.defaultAudioSink
    readonly property var reproductor: Mpris.players.values.find(p => p.isPlaying) ?? Mpris.players.values[0] ?? null
    property bool wifiActivo: true
    property real brillo: 0.5

    PwObjectTracker { objects: [panel.salida] }

    SystemClock { id: reloj; precision: SystemClock.Minutes }

    // Estado del Wi-Fi y el brillo (se consulta al abrir el panel)
    Process {
        id: leerWifi
        command: ["nmcli", "radio", "wifi"]
        stdout: StdioCollector { onStreamFinished: panel.wifiActivo = this.text.trim() === "enabled" }
    }
    Process {
        id: leerBrillo
        command: ["sh", "-c", "echo $(brightnessctl get) $(brightnessctl max)"]
        stdout: StdioCollector {
            onStreamFinished: {
                const [v, m] = this.text.trim().split(" ").map(Number);
                if (m > 0) panel.brillo = v / m;
            }
        }
    }
    onVisibleChanged: if (visible) { leerWifi.running = true; leerBrillo.running = true; }

    Rectangle {
        anchors.fill: parent
        radius: Kairo.redondeo + 6
        color: Kairo.conAlfa(Kairo.colores.fondo, Math.max(Kairo.config.apariencia.opacidad, 0.95))
        border.color: Kairo.colores.borde
        border.width: 1
        focus: true
        Keys.onEscapePressed: Kairo.panelVisible = false

        Flickable {
            anchors.fill: parent
            anchors.margins: 18
            contentHeight: contenido.implicitHeight
            clip: true

            ColumnLayout {
                id: contenido
                width: parent.width
                spacing: 16

                // ── Saludo y hora
                Column {
                    Layout.fillWidth: true
                    Texto {
                        text: Qt.formatDateTime(reloj.date, "HH:mm")
                        font.pixelSize: 52
                        font.weight: Font.Bold
                        color: Kairo.colores.primario
                    }
                    Texto {
                        text: Qt.formatDateTime(reloj.date, "dddd, d 'de' MMMM")
                        color: Kairo.colores.texto_suave
                    }
                }

                // ── Controles rápidos
                GridLayout {
                    Layout.fillWidth: true
                    columns: 4
                    columnSpacing: 10
                    BotonIcono {
                        Layout.fillWidth: true; implicitHeight: 48; radius: Kairo.redondeo
                        icono: panel.wifiActivo ? "wifi" : "wifi_off"
                        activo: panel.wifiActivo
                        onClic: {
                            Kairo.ejecutar(["nmcli", "radio", "wifi", panel.wifiActivo ? "off" : "on"]);
                            panel.wifiActivo = !panel.wifiActivo;
                        }
                    }
                    BotonIcono {
                        Layout.fillWidth: true; implicitHeight: 48; radius: Kairo.redondeo
                        icono: "bluetooth"
                        onClic: Kairo.ejecutar(["sh", "-c", "bluetoothctl show | grep -q 'Powered: yes' && bluetoothctl power off || bluetoothctl power on"])
                    }
                    BotonIcono {
                        Layout.fillWidth: true; implicitHeight: 48; radius: Kairo.redondeo
                        icono: Notificaciones.noMolestar ? "notifications_off" : "notifications"
                        activo: Notificaciones.noMolestar
                        onClic: Notificaciones.noMolestar = !Notificaciones.noMolestar
                    }
                    BotonIcono {
                        Layout.fillWidth: true; implicitHeight: 48; radius: Kairo.redondeo
                        icono: "settings"
                        onClic: { Kairo.ejecutar(["kairo-settings"]); Kairo.panelVisible = false; }
                    }
                }

                // ── Deslizadores
                Deslizador {
                    Layout.fillWidth: true
                    icono: "volume_up"
                    valor: panel.salida?.audio?.volume ?? 0
                    onMovido: v => { if (panel.salida) panel.salida.audio.volume = v; }
                }
                Deslizador {
                    Layout.fillWidth: true
                    icono: "light_mode"
                    valor: panel.brillo
                    onMovido: v => {
                        panel.brillo = v;
                        Kairo.ejecutar(["brightnessctl", "set", Math.max(1, Math.round(v * 100)) + "%"]);
                    }
                }

                // ── Música (cualquier reproductor compatible con MPRIS)
                Rectangle {
                    visible: panel.reproductor !== null
                    Layout.fillWidth: true
                    implicitHeight: 92
                    radius: Kairo.redondeo
                    color: Kairo.colores.superficie

                    Row {
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 12
                        Rectangle {
                            width: 68; height: 68; radius: Kairo.redondeo - 4
                            color: Kairo.colores.contenedor_primario
                            clip: true
                            Image {
                                anchors.fill: parent
                                source: panel.reproductor?.trackArtUrl ?? ""
                                fillMode: Image.PreserveAspectCrop
                            }
                        }
                        Column {
                            width: parent.width - 80
                            anchors.verticalCenter: parent.verticalCenter
                            Texto { width: parent.width; text: panel.reproductor?.trackTitle || "Sin título"; font.weight: Font.DemiBold }
                            Texto { width: parent.width; text: panel.reproductor?.trackArtist ?? ""; color: Kairo.colores.texto_suave }
                            Row {
                                spacing: 4
                                BotonIcono { icono: "skip_previous"; onClic: panel.reproductor.previous() }
                                BotonIcono {
                                    icono: panel.reproductor?.isPlaying ? "pause" : "play_arrow"
                                    activo: true
                                    onClic: panel.reproductor.togglePlaying()
                                }
                                BotonIcono { icono: "skip_next"; onClic: panel.reproductor.next() }
                            }
                        }
                    }
                }

                // ── Plugins de tipo "panel"
                Repeater {
                    model: Kairo.plugins.filter(p => p.lugar === "panel")
                    Loader {
                        required property var modelData
                        Layout.fillWidth: true
                        source: modelData.ruta
                        onLoaded: if ("kairo" in item) item.kairo = Kairo
                    }
                }

                // ── Notificaciones
                RowLayout {
                    Layout.fillWidth: true
                    Texto { text: "Notificaciones"; font.weight: Font.DemiBold; Layout.fillWidth: true }
                    BotonIcono {
                        visible: Notificaciones.historial.length > 0
                        icono: "clear_all"
                        onClic: Notificaciones.limpiar()
                    }
                }
                Texto {
                    visible: Notificaciones.historial.length === 0
                    text: "Todo al día ✨"
                    color: Kairo.colores.texto_suave
                }
                Repeater {
                    model: Notificaciones.historial
                    TarjetaNotificacion {
                        required property var modelData
                        Layout.fillWidth: true
                        notificacion: modelData
                    }
                }
            }
        }
    }
}

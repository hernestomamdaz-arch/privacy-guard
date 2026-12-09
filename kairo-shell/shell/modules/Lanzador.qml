// Lanzador de aplicaciones (SUPER + D).
//
//   texto      → busca aplicaciones
//   =2+2*3     → calculadora
//   >comando   → ejecuta un comando
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Wayland
import Quickshell.Widgets
import qs.services
import qs.widgets

PanelWindow {
    id: lanzador

    visible: Kairo.lanzadorVisible
    screen: Quickshell.screens.find(s => s.name === Hyprland.focusedMonitor?.name) ?? null
    WlrLayershell.namespace: "kairo-lanzador"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    implicitWidth: 600
    implicitHeight: caja.implicitHeight

    readonly property string consulta: entrada.text.trim()
    readonly property bool modoCalculo: consulta.startsWith("=")
    readonly property bool modoComando: consulta.startsWith(">")

    readonly property var resultados: {
        if (modoCalculo || modoComando) return [];
        const q = consulta.toLowerCase();
        const apps = DesktopEntries.applications.values.filter(a => !a.noDisplay);
        if (!q) return apps.slice().sort((a, b) => a.name.localeCompare(b.name)).slice(0, Kairo.config.lanzador.max_resultados);
        // Puntuación simple: empieza por > contiene en nombre > contiene en descripción/palabras clave
        const puntos = a => {
            const n = a.name.toLowerCase();
            if (n.startsWith(q)) return 3;
            if (n.includes(q)) return 2;
            const extra = ((a.genericName ?? "") + " " + (a.comment ?? "") + " " + (a.keywords ?? []).join(" ")).toLowerCase();
            return extra.includes(q) ? 1 : 0;
        };
        return apps.map(a => ({ app: a, p: puntos(a) }))
                   .filter(x => x.p > 0)
                   .sort((x, y) => y.p - x.p || x.app.name.localeCompare(y.app.name))
                   .slice(0, Kairo.config.lanzador.max_resultados)
                   .map(x => x.app);
    }

    readonly property string resultadoCalculo: {
        if (!modoCalculo) return "";
        const expr = consulta.substring(1).replace(/\^/g, "**").replace(/,/g, ".");
        if (!/^[0-9+\-*/().%\s*]*$/.test(expr) || !expr.trim()) return "";
        try {
            const r = Function("\"use strict\"; return (" + expr + ")")();
            return Number.isFinite(r) ? String(Math.round(r * 1e10) / 1e10) : "";
        } catch (e) {
            return "";
        }
    }

    function cerrar() {
        Kairo.lanzadorVisible = false;
    }

    function activar(indice) {
        if (modoComando) {
            const cmd = consulta.substring(1).trim();
            if (cmd) Kairo.ejecutar(["sh", "-c", cmd]);
        } else if (modoCalculo) {
            if (resultadoCalculo) Kairo.ejecutar(["wl-copy", resultadoCalculo]);
        } else if (resultados.length > 0) {
            resultados[Math.max(0, Math.min(indice, resultados.length - 1))].execute();
        }
        cerrar();
    }

    onVisibleChanged: {
        if (visible) {
            entrada.text = "";
            lista.currentIndex = 0;
            entrada.forceActiveFocus();
        }
    }

    Rectangle {
        id: caja
        width: parent.width
        implicitHeight: columna.implicitHeight + 24
        radius: Kairo.redondeo + 6
        color: Kairo.conAlfa(Kairo.colores.fondo, Math.max(Kairo.config.apariencia.opacidad, 0.95))
        border.color: Kairo.colores.borde
        border.width: 1

        Column {
            id: columna
            anchors.fill: parent
            anchors.margins: 12
            spacing: 8

            Rectangle {
                width: parent.width
                height: 46
                radius: Kairo.redondeo
                color: Kairo.colores.superficie

                Row {
                    anchors.fill: parent
                    anchors.leftMargin: 14
                    spacing: 10
                    Icono {
                        anchors.verticalCenter: parent.verticalCenter
                        nombre: lanzador.modoCalculo ? "calculate" : (lanzador.modoComando ? "terminal" : "search")
                        color: Kairo.colores.primario
                        tamano: 22
                    }
                    TextInput {
                        id: entrada
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width - 60
                        color: Kairo.colores.texto
                        font.family: Kairo.fuente
                        font.pixelSize: Kairo.tamano + 3
                        selectionColor: Kairo.colores.contenedor_primario
                        clip: true

                        Texto {
                            visible: !entrada.text
                            text: "Buscar apps…   (= calcular,  > comando)"
                            color: Kairo.colores.borde
                            font.pixelSize: entrada.font.pixelSize
                        }

                        onTextChanged: lista.currentIndex = 0
                        Keys.onEscapePressed: lanzador.cerrar()
                        Keys.onReturnPressed: lanzador.activar(lista.currentIndex)
                        Keys.onEnterPressed: lanzador.activar(lista.currentIndex)
                        Keys.onDownPressed: lista.incrementCurrentIndex()
                        Keys.onUpPressed: lista.decrementCurrentIndex()
                        Keys.onTabPressed: lista.incrementCurrentIndex()
                    }
                }
            }

            // Resultado de calculadora o vista previa del comando
            Texto {
                visible: lanzador.modoCalculo || lanzador.modoComando
                width: parent.width
                leftPadding: 14
                height: 40
                text: lanzador.modoCalculo
                      ? (lanzador.resultadoCalculo ? "= " + lanzador.resultadoCalculo + "   (Enter copia)" : "Escribe una operación, p. ej. =12*7")
                      : "Enter ejecuta: " + lanzador.consulta.substring(1)
                color: Kairo.colores.primario
                font.pixelSize: Kairo.tamano + 4
            }

            ListView {
                id: lista
                visible: count > 0
                width: parent.width
                height: Math.min(contentHeight, 8 * 48)
                model: lanzador.resultados
                clip: true
                spacing: 2
                highlightMoveDuration: Kairo.duracionAnim
                highlight: Rectangle {
                    radius: Kairo.redondeo
                    color: Kairo.colores.contenedor_primario
                }

                delegate: MouseArea {
                    id: fila
                    required property var modelData
                    required property int index
                    width: lista.width
                    height: 46
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onEntered: lista.currentIndex = index
                    onClicked: lanzador.activar(index)

                    Row {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        spacing: 12
                        IconImage {
                            visible: Kairo.config.lanzador.mostrar_iconos
                            anchors.verticalCenter: parent.verticalCenter
                            implicitSize: 30
                            source: Quickshell.iconPath(fila.modelData.icon, "application-x-executable")
                        }
                        Column {
                            anchors.verticalCenter: parent.verticalCenter
                            width: fila.width - 70
                            Texto { width: parent.width; text: fila.modelData.name; font.weight: Font.Medium }
                            Texto {
                                width: parent.width
                                visible: text !== ""
                                text: fila.modelData.comment || fila.modelData.genericName || ""
                                color: Kairo.colores.texto_suave
                                font.pixelSize: Kairo.tamano - 2
                            }
                        }
                    }
                }
            }

            Texto {
                visible: !lanzador.modoCalculo && !lanzador.modoComando && lista.count === 0
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                height: 40
                text: "Sin resultados para «" + lanzador.consulta + "»"
                color: Kairo.colores.texto_suave
            }
        }
    }
}

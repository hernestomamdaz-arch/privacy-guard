pragma Singleton

// Servidor de notificaciones: emergentes + historial para el panel.
import QtQuick
import Quickshell
import Quickshell.Services.Notifications

Singleton {
    id: root

    property var historial: []
    property var emergentes: []
    property bool noMolestar: false

    function ocultar(n) {
        emergentes = emergentes.filter(x => x !== n);
    }

    function quitar(n) {
        ocultar(n);
        historial = historial.filter(x => x !== n);
    }

    function limpiar() {
        for (const n of historial.slice())
            n.dismiss();
        historial = [];
        emergentes = [];
    }

    NotificationServer {
        actionsSupported: true
        imageSupported: true
        bodyMarkupSupported: false
        keepOnReload: false

        onNotification: n => {
            n.tracked = true;
            root.historial = [n, ...root.historial].slice(0, 50);
            if (!root.noMolestar)
                root.emergentes = [...root.emergentes, n];
            n.closed.connect(() => root.quitar(n));
        }
    }
}

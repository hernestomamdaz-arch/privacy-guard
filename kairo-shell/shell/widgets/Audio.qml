// Volumen: clic = silenciar, rueda = subir/bajar.
import QtQuick
import Quickshell.Services.Pipewire
import qs.services

Row {
    id: audio
    readonly property var salida: Pipewire.defaultAudioSink
    readonly property real volumen: salida?.audio?.volume ?? 0
    readonly property bool silenciado: salida?.audio?.muted ?? false

    spacing: 2

    PwObjectTracker { objects: [audio.salida] }

    BotonIcono {
        icono: audio.silenciado ? "volume_off" : (audio.volumen > 0.5 ? "volume_up" : (audio.volumen > 0 ? "volume_down" : "volume_mute"))
        onClic: if (audio.salida) audio.salida.audio.muted = !audio.silenciado
        onRueda: delta => {
            if (!audio.salida) return;
            const nuevo = audio.volumen + (delta > 0 ? 0.05 : -0.05);
            audio.salida.audio.volume = Math.max(0, Math.min(1, nuevo));
        }
    }

    Texto {
        anchors.verticalCenter: parent.verticalCenter
        text: Math.round(audio.volumen * 100) + "%"
        color: Kairo.colores.texto_suave
    }
}

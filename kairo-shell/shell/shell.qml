//@ pragma UseQApplication
// Kairo Shell — punto de entrada de la interfaz (Quickshell).
// Se instala en ~/.config/quickshell/kairo y se arranca con `kairo start`.
import Quickshell
import Quickshell.Io
import qs.services
import qs.modules

ShellRoot {
    Barra {}
    Lanzador {}
    Panel {}
    MenuSesion {}
    Emergentes {}
    Osd {}

    // `kairo toggle <nombre>` llama a estas funciones por IPC.
    IpcHandler {
        target: "lanzador"
        function toggle(): void { Kairo.alternar("lanzador"); }
    }
    IpcHandler {
        target: "panel"
        function toggle(): void { Kairo.alternar("panel"); }
    }
    IpcHandler {
        target: "sesion"
        function toggle(): void { Kairo.alternar("sesion"); }
    }
    IpcHandler {
        target: "kairo"
        function recargar(): void { Kairo.recargar(); }
    }
}

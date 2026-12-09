#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
#  Instalador de Kairo Shell
#
#  Uso:
#    ./install.sh                    instala dependencias, compila e instala
#    ./install.sh --sin-dependencias solo compila e instala (ya tienes todo)
#    ./install.sh --desinstalar      quita Kairo (tu configuración se conserva)
#
#  Todo se instala en tu usuario (~/.local), sin tocar el sistema,
#  salvo los paquetes de dependencias (que piden contraseña de sudo).
# ─────────────────────────────────────────────────────────────
set -euo pipefail

REPO_URL="${KAIRO_REPO:-https://github.com/TU-USUARIO/kairo-shell.git}"
BIN="$HOME/.local/bin"
LIB="$HOME/.local/lib/kairo"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
SHELL_DIR="$CONF/quickshell/kairo"

verde() { printf '\033[1;32m%s\033[0m\n' "$*"; }
azul()  { printf '\033[1;34m==> %s\033[0m\n' "$*"; }
aviso() { printf '\033[1;33m!! %s\033[0m\n' "$*"; }
fallo() { printf '\033[1;31mxx %s\033[0m\n' "$*" >&2; exit 1; }

DEPS=1
for arg in "$@"; do
  case "$arg" in
    --sin-dependencias) DEPS=0 ;;
    --desinstalar)      MODO=desinstalar ;;
    -h|--help)          sed -n '2,12p' "$0"; exit 0 ;;
    *)                  fallo "opción desconocida: $arg (usa --help)" ;;
  esac
done

# ── Desinstalar ───────────────────────────────────────────────
if [[ "${MODO:-}" == desinstalar ]]; then
  azul "Desinstalando Kairo Shell"
  rm -f  "$BIN/kairo" "$BIN/kairo-settings" "$DATA/applications/kairo-settings.desktop"
  rm -rf "${LIB:?}" "${SHELL_DIR:?}"
  if [[ -f "$CONF/hypr/hyprland.conf" ]]; then
    sed -i '/^# Kairo Shell$/d; \|^source = ~/.config/hypr/kairo.conf$|d' "$CONF/hypr/hyprland.conf"
  fi
  rm -f "$CONF/hypr/kairo.conf"
  verde "Kairo se ha quitado. Tu configuración sigue en $CONF/kairo (bórrala si quieres)."
  exit 0
fi

# ── Si se ejecuta con curl | bash, descarga el código primero ──
ORIGEN="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [[ ! -f "$ORIGEN/core/Cargo.toml" ]]; then
  command -v git >/dev/null || fallo "necesitas git para descargar Kairo"
  ORIGEN="$(mktemp -d)/kairo-shell"
  azul "Descargando Kairo en $ORIGEN"
  git clone --depth 1 "$REPO_URL" "$ORIGEN"
fi
cd "$ORIGEN"

# ── Dependencias ──────────────────────────────────────────────
instalar_aur() {
  local helper=""
  for h in paru yay; do command -v "$h" >/dev/null && helper="$h" && break; done
  if [[ -z "$helper" ]]; then
    aviso "No hay ayudante de AUR (paru/yay). Instala a mano: $*"
    return 0
  fi
  "$helper" -S --needed --noconfirm "$@"
}

if [[ "$DEPS" == 1 ]]; then
  azul "Instalando dependencias"
  if command -v pacman >/dev/null; then
    sudo pacman -S --needed --noconfirm \
      hyprland rust cmake gcc git dotnet-sdk-8.0 \
      pipewire wireplumber brightnessctl libnotify networkmanager wl-clipboard \
      swww hyprlock ttf-inter
    instalar_aur quickshell ttf-material-symbols-variable-git
  elif command -v dnf >/dev/null; then
    sudo dnf copr enable -y errornointernet/quickshell || true
    sudo dnf install -y hyprland quickshell rust cargo cmake gcc-c++ git dotnet-sdk-8.0 \
      pipewire wireplumber brightnessctl libnotify NetworkManager wl-clipboard \
      hyprlock google-material-symbols-fonts rsms-inter-fonts || \
      aviso "Algún paquete no se encontró; revisa la lista con: kairo doctor"
  else
    aviso "Tu distribución no está soportada automáticamente."
    aviso "Instala Hyprland, Quickshell, Rust, CMake, g++ y .NET 8, y ejecuta: ./install.sh --sin-dependencias"
    exit 1
  fi
fi

command -v cargo  >/dev/null || fallo "falta Rust (cargo). Instálalo o ejecuta sin --sin-dependencias"
command -v dotnet >/dev/null || aviso "falta .NET 8: se instalará todo menos la app Kairo Ajustes"

# ── Compilar ──────────────────────────────────────────────────
azul "Compilando el núcleo (Rust + C++)"
cargo build --release --manifest-path core/Cargo.toml

if command -v dotnet >/dev/null; then
  azul "Compilando Kairo Ajustes (C#)"
  dotnet publish settings/KairoSettings.csproj -c Release -o "$ORIGEN/build/settings" --nologo -v quiet
fi

# ── Instalar ──────────────────────────────────────────────────
azul "Instalando en tu usuario"
mkdir -p "$BIN" "$LIB" "$DATA/kairo" "$DATA/applications" "$(dirname "$SHELL_DIR")"
install -m 755 core/target/release/kairo "$BIN/kairo"

if [[ -d "$SHELL_DIR" && ! -f "$SHELL_DIR/.kairo" ]]; then
  aviso "Ya había algo en $SHELL_DIR; se guarda como $SHELL_DIR.antes-de-kairo"
  mv "$SHELL_DIR" "$SHELL_DIR.antes-de-kairo.$(date +%s)"
fi
rm -rf "${SHELL_DIR:?}"
cp -r shell "$SHELL_DIR"
touch "$SHELL_DIR/.kairo"

cp store/catalog.json "$DATA/kairo/catalog.json"

if [[ -d build/settings ]]; then
  rm -rf "${LIB:?}/settings"
  cp -r build/settings "$LIB/settings"
  cp store/catalog.json "$LIB/settings/catalog.json"
  ln -sf "$LIB/settings/kairo-settings" "$BIN/kairo-settings"
  cat > "$DATA/applications/kairo-settings.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Kairo Ajustes
Comment=Configura tu escritorio Kairo Shell
Exec=$BIN/kairo-settings
Icon=preferences-desktop-theme
Categories=Settings;DesktopSettings;
Keywords=hyprland;tema;barra;fondo;kairo;
EOF
fi

case ":$PATH:" in
  *":$BIN:"*) ;;
  *) aviso "Añade $BIN a tu PATH (p. ej. en ~/.bashrc: export PATH=\"\$HOME/.local/bin:\$PATH\")" ;;
esac

azul "Configuración inicial"
"$BIN/kairo" init

echo
verde "✔ Kairo Shell instalado."
echo "  • Cierra sesión y entra en Hyprland: la barra aparecerá sola."
echo "  • SUPER+D lanzador · SUPER+A panel · SUPER+ESC sesión"
echo "  • Cambia todo de forma visual con la app «Kairo Ajustes»."
echo "  • ¿Algo no va? Ejecuta: kairo doctor"

#!/usr/bin/env bash
# Instala Privacy Guard: motor Rust (+ nativo C/C++) como servicio y la interfaz C#.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
APP_DIR="$HOME/.local/share/privacy_guard/app"

echo "========================================================"
echo "   🛡️ Instalador de Privacy Guard (Linux)"
echo "========================================================"

echo "[*] Instalando dependencias del sistema..."
if command -v apt &>/dev/null; then
    sudo apt update && sudo apt install -y gcc g++ curl libnotify-bin
elif command -v dnf &>/dev/null; then
    sudo dnf install -y gcc gcc-c++ curl libnotify
elif command -v pacman &>/dev/null; then
    sudo pacman -S --noconfirm --needed gcc curl libnotify
fi

if ! command -v cargo &>/dev/null; then
    echo "[*] Instalando Rust (rustup)..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
fi

echo "[*] Compilando el motor (Rust + C + C++)..."
cargo build --release --manifest-path "$PROJECT_DIR/engine/Cargo.toml"

echo "[*] Copiando archivos a $APP_DIR..."
mkdir -p "$APP_DIR"
install -m 755 "$PROJECT_DIR/engine/target/release/privacy_guard_engine" "$APP_DIR/"
rm -rf "$APP_DIR/yara_rules" && cp -r "$PROJECT_DIR/yara_rules" "$APP_DIR/"
[ -d "$PROJECT_DIR/data" ] && cp -r "$PROJECT_DIR/data" "$APP_DIR/"
cp "$PROJECT_DIR/logo.png" "$APP_DIR/"

echo "[*] Registrando servicio en segundo plano..."
mkdir -p "$HOME/.config/systemd/user"
cat > "$HOME/.config/systemd/user/privacy-guard.service" << UNIT
[Unit]
Description=Privacy Guard Endpoint Agent
After=default.target

[Service]
Type=simple
ExecStart=$APP_DIR/privacy_guard_engine
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
UNIT
systemctl --user daemon-reload
systemctl --user enable privacy-guard.service
systemctl --user restart privacy-guard.service

# Interfaz: C# (Avalonia) si hay .NET; si no, la interfaz Python de respaldo.
if command -v dotnet &>/dev/null; then
    echo "[*] Compilando la interfaz C#..."
    dotnet publish "$PROJECT_DIR/csharp_ui/csharp_ui/PrivacyGuardUI/PrivacyGuardUI.csproj" \
        -c Release -r linux-x64 --self-contained true -p:PublishSingleFile=true -o "$APP_DIR/ui"
    EXEC="$APP_DIR/ui/PrivacyGuardUI"
else
    echo "[!] .NET no encontrado: se usa la interfaz Python de respaldo."
    python3 -m venv "$PROJECT_DIR/.venv"
    "$PROJECT_DIR/.venv/bin/pip" install -q -r "$PROJECT_DIR/requirements.txt"
    EXEC="$PROJECT_DIR/.venv/bin/python $PROJECT_DIR/gui.py"
fi

mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/privacy-guard.desktop" << DESKTOP
[Desktop Entry]
Name=Privacy Guard
Comment=Panel de control de seguridad
Exec=$EXEC
Icon=$APP_DIR/logo.png
Terminal=false
Type=Application
Categories=System;Security;
StartupWMClass=PrivacyGuardUI
DESKTOP

echo ""
echo "✅ ¡Instalación completada!"
echo "👉 Busca 'Privacy Guard' en el menú de aplicaciones."

#!/usr/bin/env bash
# Instala la interfaz C# + el motor empaquetado en ~/.local/share/privacy_guard/app
set -euo pipefail

UI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$UI_DIR/../../.." && pwd)"
INSTALL_DIR="$HOME/.local/share/privacy_guard/app"

UI_BIN="$UI_DIR/bin/Release/net8.0/linux-x64/publish/PrivacyGuardUI"
ENGINE_BIN="$PROJECT_DIR/dist/privacy_guard_engine"

echo "📦 Instalando Privacy Guard..."

# 1. Compilar lo que falte
if [ ! -f "$UI_BIN" ]; then
    echo "[*] Compilando la interfaz (dotnet publish)..."
    (cd "$UI_DIR" && dotnet publish -c Release -r linux-x64 --self-contained true -p:PublishSingleFile=true)
fi
if [ ! -f "$ENGINE_BIN" ]; then
    echo "[*] Empaquetando el motor (pyinstaller)..."
    (cd "$PROJECT_DIR" && pyinstaller --noconfirm privacy_guard_engine.spec)
fi

# 2. Copiar ejecutables (la interfaz arranca sola el motor si esta a su lado)
mkdir -p "$INSTALL_DIR"
cp "$UI_BIN" "$INSTALL_DIR/PrivacyGuardUI"
cp "$ENGINE_BIN" "$INSTALL_DIR/privacy_guard_engine"
cp "$PROJECT_DIR/logo.png" "$INSTALL_DIR/logo.png"
chmod +x "$INSTALL_DIR/PrivacyGuardUI" "$INSTALL_DIR/privacy_guard_engine"

# 3. Icono del menu
mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/privacy-guard.desktop" << DESKTOP
[Desktop Entry]
Name=Privacy Guard
Comment=Endpoint Security Antivirus
Exec=$INSTALL_DIR/PrivacyGuardUI
Icon=$INSTALL_DIR/logo.png
Terminal=false
Type=Application
Categories=System;Security;
StartupWMClass=PrivacyGuardUI
DESKTOP
chmod +x "$HOME/.local/share/applications/privacy-guard.desktop"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true

echo "✅ ¡Instalación completada!"
echo "👉 Busca 'Privacy Guard' en el menú de aplicaciones de tu sistema."

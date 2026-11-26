#!/usr/bin/env bash

INSTALL_DIR="$HOME/.local/share/privacy_guard"
BIN_DIR="$HOME/.local/bin"

echo "📦 Instalando Privacy Guard..."

# 1. Crear carpetas
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# 2. Copiar los ejecutables (asegúrate de que las rutas sean correctas)
cp "/home/morel24d/privacy_firewall/csharp_ui/csharp_ui/PrivacyGuardUI/bin/Release/net8.0/linux-x64/publish/PrivacyGuardUI" "$INSTALL_DIR/PrivacyGuardUI"
cp "/home/morel24d/privacy_firewall/dist/privacy_guard_engine" "$INSTALL_DIR/privacy_guard_engine"

# 3. DAR PERMISOS DE EJECUCIÓN (¡La parte que faltaba!)
chmod +x "$INSTALL_DIR/PrivacyGuardUI"
chmod +x "$INSTALL_DIR/privacy_guard_engine"

# 4. Crear el archivo .desktop (Icono del menú)
mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/privacy-guard.desktop" << DESKTOP
[Desktop Entry]
Name=Privacy Guard
Comment=Endpoint Security Antivirus
Exec=$INSTALL_DIR/PrivacyGuardUI
Icon=$HOME/privacy_firewall/logo.png
Terminal=false
Type=Application
Categories=System;Security;
StartupWMClass=PrivacyGuardUI
DESKTOP

chmod +x "$HOME/.local/share/applications/privacy-guard.desktop"

# Actualizar la base de datos de aplicaciones (por si acaso)
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true

echo "✅ ¡Instalación completada!"
echo "👉 Busca 'Privacy Guard' en el menú de aplicaciones de tu sistema."

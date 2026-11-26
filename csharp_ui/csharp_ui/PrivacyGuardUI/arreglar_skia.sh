#!/usr/bin/env bash

echo "🔧 1. Preparando C# para compilar con sus librerías nativas..."
cd ~/privacy_firewall/csharp_ui/csharp_ui/PrivacyGuardUI

# Compilamos SIN PublishSingleFile para que las .so queden en la carpeta
dotnet publish -c Release -r linux-x64 --self-contained true

echo "📦 2. Instalando la carpeta completa en el sistema..."
INSTALL_DIR="$HOME/.local/share/privacy_guard"
rm -rf "$INSTALL_DIR"
mkdir -p "$INSTALL_DIR"

# Copiamos TODO el contenido de la carpeta publish (ejecutable + librerías)
cp -r "/home/morel24d/privacy_firewall/csharp_ui/csharp_ui/PrivacyGuardUI/bin/Release/net8.0/linux-x64/publish/"* "$INSTALL_DIR/"

# Copiamos el motor de Python
cp "/home/morel24d/privacy_firewall/dist/privacy_guard_engine" "$INSTALL_DIR/privacy_guard_engine"

# Dar permisos al ejecutable y al motor
chmod +x "$INSTALL_DIR/PrivacyGuardUI"
chmod +x "$INSTALL_DIR/privacy_guard_engine"

echo "🚀 3. Actualizando el lanzador del menú..."
cat > "$HOME/.local/share/applications/privacy-guard.desktop" << DESKTOP
[Desktop Entry]
Name=Privacy Guard
Comment=Endpoint Security Antivirus
Exec=$INSTALL_DIR/PrivacyGuardUI
Icon=$HOME/privacy_firewall/logo.png
Terminal=false
Type=Application
Categories=System;Security;
DESKTOP
chmod +x "$HOME/.local/share/applications/privacy-guard.desktop"

echo "✅ ¡TODO LISTO!"
echo "Ahora ejecuta esto para probar:"
echo "$INSTALL_DIR/PrivacyGuardUI"

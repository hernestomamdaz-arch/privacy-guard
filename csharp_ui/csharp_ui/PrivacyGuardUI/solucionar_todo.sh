#!/usr/bin/env bash

echo "🔧 1. Forzando renderizado por software para Hyprland..."
cd ~/privacy_firewall/csharp_ui/csharp_ui/PrivacyGuardUI

cat > Program.cs << 'PROGRAM_EOF'
using Avalonia;
using System;

namespace PrivacyGuardUI
{
    class Program
    {
        [STAThread]
        public static void Main(string[] args) => BuildAvaloniaApp()
            .StartWithClassicDesktopLifetime(args);

        public static AppBuilder BuildAvaloniaApp()
            => AppBuilder.Configure<App>()
                .UsePlatformDetect()
                .With(new X11PlatformOptions
                {
                    RenderingMode = new[] { X11RenderingMode.Software } // Evita crashes en Hyprland
                })
                .LogToTrace();
    }
}
PROGRAM_EOF

echo "📦 2. Recompilando la interfaz de C#..."
dotnet publish -c Release -r linux-x64 --self-contained true /p:PublishSingleFile=true -p:PublishTrimmed=true

echo "🐍 3. Recompilando el motor de Python (por si falló antes)..."
cd ~/privacy_firewall
source .venv/bin/activate
pyinstaller --onefile --name privacy_guard_engine api_server.py

echo "🚀 4. Instalando todo en el sistema..."
INSTALL_DIR="$HOME/.local/share/privacy_guard"
mkdir -p "$INSTALL_DIR"

# Copiar los binarios
cp "/home/morel24d/privacy_firewall/csharp_ui/csharp_ui/PrivacyGuardUI/bin/Release/net8.0/linux-x64/publish/PrivacyGuardUI" "$INSTALL_DIR/PrivacyGuardUI"
cp "/home/morel24d/privacy_firewall/dist/privacy_guard_engine" "$INSTALL_DIR/privacy_guard_engine"

# Dar permisos
chmod +x "$INSTALL_DIR/PrivacyGuardUI"
chmod +x "$INSTALL_DIR/privacy_guard_engine"

# Recrear el lanzador del menú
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

echo "✅ ¡TODO LISTO! Ahora intenta abrirlo desde el menú."
echo "Si sigue sin abrir, copia y pega el resultado de este comando:"
echo "$INSTALL_DIR/PrivacyGuardUI"

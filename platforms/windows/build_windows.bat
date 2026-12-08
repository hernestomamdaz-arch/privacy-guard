@echo off
echo [*] Instalando dependencias de compilacion...
pip install pyinstaller customtkinter yara-python watchdog psutil flask pillow send2trash

echo [*] Compilando Privacy Guard GUI...
pyinstaller --noconfirm --onedir --windowed --add-data "yara_rules;yara_rules" --add-data "data;data" --name "PrivacyGuard" gui.py

echo [*] Compilando el motor (API + proteccion)...
pyinstaller --noconfirm privacy_guard_engine.spec

echo [OK] Compilacion terminada. Busca la carpeta 'dist'.
pause

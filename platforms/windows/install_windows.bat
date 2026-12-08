@echo off
echo ========================================================
echo    Instalando Privacy Guard en Windows 10/11...
echo ========================================================

set "INSTALL_DIR=%LOCALAPPDATA%\PrivacyGuard"
echo [*] Instalando en %INSTALL_DIR%...
mkdir "%INSTALL_DIR%"
xcopy /E /I /Y "%~dp0PrivacyGuard" "%INSTALL_DIR%\PrivacyGuard"
copy /Y "%~dp0privacy_guard_engine.exe" "%INSTALL_DIR%\privacy_guard_engine.exe"
xcopy /E /I /Y "%~dp0PrivacyGuard\yara_rules" "%INSTALL_DIR%\yara_rules"

echo [*] Configurando inicio automatico...
schtasks /create /tn "PrivacyGuard_Engine" /tr "\"%INSTALL_DIR%\privacy_guard_engine.exe\"" /sc onlogon /rl highest /f

echo [*] Creando acceso directo...
powershell -Command "$WS = New-Object -ComObject WScript.Shell; $SC = $WS.CreateShortcut('%USERPROFILE%\Desktop\Privacy Guard.lnk'); $SC.TargetPath = '%INSTALL_DIR%\PrivacyGuard\PrivacyGuardUI.exe'; $SC.Save()"

start "" "%INSTALL_DIR%\privacy_guard_engine.exe"
start "" "%INSTALL_DIR%\PrivacyGuard\PrivacyGuardUI.exe"

echo.
echo [OK] Instalacion completada.
pause

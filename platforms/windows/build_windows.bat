@echo off
REM Compila Privacy Guard para Windows: motor Rust (+ C/C++) e interfaz C#.
REM Requisitos: Rust (rustup, con MSVC Build Tools) y .NET 8 SDK.
cd /d "%~dp0..\.."

echo [*] Compilando el motor (Rust + C + C++)...
cargo build --release --manifest-path engine\Cargo.toml || goto :error

echo [*] Compilando la interfaz C#...
dotnet publish csharp_ui\csharp_ui\PrivacyGuardUI\PrivacyGuardUI.csproj -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -o dist\PrivacyGuard || goto :error

copy /Y engine\target\release\privacy_guard_engine.exe dist\PrivacyGuard\ >nul
xcopy /E /I /Y yara_rules dist\PrivacyGuard\yara_rules >nul
copy /Y engine\target\release\privacy_guard_engine.exe dist\ >nul
copy /Y platforms\windows\install_windows.bat dist\ >nul

echo [OK] Listo: carpeta dist\ (ejecuta dist\install_windows.bat)
pause
exit /b 0

:error
echo [!] Error de compilacion.
pause
exit /b 1

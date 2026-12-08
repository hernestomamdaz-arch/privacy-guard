# -*- mode: python ; coding: utf-8 -*-
# Ejecutable unico del motor: API local + proteccion en tiempo real.
#   pyinstaller --noconfirm privacy_guard_engine.spec
import os

datas = [("yara_rules", "yara_rules"), ("plugins", "plugins")]
if os.path.isdir("data"):
    datas.append(("data", "data"))
binaries = []

a = Analysis(
    ['api_server.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=["endpoint.file_guardian", "endpoint.process_guardian"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["customtkinter", "tkinter", "PIL"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='privacy_guard_engine',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

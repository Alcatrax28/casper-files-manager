# -*- mode: python ; coding: utf-8 -*-
import os


a = Analysis(
    ['echo.py'],
    pathex=[],
    binaries=[],
    datas=[('echo.png', '.')],
    # Imports invisibles pour PyInstaller : faits dans des fonctions (Pillow, imagehash,
    # pillow-heif) ou par importlib (gui.app, chargé ainsi par main.py).
    hiddenimports=['PIL.Image', 'pillow_heif'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['cv2', 'imagehash'],   # Echo : F4 seul, sans visages
    noarchive=False,
    optimize=0,
)
exec(open(os.path.join(SPECPATH, 'gtk_prune.py')).read())   # thème GTK retiré (~60 Mo)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='echo-renaming-utility',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    icon='echo.png',   # .exe Windows (Pillow le convertit en .ico)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

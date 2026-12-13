# -*- mode: python ; coding: utf-8 -*-
import os


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('icon.png', '.'), ('models', 'models')],   # modèles de visages (F6)
    # Imports invisibles pour PyInstaller : faits dans des fonctions (Pillow, imagehash,
    # pillow-heif) ou par importlib (gui.app, chargé ainsi par main.py).
    hiddenimports=['gui.app', 'PIL.Image', 'imagehash', 'pillow_heif'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='casper-files-manager',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

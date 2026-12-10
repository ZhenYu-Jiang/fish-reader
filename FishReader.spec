# -*- mode: python ; coding: utf-8 -*-
import os

a = Analysis(
    ["main.py"],
    pathex=[os.path.dirname(os.path.abspath(SPECPATH))],
    binaries=[],
    datas=[
        ("sources", "sources"),
        ("assets", "assets"),
    ],
    hiddenimports=["lxml", "requests", "bs4"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    module_collection_mode={},
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="FishReader",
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
    contents_directory="_internal",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="FishReader",
)

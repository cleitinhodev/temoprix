# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for Temoprix (single-file, windowed .exe).
# Build:  pyinstaller packaging/temoprix.spec --noconfirm

from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).resolve().parent
SRC = ROOT / "src"

datas = [(str(SRC / "temoprix" / "resources"), "temoprix/resources")]
datas += collect_data_files("tzdata")          # IANA time zones (Windows has none)
hiddenimports = collect_submodules("tzdata") + collect_submodules("temoprix")

excludes = [
    "tkinter", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuickWidgets",
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebChannel",
    "PySide6.QtMultimedia", "PySide6.Qt3DCore", "PySide6.QtCharts", "PySide6.QtDataVisualization",
    "PySide6.QtPdf", "PySide6.QtSql", "PySide6.QtTest", "PySide6.QtNetwork", "PySide6.QtOpenGL",
    "PySide6.QtSvg", "PySide6.QtBluetooth", "PySide6.QtPositioning", "PySide6.QtSensors",
    "PySide6.QtSerialPort", "PySide6.QtDesigner", "PySide6.QtHelp", "PySide6.QtXml",
]

a = Analysis(
    [str(ROOT / "packaging" / "temoprix_launcher.py")],
    pathex=[str(SRC)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=excludes,
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Temoprix",
    debug=False,
    strip=False,
    upx=False,
    console=False,
    icon=str(SRC / "temoprix" / "resources" / "temoprix.ico"),
    version=str(ROOT / "packaging" / "version_info.txt"),
)

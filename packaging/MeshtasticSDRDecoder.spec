# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller folder build for the widgets-only desktop application."""

from pathlib import Path
import sys

from PyInstaller.building.datastruct import TOC


PROJECT_ROOT = Path(SPECPATH).resolve().parent
SITE_PACKAGES = Path(sys.prefix) / "Lib" / "site-packages"
PYTHON_LIB = SITE_PACKAGES / "PySide6"
RTLSDR_DLL = (
    SITE_PACKAGES
    / "pyrtlsdrlib"
    / "lib"
    / "librtlsdr_w64_static.dll"
)
QT_MODULES_USED = {"QtCore", "QtGui", "QtWidgets"}
UNUSED_QT_DLLS = {
    "qt6network.dll",
    "qt6opengl.dll",
    "qt6pdf.dll",
    "qt6qml.dll",
    "qt6qmlmeta.dll",
    "qt6qmlmodels.dll",
    "qt6qmlworkerscript.dll",
    "qt6quick.dll",
    "qt6svg.dll",
    "qt6virtualkeyboard.dll",
}
UNUSED_QT_PLUGINS = {
    "imageformats/qgif.dll",
    "imageformats/qicns.dll",
    "imageformats/qjpeg.dll",
    "generic/qtuiotouchplugin.dll",
    "iconengines/qsvgicon.dll",
    "imageformats/qpdf.dll",
    "imageformats/qsvg.dll",
    "imageformats/qtga.dll",
    "imageformats/qtiff.dll",
    "imageformats/qwbmp.dll",
    "imageformats/qwebp.dll",
    "platforminputcontexts/qtvirtualkeyboardplugin.dll",
    "platforms/qdirect2d.dll",
    "platforms/qminimal.dll",
    "platforms/qoffscreen.dll",
}

# PySide6's package initializer advertises every installed Qt binding to static
# analysis. This application only imports Core, Gui, and Widgets.
unused_qt_modules = [
    f"PySide6.{module_file.stem}"
    for module_file in PYTHON_LIB.glob("Qt*.pyd")
    if module_file.stem not in QT_MODULES_USED
]

if not RTLSDR_DLL.is_file():
    raise FileNotFoundError(f"Required RTL-SDR library not found: {RTLSDR_DLL}")

# This is a 64-bit Windows build. PyInstaller's collect_all would also bundle
# the Linux and macOS libraries and the 32-bit Windows DLL.
rtl_binaries = [(str(RTLSDR_DLL), "pyrtlsdrlib/lib")]

a = Analysis(
    [str(PROJECT_ROOT / "app.py")],
    pathex=[str(PROJECT_ROOT)],
    binaries=rtl_binaries,
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=unused_qt_modules,
    noarchive=False,
    optimize=0,
)

# PyInstaller's standard Qt hooks include some optional components even though
# the application only uses the Qt Widgets UI. Remove the software OpenGL
# renderer and optional libraries/plugins with no corresponding UI usage.
a.binaries = TOC(
    item
    for item in a.binaries
    if Path(item[0]).name.casefold() not in UNUSED_QT_DLLS | {"opengl32sw.dll"}
    and "pyside6/translations/"
    not in item[0].replace("\\", "/").casefold()
    and item[0].replace("\\", "/").casefold().split("pyside6/plugins/")[-1]
    not in UNUSED_QT_PLUGINS
)

# The application does not install QTranslator instances. Qt uses its built-in
# English source strings, so bundled .qm translations are not needed. Qt's
# hook classifies these files as binaries, but filter both TOCs for resilience.
a.datas = TOC(
    item
    for item in a.datas
    if "pyside6/translations/"
    not in item[0].replace("\\", "/").casefold()
    and "setuptools/_vendor/jaraco/text/lorem ipsum.txt"
    not in item[0].replace("\\", "/").casefold()
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="MeshtasticSDRDecoder",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="MeshtasticSDRDecoder",
)

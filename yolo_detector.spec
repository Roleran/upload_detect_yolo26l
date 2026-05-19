# -*- mode: python ; coding: utf-8 -*-
# Portable onedir build for Windows 10/11 (all DLLs beside exe).

from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_dynamic_libs

project_dir = Path(SPECPATH)
model_file = project_dir / "yolo26l.pt"

if not model_file.is_file():
    raise SystemExit(f"缺少模型文件: {model_file}")

datas = [(str(model_file), ".")]
binaries = []
hiddenimports = [
    "ultralytics",
    "ultralytics.nn",
    "ultralytics.nn.modules",
    "ultralytics.utils",
    "torch",
    "torchvision",
    "cv2",
    "numpy",
    "PIL",
    "PIL.Image",
    "PIL.ImageTk",
    "yaml",
    "requests",
    "matplotlib",
    "pandas",
    "scipy",
    "tqdm",
    "psutil",
    "lap",
]

# Bundle heavy deps explicitly (torch / cv2 / ultralytics).
for pkg in ("torch", "torchvision", "cv2", "ultralytics"):
    try:
        pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
        datas += pkg_datas
        binaries += pkg_binaries
        hiddenimports += pkg_hidden
    except Exception:
        pass

# Tcl/Tk for tkinter GUI.
datas += collect_data_files("tkinter")
binaries += collect_dynamic_libs("tkinter")

a = Analysis(
    [str(project_dir / "src" / "main.py")],
    pathex=[str(project_dir / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=list(dict.fromkeys(hiddenimports)),
    hookspath=[str(project_dir / "hooks")],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter.test", "PyQt6", "PyQt5", "PySide6", "PySide2"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="YOLO26Detector",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="YOLO26Detector",
)

"""Ensure bundled DLLs are discoverable in PyInstaller one-file mode."""

import os
import sys

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    base = sys._MEIPASS
    os.environ["PATH"] = base + os.pathsep + os.environ.get("PATH", "")
    for sub in ("torch/lib", "cv2", "numpy.libs", "scipy.libs"):
        folder = os.path.join(base, sub)
        if os.path.isdir(folder):
            os.environ["PATH"] = folder + os.pathsep + os.environ["PATH"]
            if hasattr(os, "add_dll_directory"):
                os.add_dll_directory(folder)
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(base)

# Collect Tcl/Tk runtime files required by tkinter on Windows.

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

datas = collect_data_files("tkinter")
binaries = collect_dynamic_libs("tkinter")

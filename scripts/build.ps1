# Build portable Windows app: dist\YOLO26Detector\ + zip package
$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

if (-not (Test-Path "yolo26l.pt")) {
    throw "请在项目根目录放置 yolo26l.pt"
}

function Find-Python {
    $candidates = @(
        $env:YOLO_APP_PYTHON,
        "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
        "C:\dlcv\python.exe",
        (Get-Command python -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source)
    ) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -Unique

    foreach ($py in $candidates) {
        & $py -c "import sys; print(sys.executable)" 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) { return $py }
    }
    throw "未找到可用 Python。请安装 Python 3.11+ 或设置 YOLO_APP_PYTHON"
}

$basePython = Find-Python
Write-Host "使用 Python: $basePython"

$venv = Join-Path $ProjectRoot ".venv"
if (-not (Test-Path $venv)) {
    & $basePython -m venv $venv
}
$python = Join-Path $venv "Scripts\python.exe"
$pip = Join-Path $venv "Scripts\pip.exe"

& $python -m pip install -U pip
& $pip install -r requirements.txt --upgrade

& $python -c "import tkinter; from PIL import ImageTk; import torch; from ultralytics import YOLO; print('deps ok')"

& $python -m PyInstaller --noconfirm --clean yolo_detector.spec

$distDir = Join-Path $ProjectRoot "dist\YOLO26Detector"
$zipPath = Join-Path $ProjectRoot "dist\YOLO26Detector-portable.zip"
& $python -c @"
import shutil
from pathlib import Path
root = Path(r'$distDir')
zip_base = Path(r'$zipPath').with_suffix('')
if zip_base.with_suffix('.zip').exists():
    zip_base.with_suffix('.zip').unlink()
shutil.make_archive(str(zip_base), 'zip', root)
print('zip ok')
"@

Write-Host ""
Write-Host "构建完成:"
Write-Host "  目录: $distDir"
Write-Host "  启动: $distDir\YOLO26Detector.exe"
Write-Host "  压缩包: $zipPath"
Write-Host ""
Write-Host "分发说明: 将整个 YOLO26Detector 文件夹(或 zip 解压后)复制到目标电脑即可。"

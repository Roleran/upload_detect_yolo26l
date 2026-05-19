# Build single-file exe + compressed zip: dist\YOLO26Detector.exe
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

Write-Host "正在打包单文件 exe（约 5~15 分钟）..."
& $python -m PyInstaller --noconfirm --clean yolo_detector.spec

$exePath = Join-Path $ProjectRoot "dist\YOLO26Detector.exe"
if (-not (Test-Path $exePath)) {
    throw "打包失败: 未找到 $exePath"
}

$zipPath = Join-Path $ProjectRoot "dist\YOLO26Detector.exe.zip"
& $python -c @"
import zipfile
from pathlib import Path

exe = Path(r'$exePath')
out = Path(r'$zipPath')
with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
    zf.write(exe, exe.name)
print(f'zip: {out} ({out.stat().st_size / 1024 / 1024:.1f} MB)')
"@

$exeMb = [math]::Round((Get-Item $exePath).Length / 1MB, 1)
$zipMb = [math]::Round((Get-Item $zipPath).Length / 1MB, 1)

Write-Host ""
Write-Host "构建完成:"
Write-Host "  单文件 exe : $exePath  ($exeMb MB)"
Write-Host "  压缩包     : $zipPath  ($zipMb MB)"
Write-Host ""
Write-Host "分发: 将 exe 或 zip 复制到目标 Win10/11 电脑即可。"
Write-Host "      若使用 zip，解压后双击 YOLO26Detector.exe 运行。"

# YOLO26 图片检测桌面程序

基于 **tkinter + Ultralytics YOLO26l** 的 Windows 离线检测工具，针对 Win10/Win11 打包，避免 PyQt DLL 兼容问题。

## 功能

- **上传图片**：png / jpg / jpeg / bmp / webp
- **清空**：清除图片与结果
- **检测**：使用 `yolo26l.pt` 检测并绘制框，右侧显示类别与置信度

## 模型文件

将 **yolo26l.pt** 放在项目根目录（与 `requirements.txt` 同级）。该文件体积较大，未纳入 Git，请自行准备或从 Ultralytics 获取对应权重后重命名为 `yolo26l.pt`。

**更换为自己训练的模型**：详见 [docs/MODEL_REPLACE.md](docs/MODEL_REPLACE.md)。

## 开发运行

```powershell
git clone https://github.com/Roleran/upload_detect_yolo26l.git
cd upload_detect_yolo26l
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src\main.py
```

## 打包（单文件 exe）

```powershell
.\scripts\build.ps1
```

产物：

| 路径 | 说明 |
|------|------|
| `dist\YOLO26Detector.exe` | **单个可执行文件**（模型与依赖已内嵌） |
| `dist\YOLO26Detector.exe.zip` | 压缩包，便于拷贝 |

**使用方式**：将 `YOLO26Detector.exe`（或解压 zip 后的 exe）复制到目标 Win10/11 电脑，双击运行。

> 因包含 PyTorch + YOLO，exe 约 350-400 MB，zip 约 330-380 MB。首次启动会解压到临时目录，需等待数十秒。

### 指定 Python（可选）

若自动检测失败，请安装 [python.org](https://www.python.org/downloads/) 官方版，并设置：

```powershell
$env:YOLO_APP_PYTHON = "C:\Path\To\python.exe"
.\scripts\build.ps1
```

**不要用 Anaconda + pip PyQt** 混装环境打包，易出现 DLL 加载失败。

## 常见问题

1. **QtWidgets DLL 错误**：已改用 tkinter，请用新脚本重新打包。
2. **目标电脑缺少 VC++ 运行库**：安装 [Microsoft Visual C++ 2015-2022 Redistributable (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe)。
3. **杀毒误报**：将 exe 或解压目录加入信任即可。

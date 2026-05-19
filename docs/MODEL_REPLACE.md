# 更换检测模型说明

本程序默认加载项目根目录下的 **`yolo26l.pt`**。若你使用 YOLO 自行训练了其他检测模型，可按以下方式替换，**无需修改代码**。

## 前提条件

| 项目 | 要求 |
|------|------|
| 文件格式 | Ultralytics 标准 `.pt` 权重（如 `yolo train` 得到的 `best.pt` / `last.pt`） |
| 任务类型 | **目标检测（detect）**；分割、分类、姿态等需改程序后才支持 |
| 文件名 | 必须重命名为 **`yolo26l.pt`**（程序写死了该名称） |

类别名称由模型自带，界面会自动显示，无需额外配置。

---

## 方式一：开发环境调试

适用于在本机用 `python src\main.py` 直接运行。

1. **备份** 原 `yolo26l.pt`（可选）
2. 将训练好的权重复制到项目根目录（与 `requirements.txt` 同级）
3. **重命名** 为 `yolo26l.pt`，覆盖原文件
4. 重新启动程序，上传图片并点击「检测」验证效果

```powershell
cd upload_detect_yolo26l
copy D:\train\runs\detect\exp\weights\best.pt .\yolo26l.pt
python src\main.py
```

---

## 方式二：已打包的单文件 exe

模型在打包时**内嵌进 exe**，仅替换旁边的文件**不会生效**。

1. 用新权重替换项目根目录的 `yolo26l.pt`（同样需此文件名）
2. 重新执行打包脚本：

   ```powershell
   .\scripts\build.ps1
   ```

3. 使用新生成的产物分发：
   - `dist\YOLO26Detector.exe`
   - 或 `dist\YOLO26Detector.exe.zip`

4. 将新 exe（或解压后的 exe）复制到目标电脑运行

---

## 推荐流程

1. 备份旧模型
2. 新权重复制到项目根并改名为 `yolo26l.pt`
3. `python src\main.py` 本地测几张图
4. 确认无误后执行 `.\scripts\build.ps1` 生成新 exe
5. 再拷贝到其他电脑

---

## 常见问题

**Q：可以用 `my_model.pt` 而不改名吗？**  
A：当前版本不行，必须叫 `yolo26l.pt`。若需保留多个模型名，需改代码（后续可扩展）。

**Q：YOLOv8 / YOLO11 训练的 pt 能用吗？**  
A：只要是 Ultralytics 检测任务的 `.pt`，一般可直接使用。

**Q：换模型后检测很慢？**  
A：与模型大小（n/s/m/l/x）、图片分辨率、是否 GPU 有关；本程序默认 CPU 推理。

**Q：Git 仓库里没有模型文件？**  
A：`yolo26l.pt` 体积大，已在 `.gitignore` 中忽略，请自行准备后放入项目根目录。

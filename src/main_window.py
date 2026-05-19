"""Main application window (tkinter, PyInstaller-friendly on Windows)."""

from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np
from PIL import Image, ImageTk

from detector import YoloDetector

UI_FONT = "Microsoft YaHei UI"
BTN_FONT = (UI_FONT, 18)
TITLE_FONT = (UI_FONT, 20)
RESULT_FONT = (UI_FONT, 22)
HINT_FONT = (UI_FONT, 28)
STATUS_FONT = (UI_FONT, 14)


def bgr_to_pil(image_bgr: np.ndarray, max_side: int = 1200) -> Image.Image:
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    if max(h, w) > max_side:
        scale = max_side / max(h, w)
        rgb = cv2.resize(rgb, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    return Image.fromarray(rgb)


class MainWindow:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("YOLO26 图片检测")
        self.root.geometry("1100x760")
        self.root.minsize(800, 600)

        self._source_bgr: np.ndarray | None = None
        self._photo: ImageTk.PhotoImage | None = None
        self._detector: YoloDetector | None = None
        self._detecting = False

        self._build_ui()
        self.root.after(100, self._init_detector)

    def _build_ui(self) -> None:
        style = ttk.Style()
        style.configure("TButton", font=BTN_FONT, padding=(16, 10))
        style.configure("Status.TLabel", font=STATUS_FONT)
        style.configure("Title.TLabel", font=TITLE_FONT)

        toolbar = ttk.Frame(self.root, padding=(12, 12, 12, 6))
        toolbar.pack(fill=tk.X)

        self.btn_upload = ttk.Button(toolbar, text="上传图片", command=self._on_upload)
        self.btn_clear = ttk.Button(toolbar, text="清空", command=self._on_clear)
        self.btn_detect = ttk.Button(toolbar, text="检测", command=self._on_detect, state=tk.DISABLED)

        self.btn_upload.pack(side=tk.LEFT, padx=(0, 8))
        self.btn_clear.pack(side=tk.LEFT, padx=(0, 8))
        self.btn_detect.pack(side=tk.LEFT)

        body = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        body.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 6))

        image_frame = ttk.Frame(body)
        self.canvas = tk.Canvas(image_frame, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self._canvas_text = self.canvas.create_text(
            200,
            200,
            text="请上传图片",
            fill="#aaaaaa",
            font=HINT_FONT,
        )
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        result_frame = ttk.Frame(body, width=320)
        ttk.Label(result_frame, text="检测结果", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 8))
        self.result_text = tk.Text(
            result_frame,
            wrap=tk.WORD,
            width=24,
            height=16,
            font=RESULT_FONT,
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

        body.add(image_frame, weight=4)
        body.add(result_frame, weight=1)

        self.status_var = tk.StringVar(value="就绪")
        status = ttk.Label(
            self.root,
            textvariable=self.status_var,
            anchor=tk.W,
            padding=(12, 0, 12, 12),
            style="Status.TLabel",
        )
        status.pack(fill=tk.X)

    def _init_detector(self) -> None:
        self.status_var.set("正在加载模型，首次可能较慢…")
        self.root.update_idletasks()

        def load() -> None:
            try:
                detector = YoloDetector()
                self.root.after(0, lambda: self._on_model_ready(detector))
            except Exception as exc:  # noqa: BLE001
                self.root.after(0, lambda: self._on_model_failed(str(exc)))

        threading.Thread(target=load, daemon=True).start()

    def _on_model_ready(self, detector: YoloDetector) -> None:
        self._detector = detector
        self.status_var.set("模型已加载，请上传图片")

    def _on_model_failed(self, message: str) -> None:
        self.status_var.set("模型加载失败")
        messagebox.showerror("错误", f"无法加载 YOLO 模型:\n{message}")

    def _on_canvas_resize(self, _event: tk.Event | None = None) -> None:
        if self._photo is not None:
            self._redraw_image()
        else:
            w = self.canvas.winfo_width()
            h = self.canvas.winfo_height()
            self.canvas.coords(self._canvas_text, w / 2, h / 2)

    def _redraw_image(self) -> None:
        if self._photo is None:
            return
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 1)
        h = max(self.canvas.winfo_height(), 1)
        self.canvas.create_image(w / 2, h / 2, image=self._photo, anchor=tk.CENTER)

    def _set_image(self, image_bgr: np.ndarray | None) -> None:
        self.canvas.delete("all")
        self._photo = None

        if image_bgr is None:
            self._canvas_text = self.canvas.create_text(
                200,
                200,
                text="请上传图片",
                fill="#aaaaaa",
                font=HINT_FONT,
            )
            self.btn_detect.config(state=tk.DISABLED)
            self._on_canvas_resize()
            return

        pil = bgr_to_pil(image_bgr)
        self._photo = ImageTk.PhotoImage(pil)
        self._redraw_image()
        self.btn_detect.config(state=tk.NORMAL if self._source_bgr is not None else tk.DISABLED)

    def _on_upload(self) -> None:
        path = filedialog.askopenfilename(
            title="选择图片",
            filetypes=[
                ("图片", "*.png *.jpg *.jpeg *.bmp *.webp"),
                ("所有文件", "*.*"),
            ],
        )
        if not path:
            return
        try:
            image = YoloDetector.read_image(Path(path))
        except Exception as exc:  # noqa: BLE001
            messagebox.showwarning("提示", str(exc))
            return

        self._source_bgr = image
        self._set_image(image)
        self.result_text.delete("1.0", tk.END)
        self.status_var.set(f"已加载: {Path(path).name}")

    def _on_clear(self) -> None:
        if self._detecting:
            messagebox.showinfo("提示", "检测进行中，请稍候")
            return
        self._source_bgr = None
        self._set_image(None)
        self.result_text.delete("1.0", tk.END)
        self.status_var.set("已清空")

    def _on_detect(self) -> None:
        if self._source_bgr is None or self._detector is None or self._detecting:
            return

        self._detecting = True
        self.btn_upload.config(state=tk.DISABLED)
        self.btn_clear.config(state=tk.DISABLED)
        self.btn_detect.config(state=tk.DISABLED)
        self.status_var.set("检测中…")

        image = self._source_bgr.copy()
        detector = self._detector

        def work() -> None:
            try:
                annotated, labels = detector.detect(image)
                self.root.after(0, lambda: self._on_detect_done(annotated, labels))
            except Exception as exc:  # noqa: BLE001
                self.root.after(0, lambda: self._on_detect_error(str(exc)))

        threading.Thread(target=work, daemon=True).start()

    def _on_detect_done(self, annotated: np.ndarray, labels: list[str]) -> None:
        self._set_image(annotated)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, "\n".join(labels))
        count = 0 if labels == ["未检测到目标"] else len(labels)
        self.status_var.set(f"检测完成，共 {count} 个目标")
        self._restore_buttons()

    def _on_detect_error(self, message: str) -> None:
        messagebox.showerror("检测失败", message)
        self.status_var.set("检测失败")
        self._restore_buttons()

    def _restore_buttons(self) -> None:
        self._detecting = False
        self.btn_upload.config(state=tk.NORMAL)
        self.btn_clear.config(state=tk.NORMAL)
        self.btn_detect.config(state=tk.NORMAL if self._source_bgr is not None else tk.DISABLED)

    def run(self) -> None:
        self.root.mainloop()

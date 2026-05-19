"""YOLO26 detection wrapper."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

from paths import default_model_path


class YoloDetector:
    def __init__(self, model_path: Path | None = None) -> None:
        path = model_path or default_model_path()
        if not path.is_file():
            raise FileNotFoundError(f"模型文件不存在: {path}")
        self._model = YOLO(str(path))

    def detect(self, image_bgr: np.ndarray) -> tuple[np.ndarray, list[str]]:
        results = self._model.predict(
            source=image_bgr,
            verbose=False,
        )
        result = results[0]
        annotated = result.plot()
        labels = self._format_labels(result)
        return annotated, labels

    @staticmethod
    def _format_labels(result) -> list[str]:
        names = result.names
        lines: list[str] = []
        if result.boxes is None or len(result.boxes) == 0:
            lines.append("未检测到目标")
            return lines

        for box in result.boxes:
            cls_id = int(box.cls.item())
            conf = float(box.conf.item())
            name = names.get(cls_id, str(cls_id))
            lines.append(f"{name}  {conf:.1%}")
        return lines

    @staticmethod
    def read_image(path: Path) -> np.ndarray:
        image = cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"无法读取图片: {path}")
        return image

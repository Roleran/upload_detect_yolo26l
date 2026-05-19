"""Resolve bundled resources for dev and PyInstaller builds."""

from __future__ import annotations

import sys
from pathlib import Path


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def bundled_resource(name: str) -> Path:
    """Bundled file in _MEIPASS (onefile/onedir) or project root in dev."""
    candidates: list[Path] = []

    if getattr(sys, "frozen", False):
        if hasattr(sys, "_MEIPASS"):
            candidates.append(Path(sys._MEIPASS) / name)
        candidates.append(project_root() / name)
        candidates.append(project_root() / "_internal" / name)
    else:
        candidates.append(Path(__file__).resolve().parent.parent / name)

    for path in candidates:
        if path.is_file():
            return path

    return candidates[-1]


def default_model_path() -> Path:
    return bundled_resource("yolo26l.pt")

"""YOLO26 image detection desktop app entry point."""

import sys

from main_window import MainWindow


def main() -> int:
    window = MainWindow()
    window.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

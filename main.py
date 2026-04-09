from __future__ import annotations

import logging
import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from gui.main_window import MainWindow


def configure_logging() -> None:
    """Configure application logging.

    Returns:
        None
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def get_project_root() -> Path:
    """Return project root path for resolving resources.

    Returns:
        Path: Project root.
    """
    return Path(__file__).resolve().parent


def start_application() -> int:
    """Start the PyQt application.

    Returns:
        int: Exit code.
    """
    configure_logging()
    project_root = get_project_root()

    app = QApplication(sys.argv)
    window = MainWindow(project_root)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(start_application())


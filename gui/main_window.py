from __future__ import annotations

from pathlib import Path

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from gui.analysis_tab import AnalysisTab
from gui.driver_tab import DriverTab
from gui.pitstop_tab import PitStopTab
from gui.race_tab import RaceTab
from gui.widgets import BannerHeader
from src.data_loader import get_default_data_path, load_csv_data


class MainWindow(QMainWindow):
    """Main window hosting the 4-tab F1 predictor GUI."""

    def __init__(self, project_root: Path) -> None:
        super().__init__()
        self._project_root = project_root
        self._data = load_csv_data(get_default_data_path(project_root)).data

        self.setWindowTitle("F1 Tahmin - ML")
        self.resize(1400, 900)
        self.setMinimumSize(1400, 900)

        self._apply_dark_theme()
        self._initialize_ui()

    def _initialize_ui(self) -> None:
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        header = BannerHeader(title="F1 TAHMİN")
        container_layout.addWidget(header)

        tabs = QTabWidget()
        tabs.setDocumentMode(True)
        tabs.setMovable(False)
        tabs.addTab(RaceTab(self._project_root, self._data), "🏁 Yarış")
        tabs.addTab(PitStopTab(self._project_root, self._data), "⏱️ Pit Stop")
        tabs.addTab(DriverTab(self._project_root, self._data), "👨‍🏎️ Sürücü")
        tabs.addTab(AnalysisTab(self._project_root, self._data), "📊 Analiz")

        container_layout.addWidget(tabs)
        self.setCentralWidget(container)

    def _apply_dark_theme(self) -> None:
        self.setFont(QFont("Segoe UI", 10))
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #0b0b0b;
                color: #f5f5f5;
            }
            QWidget {
                background-color: #0b0b0b;
                color: #f5f5f5;
            }
            QWidget#bannerHeader {
                background: transparent;
            }
            QWidget#inputPanel {
                background-color: #1a1a1a;
                border: 1px solid #2a2a2a;
                border-radius: 12px;
            }
            QTabWidget::pane {
                border: 1px solid #2a2a2a;
                top: -1px;
                background: #0b0b0b;
            }
            QTabBar::tab {
                background: #151515;
                color: #f5f5f5;
                padding: 12px 16px;
                border: 1px solid #2a2a2a;
                border-bottom: none;
                min-width: 160px;
                font-weight: 600;
            }
            QTabBar::tab:selected {
                background: #1f1f1f;
                border-color: #e10600;
            }
            QLabel#titleLabel {
                font-size: 18px;
                font-weight: 600;
                color: #f5f5f5;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #e10600, stop:1 #ff1a14);
                color: #ffffff;
                border: none;
                padding: 10px 12px;
                border-radius: 6px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #ff1a14, stop:1 #ff3b36);
            }
            QPushButton:disabled {
                background-color: #5a0b09;
                color: #cfcfcf;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: #151515;
                border: 1px solid #2a2a2a;
                border-radius: 6px;
                padding: 8px;
                color: #f5f5f5;
            }
            QTextEdit {
                background-color: #101010;
                border: 1px solid #2a2a2a;
                border-radius: 6px;
                color: #f5f5f5;
            }
            """
        )


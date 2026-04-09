from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PyQt6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QFrame,
    QWidget,
)

from gui.widgets import ResultCard
from src.models.driver_model import DriverPerformanceAnalyzer
from src.visualizer import create_driver_leaderboard_plot, save_figure

LOGGER = logging.getLogger(__name__)


class AnalysisTab(QWidget):
    """General analysis tab (dataset-level)."""

    def __init__(self, project_root: Path, data: pd.DataFrame) -> None:
        super().__init__()
        self._project_root = project_root
        self._data = data
        self._analyzer = DriverPerformanceAnalyzer()

        self._result_text: Optional[QTextEdit] = None
        self._figure_canvas: Optional[FigureCanvas] = None

        self._initialize_ui()

    def _initialize_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(16)

        input_panel = QFrame()
        input_panel.setObjectName("inputPanel")
        input_layout = QFormLayout(input_panel)
        input_layout.setContentsMargins(16, 16, 16, 16)

        self._top_n_input = QSpinBox()
        self._top_n_input.setRange(3, 20)
        self._top_n_input.setValue(10)

        input_layout.addRow("Top N sürücü", self._top_n_input)

        refresh_button = QPushButton("Analizi Yenile")
        refresh_button.clicked.connect(self._on_refresh_clicked)
        input_layout.addRow(refresh_button)

        self._result_text = QTextEdit()
        self._result_text.setReadOnly(True)
        self._result_text.setFixedHeight(190)

        initial_leaderboard = self._analyzer.get_top_drivers(self._data, top_n=int(self._top_n_input.value()))
        initial_figure = create_driver_leaderboard_plot(initial_leaderboard)
        self._figure_canvas = FigureCanvas(initial_figure)
        result_card = ResultCard("Genel analiz")
        result_card.add_content_widget(self._result_text)
        result_card.add_content_widget(self._figure_canvas)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(result_card)
        right_layout.addStretch(1)

        layout.addWidget(input_panel, 1)
        layout.addWidget(right_widget, 2)

        self._update_summary_text()

    def _on_refresh_clicked(self) -> None:
        if not self._figure_canvas:
            return

        top_n = int(self._top_n_input.value())
        leaderboard = self._analyzer.get_top_drivers(self._data, top_n=top_n)

        figure = create_driver_leaderboard_plot(leaderboard)
        self._figure_canvas.figure = figure
        self._figure_canvas.draw()

        outputs_dir = self._project_root / "outputs"
        save_figure(figure, outputs_dir, filename="general_analysis_leaderboard.png")

        self._update_summary_text()

    def _update_summary_text(self) -> None:
        if not self._result_text:
            return

        row_count = int(self._data.shape[0])
        seasons = sorted({int(value) for value in self._data["season"].unique().tolist()})
        circuits_count = int(self._data["circuit"].nunique())
        drivers_count = int(self._data["driver"].nunique())
        teams_count = int(self._data["team"].nunique())

        self._result_text.setText(
            "\n".join(
                [
                    f"Kayıt sayısı: {row_count}",
                    f"Sezonlar: {seasons[0]} - {seasons[-1]}",
                    f"Pist sayısı: {circuits_count}",
                    f"Sürücü sayısı: {drivers_count}",
                    f"Takım sayısı: {teams_count}",
                ]
            )
        )


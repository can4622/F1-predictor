from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QFrame,
    QWidget,
)

from gui.widgets import ResultCard, TeamColorComboBox, get_default_team_colors
from src.models.driver_model import DriverPerformanceAnalyzer
from src.visualizer import create_driver_leaderboard_plot, save_figure

LOGGER = logging.getLogger(__name__)


class DriverTab(QWidget):
    """Driver performance analysis tab."""

    def __init__(self, project_root: Path, data: pd.DataFrame) -> None:
        super().__init__()
        self._project_root = project_root
        self._data = data
        self._analyzer = DriverPerformanceAnalyzer()
        self._driver_team_map = self._build_driver_team_map()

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

        self._driver_input = QComboBox()
        self._driver_input.addItems(sorted(self._data["driver"].unique().tolist()))
        self._driver_input.currentTextChanged.connect(self._on_driver_changed)

        self._team_input = TeamColorComboBox()
        self._team_input.set_teams_with_colors(
            teams=sorted(self._data["team"].unique().tolist()),
            team_colors=get_default_team_colors(),
        )

        input_layout.addRow("Sürücü", self._driver_input)
        input_layout.addRow("Takım", self._team_input)

        self._on_driver_changed(self._driver_input.currentText())

        analyze_button = QPushButton("Analiz Et")
        analyze_button.clicked.connect(self._on_analyze_clicked)
        input_layout.addRow(analyze_button)

        self._result_text = QTextEdit()
        self._result_text.setReadOnly(True)
        self._result_text.setFixedHeight(190)

        leaderboard = self._analyzer.get_top_drivers(self._data, top_n=10)
        initial_figure = create_driver_leaderboard_plot(leaderboard)
        self._figure_canvas = FigureCanvas(initial_figure)
        result_card = ResultCard("Sürücü performans analizi")
        result_card.add_content_widget(self._result_text)
        result_card.add_content_widget(self._figure_canvas)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(result_card)
        right_layout.addStretch(1)

        layout.addWidget(input_panel, 1)
        layout.addWidget(right_widget, 2)

    def _on_analyze_clicked(self) -> None:
        if not self._result_text or not self._figure_canvas:
            return

        driver = str(self._driver_input.currentText())
        team = str(self._team_input.currentText())

        try:
            summary = self._analyzer.summarize_driver(self._data, driver=driver, team=team)
            leaderboard = self._analyzer.get_top_drivers(self._data, top_n=10)
        except ValueError as exc:
            LOGGER.exception("Driver analysis failed.")
            self._result_text.setText(f"Hata: {exc}")
            return

        self._result_text.setText(
            "\n".join(
                [
                    f"Sürücü: {summary.driver} | Takım: {summary.team}",
                    f"Yarış sayısı: {summary.races}",
                    f"Ortalama bitiş pozisyonu: {summary.average_finish_position:.2f}",
                    f"Ortalama puan: {summary.average_points:.2f}",
                    f"Toplam puan: {summary.total_points:.1f}",
                    f"Ortalama pit stop (sn): {summary.average_pit_stop_time_seconds:.2f}",
                ]
            )
        )

        figure = create_driver_leaderboard_plot(leaderboard)
        self._figure_canvas.figure = figure
        self._figure_canvas.draw()

        outputs_dir = self._project_root / "outputs"
        save_figure(figure, outputs_dir, filename="driver_leaderboard.png")

    def _on_driver_changed(self, driver: str) -> None:
        """Update team dropdown when driver selection changes.

        Args:
            driver: Selected driver name.

        Returns:
            None
        """
        team = self._driver_team_map.get(driver)
        if not team:
            return

        index = self._team_input.findText(team)
        if index >= 0:
            self._team_input.setCurrentIndex(index)

    def _build_driver_team_map(self) -> dict[str, str]:
        """Build driver -> team mapping from the most recent season data.

        Returns:
            dict[str, str]: Driver name to team name.
        """
        latest_season = self._data["season"].max()
        recent_data = self._data[self._data["season"] == latest_season]
        return dict(zip(recent_data["driver"], recent_data["team"], strict=False))


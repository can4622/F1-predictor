from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from gui.widgets import ResultCard, TeamColorComboBox, get_default_team_colors
from src.models.race_model import RacePredictionInput, RaceResultModel
from src.visualizer import save_figure

LOGGER = logging.getLogger(__name__)

F1_BLACK = "#0b0b0b"
F1_RED = "#e10600"
F1_WHITE = "#f5f5f5"
MAX_GRID_POSITION = 20


class RaceTab(QWidget):
    """Race result prediction tab."""

    def __init__(self, project_root: Path, data: pd.DataFrame) -> None:
        super().__init__()
        self._project_root = project_root
        self._data = data

        self._model = RaceResultModel()
        self._model.train(self._data)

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

        self._season_input = QSpinBox()
        self._season_input.setRange(2000, 2030)
        self._season_input.setValue(int(self._data["season"].max()))

        self._round_input = QSpinBox()
        self._round_input.setRange(1, 30)
        self._round_input.setValue(1)

        self._circuit_input = QComboBox()
        self._circuit_input.addItems(sorted(self._data["circuit"].unique().tolist()))

        self._driver_input = QComboBox()
        self._driver_input.addItems(sorted(self._data["driver"].unique().tolist()))

        self._team_input = TeamColorComboBox()
        self._team_input.set_teams_with_colors(
            teams=sorted(self._data["team"].unique().tolist()),
            team_colors=get_default_team_colors(),
        )

        self._grid_input = QSpinBox()
        self._grid_input.setRange(1, 20)
        self._grid_input.setValue(10)

        self._weather_input = QComboBox()
        self._weather_input.addItems(sorted(self._data["weather"].unique().tolist()))

        self._laps_input = QSpinBox()
        self._laps_input.setRange(30, 80)
        self._laps_input.setValue(int(self._data["laps"].median()))

        self._qualifying_time_input = QDoubleSpinBox()
        self._qualifying_time_input.setDecimals(3)
        self._qualifying_time_input.setRange(50.0, 120.0)
        self._qualifying_time_input.setValue(float(self._data["qualifying_time_seconds"].median()))

        input_layout.addRow("Sezon", self._season_input)
        input_layout.addRow("Round", self._round_input)
        input_layout.addRow("Pist", self._circuit_input)
        input_layout.addRow("Sürücü", self._driver_input)
        input_layout.addRow("Takım", self._team_input)
        input_layout.addRow("Grid", self._grid_input)
        input_layout.addRow("Hava", self._weather_input)
        input_layout.addRow("Tur sayısı", self._laps_input)
        input_layout.addRow("Sıralama zamanı (sn)", self._qualifying_time_input)

        predict_button = QPushButton("Tahmin Et")
        predict_button.clicked.connect(self._on_predict_clicked)
        input_layout.addRow(predict_button)

        self._result_text = QTextEdit()
        self._result_text.setReadOnly(True)
        self._result_text.setFixedHeight(160)

        self._figure = Figure(figsize=(6, 3), dpi=100)
        self._figure.patch.set_facecolor(F1_BLACK)
        self._figure_canvas = FigureCanvas(self._figure)
        self._draw_empty_chart()

        result_card = ResultCard("Yarış sonucu tahmini")
        result_card.add_content_widget(self._result_text)
        result_card.add_content_widget(self._figure_canvas)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(result_card)
        right_layout.addStretch(1)

        layout.addWidget(input_panel, 1)
        layout.addWidget(right_widget, 2)

    def _on_predict_clicked(self) -> None:
        if not self._result_text or not self._figure_canvas:
            return

        try:
            model_input = self._collect_input()
            predicted_position = self._model.predict(model_input)
        except (ValueError, RuntimeError) as exc:
            LOGGER.exception("Race prediction failed.")
            self._result_text.setText(f"Hata: {exc}")
            return

        self._result_text.setText(
            f"Sürücü: {model_input.driver} | Tahmini Pozisyon: {predicted_position:.2f}"
        )

        self._draw_prediction_chart(
            driver=model_input.driver,
            predicted_position=predicted_position,
        )

        try:
            outputs_dir = self._project_root / "outputs"
            save_figure(self._figure, outputs_dir, filename="race_prediction.png")
        except OSError:
            LOGGER.exception("Failed to save race prediction figure.")

    def _draw_empty_chart(self) -> None:
        """Draw placeholder chart before any prediction.

        Returns:
            None
        """
        self._figure.clf()
        axis = self._figure.add_subplot(111)
        _style_axis(axis)
        axis.set_title("Tahmin bekleniyor...", color=F1_WHITE, fontsize=12)
        axis.set_ylim(0, MAX_GRID_POSITION)
        self._figure.tight_layout()
        self._figure_canvas.draw()
        self._figure_canvas.flush_events()

    def _draw_prediction_chart(self, driver: str, predicted_position: float) -> None:
        """Draw bar chart with the prediction result.

        Args:
            driver: Driver name for x-axis label.
            predicted_position: Predicted finish position (1-20).

        Returns:
            None
        """
        self._figure.clf()
        axis = self._figure.add_subplot(111)
        _style_axis(axis)

        bar_container = axis.bar(
            [driver],
            [predicted_position],
            color=F1_RED,
            width=0.5,
            edgecolor="#ff3b36",
            linewidth=1.2,
        )

        axis.set_title("Tahmini Bitiş Pozisyonu", color=F1_WHITE, fontsize=13, fontweight="bold")
        axis.set_ylabel("Pozisyon", color=F1_WHITE, fontsize=10)
        axis.set_ylim(0, MAX_GRID_POSITION + 1)

        bar_height = bar_container[0].get_height()
        axis.text(
            bar_container[0].get_x() + bar_container[0].get_width() / 2.0,
            bar_height + 0.3,
            f"P{predicted_position:.1f}",
            ha="center",
            va="bottom",
            color=F1_WHITE,
            fontweight="bold",
            fontsize=14,
        )

        self._figure.tight_layout()
        self._figure_canvas.draw()
        self._figure_canvas.flush_events()

    def _collect_input(self) -> RacePredictionInput:
        return RacePredictionInput(
            season=int(self._season_input.value()),
            round=int(self._round_input.value()),
            circuit=str(self._circuit_input.currentText()),
            driver=str(self._driver_input.currentText()),
            team=str(self._team_input.currentText()),
            grid=int(self._grid_input.value()),
            weather=str(self._weather_input.currentText()),
            laps=int(self._laps_input.value()),
            qualifying_time_seconds=float(self._qualifying_time_input.value()),
        )


def _style_axis(axis: "object") -> None:
    """Apply F1 dark theme to a matplotlib axis.

    Args:
        axis: Matplotlib Axes instance.

    Returns:
        None
    """
    axis.set_facecolor(F1_BLACK)
    axis.tick_params(axis="x", colors=F1_WHITE, labelsize=10)
    axis.tick_params(axis="y", colors=F1_WHITE, labelsize=9)
    for spine in axis.spines.values():
        spine.set_color("#2a2a2a")

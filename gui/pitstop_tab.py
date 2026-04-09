from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from PyQt6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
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

from gui.widgets import ResultCard, TeamColorComboBox, get_default_team_colors
from src.models.pitstop_model import PitStopPredictionInput, PitStopTimeModel
from src.visualizer import create_single_value_bar_plot, save_figure

LOGGER = logging.getLogger(__name__)


class PitStopTab(QWidget):
    """Pit stop time prediction tab."""

    def __init__(self, project_root: Path, data: pd.DataFrame) -> None:
        super().__init__()
        self._project_root = project_root
        self._data = data

        self._model = PitStopTimeModel()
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

        initial_figure = create_single_value_bar_plot(
            title="Tahmin",
            label="Pit Stop (sn)",
            value=0.0,
        )
        self._figure_canvas = FigureCanvas(initial_figure)
        result_card = ResultCard("Pit stop süresi tahmini")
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
            predicted_time = self._model.predict(model_input)
        except (ValueError, RuntimeError) as exc:
            LOGGER.exception("Pit stop prediction failed.")
            self._result_text.setText(f"Hata: {exc}")
            return

        self._result_text.setText(
            "\n".join(
                [
                    f"Sürücü: {model_input.driver} ({model_input.team})",
                    f"Pist: {model_input.circuit} | Sezon: {model_input.season} Round: {model_input.round}",
                    f"Tahmini pit stop süresi: {predicted_time:.2f} sn",
                ]
            )
        )

        figure = create_single_value_bar_plot(
            title="Tahmini Pit Stop Süresi (sn)",
            label=model_input.driver,
            value=predicted_time,
        )
        self._figure_canvas.figure = figure
        self._figure_canvas.draw()

        outputs_dir = self._project_root / "outputs"
        save_figure(figure, outputs_dir, filename="pitstop_prediction.png")

    def _collect_input(self) -> PitStopPredictionInput:
        return PitStopPredictionInput(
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


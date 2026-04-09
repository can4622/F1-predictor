from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline

from src.preprocessor import create_preprocessing_pipeline, prepare_features_and_target


@dataclass(frozen=True)
class PitStopPredictionInput:
    """Input features for pit stop time prediction.

    Attributes:
        season: Season year.
        round: Race round.
        circuit: Circuit name.
        driver: Driver name.
        team: Team name.
        grid: Starting grid position.
        weather: Weather category.
        laps: Total laps.
        qualifying_time_seconds: Qualifying lap time in seconds.
    """

    season: int
    round: int
    circuit: str
    driver: str
    team: str
    grid: int
    weather: str
    laps: int
    qualifying_time_seconds: float


class PitStopTimeModel:
    """Predict pit stop duration (seconds) using Linear Regression."""

    def __init__(self) -> None:
        self._pipeline: Optional[Pipeline] = None

    def train(self, data: pd.DataFrame) -> None:
        """Train the model on historical data.

        Args:
            data: Cleaned dataset.
        """
        prepared_data = prepare_features_and_target(data, target_column="pit_stop_time_seconds")
        self._pipeline = self._build_pipeline()
        self._pipeline.fit(prepared_data.features, prepared_data.target)

    def predict(self, pit_stop_input: PitStopPredictionInput) -> float:
        """Predict pit stop time for a single input.

        Args:
            pit_stop_input: Feature input.

        Returns:
            float: Predicted pit stop duration in seconds.

        Raises:
            RuntimeError: If model is not trained.
        """
        if not self._pipeline:
            raise RuntimeError("PitStopTimeModel is not trained.")
        input_frame = pd.DataFrame([pit_stop_input.__dict__])
        prediction = self._pipeline.predict(input_frame)
        return float(prediction[0])

    def get_model_details(self) -> dict[str, Any]:
        """Return basic model metadata for display.

        Returns:
            dict[str, Any]: Model details.
        """
        if not self._pipeline:
            return {"is_trained": False}
        return {"is_trained": True, "model": "LinearRegression"}

    def _build_pipeline(self) -> Pipeline:
        """Create a preprocessing + model pipeline.

        Returns:
            Pipeline: Pipeline ready for fitting.
        """
        preprocessor = create_preprocessing_pipeline()
        model = LinearRegression()
        return Pipeline(steps=[("preprocessor", preprocessor), ("model", model)])


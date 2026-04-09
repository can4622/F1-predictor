from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Optional

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline

from src.preprocessor import PreparedData, create_preprocessing_pipeline, prepare_features_and_target

LOGGER = logging.getLogger(__name__)
RANDOM_SEED = 42


@dataclass(frozen=True)
class RacePredictionInput:
    """Input features for race result prediction.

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


class RaceResultModel:
    """Predict finish position using a Random Forest regressor."""

    def __init__(self) -> None:
        self._pipeline: Optional[Pipeline] = None

    def train(self, data: pd.DataFrame) -> None:
        """Train the model on historical data.

        Args:
            data: Cleaned dataset.
        """
        prepared_data = prepare_features_and_target(data, target_column="finish_position")
        self._pipeline = self._build_pipeline()
        self._pipeline.fit(prepared_data.features, prepared_data.target)

    def predict(self, race_input: RacePredictionInput) -> float:
        """Predict finish position for a single input.

        Args:
            race_input: Feature input.

        Returns:
            float: Predicted finish position (lower is better).

        Raises:
            RuntimeError: If model is not trained.
        """
        if not self._pipeline:
            raise RuntimeError("RaceResultModel is not trained.")

        input_frame = pd.DataFrame([race_input.__dict__])
        prediction = self._pipeline.predict(input_frame)
        return float(prediction[0])

    def get_model_details(self) -> dict[str, Any]:
        """Return basic model metadata for display.

        Returns:
            dict[str, Any]: Model details.
        """
        if not self._pipeline:
            return {"is_trained": False}
        return {"is_trained": True, "model": "RandomForestRegressor"}

    def _build_pipeline(self) -> Pipeline:
        """Create a preprocessing + model pipeline.

        Returns:
            Pipeline: Pipeline ready for fitting.
        """
        preprocessor = create_preprocessing_pipeline()
        model = RandomForestRegressor(
            n_estimators=250,
            random_state=RANDOM_SEED,
            n_jobs=-1,
        )
        return Pipeline(steps=[("preprocessor", preprocessor), ("model", model)])


from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class DriverPerformanceSummary:
    """Summary metrics for a driver.

    Attributes:
        driver: Driver name.
        team: Team name.
        races: Number of races.
        average_finish_position: Mean finish position.
        average_points: Mean points.
        total_points: Total points.
        average_pit_stop_time_seconds: Mean pit stop time.
    """

    driver: str
    team: str
    races: int
    average_finish_position: float
    average_points: float
    total_points: float
    average_pit_stop_time_seconds: float


class DriverPerformanceAnalyzer:
    """Analyze driver performance from historical data."""

    def summarize_driver(self, data: pd.DataFrame, driver: str, team: str) -> DriverPerformanceSummary:
        """Create a summary for a driver within a team.

        Args:
            data: Cleaned dataset.
            driver: Driver name.
            team: Team name.

        Returns:
            DriverPerformanceSummary: Aggregated performance metrics.

        Raises:
            ValueError: If there is no matching data.
        """
        filtered_data = data[(data["driver"] == driver) & (data["team"] == team)].copy()
        if filtered_data.empty:
            raise ValueError("Seçilen sürücü ve takım için veri bulunamadı.")

        races = int(filtered_data.shape[0])
        average_finish_position = float(filtered_data["finish_position"].mean())
        average_points = float(filtered_data["points"].mean())
        total_points = float(filtered_data["points"].sum())
        average_pit_stop = float(filtered_data["pit_stop_time_seconds"].mean())

        return DriverPerformanceSummary(
            driver=driver,
            team=team,
            races=races,
            average_finish_position=average_finish_position,
            average_points=average_points,
            total_points=total_points,
            average_pit_stop_time_seconds=average_pit_stop,
        )

    def get_top_drivers(self, data: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
        """Return top drivers by total points.

        Args:
            data: Cleaned dataset.
            top_n: Number of drivers to return.

        Returns:
            pd.DataFrame: Aggregated leaderboard dataframe.
        """
        leaderboard = (
            data.groupby(["driver", "team"], as_index=False)
            .agg(total_points=("points", "sum"), average_finish_position=("finish_position", "mean"))
            .sort_values(["total_points", "average_finish_position"], ascending=[False, True])
            .head(top_n)
            .reset_index(drop=True)
        )
        return leaderboard

    def get_analyzer_details(self) -> dict[str, Any]:
        """Return analyzer metadata for display.

        Returns:
            dict[str, Any]: Analyzer details.
        """
        return {"analyzer": "DriverPerformanceAnalyzer"}


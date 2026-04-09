from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pandas as pd

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class DataLoadResult:
    """Container for loaded dataset.

    Attributes:
        data: Cleaned dataframe.
        source_path: Loaded file path.
    """

    data: pd.DataFrame
    source_path: Path


def load_csv_data(csv_path: Path) -> DataLoadResult:
    """Load F1 dataset from a CSV file and perform basic cleaning.

    Args:
        csv_path: Path to the CSV file.

    Returns:
        DataLoadResult: Loaded and cleaned dataset with metadata.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the CSV is empty or missing required columns.
    """
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    try:
        data = pd.read_csv(csv_path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        LOGGER.exception("Failed to read CSV file.")
        raise ValueError("CSV could not be read.") from exc

    if data.empty:
        raise ValueError("CSV is empty.")

    cleaned_data = clean_f1_data(data)
    validate_required_columns(cleaned_data)
    return DataLoadResult(data=cleaned_data, source_path=csv_path)


def clean_f1_data(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names and handle missing values.

    Args:
        data: Raw dataframe.

    Returns:
        pd.DataFrame: Cleaned dataframe.
    """
    cleaned_data = data.copy()
    cleaned_data.columns = [str(column).strip().lower() for column in cleaned_data.columns]

    cleaned_data = _coerce_numeric_columns(
        cleaned_data,
        numeric_columns=[
            "season",
            "round",
            "grid",
            "laps",
            "pit_stop_time_seconds",
            "qualifying_time_seconds",
            "finish_position",
            "points",
        ],
    )

    cleaned_data = _fill_missing_text(cleaned_data, default_value="unknown")
    cleaned_data = cleaned_data.dropna(subset=["finish_position", "pit_stop_time_seconds"])
    return cleaned_data.reset_index(drop=True)


def validate_required_columns(data: pd.DataFrame) -> None:
    """Validate that required columns exist in the dataset.

    Args:
        data: Cleaned dataframe.

    Raises:
        ValueError: If required columns are missing.
    """
    required_columns = {
        "season",
        "round",
        "circuit",
        "driver",
        "team",
        "grid",
        "weather",
        "laps",
        "qualifying_time_seconds",
        "pit_stop_time_seconds",
        "finish_position",
        "points",
    }
    missing_columns = sorted(required_columns - set(data.columns))
    if not missing_columns:
        return

    raise ValueError(f"Missing required columns: {missing_columns}")


def get_default_data_path(project_root: Path, relative_path: Optional[str] = None) -> Path:
    """Resolve dataset path with a sensible default.

    Args:
        project_root: Root path of the project.
        relative_path: Optional relative path override.

    Returns:
        Path: Path to the dataset CSV.
    """
    if relative_path:
        return project_root / relative_path
    return project_root / "data" / "f1_data.csv"


def _coerce_numeric_columns(data: pd.DataFrame, numeric_columns: list[str]) -> pd.DataFrame:
    """Coerce selected columns to numeric values.

    Args:
        data: Input dataframe.
        numeric_columns: Columns to coerce to numeric.

    Returns:
        pd.DataFrame: Updated dataframe.
    """
    updated_data = data.copy()
    for column in numeric_columns:
        if column not in updated_data.columns:
            continue
        updated_data[column] = pd.to_numeric(updated_data[column], errors="coerce")
    return updated_data


def _fill_missing_text(data: pd.DataFrame, default_value: str) -> pd.DataFrame:
    """Fill missing values for object columns.

    Args:
        data: Input dataframe.
        default_value: Fill value for missing entries.

    Returns:
        pd.DataFrame: Updated dataframe.
    """
    updated_data = data.copy()
    object_columns = updated_data.select_dtypes(include=["object"]).columns
    for column in object_columns:
        updated_data[column] = updated_data[column].fillna(default_value).astype(str)
    return updated_data

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


@dataclass(frozen=True)
class PreparedData:
    """Prepared features and target for modeling.

    Attributes:
        features: Feature dataframe.
        target: Target series.
    """

    features: pd.DataFrame
    target: pd.Series


def get_feature_columns() -> list[str]:
    """Return the feature columns used by the models.

    Returns:
        list[str]: Feature column names.
    """
    return [
        "season",
        "round",
        "circuit",
        "driver",
        "team",
        "grid",
        "weather",
        "laps",
        "qualifying_time_seconds",
    ]


def prepare_features_and_target(
    data: pd.DataFrame,
    target_column: str,
) -> PreparedData:
    """Select features and target from a cleaned dataframe.

    Args:
        data: Cleaned dataframe.
        target_column: Name of the target column.

    Returns:
        PreparedData: Selected features and target.

    Raises:
        ValueError: If required columns are missing.
    """
    feature_columns = get_feature_columns()
    required_columns = set(feature_columns + [target_column])
    missing_columns = sorted(required_columns - set(data.columns))
    if missing_columns:
        raise ValueError(f"Missing columns for modeling: {missing_columns}")

    features = data[feature_columns].copy()
    target = data[target_column].copy()
    return PreparedData(features=features, target=target)


def create_preprocessing_pipeline(
    categorical_columns: Optional[list[str]] = None,
    numeric_columns: Optional[list[str]] = None,
) -> ColumnTransformer:
    """Create a preprocessing transformer for mixed feature types.

    Args:
        categorical_columns: Optional override for categorical columns.
        numeric_columns: Optional override for numeric columns.

    Returns:
        ColumnTransformer: Preprocessing transformer.
    """
    default_categorical_columns = ["circuit", "driver", "team", "weather"]
    default_numeric_columns = [
        "season",
        "round",
        "grid",
        "laps",
        "qualifying_time_seconds",
    ]

    used_categorical_columns = categorical_columns or default_categorical_columns
    used_numeric_columns = numeric_columns or default_numeric_columns

    categorical_pipeline = Pipeline(
        steps=[
            ("one_hot_encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    numeric_pipeline = Pipeline(
        steps=[
            ("standard_scaler", StandardScaler()),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("categorical", categorical_pipeline, used_categorical_columns),
            ("numeric", numeric_pipeline, used_numeric_columns),
        ],
        remainder="drop",
    )

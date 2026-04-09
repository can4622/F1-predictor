from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import matplotlib
from matplotlib.figure import Figure

matplotlib.use("QtAgg")

F1_BLACK = "#0b0b0b"
F1_RED = "#e10600"
F1_WHITE = "#f5f5f5"


@dataclass(frozen=True)
class PlotResult:
    """Plot generation result.

    Attributes:
        figure: Matplotlib figure.
        saved_path: Optional saved path if written to disk.
    """

    figure: Figure
    saved_path: Optional[Path]


def create_single_value_bar_plot(title: str, label: str, value: float) -> Figure:
    """Create a dark-themed bar plot for a single value.

    Args:
        title: Plot title.
        label: Bar label.
        value: Numeric value.

    Returns:
        Figure: Matplotlib figure.
    """
    figure = Figure(figsize=(6.2, 3.2), tight_layout=True)
    axis = figure.add_subplot(111)

    figure.patch.set_facecolor(F1_BLACK)
    axis.set_facecolor(F1_BLACK)

    axis.bar([label], [value], color=F1_RED)
    axis.set_title(title, color=F1_WHITE)
    axis.tick_params(axis="x", colors=F1_WHITE)
    axis.tick_params(axis="y", colors=F1_WHITE)
    for spine in axis.spines.values():
        spine.set_color(F1_WHITE)
    return figure


def create_driver_leaderboard_plot(leaderboard: "object") -> Figure:
    """Create a bar chart for driver leaderboard (total points).

    Args:
        leaderboard: DataFrame-like with `driver` and `total_points`.

    Returns:
        Figure: Matplotlib figure.
    """
    figure = Figure(figsize=(7.2, 3.6), tight_layout=True)
    axis = figure.add_subplot(111)

    figure.patch.set_facecolor(F1_BLACK)
    axis.set_facecolor(F1_BLACK)

    drivers = [str(value) for value in leaderboard["driver"].tolist()]
    points = [float(value) for value in leaderboard["total_points"].tolist()]

    axis.bar(drivers, points, color=F1_RED)
    axis.set_title("Top Sürücüler (Toplam Puan)", color=F1_WHITE)
    axis.tick_params(axis="x", colors=F1_WHITE, rotation=35)
    axis.tick_params(axis="y", colors=F1_WHITE)
    for spine in axis.spines.values():
        spine.set_color(F1_WHITE)
    return figure


def save_figure(figure: Figure, outputs_dir: Path, filename: str) -> Path:
    """Save a matplotlib figure into outputs directory.

    Args:
        figure: Figure to save.
        outputs_dir: Output directory path.
        filename: File name (e.g. `plot.png`).

    Returns:
        Path: Saved file path.
    """
    outputs_dir.mkdir(parents=True, exist_ok=True)
    save_path = outputs_dir / filename
    figure.savefig(save_path, dpi=150, facecolor=F1_BLACK)
    return save_path


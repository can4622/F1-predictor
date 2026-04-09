from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from PyQt6.QtCore import Qt, QRect, QSize
from PyQt6.QtGui import (
    QColor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPaintEvent,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

F1_BLACK = "#0b0b0b"
PANEL_BLACK = "#1a1a1a"
F1_RED = "#e10600"
TEXT_WHITE = "#f5f5f5"
BANNER_HEIGHT = 150
RED_ACCENT_WIDTH = 4
SUBTITLE_TEXT = "Makine Öğrenmesi ile Yarış Analizi"

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class TeamColor:
    """Team color mapping for dropdown display.

    Attributes:
        team: Team name.
        color_hex: Hex color string.
    """

    team: str
    color_hex: str


def get_default_team_colors() -> list[TeamColor]:
    """Return a default team -> color palette.

    Returns:
        list[TeamColor]: Team color list.
    """
    return [
        TeamColor(team="Red Bull", color_hex="#1E41FF"),
        TeamColor(team="Ferrari", color_hex="#DC0000"),
        TeamColor(team="Mercedes", color_hex="#00D2BE"),
        TeamColor(team="McLaren", color_hex="#FF8700"),
        TeamColor(team="Aston Martin", color_hex="#006F62"),
        TeamColor(team="Alpine", color_hex="#0090FF"),
        TeamColor(team="Williams", color_hex="#005AFF"),
        TeamColor(team="Haas", color_hex="#B6BABD"),
        TeamColor(team="Alfa Romeo", color_hex="#900000"),
        TeamColor(team="AlphaTauri", color_hex="#2B4562"),
    ]


class BannerHeader(QWidget):
    """Full-width banner drawn via paintEvent for reliable rendering."""

    def __init__(self, title: str) -> None:
        super().__init__()
        self.setObjectName("bannerHeader")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self._title = title
        self.setFixedHeight(BANNER_HEIGHT)

    def paintEvent(self, event: QPaintEvent) -> None:
        """Draw gradient background, red accent, title, and subtitle.

        Args:
            event: Paint event.

        Returns:
            None
        """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        widget_rect = self.rect()

        self._paint_background(painter, widget_rect)
        self._paint_red_accent(painter, widget_rect)
        self._paint_title(painter, widget_rect)
        self._paint_subtitle(painter, widget_rect)

        painter.end()

    def _paint_background(self, painter: QPainter, target_rect: QRect) -> None:
        """Paint dark gradient background with subtle red center.

        Args:
            painter: Active QPainter.
            target_rect: Widget rectangle.

        Returns:
            None
        """
        gradient = QLinearGradient(0, 0, target_rect.width(), 0)
        gradient.setColorAt(0.0, QColor("#0a0a0a"))
        gradient.setColorAt(0.5, QColor("#1a0000"))
        gradient.setColorAt(1.0, QColor("#0a0a0a"))
        painter.fillRect(target_rect, gradient)

    def _paint_red_accent(self, painter: QPainter, target_rect: QRect) -> None:
        """Paint vertical red accent line on the left edge.

        Args:
            painter: Active QPainter.
            target_rect: Widget rectangle.

        Returns:
            None
        """
        accent_rect = QRect(0, 0, RED_ACCENT_WIDTH, target_rect.height())
        painter.fillRect(accent_rect, QColor(F1_RED))

    def _paint_title(self, painter: QPainter, target_rect: QRect) -> None:
        """Paint main title text.

        Args:
            painter: Active QPainter.
            target_rect: Widget rectangle.

        Returns:
            None
        """
        painter.setPen(QColor(TEXT_WHITE))
        painter.setFont(QFont("Segoe UI", 34, QFont.Weight.Bold))
        text_left = RED_ACCENT_WIDTH + 28
        text_rect = QRect(text_left, 0, target_rect.width() - text_left - 32, target_rect.height() - 20)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._title)

    def _paint_subtitle(self, painter: QPainter, target_rect: QRect) -> None:
        """Paint subtitle text below the title.

        Args:
            painter: Active QPainter.
            target_rect: Widget rectangle.

        Returns:
            None
        """
        painter.setPen(QColor("#888888"))
        painter.setFont(QFont("Segoe UI", 12))
        text_left = RED_ACCENT_WIDTH + 28
        subtitle_rect = QRect(text_left, target_rect.height() - 45, target_rect.width() - text_left - 32, 30)
        painter.drawText(subtitle_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, SUBTITLE_TEXT)


class ResultCard(QFrame):
    """Card-like container with red left border."""

    def __init__(self, title: str) -> None:
        super().__init__()
        self.setObjectName("resultCard")
        self.setStyleSheet(
            f"""
            QFrame#resultCard {{
                background-color: #101010;
                border: 1px solid #2a2a2a;
                border-left: 4px solid {F1_RED};
                border-radius: 10px;
            }}
            """
        )

        self._title_label = QLabel(title)
        self._title_label.setStyleSheet(f"color: {TEXT_WHITE}; font-weight: 700; font-size: 14px;")

        self._root_layout = QVBoxLayout(self)
        self._root_layout.setContentsMargins(14, 12, 14, 14)
        self._root_layout.setSpacing(10)

        self._header_layout = QHBoxLayout()
        self._header_layout.setContentsMargins(0, 0, 0, 0)
        self._header_layout.addWidget(self._title_label)
        self._root_layout.addLayout(self._header_layout)

        self._content_layout = QVBoxLayout()
        self._content_layout.setContentsMargins(0, 0, 0, 0)
        self._content_layout.setSpacing(10)
        self._root_layout.addLayout(self._content_layout)

    def set_header_right_widget(self, widget: QWidget) -> None:
        """Place a widget to the right side of the card header.

        Args:
            widget: Widget to show on the right.

        Returns:
            None
        """
        self._header_layout.addStretch(1)
        self._header_layout.addWidget(widget)

    def add_content_widget(self, widget: QWidget) -> None:
        """Add a widget into the card content area.

        Args:
            widget: Widget to add.

        Returns:
            None
        """
        self._content_layout.addWidget(widget)


class TeamColorComboBox(QComboBox):
    """ComboBox that displays teams with colored indicators."""

    def __init__(self) -> None:
        super().__init__()
        self.setIconSize(QSize(12, 12))

    def set_teams_with_colors(self, teams: list[str], team_colors: list[TeamColor]) -> None:
        """Populate teams and apply colors.

        Args:
            teams: Team names.
            team_colors: Color mapping list.

        Returns:
            None
        """
        self.clear()
        color_map = {item.team: item.color_hex for item in team_colors}
        for team in teams:
            color_hex = color_map.get(team, "#cfcfcf")
            icon = _create_color_dot_icon(color_hex)
            self.addItem(icon, team)
            self.setItemData(self.count() - 1, QColor(color_hex), Qt.ItemDataRole.ForegroundRole)


def _create_color_dot_icon(color_hex: str) -> QIcon:
    """Create a small colored dot icon.

    Args:
        color_hex: Hex color.

    Returns:
        QIcon: Icon for combo box items.
    """
    size = 14
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(color_hex))
    painter.drawEllipse(1, 1, size - 2, size - 2)
    painter.end()

    return QIcon(pixmap)

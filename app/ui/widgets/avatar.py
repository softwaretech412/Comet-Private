"""Avatar widget with photo or initials fallback."""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel

from app.ui.styles import COLORS
from app.utils.helpers import get_initials


class AvatarWidget(QLabel):
    def __init__(self, size: int = 44, parent=None):
        super().__init__(parent)
        self._size = size
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name = ""

    def set_client(self, name: str, photo_path: str = "") -> None:
        self._name = name
        pixmap = self._load_pixmap(photo_path)
        if pixmap and not pixmap.isNull():
            scaled = pixmap.scaled(
                self._size,
                self._size,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.setPixmap(scaled)
            self.setStyleSheet(
                f"""
                QLabel {{
                    border-radius: {self._size // 2 if self._size <= 60 else 12}px;
                    background: transparent;
                }}
                """
            )
        else:
            self.setPixmap(QPixmap())
            initials = get_initials(name)
            radius = self._size // 2 if self._size <= 60 else 12
            self.setText(initials)
            self.setStyleSheet(
                f"""
                QLabel {{
                    background-color: {COLORS['accent']};
                    color: white;
                    border-radius: {radius}px;
                    font-size: {max(10, self._size // 3)}px;
                    font-weight: 700;
                }}
                """
            )

    def _load_pixmap(self, photo_path: str) -> QPixmap | None:
        if not photo_path or not Path(photo_path).exists():
            return None
        pm = QPixmap(photo_path)
        return pm if not pm.isNull() else None

"""Status badge widget."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from app.utils.constants import STATUS_CONFIG, DEFAULT_STATUS


class StatusBadge(QLabel):
    def __init__(self, status: str = DEFAULT_STATUS, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.set_status(status)

    def set_status(self, status: str) -> None:
        config = STATUS_CONFIG.get(status, STATUS_CONFIG[DEFAULT_STATUS])
        self.setText(config.label)
        self.setStyleSheet(
            f"""
            QLabel {{
                background-color: {config.bg_color};
                color: {config.color};
                border-radius: 6px;
                padding: 3px 10px;
                font-size: 11px;
                font-weight: 600;
            }}
            """
        )

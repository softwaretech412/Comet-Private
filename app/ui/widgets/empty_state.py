"""Empty state widget."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout

from app.ui.styles import COLORS


class EmptyState(QFrame):
    action_clicked = Signal()

    def __init__(
        self,
        title: str = "No clients yet",
        subtitle: str = "Add your first client to get started.",
        action_text: str = "+ Add Client",
        show_action: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)

        icon_label = QLabel("👥")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet(f"font-size: 48px; color: {COLORS['text_muted']};")
        layout.addWidget(icon_label)

        self.title = QLabel(title)
        self.title.setObjectName("pageTitle")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title)

        self.subtitle = QLabel(subtitle)
        self.subtitle.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 14px;")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setWordWrap(True)
        layout.addWidget(self.subtitle)

        self.action_btn = QPushButton(action_text)
        self.action_btn.setObjectName("primaryButton")
        self.action_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.action_btn.clicked.connect(self.action_clicked.emit)
        self.action_btn.setVisible(show_action)
        layout.addWidget(self.action_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def configure(self, title: str, subtitle: str, show_action: bool = True) -> None:
        self.title.setText(title)
        self.subtitle.setText(subtitle)
        self.action_btn.setVisible(show_action)

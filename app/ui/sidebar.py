"""Sidebar navigation widget."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from app.ui.styles import COLORS


class SidebarButton(QPushButton):
    def __init__(self, text: str, icon_pixmap, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebarButton")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setIcon(icon_pixmap)
        self.setText(f"  {text}")
        self.setMinimumHeight(42)

    def set_active(self, active: bool) -> None:
        self.setProperty("active", active)
        self.style().unpolish(self)
        self.style().polish(self)


class Sidebar(QFrame):
    page_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        self._buttons: dict[str, SidebarButton] = {}
        self._current = "dashboard"
        self._style = self.style()
        self._pages = [
            ("dashboard", "Dashboard", QStyle.StandardPixmap.SP_DirHomeIcon),
            ("clients", "Clients", QStyle.StandardPixmap.SP_FileDialogContentsView),
            ("settings", "Settings", QStyle.StandardPixmap.SP_FileDialogDetailedView),
        ]
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 20, 12, 16)
        layout.setSpacing(4)

        logo = QLabel("Comet")
        logo.setStyleSheet(
            f"font-size: 16px; font-weight: 700; color: {COLORS['accent_light']}; padding: 8px 8px 16px;"
        )
        layout.addWidget(logo)

        for key, label, icon_enum in self._pages:
            icon = self._style.standardIcon(icon_enum)
            btn = SidebarButton(label, icon)
            btn.clicked.connect(lambda checked=False, k=key: self._on_click(k))
            self._buttons[key] = btn
            layout.addWidget(btn)

        layout.addStretch()

        footer = QFrame()
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(8, 8, 8, 8)

        user_info = QVBoxLayout()
        user_name = QLabel("You")
        user_name.setStyleSheet(f"font-weight: 600; color: {COLORS['text_primary']};")
        user_email = QLabel("Comet")
        user_email.setStyleSheet(f"font-size: 11px; color: {COLORS['text_muted']};")
        user_info.addWidget(user_name)
        user_info.addWidget(user_email)
        footer_layout.addLayout(user_info)
        layout.addWidget(footer)

        self.set_page("dashboard")

    def _on_click(self, page: str) -> None:
        self.set_page(page)
        self.page_changed.emit(page)

    def set_page(self, page: str) -> None:
        self._current = page
        for key, btn in self._buttons.items():
            btn.set_active(key == page)

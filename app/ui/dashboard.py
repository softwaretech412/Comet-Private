"""Dashboard page."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.database.models import Client
from app.ui.styles import COLORS
from app.ui.widgets.avatar import AvatarWidget
from app.ui.widgets.status_badge import StatusBadge
from app.utils.constants import STATUS_CONFIG


class StatCard(QFrame):
    def __init__(self, title: str, value: str, color: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        t = QLabel(title)
        t.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px; font-weight: 600;")
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(
            f"font-size: 32px; font-weight: 700; color: {color or COLORS['text_primary']};"
        )
        layout.addWidget(t)
        layout.addWidget(self.value_label)

    def set_value(self, value: str) -> None:
        self.value_label.setText(value)


class DashboardPage(QWidget):
    company_clicked = Signal(str)
    client_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        stats_grid = QGridLayout()
        stats_grid.setSpacing(12)
        self.stat_total = StatCard("Total Clients", "0", COLORS["accent_light"])
        self.stat_active = StatCard("Active", "0", STATUS_CONFIG["active"].color)
        self.stat_pending = StatCard("Pending", "0", STATUS_CONFIG["pending"].color)
        self.stat_progress = StatCard("In Progress", "0", STATUS_CONFIG["in_progress"].color)
        self.stat_completed = StatCard("Completed", "0", STATUS_CONFIG["completed"].color)
        stats_grid.addWidget(self.stat_total, 0, 0)
        stats_grid.addWidget(self.stat_active, 0, 1)
        stats_grid.addWidget(self.stat_pending, 0, 2)
        stats_grid.addWidget(self.stat_progress, 1, 0)
        stats_grid.addWidget(self.stat_completed, 1, 1)
        layout.addLayout(stats_grid)

        bottom = QHBoxLayout()
        bottom.setSpacing(16)

        companies_card = QFrame()
        companies_card.setObjectName("card")
        companies_layout = QVBoxLayout(companies_card)
        companies_layout.setContentsMargins(16, 14, 16, 14)
        companies_title = QLabel("Top Companies")
        companies_title.setObjectName("cardTitle")
        companies_layout.addWidget(companies_title)
        self.companies_list = QVBoxLayout()
        self.companies_list.setSpacing(6)
        companies_layout.addLayout(self.companies_list)
        bottom.addWidget(companies_card, stretch=1)

        recent_card = QFrame()
        recent_card.setObjectName("card")
        recent_layout = QVBoxLayout(recent_card)
        recent_layout.setContentsMargins(16, 14, 16, 14)
        recent_title = QLabel("Recent Clients")
        recent_title.setObjectName("cardTitle")
        recent_layout.addWidget(recent_title)
        self.recent_list = QVBoxLayout()
        self.recent_list.setSpacing(6)
        recent_layout.addLayout(self.recent_list)
        bottom.addWidget(recent_card, stretch=1)

        layout.addLayout(bottom)
        layout.addStretch()

    def update_stats(self, stats: dict) -> None:
        self.stat_total.set_value(str(stats.get("total", 0)))
        self.stat_active.set_value(str(stats.get("active", 0)))
        self.stat_pending.set_value(str(stats.get("pending", 0)))
        self.stat_progress.set_value(str(stats.get("in_progress", 0)))
        self.stat_completed.set_value(str(stats.get("completed", 0)))

        self._clear_layout(self.companies_list)
        companies = stats.get("companies", [])
        if not companies:
            lbl = QLabel("No companies yet")
            lbl.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.companies_list.addWidget(lbl)
        else:
            for name, count in companies:
                row = QHBoxLayout()
                btn = QPushButton(name)
                btn.setObjectName("ghostButton")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda checked=False, n=name: self.company_clicked.emit(n))
                count_lbl = QLabel(str(count))
                count_lbl.setStyleSheet(
                    f"background: {COLORS['bg_hover']}; padding: 2px 10px; border-radius: 10px;"
                )
                row.addWidget(btn)
                row.addStretch()
                row.addWidget(count_lbl)
                container = QWidget()
                container.setLayout(row)
                self.companies_list.addWidget(container)

        self._clear_layout(self.recent_list)
        recent: list[Client] = stats.get("recent", [])
        if not recent:
            lbl = QLabel("No recent clients")
            lbl.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.recent_list.addWidget(lbl)
        else:
            for client in recent:
                row = QHBoxLayout()
                avatar = AvatarWidget(32)
                avatar.set_client(client.full_name, client.photo_path)
                name_btn = QPushButton(client.full_name)
                name_btn.setObjectName("ghostButton")
                name_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                name_btn.clicked.connect(lambda checked=False, cid=client.id: self.client_clicked.emit(cid))
                badge = StatusBadge(client.status)
                row.addWidget(avatar)
                row.addWidget(name_btn)
                row.addStretch()
                row.addWidget(badge)
                container = QWidget()
                container.setLayout(row)
                self.recent_list.addWidget(container)

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                while item.layout().count():
                    sub = item.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

"""Client list panel with filters and pagination."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.database.models import Client
from app.ui.styles import COLORS
from app.ui.widgets.avatar import AvatarWidget
from app.ui.widgets.empty_state import EmptyState
from app.ui.widgets.status_badge import StatusBadge
from app.utils.constants import PAGE_SIZE, SORT_OPTIONS, STATUS_CONFIG


class ClientRow(QFrame):
    clicked = Signal(int)
    edit_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, client: Client, parent=None):
        super().__init__(parent)
        self.client_id = client.id
        self.setObjectName("clientRow")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setProperty("selected", False)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)

        self.avatar = AvatarWidget(44)
        self.avatar.set_client(client.full_name, client.photo_path)
        layout.addWidget(self.avatar)

        info = QVBoxLayout()
        info.setSpacing(2)
        name = QLabel(client.full_name)
        name.setStyleSheet(f"font-weight: 600; font-size: 14px; color: {COLORS['text_primary']};")
        email = QLabel(client.email or "No email")
        email.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        company = QLabel(client.company or "No company")
        company.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        info.addWidget(name)
        info.addWidget(email)
        info.addWidget(company)
        layout.addLayout(info, stretch=1)

        self.badge = StatusBadge(client.status)
        layout.addWidget(self.badge, alignment=Qt.AlignmentFlag.AlignTop)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.client_id)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.edit_requested.emit(self.client_id)
        super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        edit_action = menu.addAction("Edit Client")
        delete_action = menu.addAction("Delete Client")
        action = menu.exec(event.globalPos())
        if action == edit_action:
            self.edit_requested.emit(self.client_id)
        elif action == delete_action:
            self.delete_requested.emit(self.client_id)

    def set_selected(self, selected: bool) -> None:
        self.setProperty("selected", selected)
        self.style().unpolish(self)
        self.style().polish(self)


class ClientListPanel(QWidget):
    client_selected = Signal(int)
    edit_requested = Signal(int)
    delete_requested = Signal(int)
    add_client_requested = Signal()
    filters_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._clients: list[Client] = []
        self._selected_id: int | None = None
        self._total = 0
        self._page = 0
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self.filters_changed.emit)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 8, 16)
        layout.setSpacing(12)

        filters = QHBoxLayout()
        filters.setSpacing(8)

        self.company_filter = QComboBox()
        self.company_filter.addItem("All Companies", "all")
        self.company_filter.currentIndexChanged.connect(self._on_filter_change)

        self.status_filter = QComboBox()
        self.status_filter.addItem("All Status", "all")
        for key, cfg in STATUS_CONFIG.items():
            self.status_filter.addItem(cfg.label, key)
        self.status_filter.currentIndexChanged.connect(self._on_filter_change)

        self.sort_filter = QComboBox()
        for key, label in SORT_OPTIONS.items():
            self.sort_filter.addItem(f"Sort: {label}", key)
        self.sort_filter.currentIndexChanged.connect(self._on_filter_change)

        filters.addWidget(self.company_filter)
        filters.addWidget(self.status_filter)
        filters.addWidget(self.sort_filter)
        filters.addStretch()
        layout.addLayout(filters)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0, 0, 4, 0)
        self.list_layout.setSpacing(4)
        self.list_layout.addStretch()

        self.scroll.setWidget(self.list_container)
        layout.addWidget(self.scroll, stretch=1)

        self.empty_state = EmptyState()
        self.empty_state.action_clicked.connect(self.add_client_requested.emit)
        self.empty_state.hide()
        layout.addWidget(self.empty_state)

        pagination = QHBoxLayout()
        self.page_label = QLabel()
        self.page_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px;")
        pagination.addWidget(self.page_label)
        pagination.addStretch()

        self.prev_btn = QPushButton("← Prev")
        self.prev_btn.setObjectName("ghostButton")
        self.prev_btn.clicked.connect(self._prev_page)
        self.next_btn = QPushButton("Next →")
        self.next_btn.setObjectName("ghostButton")
        self.next_btn.clicked.connect(self._next_page)
        pagination.addWidget(self.prev_btn)
        pagination.addWidget(self.next_btn)
        layout.addLayout(pagination)

    def _on_filter_change(self) -> None:
        self._page = 0
        self.filters_changed.emit()

    def get_filters(self) -> dict:
        return {
            "company": self.company_filter.currentData(),
            "status": self.status_filter.currentData(),
            "sort": self.sort_filter.currentData(),
            "offset": self._page * PAGE_SIZE,
            "limit": PAGE_SIZE,
        }

    def set_companies(self, companies: list[str]) -> None:
        current = self.company_filter.currentData()
        self.company_filter.blockSignals(True)
        self.company_filter.clear()
        self.company_filter.addItem("All Companies", "all")
        for c in companies:
            self.company_filter.addItem(c, c)
        idx = self.company_filter.findData(current)
        self.company_filter.setCurrentIndex(idx if idx >= 0 else 0)
        self.company_filter.blockSignals(False)

    def set_company_filter(self, company: str) -> None:
        idx = self.company_filter.findData(company)
        if idx >= 0:
            self.company_filter.setCurrentIndex(idx)

    def set_status_filter(self, status: str) -> None:
        idx = self.status_filter.findData(status)
        if idx >= 0:
            self.status_filter.setCurrentIndex(idx)

    def update_clients(self, clients: list[Client], total: int, search: str = "") -> None:
        self._clients = clients
        self._total = total

        while self.list_layout.count() > 1:
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        has_filters = (
            self.company_filter.currentData() != "all"
            or self.status_filter.currentData() != "all"
            or search
        )

        if not clients:
            self.scroll.hide()
            self.empty_state.show()
            if has_filters or search:
                self.empty_state.configure(
                    "No clients found",
                    "Try a different name, email, company, or status.",
                    show_action=False,
                )
            else:
                self.empty_state.configure(
                    "No clients yet",
                    "Add your first client to get started.",
                    show_action=True,
                )
        else:
            self.empty_state.hide()
            self.scroll.show()
            for client in clients:
                row = ClientRow(client)
                row.clicked.connect(self._on_row_clicked)
                row.edit_requested.connect(self.edit_requested.emit)
                row.delete_requested.connect(self.delete_requested.emit)
                row.set_selected(client.id == self._selected_id)
                self.list_layout.insertWidget(self.list_layout.count() - 1, row)

        start = self._page * PAGE_SIZE + 1 if total else 0
        end = min((self._page + 1) * PAGE_SIZE, total)
        self.page_label.setText(f"Showing {start} to {end} of {total} clients")
        self.prev_btn.setEnabled(self._page > 0)
        self.next_btn.setEnabled((self._page + 1) * PAGE_SIZE < total)

    def select_client(self, client_id: int | None) -> None:
        self._selected_id = client_id
        for i in range(self.list_layout.count() - 1):
            widget = self.list_layout.itemAt(i).widget()
            if isinstance(widget, ClientRow):
                widget.set_selected(widget.client_id == client_id)

    def _on_row_clicked(self, client_id: int) -> None:
        self.select_client(client_id)
        self.client_selected.emit(client_id)

    def _prev_page(self) -> None:
        if self._page > 0:
            self._page -= 1
            self.filters_changed.emit()

    def _next_page(self) -> None:
        if (self._page + 1) * PAGE_SIZE < self._total:
            self._page += 1
            self.filters_changed.emit()

    def get_selected_client_id(self) -> int | None:
        return self._selected_id

    def reset_page(self) -> None:
        self._page = 0

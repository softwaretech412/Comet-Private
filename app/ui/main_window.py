"""Main application window."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QSystemTrayIcon,
    QMenu,
    QVBoxLayout,
    QWidget,
    QApplication,
)

from app import __app_name__, __version__
from app.services.client_service import ClientService
from app.services.hotkey_service import HotkeyService
from app.services.settings_service import AppSettings
from app.ui.client_detail import ClientDetailPanel
from app.ui.client_form import ClientFormDialog
from app.ui.client_list import ClientListPanel
from app.ui.dashboard import DashboardPage
from app.ui.dialogs import confirm_delete_client, input_note, show_error
from app.ui.settings_page import SettingsPage
from app.ui.sidebar import Sidebar
from app.ui.styles import COLORS
from app.ui.widgets.toast import Toast
from app.utils.constants import (
    DEFAULT_WINDOW_HEIGHT,
    DEFAULT_WINDOW_WIDTH,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    SEARCH_DEBOUNCE_MS,
)


class MainWindow(QMainWindow):
    def __init__(self, settings: AppSettings, hotkey_service: HotkeyService):
        super().__init__()
        self.settings = settings
        self.hotkey_service = hotkey_service
        self.client_service = ClientService()
        self._search_text = ""
        self._is_quitting = False

        self.setWindowTitle(__app_name__)
        self.setMinimumSize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)

        self._build_ui()
        self._setup_tray()
        self._setup_shortcuts()
        self._connect_signals()

        QTimer.singleShot(0, self._initial_load)

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar()
        root.addWidget(self.sidebar)

        right = QVBoxLayout()
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(0)

        # Top bar
        top_bar = QFrame()
        top_bar.setObjectName("topBar")
        top_bar.setFixedHeight(64)
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(16, 12, 16, 12)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search clients...")
        self.search_input.setMinimumHeight(36)
        self.search_input.textChanged.connect(self._on_search_changed)
        top_layout.addWidget(self.search_input, stretch=1)

        self.hotkey_hint = QLabel(f"Hotkey: {self.hotkey_service.hotkey_display}")
        self.hotkey_hint.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; padding-left: 8px;")
        top_layout.addWidget(self.hotkey_hint)

        right.addWidget(top_bar)

        # Content stack
        self.stack = QStackedWidget()

        # Clients page (list + detail)
        clients_page = QWidget()
        clients_layout = QHBoxLayout(clients_page)
        clients_layout.setContentsMargins(0, 0, 0, 0)
        clients_layout.setSpacing(0)

        self.client_list = ClientListPanel()
        self.client_list.setMinimumWidth(380)
        self.client_list.setMaximumWidth(520)
        clients_layout.addWidget(self.client_list)

        detail_sep = QFrame()
        detail_sep.setFixedWidth(1)
        detail_sep.setStyleSheet(f"background: {COLORS['border_subtle']};")
        clients_layout.addWidget(detail_sep)

        self.client_detail = ClientDetailPanel()
        clients_layout.addWidget(self.client_detail, stretch=1)

        self.dashboard = DashboardPage()
        self.settings_page = SettingsPage(self.settings)

        self.stack.addWidget(self.dashboard)
        self.stack.addWidget(clients_page)
        self.stack.addWidget(self.settings_page)

        self._page_map = {
            "dashboard": 0,
            "clients": 1,
            "settings": 2,
        }

        right.addWidget(self.stack)
        root.addLayout(right, stretch=1)

        self.toast = Toast(self)
        self.toast.setParent(central)

    def _setup_tray(self) -> None:
        self.tray = QSystemTrayIcon(self)
        self.tray.setToolTip(__app_name__)

        # Use standard icon
        icon = self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon)
        self.tray.setIcon(icon)
        self.setWindowIcon(icon)

        menu = QMenu()
        show_action = menu.addAction("Show Comet")
        show_action.triggered.connect(self.show_and_focus)
        add_action = menu.addAction("Add Client")
        add_action.triggered.connect(self._add_client)
        search_action = menu.addAction("Search Clients")
        search_action.triggered.connect(self._focus_search)
        menu.addSeparator()
        settings_action = menu.addAction("Settings")
        settings_action.triggered.connect(lambda: self._navigate("settings"))
        exit_action = menu.addAction("Exit")
        exit_action.triggered.connect(self.quit_app)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _setup_shortcuts(self) -> None:
        QShortcut(QKeySequence("Ctrl+N"), self, self._add_client)
        QShortcut(QKeySequence("Ctrl+F"), self, self._focus_search)
        QShortcut(QKeySequence("Ctrl+E"), self, self._edit_selected)
        QShortcut(QKeySequence("Delete"), self, self._delete_selected)
        QShortcut(QKeySequence("Return"), self, self._enter_selected)
        QShortcut(QKeySequence("Escape"), self, self._escape_pressed)

    def _connect_signals(self) -> None:
        self.sidebar.page_changed.connect(self._navigate)
        self.client_list.client_selected.connect(self._on_client_selected)
        self.client_list.edit_requested.connect(self._edit_client)
        self.client_list.delete_requested.connect(self._delete_client)
        self.client_list.filters_changed.connect(self.refresh_clients)
        self.client_list.add_client_requested.connect(self._add_client)

        self.client_detail.edit_requested.connect(self._edit_client)
        self.client_detail.copy_email_requested.connect(lambda _: self._show_toast("Email copied"))
        self.client_detail.copy_phone_requested.connect(lambda _: self._show_toast("Phone copied"))
        self.client_detail.delete_requested.connect(self._delete_client)
        self.client_detail.status_changed.connect(self._change_status)
        self.client_detail.add_note_requested.connect(self._add_note)
        self.client_detail.edit_note_requested.connect(self._edit_note)
        self.client_detail.delete_note_requested.connect(self._delete_note)

        self.dashboard.company_clicked.connect(self._filter_by_company)
        self.dashboard.client_clicked.connect(self._open_client)
        self.settings_page.settings_saved.connect(self._on_settings_saved)

        self.hotkey_service.toggled.connect(self.toggle_visibility)

    def _initial_load(self) -> None:
        self.refresh_all()
        self._navigate("dashboard")

    def _navigate(self, page: str) -> None:
        idx = self._page_map.get(page, 0)
        self.stack.setCurrentIndex(idx)
        self.sidebar.set_page(page)
        if page == "dashboard":
            self.refresh_dashboard()

    def refresh_all(self) -> None:
        companies = self.client_service.get_unique_companies()
        self.client_list.set_companies(companies)
        self.refresh_clients()
        self.refresh_dashboard()

    def refresh_clients(self) -> None:
        filters = self.client_list.get_filters()
        clients, total = self.client_service.list_clients(
            search=self._search_text,
            company=filters["company"],
            status=filters["status"],
            sort=filters["sort"],
            offset=filters["offset"],
            limit=filters["limit"],
        )
        self.client_list.update_clients(clients, total, self._search_text)

    def refresh_dashboard(self) -> None:
        stats = self.client_service.get_dashboard_stats()
        self.dashboard.update_stats(stats)

    def _on_search_changed(self, text: str) -> None:
        self._search_text = text
        self.client_list.reset_page()
        if not hasattr(self, "_search_debounce"):
            self._search_debounce = QTimer(self)
            self._search_debounce.setSingleShot(True)
            self._search_debounce.timeout.connect(self.refresh_clients)
        self._search_debounce.start(SEARCH_DEBOUNCE_MS)

    def _on_client_selected(self, client_id: int) -> None:
        client = self.client_service.get_client(client_id)
        notes = self.client_service.get_notes(client_id) if client else []
        self.client_detail.show_client(client, notes)

    def _open_client(self, client_id: int) -> None:
        self._navigate("clients")
        self.client_list.select_client(client_id)
        self._on_client_selected(client_id)

    def _filter_by_company(self, company: str) -> None:
        self._navigate("clients")
        self.client_list.set_company_filter(company)
        self.client_list.reset_page()
        self.refresh_clients()

    def _add_client(self) -> None:
        companies = self.client_service.get_unique_companies()
        dialog = ClientFormDialog(companies, self)
        if dialog.exec():
            data = dialog.get_data()
            client, error = self.client_service.create_client(data, dialog.photo_source)
            if error:
                show_error(self, "Error", error)
                return
            self.refresh_all()
            self._navigate("clients")
            if client:
                self._open_client(client.id)
            self._show_toast("Client added successfully")

    def _edit_client(self, client_id: int) -> None:
        client = self.client_service.get_client(client_id)
        if not client:
            return
        companies = self.client_service.get_unique_companies()
        dialog = ClientFormDialog(companies, self)
        dialog.set_edit_mode(client, companies)
        if dialog.exec():
            data = dialog.get_data()
            updated, error = self.client_service.update_client(
                client_id, data, dialog.photo_source, dialog.remove_photo
            )
            if error:
                show_error(self, "Error", error)
                return
            self.refresh_all()
            self._on_client_selected(client_id)
            self._show_toast("Client updated")

    def _delete_client(self, client_id: int) -> None:
        if not confirm_delete_client(self):
            return
        success, error = self.client_service.delete_client(client_id)
        if not success:
            show_error(self, "Error", error or "Could not delete client.")
            return
        self.client_detail.show_client(None)
        self.refresh_all()
        self._show_toast("Client deleted")

    def _edit_selected(self) -> None:
        client_id = self.client_list.get_selected_client_id()
        if client_id:
            self._edit_client(client_id)

    def _delete_selected(self) -> None:
        client_id = self.client_list.get_selected_client_id()
        if client_id:
            self._delete_client(client_id)

    def _change_status(self, client_id: int, status: str) -> None:
        _, error = self.client_service.update_status(client_id, status)
        if error:
            show_error(self, "Error", error)
            return
        self.refresh_clients()
        self.refresh_dashboard()
        self._show_toast("Status updated")

    def _add_note(self, client_id: int) -> None:
        text, ok = input_note(self, "Add Note")
        if ok and text.strip():
            _, error = self.client_service.add_note(client_id, text.strip())
            if error:
                show_error(self, "Error", error)
                return
            self._on_client_selected(client_id)
            self._show_toast("Note added")

    def _edit_note(self, note_id: int, current: str) -> None:
        text, ok = input_note(self, "Edit Note", current)
        if ok and text.strip():
            _, error = self.client_service.update_note(note_id, text.strip())
            if error:
                show_error(self, "Error", error)
                return
            client_id = self.client_list.get_selected_client_id()
            if client_id:
                self._on_client_selected(client_id)
            self._show_toast("Note updated")

    def _delete_note(self, note_id: int) -> None:
        if self.client_service.delete_note(note_id):
            client_id = self.client_list.get_selected_client_id()
            if client_id:
                self._on_client_selected(client_id)
            self._show_toast("Note deleted")

    def _on_settings_saved(self, settings: AppSettings, needs_restart: bool) -> None:
        self.settings = settings
        if self.hotkey_service.register(settings.normalized_hotkey()):
            self.hotkey_hint.setText(f"Hotkey: {self.hotkey_service.hotkey_display}")
            self._show_toast("Hotkey updated")
        else:
            show_error(
                self,
                "Hotkey Registration Failed",
                "Could not register the new hotkey. Try a different combination or run as administrator.",
            )

        if needs_restart:
            self._show_toast("Data folder saved — restart Comet to apply")

    def _focus_search(self) -> None:
        self.show_and_focus()
        self._navigate("clients")
        self.search_input.setFocus()
        self.search_input.selectAll()

    def _enter_selected(self) -> None:
        client_id = self.client_list.get_selected_client_id()
        if client_id:
            self._on_client_selected(client_id)

    def _escape_pressed(self) -> None:
        self.search_input.clear()
        self.search_input.clearFocus()

    def _show_toast(self, message: str) -> None:
        self.toast.show_message(message)
        # Position toast bottom-right
        geo = self.geometry()
        self.toast.move(geo.width() - self.toast.width() - 40, geo.height() - 80)

    def show_and_focus(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.search_input.setFocus()

    def toggle_visibility(self) -> None:
        if self.isVisible() and not self.isMinimized() and self.isActiveWindow():
            self.hide()
        else:
            self.show_and_focus()

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_and_focus()

    def closeEvent(self, event) -> None:
        if self._is_quitting:
            event.accept()
        else:
            event.ignore()
            self.hide()
            self.tray.showMessage(
                __app_name__,
                "Comet is still running in the system tray.",
                QSystemTrayIcon.MessageIcon.Information,
                2000,
            )

    def quit_app(self) -> None:
        self._is_quitting = True
        self.hotkey_service.unregister()
        self.tray.hide()
        QApplication.quit()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if hasattr(self, "toast"):
            self.toast.move(self.width() - self.toast.width() - 40, self.height() - 80)

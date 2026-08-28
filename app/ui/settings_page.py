"""Settings page."""

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app import __version__
from app.services.settings_service import AppSettings
from app.ui.styles import COLORS
from app.utils.helpers import (
    format_hotkey_display,
    get_bootstrap_dir,
    get_database_path,
    is_folder_writable,
    is_valid_hotkey,
    normalize_hotkey,
)


class SettingsPage(QWidget):
    settings_saved = Signal(object, bool)  # AppSettings, needs_restart

    def __init__(self, settings: AppSettings, parent=None):
        super().__init__(parent)
        self._settings = settings
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Settings")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName("card")
        form = QFormLayout(card)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(14)

        self.hotkey_input = QLineEdit(format_hotkey_display(self._settings.hotkey))
        self.hotkey_input.setPlaceholderText("e.g. Ctrl + Alt + C")
        form.addRow("Global Hotkey", self.hotkey_input)

        folder_row = QWidget()
        folder_layout = QHBoxLayout(folder_row)
        folder_layout.setContentsMargins(0, 0, 0, 0)
        folder_layout.setSpacing(8)

        self.data_folder_input = QLineEdit(
            self._settings.data_folder or str(get_bootstrap_dir())
        )
        self.data_folder_input.setPlaceholderText(str(get_bootstrap_dir()))
        browse_btn = QPushButton("Browse…")
        browse_btn.setObjectName("ghostButton")
        browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        browse_btn.clicked.connect(self._browse_folder)
        folder_layout.addWidget(self.data_folder_input, stretch=1)
        folder_layout.addWidget(browse_btn)
        form.addRow("Data Folder", folder_row)

        db_hint = QLabel(f"Database: {get_database_path()}")
        db_hint.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px;")
        db_hint.setWordWrap(True)
        form.addRow("", db_hint)
        self.db_hint = db_hint

        restart_note = QLabel("Changing the data folder requires restarting Comet.")
        restart_note.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        restart_note.setWordWrap(True)
        form.addRow("", restart_note)

        about = QLabel(f"Comet v{__version__}")
        about.setStyleSheet(f"color: {COLORS['text_muted']};")
        form.addRow("About", about)

        layout.addWidget(card)

        self.error_label = QLabel()
        self.error_label.setStyleSheet(f"color: {COLORS['danger']};")
        self.error_label.hide()
        layout.addWidget(self.error_label)

        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("primaryButton")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._save)
        layout.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        layout.addStretch()

    def _browse_folder(self) -> None:
        start = self.data_folder_input.text().strip() or str(get_bootstrap_dir())
        folder = QFileDialog.getExistingDirectory(self, "Select Data Folder", start)
        if folder:
            self.data_folder_input.setText(folder)

    def _save(self) -> None:
        hotkey_raw = self.hotkey_input.text().strip()
        if not hotkey_raw:
            hotkey_raw = self._settings.hotkey
        if not is_valid_hotkey(hotkey_raw):
            self.error_label.setText("Invalid hotkey. Use format like Ctrl + Alt + C")
            self.error_label.show()
            return

        folder_raw = self.data_folder_input.text().strip()
        folder_path = Path(folder_raw).expanduser() if folder_raw else get_bootstrap_dir()
        try:
            folder_path = folder_path.resolve()
        except OSError:
            self.error_label.setText("Invalid folder path.")
            self.error_label.show()
            return

        if not is_folder_writable(folder_path):
            self.error_label.setText("Selected folder is not writable. Choose another location.")
            self.error_label.show()
            return

        bootstrap = get_bootstrap_dir()
        new_data_folder = "" if folder_path.resolve() == bootstrap.resolve() else str(folder_path)
        old_data_folder = self._settings.data_folder
        old_hotkey = self._settings.normalized_hotkey()

        self._settings.hotkey = normalize_hotkey(hotkey_raw)
        self._settings.data_folder = new_data_folder
        self._settings.save()

        self.hotkey_input.setText(format_hotkey_display(self._settings.hotkey))
        self.data_folder_input.setText(str(folder_path))
        self.error_label.hide()

        needs_restart = new_data_folder != old_data_folder
        self.db_hint.setText(f"Database: {folder_path / 'clients.db'}")
        if needs_restart:
            self.db_hint.setText(
                f"Database (restart required): {folder_path / 'clients.db'}"
            )

        self.settings_saved.emit(self._settings, needs_restart)


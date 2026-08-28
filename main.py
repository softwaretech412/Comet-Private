"""Comet entry point."""

from __future__ import annotations

import os
import sys

# Ensure project root is on path (dev + PyInstaller)
_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
os.chdir(_ROOT)

from PySide6.QtCore import Qt
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QMessageBox

from app import __app_name__, __version__
from app.database.database import init_database
from app.services.hotkey_service import HotkeyService
from app.services.settings_service import AppSettings
from app.ui.main_window import MainWindow
from app.ui.styles import apply_theme
from app.utils.helpers import configure_data_dir, get_app_data_dir, get_bootstrap_dir


SINGLE_INSTANCE_KEY = "CometSingleInstance"


def ensure_single_instance(app: QApplication) -> QLocalServer | None:
    """Return server if this is the primary instance, else activate existing and exit."""
    socket = QLocalSocket()
    socket.connectToServer(SINGLE_INSTANCE_KEY)
    if socket.waitForConnected(500):
        socket.write(b"SHOW")
        socket.flush()
        socket.waitForBytesWritten(500)
        socket.disconnectFromServer()
        return None

    server = QLocalServer()
    QLocalServer.removeServer(SINGLE_INSTANCE_KEY)
    if not server.listen(SINGLE_INSTANCE_KEY):
        return None
    return server


def _configure_storage(settings: AppSettings) -> None:
    if settings.data_folder:
        configure_data_dir(settings.data_folder)
    get_bootstrap_dir()
    get_app_data_dir()


def _init_storage(settings: AppSettings) -> bool:
    try:
        _configure_storage(settings)
        init_database()
        return True
    except Exception as first_error:
        if settings.data_folder:
            try:
                settings.data_folder = ""
                settings.save()
                configure_data_dir(None)
                get_app_data_dir()
                init_database()
                QMessageBox.warning(
                    None,
                    "Data Folder Reset",
                    "Comet could not open the database in the configured data folder.\n"
                    "The folder setting was reset to the default location.\n\n"
                    f"Details: {first_error}",
                )
                return True
            except Exception:
                pass

        QMessageBox.critical(
            None,
            "Database Error",
            "Comet could not open its database.\n\n"
            "Try these steps:\n"
            "1. Close any other Comet windows\n"
            "2. Restart the app\n"
            "3. If it still fails, check the data folder in Settings\n\n"
            f"Details: {first_error}",
        )
        return False


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setApplicationVersion(__version__)
    app.setQuitOnLastWindowClosed(False)

    server = ensure_single_instance(app)
    if server is None:
        return 0

    settings = AppSettings.load()
    if not _init_storage(settings):
        return 1

    apply_theme(app)

    hotkey_service = HotkeyService()
    if not hotkey_service.register(settings.normalized_hotkey()):
        QMessageBox.warning(
            None,
            "Hotkey Registration Failed",
            f"Could not register the global hotkey {settings.hotkey}.\n"
            "The application will still work, but the hotkey may not be available.\n"
            "Try running as administrator if the issue persists.",
        )

    window = MainWindow(settings, hotkey_service)

    def on_new_connection():
        conn = server.nextPendingConnection()
        if conn:
            conn.readyRead.connect(lambda: _handle_connection(conn, window))

    server.newConnection.connect(on_new_connection)
    window.show()

    return app.exec()


def _handle_connection(conn: QLocalSocket, window: MainWindow) -> None:
    if conn.bytesAvailable() or conn.waitForReadyRead(500):
        window.show_and_focus()
    conn.disconnectFromServer()


if __name__ == "__main__":
    sys.exit(main())

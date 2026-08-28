"""Common dialogs."""

from PySide6.QtWidgets import QInputDialog, QMessageBox


def confirm_delete(parent, title: str, message: str) -> bool:
    reply = QMessageBox.question(
        parent,
        title,
        message,
        QMessageBox.StandardButton.Cancel | QMessageBox.StandardButton.Yes,
        QMessageBox.StandardButton.Cancel,
    )
    return reply == QMessageBox.StandardButton.Yes


def confirm_delete_client(parent) -> bool:
    return confirm_delete(
        parent,
        "Delete this client?",
        "This action cannot be undone.\nAll associated notes will also be deleted.",
    )


def show_error(parent, title: str, message: str) -> None:
    QMessageBox.warning(parent, title, message)


def input_note(parent, title: str = "Add Note", initial: str = "") -> tuple[str, bool]:
    text, ok = QInputDialog.getMultiLineText(parent, title, "Note content:", initial)
    return text, ok

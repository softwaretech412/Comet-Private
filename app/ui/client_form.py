"""Client add/edit form dialog."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from app.database.models import Client
from app.ui.styles import COLORS
from app.ui.widgets.avatar import AvatarWidget
from app.utils.constants import DEFAULT_STATUS, STATUS_CONFIG


class ClientFormDialog(QDialog):
    def __init__(self, companies: list[str] | None = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Client")
        self.setMinimumWidth(520)
        self.setModal(True)
        self._photo_source = ""
        self._remove_photo = False
        self._editing_id: int | None = None
        self._companies = companies or []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Add Client")
        title.setObjectName("pageTitle")
        self.title_label = title
        layout.addWidget(title)

        photo_row = QHBoxLayout()
        self.avatar = AvatarWidget(72)
        photo_row.addWidget(self.avatar)
        photo_row.addStretch()
        self.photo_btn = QPushButton("Choose Photo")
        self.photo_btn.clicked.connect(self._choose_photo)
        self.remove_photo_btn = QPushButton("Remove")
        self.remove_photo_btn.setObjectName("ghostButton")
        self.remove_photo_btn.clicked.connect(self._remove_photo_action)
        self.remove_photo_btn.hide()
        photo_row.addWidget(self.photo_btn)
        photo_row.addWidget(self.remove_photo_btn)
        layout.addLayout(photo_row)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.full_name = QLineEdit()
        self.full_name.setPlaceholderText("Required")
        form.addRow("Full Name *", self.full_name)

        self.email = QLineEdit()
        self.email.setPlaceholderText("email@example.com")
        form.addRow("Email", self.email)

        self.phone = QLineEdit()
        form.addRow("Phone", self.phone)

        self.address = QLineEdit()
        form.addRow("Address", self.address)

        self.company = QComboBox()
        self.company.setEditable(True)
        self.company.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.company.addItem("")
        for c in self._companies:
            self.company.addItem(c)
        form.addRow("Company", self.company)

        self.description = QTextEdit()
        self.description.setMaximumHeight(80)
        form.addRow("Description", self.description)

        self.telegram = QLineEdit()
        form.addRow("Telegram", self.telegram)

        self.discord = QLineEdit()
        form.addRow("Discord", self.discord)

        self.website = QLineEdit()
        form.addRow("Website", self.website)

        self.other_contact = QLineEdit()
        form.addRow("Other Contact", self.other_contact)

        self.status = QComboBox()
        for key, cfg in STATUS_CONFIG.items():
            self.status.addItem(cfg.label, key)
        idx = self.status.findData(DEFAULT_STATUS)
        self.status.setCurrentIndex(idx if idx >= 0 else 0)
        form.addRow("Status", self.status)

        layout.addLayout(form)

        self.error_label = QLabel()
        self.error_label.setStyleSheet(f"color: {COLORS['danger']};")
        self.error_label.hide()
        layout.addWidget(self.error_label)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Save Client")
        save.setObjectName("primaryButton")
        save.clicked.connect(self._validate_and_accept)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def set_edit_mode(self, client: Client, companies: list[str]) -> None:
        self._editing_id = client.id
        self.title_label.setText("Edit Client")
        self.setWindowTitle("Edit Client")
        self._companies = companies
        self.company.clear()
        self.company.addItem("")
        for c in companies:
            self.company.addItem(c)
        if client.company and client.company not in companies:
            self.company.addItem(client.company)

        self.full_name.setText(client.full_name)
        self.email.setText(client.email or "")
        self.phone.setText(client.phone or "")
        self.address.setText(client.address or "")
        self.company.setCurrentText(client.company or "")
        self.description.setPlainText(client.description or "")
        self.telegram.setText(client.telegram or "")
        self.discord.setText(client.discord or "")
        self.website.setText(client.website or "")
        self.other_contact.setText(client.other_contact or "")
        idx = self.status.findData(client.status)
        self.status.setCurrentIndex(idx if idx >= 0 else 0)
        self.avatar.set_client(client.full_name, client.photo_path)
        if client.photo_path:
            self.remove_photo_btn.show()

    def _choose_photo(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Photo",
            "",
            "Images (*.png *.jpg *.jpeg *.webp)",
        )
        if path:
            self._photo_source = path
            self._remove_photo = False
            name = self.full_name.text() or "Client"
            self.avatar.set_client(name, path)
            self.remove_photo_btn.show()

    def _remove_photo_action(self) -> None:
        self._photo_source = ""
        self._remove_photo = True
        self.avatar.set_client(self.full_name.text() or "Client", "")
        self.remove_photo_btn.hide()

    def _validate_and_accept(self) -> None:
        if not self.full_name.text().strip():
            self.error_label.setText("Full name is required.")
            self.error_label.show()
            return
        self.error_label.hide()
        self.accept()

    def get_data(self) -> dict:
        company_text = self.company.currentText().strip()
        return {
            "full_name": self.full_name.text().strip(),
            "email": self.email.text().strip(),
            "phone": self.phone.text().strip(),
            "address": self.address.text().strip(),
            "company": company_text,
            "description": self.description.toPlainText().strip(),
            "telegram": self.telegram.text().strip(),
            "discord": self.discord.text().strip(),
            "website": self.website.text().strip(),
            "other_contact": self.other_contact.text().strip(),
            "status": self.status.currentData(),
        }

    @property
    def photo_source(self) -> str:
        return self._photo_source

    @property
    def remove_photo(self) -> bool:
        return self._remove_photo

    @property
    def editing_id(self) -> int | None:
        return self._editing_id

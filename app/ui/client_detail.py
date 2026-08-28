"""Client detail panel."""

from __future__ import annotations

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.database.models import Client, Note
from app.ui.styles import COLORS
from app.ui.widgets.avatar import AvatarWidget
from app.ui.widgets.status_badge import StatusBadge
from app.utils.constants import STATUS_CONFIG
from app.utils.helpers import format_date, normalize_telegram, normalize_website


class NoteCard(QFrame):
    edit_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, note: Note, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        content = QLabel(note.content)
        content.setWordWrap(True)
        content.setStyleSheet(f"color: {COLORS['text_primary']};")
        layout.addWidget(content)

        meta = QHBoxLayout()
        date_label = QLabel(format_date(note.created_at))
        date_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
        meta.addWidget(date_label)
        if note.author:
            author = QLabel(f"by {note.author}")
            author.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
            meta.addWidget(author)
        meta.addStretch()

        edit_btn = QPushButton("Edit")
        edit_btn.setObjectName("ghostButton")
        edit_btn.setFixedHeight(24)
        edit_btn.clicked.connect(lambda: self.edit_requested.emit(note.id))
        delete_btn = QPushButton("Delete")
        delete_btn.setObjectName("ghostButton")
        delete_btn.setFixedHeight(24)
        delete_btn.clicked.connect(lambda: self.delete_requested.emit(note.id))
        meta.addWidget(edit_btn)
        meta.addWidget(delete_btn)
        layout.addLayout(meta)


class ClientDetailPanel(QWidget):
    edit_requested = Signal(int)
    delete_requested = Signal(int)
    status_changed = Signal(int, str)
    add_note_requested = Signal(int)
    edit_note_requested = Signal(int, str)
    delete_note_requested = Signal(int)
    copy_email_requested = Signal(str)
    copy_phone_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._client: Client | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 16, 16, 16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        self.layout = QVBoxLayout(container)
        self.layout.setContentsMargins(0, 0, 8, 0)
        self.layout.setSpacing(16)

        self.placeholder = QLabel("Select a client to view details")
        self.placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.placeholder.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 15px; padding: 80px;")
        self.layout.addWidget(self.placeholder)

        self.content = QWidget()
        content_layout = QVBoxLayout(self.content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(16)

        # Header
        header = QFrame()
        header.setObjectName("card")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(20, 20, 20, 20)
        header_layout.setSpacing(12)

        top_row = QHBoxLayout()
        self.avatar = AvatarWidget(80)
        top_row.addWidget(self.avatar)
        top_row.addStretch()

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.edit_btn = QPushButton("Edit Client")
        self.edit_btn.setObjectName("primaryButton")
        self.edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.edit_btn.clicked.connect(self._on_edit)
        self.delete_btn = QPushButton("Delete Client")
        self.delete_btn.setObjectName("dangerButton")
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.clicked.connect(self._on_delete)
        actions.addWidget(self.edit_btn)
        actions.addWidget(self.delete_btn)
        top_row.addLayout(actions)
        header_layout.addLayout(top_row)

        self.name_label = QLabel()
        self.name_label.setStyleSheet("font-size: 22px; font-weight: 700;")
        header_layout.addWidget(self.name_label)

        status_row = QHBoxLayout()
        self.status_combo = QComboBox()
        for key, cfg in STATUS_CONFIG.items():
            self.status_combo.addItem(cfg.label, key)
        self.status_combo.currentIndexChanged.connect(self._on_status_change)
        self.status_badge = StatusBadge()
        status_row.addWidget(self.status_combo)
        status_row.addWidget(self.status_badge)
        status_row.addStretch()
        header_layout.addLayout(status_row)

        self.contact_layout = QVBoxLayout()
        self.contact_layout.setSpacing(8)
        header_layout.addLayout(self.contact_layout)

        social_row = QHBoxLayout()
        social_row.setSpacing(8)
        self.telegram_btn = QPushButton("Telegram")
        self.telegram_btn.setObjectName("ghostButton")
        self.telegram_btn.clicked.connect(lambda: self._open_link("telegram"))
        self.discord_btn = QPushButton("Discord")
        self.discord_btn.setObjectName("ghostButton")
        self.discord_btn.clicked.connect(lambda: self._open_link("discord"))
        self.website_btn = QPushButton("Website")
        self.website_btn.setObjectName("ghostButton")
        self.website_btn.clicked.connect(lambda: self._open_link("website"))
        self.copy_email_btn = QPushButton("Copy Email")
        self.copy_email_btn.setObjectName("ghostButton")
        self.copy_email_btn.clicked.connect(self._copy_email)
        self.copy_phone_btn = QPushButton("Copy Phone")
        self.copy_phone_btn.setObjectName("ghostButton")
        self.copy_phone_btn.clicked.connect(self._copy_phone)
        for btn in (
            self.telegram_btn,
            self.discord_btn,
            self.website_btn,
            self.copy_email_btn,
            self.copy_phone_btn,
        ):
            social_row.addWidget(btn)
        social_row.addStretch()
        header_layout.addLayout(social_row)

        content_layout.addWidget(header)

        # Description
        desc_card = QFrame()
        desc_card.setObjectName("card")
        desc_layout = QVBoxLayout(desc_card)
        desc_layout.setContentsMargins(16, 14, 16, 14)
        desc_title = QLabel("Description")
        desc_title.setObjectName("cardTitle")
        desc_layout.addWidget(desc_title)
        self.desc_label = QLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet(f"color: {COLORS['text_secondary']};")
        desc_layout.addWidget(self.desc_label)
        content_layout.addWidget(desc_card)

        # Info grid
        info_card = QFrame()
        info_card.setObjectName("card")
        info_layout = QGridLayout(info_card)
        info_layout.setContentsMargins(16, 14, 16, 14)
        info_layout.setSpacing(12)
        info_title = QLabel("Contact Details")
        info_title.setObjectName("cardTitle")
        info_layout.addWidget(info_title, 0, 0, 1, 2)
        self.info_labels: dict[str, QLabel] = {}
        fields = [
            ("company", "Company"),
            ("email", "Email"),
            ("phone", "Phone"),
            ("address", "Address"),
            ("telegram", "Telegram"),
            ("discord", "Discord"),
            ("website", "Website"),
            ("other_contact", "Other"),
        ]
        for i, (key, label) in enumerate(fields):
            row = i // 2 + 1
            col = (i % 2) * 2
            lbl = QLabel(label)
            lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px;")
            val = QLabel("—")
            val.setWordWrap(True)
            val.setStyleSheet(f"color: {COLORS['text_primary']}; font-weight: 500;")
            info_layout.addWidget(lbl, row, col)
            info_layout.addWidget(val, row, col + 1)
            self.info_labels[key] = val
        content_layout.addWidget(info_card)

        # Notes
        notes_card = QFrame()
        notes_card.setObjectName("card")
        notes_layout = QVBoxLayout(notes_card)
        notes_layout.setContentsMargins(16, 14, 16, 14)
        notes_header = QHBoxLayout()
        notes_title = QLabel("Recent Notes")
        notes_title.setObjectName("cardTitle")
        notes_header.addWidget(notes_title)
        notes_header.addStretch()
        self.add_note_btn = QPushButton("+ Add Note")
        self.add_note_btn.setObjectName("primaryButton")
        self.add_note_btn.clicked.connect(self._on_add_note)
        notes_header.addWidget(self.add_note_btn)
        notes_layout.addLayout(notes_header)

        self.notes_container = QVBoxLayout()
        self.notes_container.setSpacing(8)
        notes_layout.addLayout(self.notes_container)
        content_layout.addWidget(notes_card)

        content_layout.addStretch()
        self.content.hide()
        self.layout.addWidget(self.content)
        self.layout.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll)

    def show_client(self, client: Client | None, notes: list[Note] | None = None) -> None:
        self._client = client
        if not client:
            self.placeholder.show()
            self.content.hide()
            return

        self.placeholder.hide()
        self.content.show()

        self.avatar.set_client(client.full_name, client.photo_path)
        self.name_label.setText(client.full_name)

        self.status_combo.blockSignals(True)
        idx = self.status_combo.findData(client.status)
        self.status_combo.setCurrentIndex(idx if idx >= 0 else 0)
        self.status_combo.blockSignals(False)
        self.status_badge.set_status(client.status)

        self._clear_layout(self.contact_layout)
        contacts = [
            ("✉", client.email),
            ("☎", client.phone),
            ("📍", client.address),
            ("🏷", client.company),
        ]
        for icon, value in contacts:
            if value:
                lbl = QLabel(f"{icon}  {value}")
                lbl.setStyleSheet(f"color: {COLORS['text_secondary']};")
                if icon == "🏷":
                    lbl.setStyleSheet(f"color: {COLORS['accent_light']}; font-weight: 500;")
                self.contact_layout.addWidget(lbl)

        self.desc_label.setText(client.description or "No description provided.")
        self.info_labels["company"].setText(client.company or "—")
        self.info_labels["email"].setText(client.email or "—")
        self.info_labels["phone"].setText(client.phone or "—")
        self.info_labels["address"].setText(client.address or "—")
        self.info_labels["telegram"].setText(client.telegram or "—")
        self.info_labels["discord"].setText(client.discord or "—")
        self.info_labels["website"].setText(client.website or "—")
        self.info_labels["other_contact"].setText(client.other_contact or "—")

        self.telegram_btn.setVisible(bool(client.telegram))
        self.discord_btn.setVisible(bool(client.discord))
        self.website_btn.setVisible(bool(client.website))
        self.copy_email_btn.setVisible(bool(client.email))
        self.copy_phone_btn.setVisible(bool(client.phone))

        self._clear_layout(self.notes_container)
        notes = notes or []
        if not notes:
            empty = QLabel("No notes yet.")
            empty.setStyleSheet(f"color: {COLORS['text_muted']}; padding: 8px 0;")
            self.notes_container.addWidget(empty)
        else:
            for note in notes:
                card = NoteCard(note)
                card.edit_requested.connect(
                    lambda nid, c=note.content: self.edit_note_requested.emit(nid, c)
                )
                card.delete_requested.connect(self.delete_note_requested.emit)
                self.notes_container.addWidget(card)

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _on_edit(self) -> None:
        if self._client:
            self.edit_requested.emit(self._client.id)

    def _on_delete(self) -> None:
        if self._client:
            self.delete_requested.emit(self._client.id)

    def _on_status_change(self) -> None:
        if self._client:
            status = self.status_combo.currentData()
            self.status_badge.set_status(status)
            self.status_changed.emit(self._client.id, status)

    def _on_add_note(self) -> None:
        if self._client:
            self.add_note_requested.emit(self._client.id)

    def _open_link(self, link_type: str) -> None:
        if not self._client:
            return
        if link_type == "telegram" and self._client.telegram:
            url = normalize_telegram(self._client.telegram)
            QDesktopServices.openUrl(QUrl(url))
        elif link_type == "website" and self._client.website:
            url = normalize_website(self._client.website)
            if url:
                QDesktopServices.openUrl(QUrl(url))
        elif link_type == "discord" and self._client.discord:
            pass  # Discord usernames aren't direct URLs

    def _copy_email(self) -> None:
        if self._client and self._client.email:
            from PySide6.QtWidgets import QApplication

            QApplication.clipboard().setText(self._client.email)
            self.copy_email_requested.emit(self._client.email)

    def _copy_phone(self) -> None:
        if self._client and self._client.phone:
            from PySide6.QtWidgets import QApplication

            QApplication.clipboard().setText(self._client.phone)
            self.copy_phone_requested.emit(self._client.phone)

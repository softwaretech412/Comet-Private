"""Application stylesheet and dark theme."""

from __future__ import annotations

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication


COLORS = {
    "bg_primary": "#0F1117",
    "bg_secondary": "#161B22",
    "bg_card": "#1C2128",
    "bg_hover": "#21262D",
    "bg_selected": "#2D1B69",
    "border": "#30363D",
    "border_subtle": "#21262D",
    "text_primary": "#E6EDF3",
    "text_secondary": "#8B949E",
    "text_muted": "#6E7681",
    "accent": "#7C3AED",
    "accent_hover": "#6D28D9",
    "accent_light": "#A78BFA",
    "danger": "#EF4444",
    "success": "#34D399",
}


def get_stylesheet() -> str:
    c = COLORS
    return f"""
    * {{
        font-family: "Segoe UI", "Inter", "SF Pro Display", sans-serif;
        font-size: 13px;
        outline: none;
    }}

    QMainWindow, QDialog {{
        background-color: {c['bg_primary']};
        color: {c['text_primary']};
    }}

    QWidget {{
        background-color: transparent;
        color: {c['text_primary']};
    }}

    QScrollArea {{
        border: none;
        background: transparent;
    }}

    QScrollBar:vertical {{
        background: {c['bg_secondary']};
        width: 8px;
        border-radius: 4px;
        margin: 0;
    }}

    QScrollBar::handle:vertical {{
        background: {c['border']};
        border-radius: 4px;
        min-height: 30px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: {c['text_muted']};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}

    QScrollBar:horizontal {{
        background: {c['bg_secondary']};
        height: 8px;
        border-radius: 4px;
    }}

    QScrollBar::handle:horizontal {{
        background: {c['border']};
        border-radius: 4px;
        min-width: 30px;
    }}

    QLineEdit, QTextEdit, QPlainTextEdit {{
        background-color: {c['bg_secondary']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 8px 12px;
        color: {c['text_primary']};
        selection-background-color: {c['accent']};
    }}

    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
        border-color: {c['accent']};
    }}

    QLineEdit:disabled {{
        color: {c['text_muted']};
    }}

    QComboBox {{
        background-color: {c['bg_secondary']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 6px 12px;
        color: {c['text_primary']};
        min-height: 20px;
    }}

    QComboBox:hover {{
        border-color: {c['text_muted']};
    }}

    QComboBox:focus {{
        border-color: {c['accent']};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}

    QComboBox QAbstractItemView {{
        background-color: {c['bg_card']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        selection-background-color: {c['accent']};
        color: {c['text_primary']};
        padding: 4px;
        outline: none;
    }}

    QPushButton {{
        background-color: {c['bg_card']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 8px 16px;
        color: {c['text_primary']};
        font-weight: 500;
        outline: none;
    }}

    QPushButton:hover {{
        background-color: {c['bg_hover']};
        border-color: {c['text_muted']};
    }}

    QPushButton:pressed {{
        background-color: {c['bg_secondary']};
        border-color: {c['border']};
    }}

    QPushButton:focus {{
        outline: none;
        border: 1px solid {c['border']};
    }}

    QPushButton#primaryButton {{
        background-color: {c['accent']};
        border: none;
        color: white;
        font-weight: 600;
        outline: none;
    }}

    QPushButton#primaryButton:hover {{
        background-color: {c['accent_hover']};
    }}

    QPushButton#primaryButton:pressed {{
        background-color: {c['accent_hover']};
        border: none;
    }}

    QPushButton#primaryButton:focus {{
        outline: none;
        border: none;
    }}

    QPushButton#dangerButton {{
        background-color: transparent;
        border: 1px solid {c['danger']};
        color: {c['danger']};
        outline: none;
    }}

    QPushButton#dangerButton:hover {{
        background-color: rgba(239, 68, 68, 0.1);
    }}

    QPushButton#dangerButton:focus {{
        outline: none;
        border: 1px solid {c['danger']};
    }}

    QPushButton#ghostButton {{
        background: transparent;
        border: none;
        color: {c['text_secondary']};
        outline: none;
    }}

    QPushButton#ghostButton:hover {{
        color: {c['text_primary']};
        background: {c['bg_hover']};
    }}

    QPushButton#ghostButton:pressed {{
        background: {c['bg_hover']};
        border: none;
    }}

    QPushButton#ghostButton:focus {{
        outline: none;
        border: none;
    }}

    QPushButton#sidebarButton {{
        background: transparent;
        border: none;
        border-radius: 8px;
        padding: 10px 14px;
        text-align: left;
        color: {c['text_secondary']};
        font-weight: 500;
        outline: none;
    }}

    QPushButton#sidebarButton:hover {{
        background-color: {c['bg_hover']};
        color: {c['text_primary']};
    }}

    QPushButton#sidebarButton:focus {{
        outline: none;
        border: none;
    }}

    QPushButton#sidebarButton[active="true"] {{
        background-color: {c['bg_selected']};
        color: {c['accent_light']};
    }}

    QLabel#sectionTitle {{
        font-size: 11px;
        font-weight: 600;
        color: {c['text_muted']};
        text-transform: uppercase;
        letter-spacing: 1px;
    }}

    QLabel#pageTitle {{
        font-size: 22px;
        font-weight: 700;
        color: {c['text_primary']};
    }}

    QLabel#cardTitle {{
        font-size: 14px;
        font-weight: 600;
        color: {c['text_primary']};
    }}

    QFrame#card {{
        background-color: {c['bg_card']};
        border: 1px solid {c['border_subtle']};
        border-radius: 12px;
    }}

    QFrame#sidebar {{
        background-color: {c['bg_secondary']};
        border-right: 1px solid {c['border_subtle']};
    }}

    QFrame#topBar {{
        background-color: {c['bg_secondary']};
        border-bottom: 1px solid {c['border_subtle']};
    }}

    QFrame#clientRow {{
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
        outline: none;
    }}

    QFrame#clientRow:hover {{
        background-color: {c['bg_hover']};
    }}

    QFrame#clientRow[selected="true"] {{
        background-color: {c['bg_selected']};
        border-color: {c['accent']};
    }}

    QFrame#clientRow:focus {{
        outline: none;
        border: 1px solid transparent;
    }}

    QMenu {{
        background-color: {c['bg_card']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 4px;
    }}

    QMenu::item {{
        padding: 6px 24px;
        border-radius: 4px;
    }}

    QMenu::item:selected {{
        background-color: {c['bg_hover']};
    }}

    QToolTip {{
        background-color: {c['bg_card']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 6px 10px;
    }}
    """


def apply_theme(app: QApplication) -> None:
    c = COLORS
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(c["bg_primary"]))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(c["text_primary"]))
    palette.setColor(QPalette.ColorRole.Base, QColor(c["bg_secondary"]))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(c["bg_card"]))
    palette.setColor(QPalette.ColorRole.Text, QColor(c["text_primary"]))
    palette.setColor(QPalette.ColorRole.Button, QColor(c["bg_card"]))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(c["text_primary"]))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(c["accent"]))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
    app.setPalette(palette)
    app.setStyle("Fusion")
    app.setStyleSheet(get_stylesheet())

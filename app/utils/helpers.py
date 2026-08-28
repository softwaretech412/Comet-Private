"""Utility helpers for paths, validation, and formatting."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from app.utils.constants import APP_NAME


_data_dir_override: Path | None = None


def get_bootstrap_dir() -> Path:
    """Fixed location for settings.json (never changes with user config)."""
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    data_dir = base / APP_NAME.replace(" ", "")
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def configure_data_dir(path: str | Path | None) -> None:
    """Set the active data folder used for database and photos."""
    global _data_dir_override
    if path:
        folder = Path(path).expanduser().resolve()
        folder.mkdir(parents=True, exist_ok=True)
        if not is_folder_writable(folder):
            raise PermissionError(f"Data folder is not writable: {folder}")
        _data_dir_override = folder
    else:
        _data_dir_override = None


def is_folder_writable(folder: Path) -> bool:
    """Check whether a directory can be written to."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        test_file = folder / ".comet_write_test"
        test_file.write_text("ok", encoding="utf-8")
        test_file.unlink()
        return True
    except OSError:
        return False


def get_app_data_dir() -> Path:
    """Return the configured data directory."""
    if _data_dir_override is not None:
        _data_dir_override.mkdir(parents=True, exist_ok=True)
        return _data_dir_override
    return get_bootstrap_dir()


def get_photos_dir() -> Path:
    photos = get_app_data_dir() / "photos"
    photos.mkdir(parents=True, exist_ok=True)
    return photos


def get_database_path() -> Path:
    return get_app_data_dir() / "clients.db"


def get_settings_path() -> Path:
    return get_bootstrap_dir() / "settings.json"


def normalize_hotkey(value: str) -> str:
    return value.lower().replace(" ", "")


def is_valid_hotkey(value: str) -> bool:
    """Validate hotkey format like ctrl+alt+c."""
    normalized = normalize_hotkey(value)
    if not normalized:
        return False
    parts = normalized.split("+")
    if len(parts) < 2:
        return False
    modifiers = {"ctrl", "alt", "shift", "win", "cmd", "super"}
    has_key = False
    for part in parts:
        if not part:
            return False
        if part in modifiers:
            continue
        if len(part) == 1 and part.isalnum():
            has_key = True
            continue
        if part in {"space", "tab", "enter", "esc", "escape", "insert", "delete", "home", "end"}:
            has_key = True
            continue
        if part.startswith("f") and part[1:].isdigit():
            has_key = True
            continue
        return False
    return has_key


def format_hotkey_display(value: str) -> str:
    return " + ".join(part.upper() for part in normalize_hotkey(value).split("+"))


def get_initials(name: str) -> str:
    """Generate avatar initials from a full name."""
    if not name or not name.strip():
        return "?"
    parts = name.strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[-1][0]).upper()
    return name.strip()[:2].upper()


def format_date(dt) -> str:
    if dt is None:
        return ""
    return dt.strftime("%b %d, %Y")


def format_datetime(dt) -> str:
    if dt is None:
        return ""
    return dt.strftime("%b %d, %Y %H:%M")


def is_valid_email(email: str) -> bool:
    if not email:
        return True
    pattern = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def normalize_telegram(value: str) -> str:
    if not value:
        return ""
    value = value.strip()
    if value.startswith("http"):
        return value
    username = value.lstrip("@")
    return f"https://t.me/{username}"


def normalize_discord(value: str) -> str:
    if not value:
        return ""
    return value.strip()


def normalize_website(value: str) -> str:
    if not value:
        return ""
    value = value.strip()
    if not value.startswith(("http://", "https://")):
        value = "https://" + value
    parsed = urlparse(value)
    if parsed.scheme and parsed.netloc:
        return value
    return ""


def resource_path(relative: str) -> Path:
    """Resolve resource path for dev and PyInstaller."""
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent
    return base / "resources" / relative

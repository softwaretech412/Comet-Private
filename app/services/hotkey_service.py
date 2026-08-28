"""Global hotkey service using keyboard library."""

from __future__ import annotations

import threading
from typing import Callable, Optional

from PySide6.QtCore import QObject, Signal


class HotkeyService(QObject):
    """Bridge keyboard library callbacks to Qt main thread."""

    toggled = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._hotkey: str = "ctrl+alt+c"
        self._registered = False
        self._lock = threading.Lock()

    def register(self, hotkey: str) -> bool:
        self.unregister()
        self._hotkey = hotkey.lower().replace(" ", "")
        try:
            import keyboard

            keyboard.add_hotkey(self._hotkey, self._on_hotkey, suppress=False)
            self._registered = True
            return True
        except Exception:
            self._registered = False
            return False

    def unregister(self) -> None:
        if not self._registered:
            return
        try:
            import keyboard

            keyboard.remove_hotkey(self._hotkey)
        except Exception:
            pass
        self._registered = False

    def _on_hotkey(self) -> None:
        self.toggled.emit()

    @property
    def is_registered(self) -> bool:
        return self._registered

    @property
    def hotkey_display(self) -> str:
        parts = self._hotkey.split("+")
        return " + ".join(p.upper() for p in parts)

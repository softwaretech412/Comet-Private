"""Application settings persistence."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

from app.utils.constants import DEFAULT_HOTKEY
from app.utils.helpers import get_settings_path


@dataclass
class AppSettings:
    hotkey: str = DEFAULT_HOTKEY
    data_folder: str = ""
    start_minimized: bool = False

    @classmethod
    def load(cls) -> "AppSettings":
        path = get_settings_path()
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                return cls(
                    hotkey=data.get("hotkey", DEFAULT_HOTKEY),
                    data_folder=data.get("data_folder", ""),
                    start_minimized=data.get("start_minimized", False),
                )
            except (json.JSONDecodeError, OSError):
                pass
        return cls()

    def save(self) -> None:
        path = get_settings_path()
        path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    def normalized_hotkey(self) -> str:
        return self.hotkey.lower().replace(" ", "")

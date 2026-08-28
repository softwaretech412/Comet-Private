"""Application-wide constants and status configuration."""

from dataclasses import dataclass


APP_NAME = "Comet"
APP_VERSION = "1.0.0"
DEFAULT_HOTKEY = "ctrl+alt+c"
MIN_WINDOW_WIDTH = 1100
MIN_WINDOW_HEIGHT = 700
DEFAULT_WINDOW_WIDTH = 1440
DEFAULT_WINDOW_HEIGHT = 900
SEARCH_DEBOUNCE_MS = 200
PHOTO_MAX_SIZE = 512
THUMBNAIL_SIZE = 128
AVATAR_SIZE = 160
LIST_AVATAR_SIZE = 44
SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
PAGE_SIZE = 25


@dataclass(frozen=True)
class StatusConfig:
    key: str
    label: str
    color: str
    bg_color: str


STATUS_CONFIG: dict[str, StatusConfig] = {
    "active": StatusConfig("active", "Active", "#34D399", "#064E3B"),
    "pending": StatusConfig("pending", "Pending", "#FBBF24", "#78350F"),
    "in_progress": StatusConfig("in_progress", "In Progress", "#60A5FA", "#1E3A8A"),
    "completed": StatusConfig("completed", "Completed", "#A78BFA", "#4C1D95"),
    "inactive": StatusConfig("inactive", "Inactive", "#9CA3AF", "#374151"),
}

DEFAULT_STATUS = "active"
STATUS_KEYS = list(STATUS_CONFIG.keys())

SORT_OPTIONS = {
    "newest": "Newest",
    "oldest": "Oldest",
    "name_asc": "Name A-Z",
    "name_desc": "Name Z-A",
    "company_asc": "Company A-Z",
}

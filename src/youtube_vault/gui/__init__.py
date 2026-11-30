"""Desktop GUI (Tkinter + ttk): download queue, history and recording.

All labels and messages shown to the user are Vietnamese.
"""

from __future__ import annotations

from .app import App, main
from .formatting import (
    bitrate_choices,
    format_elapsed,
    format_row,
    item_percent,
    parse_urls,
    quality_choices,
)
from .labels import (
    COOKIES_FILE_LABEL,
    COOKIES_NONE_LABEL,
    RECORD_START_TEXT,
    RECORD_STOP_TEXT,
)

__all__ = [
    "COOKIES_FILE_LABEL",
    "COOKIES_NONE_LABEL",
    "RECORD_START_TEXT",
    "RECORD_STOP_TEXT",
    "App",
    "bitrate_choices",
    "format_elapsed",
    "format_row",
    "item_percent",
    "main",
    "parse_urls",
    "quality_choices",
]

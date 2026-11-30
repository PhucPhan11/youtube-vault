"""One entry of the download queue, and its possible states."""

from __future__ import annotations

import glob
import threading
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from ..config import (
    DEFAULT_AUDIO_FORMAT,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_EMBED_METADATA,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_QUALITY,
)
from ..downloader import Cookies, ProgressEvent


class ItemStatus(str, Enum):
    QUEUED = "queued"
    DOWNLOADING = "downloading"
    RETRYING = "retrying"
    PAUSED = "paused"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    FAILED = "failed"
    CANCELLED = "cancelled"


RUNNING_STATUSES = frozenset({ItemStatus.DOWNLOADING, ItemStatus.RETRYING})
RESUMABLE_STATUSES = frozenset({ItemStatus.PAUSED, ItemStatus.FAILED, ItemStatus.CANCELLED})
FINISHED_STATUSES = frozenset({ItemStatus.COMPLETED, ItemStatus.SKIPPED, ItemStatus.CANCELLED})


@dataclass(eq=False)
class DownloadItem:
    id: int
    url: str
    kind: str = "video"  # "video" | "audio"
    quality: str = DEFAULT_QUALITY
    audio_format: str = DEFAULT_AUDIO_FORMAT
    audio_quality: str = DEFAULT_AUDIO_QUALITY  # bitrate: "best" or kbps
    embed_metadata: bool = DEFAULT_EMBED_METADATA
    cookies: Cookies | None = None  # login cookies (private/group Facebook videos...)
    output_dir: Path = DEFAULT_OUTPUT_DIR
    force: bool = False
    status: ItemStatus = ItemStatus.QUEUED
    title: str | None = None
    progress: ProgressEvent | None = None
    attempts: int = 0
    error: str | None = None
    files: list[Path] = field(default_factory=list)
    skipped: bool = False
    _cancel_event: threading.Event = field(default_factory=threading.Event, repr=False)
    _stop_reason: str | None = field(default=None, repr=False)  # "pause" | "cancel"
    _seen_files: set[str] = field(default_factory=set, repr=False)

    @property
    def display_title(self) -> str:
        return self.title or self.url

    def request_stop(self, reason: str) -> None:
        """Ask the running download to stop; ``reason`` is ``"pause"`` or ``"cancel"``."""
        self._stop_reason = reason
        self._cancel_event.set()


def cleanup_partials(item: DownloadItem) -> None:
    """Delete the ``.part`` / ``.ytdl`` files left by a cancelled item."""
    for name in item._seen_files:
        path = Path(name)
        pattern = glob.escape(path.name)
        for leftover in [
            *path.parent.glob(pattern + ".part*"),
            *path.parent.glob(pattern + ".ytdl"),
        ]:
            try:
                leftover.unlink()
            except OSError:
                pass

"""Download queue: bounded parallel workers, pause/resume/cancel, automatic retries.

This package does NOT depend on any UI. ``on_update(item)`` is called from download
threads, so a UI must move the update onto its own main thread.

- Pause: stop downloading but keep the ``.part`` file; resuming lets yt-dlp continue it.
- Cancel: stop downloading and delete the item's ``.part`` / ``.ytdl`` files.
- The ffmpeg merge/convert step cannot be interrupted; a stop takes effect
  after it.
"""

from __future__ import annotations

from .item import (
    FINISHED_STATUSES,
    RESUMABLE_STATUSES,
    RUNNING_STATUSES,
    DownloadItem,
    ItemStatus,
)
from .queue import DownloadQueue

__all__ = [
    "FINISHED_STATUSES",
    "RESUMABLE_STATUSES",
    "RUNNING_STATUSES",
    "DownloadItem",
    "DownloadQueue",
    "ItemStatus",
]

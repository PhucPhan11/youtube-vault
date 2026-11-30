"""Progress events, and the yt-dlp hook that reports them."""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from yt_dlp.utils import DownloadCancelled


@dataclass
class ProgressEvent:
    """Progress state of one file, independent of yt-dlp."""

    status: str  # "downloading" | "finished" | "error" | "skipped"
    filename: str
    downloaded_bytes: int = 0
    total_bytes: int | None = None
    speed: float | None = None  # bytes/second
    eta: int | None = None  # seconds
    playlist_index: int | None = None
    playlist_count: int | None = None
    title: str | None = None

    @property
    def percent(self) -> float | None:
        if not self.total_bytes:
            return None
        return min(100.0, self.downloaded_bytes * 100.0 / self.total_bytes)


ProgressCallback = Callable[[ProgressEvent], None]


def _to_progress_event(d: dict[str, Any]) -> ProgressEvent:
    info = d.get("info_dict") or {}
    return ProgressEvent(
        status=d.get("status", "downloading"),
        filename=str(d.get("filename") or d.get("tmpfilename") or ""),
        downloaded_bytes=int(d.get("downloaded_bytes") or 0),
        total_bytes=d.get("total_bytes") or d.get("total_bytes_estimate"),
        speed=d.get("speed"),
        eta=d.get("eta"),
        playlist_index=info.get("playlist_index"),
        playlist_count=info.get("n_entries") or info.get("playlist_count"),
        title=info.get("title"),
    )


def make_hook(
    callback: ProgressCallback | None,
    cancel_event: threading.Event | None = None,
) -> Callable[[dict[str, Any]], None]:
    def hook(d: dict[str, Any]) -> None:
        if cancel_event is not None and cancel_event.is_set():
            raise DownloadCancelled("Đã dừng theo yêu cầu")
        if callback is not None:
            callback(_to_progress_event(d))

    return hook

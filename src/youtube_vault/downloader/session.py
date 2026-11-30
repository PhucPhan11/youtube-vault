"""Run one yt-dlp download: the part shared by video and audio downloads."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yt_dlp
from yt_dlp.postprocessor.common import PostProcessor
from yt_dlp.utils import DownloadCancelled, YoutubeDLError

from ..config import OUTPUT_TEMPLATE
from ..history import History, HistoryArchive, HistoryRecord, HistoryRecorder
from .cookies import Cookies
from .errors import DownloadCancelledError, DownloadFailedError
from .messages import SilentLogger, error_message
from .progress import ProgressCallback, ProgressEvent, make_hook


def base_opts(
    output_dir: Path,
    progress_callback: ProgressCallback | None,
    cancel_event: threading.Event | None = None,
    cookies: Cookies | None = None,
) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "outtmpl": str(output_dir / OUTPUT_TEMPLATE),
        "quiet": True,
        "logger": SilentLogger(),
        "no_warnings": True,
        "noprogress": True,
        "noplaylist": False,
    }
    if cookies is not None:
        cookies.apply(opts)
    if progress_callback is not None or cancel_event is not None:
        opts["progress_hooks"] = [make_hook(progress_callback, cancel_event)]
    return opts


def _iter_filepaths(info: dict[str, Any] | None) -> Iterator[Path]:
    if not info:
        return
    for entry in info.get("entries") or []:
        yield from _iter_filepaths(entry)
    for req in info.get("requested_downloads") or []:
        path = req.get("filepath") or req.get("filename")
        if path:
            yield Path(path)


def run(
    url: str,
    opts: dict[str, Any],
    *,
    kind: str,
    progress_callback: ProgressCallback | None,
    history: History | None,
    force: bool,
    cancel_event: threading.Event | None,
    extra_postprocessors: list[PostProcessor] | None = None,
) -> list[Path]:
    if cancel_event is not None and cancel_event.is_set():
        raise DownloadCancelledError("Đã dừng theo yêu cầu")

    if history is not None and not force:

        def on_skip(record: HistoryRecord) -> None:
            if progress_callback is not None:
                progress_callback(
                    ProgressEvent(
                        status="skipped",
                        filename=record.filepath or "",
                        title=record.title,
                    )
                )

        opts["download_archive"] = HistoryArchive(history, kind, on_skip=on_skip)

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            # runs after the postprocessors in opts (audio conversion, metadata/cover art)
            for pp in extra_postprocessors or []:
                ydl.add_post_processor(pp, when="post_process")
            if history is not None:
                ydl.add_post_processor(HistoryRecorder(history, kind), when="after_move")
            info = ydl.extract_info(url, download=True)
    except DownloadCancelled as exc:
        raise DownloadCancelledError(str(exc)) from exc
    except YoutubeDLError as exc:  # DownloadError, CookieLoadError...
        if cancel_event is not None and cancel_event.is_set():
            raise DownloadCancelledError("Đã dừng theo yêu cầu") from exc
        raise DownloadFailedError(error_message(exc)) from exc
    return list(dict.fromkeys(_iter_filepaths(info)))

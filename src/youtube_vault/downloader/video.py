"""Download videos as mp4."""

from __future__ import annotations

import threading
from pathlib import Path

from ..config import DEFAULT_OUTPUT_DIR, DEFAULT_QUALITY, VIDEO_FORMAT
from ..history import History
from .cookies import Cookies
from .ffmpeg import require_ffmpeg
from .progress import ProgressCallback
from .resolutions import format_sort_for
from .session import base_opts, run


def download_video(
    url: str,
    quality: str = DEFAULT_QUALITY,
    output_dir: Path | str = DEFAULT_OUTPUT_DIR,
    progress_callback: ProgressCallback | None = None,
    *,
    history: History | None = None,
    force: bool = False,
    cancel_event: threading.Event | None = None,
    cookies: Cookies | None = None,
) -> list[Path]:
    """Download an mp4 video (video + audio merged). Supports playlist URLs and every site
    yt-dlp supports (YouTube, Facebook...).

    - ``quality``: ``"best"`` or a line count (``"1080"``, ``"720p"``, ``"804"``...). Picks the
      largest resolution not above it; if the video has none, the smallest one.
    - ``history``: if given, record history and skip videos already downloaded (unless ``force``).
      Skipped videos are reported to the callback with ``status="skipped"``.
    - ``cancel_event``: set this event to stop → ``DownloadCancelledError``.
    - ``cookies``: login cookies (private/group Facebook videos...), see ``Cookies.resolve``.

    Returns the paths of the saved files.
    """
    format_sort = format_sort_for(quality)  # ValueError if the quality is invalid
    require_ffmpeg()
    out = Path(output_dir).expanduser()
    out.mkdir(parents=True, exist_ok=True)

    opts = base_opts(out, progress_callback, cancel_event, cookies)
    opts["format"] = VIDEO_FORMAT
    opts["format_sort"] = format_sort
    opts["merge_output_format"] = "mp4"
    return run(
        url,
        opts,
        kind="video",
        progress_callback=progress_callback,
        history=history,
        force=force,
        cancel_event=cancel_event,
    )

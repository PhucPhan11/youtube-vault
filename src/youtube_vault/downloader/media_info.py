"""Fetch video/playlist information without downloading."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import yt_dlp
from yt_dlp.utils import YoutubeDLError

from .cookies import Cookies
from .errors import DownloadFailedError
from .messages import SilentLogger, error_message


@dataclass
class FormatInfo:
    format_id: str
    ext: str | None = None
    resolution: str | None = None
    height: int | None = None
    fps: float | None = None
    vcodec: str | None = None
    acodec: str | None = None
    filesize: int | None = None
    width: int | None = None
    format_note: str | None = None  # YouTube: "1080p60", "720p", ...

    @property
    def has_video(self) -> bool:
        return self.vcodec not in (None, "none")

    @property
    def is_audio_only(self) -> bool:
        return not self.has_video and self.acodec not in (None, "none")


@dataclass
class MediaInfo:
    id: str | None
    title: str | None
    duration: float | None = None
    uploader: str | None = None
    url: str | None = None
    is_playlist: bool = False
    formats: list[FormatInfo] = field(default_factory=list)
    entries: list[MediaInfo] = field(default_factory=list)


def _parse_format(f: dict[str, Any]) -> FormatInfo:
    return FormatInfo(
        format_id=str(f.get("format_id", "")),
        ext=f.get("ext"),
        resolution=f.get("resolution"),
        height=f.get("height"),
        fps=f.get("fps"),
        vcodec=f.get("vcodec"),
        acodec=f.get("acodec"),
        filesize=f.get("filesize") or f.get("filesize_approx"),
        width=f.get("width"),
        format_note=f.get("format_note"),
    )


def _parse_info(info: dict[str, Any]) -> MediaInfo:
    is_playlist = info.get("_type") == "playlist" or "entries" in info
    entries = [_parse_info(e) for e in (info.get("entries") or []) if e]
    return MediaInfo(
        id=info.get("id"),
        title=info.get("title"),
        duration=info.get("duration"),
        uploader=info.get("uploader") or info.get("channel"),
        url=info.get("webpage_url") or info.get("url"),
        is_playlist=is_playlist,
        formats=[_parse_format(f) for f in (info.get("formats") or [])],
        entries=entries,
    )


def get_info(url: str, *, cookies: Cookies | None = None) -> MediaInfo:
    """Fetch the title, duration and available formats, without downloading.

    ``cookies``: login cookies (private/group Facebook videos...), see ``Cookies.resolve``.
    """
    opts: dict[str, Any] = {
        "quiet": True,
        "logger": SilentLogger(),
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": "in_playlist",
    }
    if cookies is not None:
        cookies.apply(opts)
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except YoutubeDLError as exc:
        raise DownloadFailedError(error_message(exc)) from exc
    if not info:
        raise DownloadFailedError(f"Không lấy được thông tin cho: {url}")
    return _parse_info(info)

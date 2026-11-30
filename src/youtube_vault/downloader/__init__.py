"""Video/audio download logic wrapping yt-dlp.

This package does NOT depend on any UI (no typer/rich/tkinter imports), so both the CLI
and the GUI reuse it. Progress is reported through ``progress_callback``.

Exception messages and hints are user-visible, so they stay Vietnamese.
"""

from __future__ import annotations

from .audio import StripAudioSourceMarker, download_audio
from .cookies import Cookies
from .errors import (
    DownloadCancelledError,
    DownloadFailedError,
    NoAudioStreamError,
    YoutubeVaultError,
)
from .ffmpeg import FFmpegNotFoundError, ffmpeg_install_instructions, is_ffmpeg_available
from .media_info import FormatInfo, MediaInfo, get_info
from .messages import friendly_error, site_name
from .progress import ProgressCallback, ProgressEvent
from .resolutions import (
    ResolutionOption,
    format_sort_for,
    list_resolutions,
    normalize_quality,
)
from .sites import list_supported_sites
from .video import download_video

__all__ = [
    "Cookies",
    "DownloadCancelledError",
    "DownloadFailedError",
    "FFmpegNotFoundError",
    "FormatInfo",
    "MediaInfo",
    "NoAudioStreamError",
    "ProgressCallback",
    "ProgressEvent",
    "ResolutionOption",
    "StripAudioSourceMarker",
    "YoutubeVaultError",
    "download_audio",
    "download_video",
    "ffmpeg_install_instructions",
    "format_sort_for",
    "friendly_error",
    "get_info",
    "is_ffmpeg_available",
    "list_resolutions",
    "list_supported_sites",
    "normalize_quality",
    "site_name",
]

"""Download audio only, and convert it to the chosen format."""

from __future__ import annotations

import glob
import threading
from pathlib import Path
from typing import Any

from yt_dlp.postprocessor.common import PostProcessor

from ..config import (
    AUDIO_FORMATS,
    AUDIO_QUALITIES,
    AUDIO_SOURCE_MARKER,
    AUDIO_SOURCE_TEMPLATE,
    DEFAULT_AUDIO_FORMAT,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_EMBED_METADATA,
    DEFAULT_OUTPUT_DIR,
    EMBED_THUMBNAIL_FORMATS,
)
from ..history import History
from .cookies import Cookies
from .errors import DownloadFailedError, NoAudioStreamError
from .ffmpeg import require_ffmpeg
from .progress import ProgressCallback
from .session import base_opts, run


_NO_AUDIO_PATTERNS = ("unable to obtain file audio codec", "does not contain any stream")


class StripAudioSourceMarker(PostProcessor):
    """Rename ``Title [id].yv-audio.mp3`` -> ``Title [id].mp3`` after the audio conversion.

    The source file of an audio download carries the ``AUDIO_SOURCE_MARKER`` suffix so that
    yt-dlp never reuses (and then deletes) a same-named video mp4; see
    ``config.AUDIO_SOURCE_TEMPLATE``.
    """

    def run(self, info: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
        path = info.get("filepath")
        if path:
            p = Path(path)
            if p.stem.endswith(AUDIO_SOURCE_MARKER):
                target = p.with_name(p.stem[: -len(AUDIO_SOURCE_MARKER)] + p.suffix)
                if p.exists():
                    p.replace(target)  # overwrite an old file of the same name (e.g. re-download with --force)
                info["filepath"] = str(target)
        return [], info


def download_audio(
    url: str,
    fmt: str = DEFAULT_AUDIO_FORMAT,
    output_dir: Path | str = DEFAULT_OUTPUT_DIR,
    progress_callback: ProgressCallback | None = None,
    *,
    history: History | None = None,
    force: bool = False,
    cancel_event: threading.Event | None = None,
    audio_quality: str = DEFAULT_AUDIO_QUALITY,
    embed_metadata: bool = DEFAULT_EMBED_METADATA,
    cookies: Cookies | None = None,
) -> list[Path]:
    """Download audio only and convert it to ``fmt`` (mp3 by default). Supports playlist URLs.

    ``history``/``force``/``cancel_event``/``cookies``: as in ``download_video``.
    ``audio_quality``: ``"best"`` (highest VBR) or a bitrate in kbps, see ``AUDIO_QUALITIES``
    (ignored for wav).
    ``embed_metadata``: embed title/artist/upload date in the file; for mp3/m4a also embed
    the thumbnail as cover art.
    A video without sound raises ``NoAudioStreamError``.
    """
    if fmt not in AUDIO_FORMATS:
        raise ValueError(
            f"Định dạng audio không hợp lệ: {fmt!r}. Chọn một trong: {', '.join(AUDIO_FORMATS)}"
        )
    if audio_quality not in AUDIO_QUALITIES:
        raise ValueError(
            f"Bitrate không hợp lệ: {audio_quality!r}. "
            f"Chọn một trong: {', '.join(AUDIO_QUALITIES)}"
        )
    require_ffmpeg()
    out = Path(output_dir).expanduser()
    out.mkdir(parents=True, exist_ok=True)

    opts = base_opts(out, progress_callback, cancel_event, cookies)
    # Source name differs from the video name: when a site only has muxed files (e.g. Facebook),
    # yt-dlp must not treat the mp4 from a "video" download as its source and delete it afterwards.
    opts["outtmpl"] = str(out / AUDIO_SOURCE_TEMPLATE)
    opts["format"] = "bestaudio/best"
    preferred = "0" if audio_quality == "best" else audio_quality
    postprocessors: list[dict[str, Any]] = [
        {"key": "FFmpegExtractAudio", "preferredcodec": fmt, "preferredquality": preferred},
    ]
    if embed_metadata:
        postprocessors.append({"key": "FFmpegMetadata", "add_metadata": True})
        if fmt in EMBED_THUMBNAIL_FORMATS:
            opts["writethumbnail"] = True
            postprocessors.append({"key": "EmbedThumbnail", "already_have_thumbnail": False})
    opts["postprocessors"] = postprocessors

    # Remember finished source files, to clean them up if the audio conversion fails.
    finished: list[str] = []

    def remember_finished(d: dict[str, Any]) -> None:
        if d.get("status") == "finished" and d.get("filename"):
            finished.append(str(d["filename"]))

    opts["progress_hooks"] = [*opts.get("progress_hooks", []), remember_finished]
    try:
        return run(
            url,
            opts,
            kind="audio",
            progress_callback=progress_callback,
            history=history,
            force=force,
            cancel_event=cancel_event,
            extra_postprocessors=[StripAudioSourceMarker()],
        )
    except DownloadFailedError as exc:
        _remove_audio_sources(finished)
        if any(p in str(exc).lower() for p in _NO_AUDIO_PATTERNS):
            raise NoAudioStreamError(
                "Video này không có âm thanh nên không tách audio được. "
                "Hãy tải dạng video nếu cần."
            ) from exc
        raise


def _remove_audio_sources(filenames: list[str]) -> None:
    """Delete leftover ``….yv-audio.*`` source files (and their thumbnail) of a failed audio download.

    Only touches files carrying ``AUDIO_SOURCE_MARKER`` for this very video; ``.part`` files
    are never in the list (finished files only), so resuming is not affected.
    """
    for name in filenames:
        src = Path(name)
        if not src.stem.endswith(AUDIO_SOURCE_MARKER):
            continue
        for leftover in src.parent.glob(glob.escape(src.stem) + ".*"):
            if not leftover.name.endswith(".part"):
                leftover.unlink(missing_ok=True)

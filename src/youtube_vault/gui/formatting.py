"""Pure helpers: parse input and format values (easy to test, no Tk needed)."""

from __future__ import annotations

from ..config import AUDIO_QUALITIES, DEFAULT_AUDIO_QUALITY, QUALITY_PRESETS
from ..download_queue import DownloadItem, ItemStatus
from ..downloader import ResolutionOption
from .labels import BEST_BITRATE_LABEL, BEST_QUALITY_LABEL, STATUS_LABELS


def parse_urls(text: str) -> tuple[list[str], list[str]]:
    """Split URLs from the input box (one link per line/whitespace).

    Returns ``(valid, invalid)``; deduplicated, order kept, ``#`` lines skipped.
    """
    valid: list[str] = []
    invalid: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for token in line.split():
            target = valid if token.startswith(("http://", "https://")) else invalid
            if token not in target:
                target.append(token)
    return valid, invalid


def _format_size(n: float | None) -> str:
    if not n:
        return ""
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def quality_choices(
    resolutions: list[ResolutionOption] | None = None,
) -> list[tuple[str, str]]:
    """``(label, quality_value)`` choices for the "Chất lượng" (Quality) box.

    - ``None``: the standard list ("Tốt nhất", 4320p (8K), ..., 144p).
    - A video's real resolutions: labels include the estimated size.
    """
    if resolutions is None:
        return [
            (BEST_QUALITY_LABEL if key == "best" else ResolutionOption(int(key)).label, key)
            for key in QUALITY_PRESETS
        ]
    choices = []
    for opt in resolutions:
        size = _format_size(opt.filesize)
        choices.append((f"{opt.label} · ~{size}" if size else opt.label, opt.quality))
    return choices


def bitrate_choices() -> list[tuple[str, str]]:
    """``(label, value)`` choices for the "Bitrate" box (e.g. ``("320 kbps", "320")``)."""
    return [
        (BEST_BITRATE_LABEL if q == "best" else f"{q} kbps", q) for q in AUDIO_QUALITIES
    ]


def default_bitrate_label() -> str:
    """The "Bitrate" label that is selected at first."""
    return next(lbl for lbl, q in bitrate_choices() if q == DEFAULT_AUDIO_QUALITY)


def shorten(text: str, limit: int = 45) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _format_eta(seconds: int | None) -> str:
    if seconds is None:
        return ""
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def format_elapsed(seconds: float) -> str:
    """Recording duration as ``MM:SS`` (or ``H:MM:SS``)."""
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def item_percent(item: DownloadItem) -> float:
    if item.status in (ItemStatus.COMPLETED, ItemStatus.SKIPPED):
        return 100.0
    if item.progress is not None and item.progress.percent is not None:
        return item.progress.percent
    return 0.0


def format_row(item: DownloadItem, max_retries: int | None = None) -> tuple[str, ...]:
    """One row of the queue table."""
    if item.kind == "video":
        kind = f"Video {item.quality}"
    else:
        kind = f"Audio {item.audio_format}"
        if item.audio_quality != "best" and item.audio_format != "wav":
            kind += f" {item.audio_quality}k"

    status = STATUS_LABELS[item.status]
    if item.status == ItemStatus.RETRYING and max_retries is not None:
        status = f"{status} ({item.attempts}/{max_retries})"
    elif item.status == ItemStatus.FAILED and item.error:
        first_line = item.error.strip().splitlines()[0] if item.error.strip() else ""
        status = f"Lỗi: {first_line}"

    progress = speed = eta = ""
    ev = item.progress
    if item.status in (ItemStatus.COMPLETED, ItemStatus.SKIPPED):
        progress = "100%"
    elif ev is not None and ev.percent is not None:
        progress = f"{ev.percent:.1f}%"
    if ev is not None and ev.playlist_index and ev.playlist_count:
        progress = f"[{ev.playlist_index}/{ev.playlist_count}] {progress}".strip()
    if item.status == ItemStatus.DOWNLOADING and ev is not None:
        speed = f"{_format_size(ev.speed)}/s" if ev.speed else ""
        eta = _format_eta(ev.eta)

    return (item.display_title, kind, status, progress, speed, eta)

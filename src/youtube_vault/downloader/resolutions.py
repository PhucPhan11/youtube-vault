"""Choose a quality, and list the resolutions a video really has."""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..config import QUALITY_PRESETS, VIDEO_FORMAT_PREFERENCE
from .media_info import FormatInfo, MediaInfo


_QUALITY_RE = re.compile(r"^(\d+)p?$")
_NOTE_HEIGHT_RE = re.compile(r"^(\d{2,4})p")
_RESOLUTION_TAGS: dict[int, str] = {4320: "8K", 2160: "4K"}


def normalize_quality(quality: str) -> str:
    """Normalise a quality: ``"best"`` or a positive line count (``"720p"`` -> ``"720"``).

    Raises ``ValueError`` if it is invalid.
    """
    q = str(quality).strip().lower()
    if q == "best":
        return q
    match = _QUALITY_RE.match(q)
    if match and int(match.group(1)) > 0:
        return str(int(match.group(1)))
    raise ValueError(
        f"Chất lượng không hợp lệ: {quality!r}. "
        f"Dùng 'best' hoặc số dòng, ví dụ: {', '.join(list(QUALITY_PRESETS)[1:])}."
    )


def format_sort_for(quality: str) -> list[str]:
    """yt-dlp ``format_sort`` for a quality level (see ``config.QUALITY_PRESETS``)."""
    q = normalize_quality(quality)
    preset = QUALITY_PRESETS.get(q)
    return list(preset) if preset else [f"res:{q}", VIDEO_FORMAT_PREFERENCE]


@dataclass
class ResolutionOption:
    """One resolution that the video actually has."""

    height: int  # nominal "p" number (1080, 720...), used as the quality value
    fps: float | None = None
    filesize: int | None = None  # estimate: largest video stream at this level + audio

    @property
    def quality(self) -> str:
        return str(self.height)

    @property
    def label(self) -> str:
        text = f"{self.height}p"
        if self.fps and self.fps > 30:
            text += str(round(self.fps))
        tag = _RESOLUTION_TAGS.get(self.height)
        return f"{text} ({tag})" if tag else text


def _nominal_height(f: FormatInfo) -> int | None:
    """A format's "p" number: from YouTube's format_note, else min(width, height)."""
    if f.format_note:
        match = _NOTE_HEIGHT_RE.match(f.format_note.strip())
        if match:
            return int(match.group(1))
    dims = [d for d in (f.width, f.height) if d]
    return min(dims) if dims else None


def _audio_size_estimate(formats: list[FormatInfo]) -> int:
    audio = [f for f in formats if f.is_audio_only and f.filesize]
    preferred = [f for f in audio if f.ext == "m4a"] or audio
    return max((f.filesize or 0 for f in preferred), default=0)


def list_resolutions(media: MediaInfo) -> list[ResolutionOption]:
    """Available video resolutions, highest first. Playlist -> ``[]``."""
    if media.is_playlist:
        return []
    groups: dict[int, ResolutionOption] = {}
    for f in media.formats:
        if not f.has_video:
            continue
        height = _nominal_height(f)
        if not height:
            continue
        opt = groups.setdefault(height, ResolutionOption(height=height))
        if f.fps and (opt.fps is None or f.fps > opt.fps):
            opt.fps = f.fps
        if f.filesize and (opt.filesize is None or f.filesize > opt.filesize):
            opt.filesize = f.filesize

    audio_size = _audio_size_estimate(media.formats)
    for opt in groups.values():
        if opt.filesize is not None:
            opt.filesize += audio_size
    return sorted(groups.values(), key=lambda o: o.height, reverse=True)

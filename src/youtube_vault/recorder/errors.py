"""Errors raised while recording."""

from __future__ import annotations

from ..downloader import YoutubeVaultError


class RecorderUnavailableError(YoutubeVaultError):
    """System audio can't be recorded (library missing, unsupported OS, no speaker)."""


class RecordingFailedError(YoutubeVaultError):
    """ffmpeg or the audio device failed while recording."""

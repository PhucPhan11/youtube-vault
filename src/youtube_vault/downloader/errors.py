"""Errors raised by the core. Messages shown to the user are Vietnamese."""

from __future__ import annotations


class YoutubeVaultError(Exception):
    """Base error of youtube-vault."""


class DownloadFailedError(YoutubeVaultError):
    """yt-dlp reported an error while fetching info or downloading."""


class DownloadCancelledError(YoutubeVaultError):
    """The download was stopped on request (via ``cancel_event``)."""


class NoAudioStreamError(YoutubeVaultError):
    """The video has no sound, so no audio can be extracted (never retried)."""

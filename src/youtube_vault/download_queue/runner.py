"""Download a single queue item, with automatic retries."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from .. import downloader
from ..downloader import (
    DownloadCancelledError,
    DownloadFailedError,
    FFmpegNotFoundError,
    ProgressEvent,
    YoutubeVaultError,
)
from ..history import History
from .item import DownloadItem, ItemStatus


class ItemRunner:
    """Runs one item on the calling (worker) thread.

    ``run()`` returns the final status without assigning it: ``DownloadQueue`` must set it
    and drop the thread together, under its lock.
    """

    def __init__(
        self,
        item: DownloadItem,
        *,
        history: History | None,
        max_retries: int,
        retry_delays: tuple[float, ...],
        notify: Callable[[DownloadItem], None],
    ) -> None:
        self._item = item
        self._history = history
        self._max_retries = max_retries
        self._retry_delays = retry_delays
        self._notify = notify

    def run(self) -> ItemStatus:
        """Run the item (with retries); return the final status without assigning it."""
        item = self._item
        while True:
            item.attempts += 1
            try:
                files = self._download()
            except DownloadCancelledError:
                return self._stop_status()
            except DownloadFailedError as exc:
                if item._cancel_event.is_set():
                    return self._stop_status()
                retry_no = item.attempts  # which retry this is (1-based)
                if retry_no > self._max_retries:
                    item.error = str(exc)
                    return ItemStatus.FAILED
                item.status = ItemStatus.RETRYING
                item.error = str(exc)
                self._notify(item)
                if item._cancel_event.wait(self._retry_delay(retry_no)):
                    return self._stop_status()
                item.status = ItemStatus.DOWNLOADING
                self._notify(item)
                continue
            except (YoutubeVaultError, ValueError) as exc:
                # Errors that won't fix themselves (missing ffmpeg, bad arguments): don't retry.
                item.error = str(exc)
                if isinstance(exc, FFmpegNotFoundError):
                    item.error += "\n" + exc.instructions
                return ItemStatus.FAILED

            item.files = files
            item.error = None
            return ItemStatus.SKIPPED if not files and item.skipped else ItemStatus.COMPLETED

    def _download(self) -> list[Path]:
        item = self._item
        if item.kind == "audio":
            return downloader.download_audio(
                item.url,
                fmt=item.audio_format,
                output_dir=item.output_dir,
                progress_callback=self._on_progress,
                history=self._history,
                force=item.force,
                cancel_event=item._cancel_event,
                audio_quality=item.audio_quality,
                embed_metadata=item.embed_metadata,
                cookies=item.cookies,
            )
        return downloader.download_video(
            item.url,
            quality=item.quality,
            output_dir=item.output_dir,
            progress_callback=self._on_progress,
            history=self._history,
            force=item.force,
            cancel_event=item._cancel_event,
            cookies=item.cookies,
        )

    def _on_progress(self, event: ProgressEvent) -> None:
        item = self._item
        if event.title:
            item.title = event.title
        if event.status == "skipped":
            item.skipped = True
        elif event.filename:
            item._seen_files.add(event.filename)
        item.progress = event
        self._notify(item)

    def _retry_delay(self, retry_no: int) -> float:
        if not self._retry_delays:
            return 0
        return self._retry_delays[min(retry_no, len(self._retry_delays)) - 1]

    def _stop_status(self) -> ItemStatus:
        return ItemStatus.CANCELLED if self._item._stop_reason == "cancel" else ItemStatus.PAUSED

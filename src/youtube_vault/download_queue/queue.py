"""The queue itself: schedules items on a bounded number of worker threads."""

from __future__ import annotations

import itertools
import threading
from collections import deque
from collections.abc import Callable
from pathlib import Path

from ..config import (
    DEFAULT_AUDIO_FORMAT,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_EMBED_METADATA,
    DEFAULT_MAX_RETRIES,
    DEFAULT_MAX_WORKERS,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_QUALITY,
    MAX_WORKERS_LIMIT,
    RETRY_DELAYS,
)
from ..downloader import Cookies
from ..history import History
from .item import (
    FINISHED_STATUSES,
    RESUMABLE_STATUSES,
    RUNNING_STATUSES,
    DownloadItem,
    ItemStatus,
    cleanup_partials,
)
from .runner import ItemRunner


def _clamp_workers(n: int) -> int:
    return max(1, min(MAX_WORKERS_LIMIT, int(n)))


class DownloadQueue:
    def __init__(
        self,
        max_workers: int = DEFAULT_MAX_WORKERS,
        max_retries: int = DEFAULT_MAX_RETRIES,
        history: History | None = None,
        on_update: Callable[[DownloadItem], None] | None = None,
        retry_delays: tuple[float, ...] = RETRY_DELAYS,
    ) -> None:
        self.max_retries = max(0, max_retries)
        self.history = history
        self.on_update = on_update
        self.retry_delays = retry_delays
        self._max_workers = _clamp_workers(max_workers)
        self._lock = threading.RLock()
        self._items: dict[int, DownloadItem] = {}
        self._pending: deque[int] = deque()
        self._threads: dict[int, threading.Thread] = {}
        self._ids = itertools.count(1)
        self._closed = False

    # ------------------------------------------------------------------ #
    # Queries
    # ------------------------------------------------------------------ #
    @property
    def max_workers(self) -> int:
        return self._max_workers

    def items(self) -> list[DownloadItem]:
        with self._lock:
            return sorted(self._items.values(), key=lambda i: i.id)

    def get(self, item_id: int) -> DownloadItem | None:
        return self._items.get(item_id)

    @property
    def running_count(self) -> int:
        with self._lock:
            return len(self._threads)

    # ------------------------------------------------------------------ #
    # Control
    # ------------------------------------------------------------------ #
    def add(
        self,
        url: str,
        kind: str = "video",
        quality: str = DEFAULT_QUALITY,
        audio_format: str = DEFAULT_AUDIO_FORMAT,
        output_dir: Path | str = DEFAULT_OUTPUT_DIR,
        force: bool = False,
        audio_quality: str = DEFAULT_AUDIO_QUALITY,
        embed_metadata: bool = DEFAULT_EMBED_METADATA,
        cookies: Cookies | None = None,
    ) -> DownloadItem:
        if kind not in ("video", "audio"):
            raise ValueError(f"Loại không hợp lệ: {kind!r}")
        item = DownloadItem(
            id=next(self._ids),
            url=url,
            kind=kind,
            quality=quality,
            audio_format=audio_format,
            audio_quality=audio_quality,
            embed_metadata=embed_metadata,
            cookies=cookies,
            output_dir=Path(output_dir).expanduser(),
            force=force,
        )
        with self._lock:
            self._items[item.id] = item
            self._pending.append(item.id)
        self._notify(item)
        self._maybe_start()
        return item

    def set_max_workers(self, n: int) -> None:
        with self._lock:
            self._max_workers = _clamp_workers(n)
        self._maybe_start()

    def pause(self, item_id: int) -> bool:
        return self._stop(item_id, "pause")

    def cancel(self, item_id: int) -> bool:
        return self._stop(item_id, "cancel")

    def resume(self, item_id: int) -> bool:
        with self._lock:
            item = self._items.get(item_id)
            if item is None or item.status not in RESUMABLE_STATUSES or item_id in self._threads:
                return False
            item.status = ItemStatus.QUEUED
            item.attempts = 0
            item.error = None
            item._stop_reason = None
            self._pending.append(item_id)
        self._notify(item)
        self._maybe_start()
        return True

    retry = resume

    def remove_finished(self) -> list[int]:
        with self._lock:
            ids = [i.id for i in self._items.values() if i.status in FINISHED_STATUSES]
            for item_id in ids:
                del self._items[item_id]
        return ids

    def shutdown(self, timeout: float = 5.0) -> None:
        """Stop accepting work, pause running items (keeping .part files), wait for threads."""
        with self._lock:
            self._closed = True
            threads = list(self._threads.items())
            for item_id, _ in threads:
                item = self._items.get(item_id)
                if item is not None:
                    item.request_stop("pause")
        for _, thread in threads:
            thread.join(timeout)

    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #
    def _notify(self, item: DownloadItem) -> None:
        if self.on_update is not None:
            try:
                self.on_update(item)
            except Exception:  # a UI error must not kill the download thread
                pass

    def _stop(self, item_id: int, reason: str) -> bool:
        notify = False
        with self._lock:
            item = self._items.get(item_id)
            if item is None:
                return False
            if item.status in RUNNING_STATUSES:
                item.request_stop(reason)
                return True
            if item.status == ItemStatus.QUEUED:
                try:
                    self._pending.remove(item_id)
                except ValueError:
                    pass
                item.status = ItemStatus.PAUSED if reason == "pause" else ItemStatus.CANCELLED
                notify = True
            elif reason == "cancel" and item.status in (ItemStatus.PAUSED, ItemStatus.FAILED):
                item.status = ItemStatus.CANCELLED
                cleanup_partials(item)
                notify = True
        if notify:
            self._notify(item)
        return notify

    def _maybe_start(self) -> None:
        started: list[DownloadItem] = []
        with self._lock:
            if self._closed:
                return
            while self._pending and len(self._threads) < self._max_workers:
                item = self._items.get(self._pending.popleft())
                if item is None or item.status != ItemStatus.QUEUED:
                    continue
                item.status = ItemStatus.DOWNLOADING
                item._cancel_event = threading.Event()
                item._stop_reason = None
                thread = threading.Thread(
                    target=self._worker, args=(item,), daemon=True, name=f"yv-download-{item.id}"
                )
                self._threads[item.id] = thread
                started.append(item)
                thread.start()
        for item in started:
            self._notify(item)

    def _worker(self, item: DownloadItem) -> None:
        final = ItemStatus.FAILED
        try:
            runner = ItemRunner(
                item,
                history=self.history,
                max_retries=self.max_retries,
                retry_delays=self.retry_delays,
                notify=self._notify,
            )
            final = runner.run()
            # Clean up before a retry is possible: its .part files would have the same names.
            if final == ItemStatus.CANCELLED:
                cleanup_partials(item)
        except Exception as exc:  # safety net: never let the thread die silently
            item.error = f"Lỗi không mong muốn: {exc}"
        finally:
            # Set the final status and drop the thread together, so an immediate resume/retry is valid.
            with self._lock:
                item.status = final
                self._threads.pop(item.id, None)
            self._notify(item)
            self._maybe_start()

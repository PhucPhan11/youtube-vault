"""Run slow work on background threads and hand the results to the Tk thread."""

from __future__ import annotations

import sys
import threading
from collections.abc import Callable
from queue import Empty, SimpleQueue
from typing import Any, TypeVar

T = TypeVar("T")


class BackgroundTasks:
    """``run()`` starts a thread; its result callback runs later, inside ``drain()``.

    Tkinter is not safe to call from other threads, so ``work`` must NEVER touch widgets.
    Only ``on_success``/``on_error`` may, because the Tk thread calls ``drain()``.
    """

    def __init__(self, report_error: Callable[..., Any]) -> None:
        # Called with ``sys.exc_info()`` when a result callback raises.
        self._report_error = report_error
        self._calls: SimpleQueue[Callable[[], None]] = SimpleQueue()

    def run(
        self,
        work: Callable[[], T],
        on_success: Callable[[T], None],
        on_error: Callable[[Exception], None],
        *,
        name: str,
    ) -> None:
        def target() -> None:
            try:
                result = work()
            except Exception as exc:
                self._calls.put(lambda e=exc: on_error(e))
            else:
                self._calls.put(lambda: on_success(result))

        threading.Thread(target=target, daemon=True, name=name).start()

    def drain(self) -> None:
        """Run the waiting result callbacks (Tk thread only)."""
        while True:
            try:
                call = self._calls.get_nowait()
            except Empty:
                return
            try:
                call()
            except Exception:  # report like Tk does, but keep the polling loop alive
                self._report_error(*sys.exc_info())

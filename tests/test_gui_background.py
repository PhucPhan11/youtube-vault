"""BackgroundTasks: results are delivered only by ``drain()`` (no display needed)."""

from __future__ import annotations

import threading
import time

from youtube_vault.gui.background import BackgroundTasks


def _wait_for_worker(name: str, timeout: float = 3.0) -> None:
    deadline = time.monotonic() + timeout
    while any(t.name == name for t in threading.enumerate()):
        assert time.monotonic() < deadline, "Hết thời gian chờ"
        time.sleep(0.005)


def test_callbacks_run_only_in_drain_on_the_calling_thread():
    tasks = BackgroundTasks(lambda *exc_info: None)
    main_thread = threading.get_ident()
    worker_ids: list[int] = []
    results: list[tuple] = []

    def work() -> str:
        worker_ids.append(threading.get_ident())
        return "ok"

    def broken() -> str:
        raise ValueError("boom")

    def on_success(value: str) -> None:
        results.append(("success", value, threading.get_ident()))

    def on_error(exc: Exception) -> None:
        results.append(("error", str(exc), threading.get_ident()))

    tasks.run(work, on_success, on_error, name="test-bg-ok")
    _wait_for_worker("test-bg-ok")
    tasks.run(broken, on_success, on_error, name="test-bg-error")
    _wait_for_worker("test-bg-error")
    assert worker_ids and worker_ids[0] != main_thread
    assert results == []  # nothing is delivered before drain()

    tasks.drain()
    assert results == [("success", "ok", main_thread), ("error", "boom", main_thread)]
    tasks.drain()
    assert len(results) == 2  # each result is delivered once


def test_failed_callback_is_reported_and_does_not_block_the_next():
    reported: list[type] = []
    results: list[int] = []
    tasks = BackgroundTasks(lambda exc_type, exc, tb: reported.append(exc_type))

    def bad_callback(value: int) -> None:
        raise RuntimeError("callback failed")

    tasks.run(lambda: 1, bad_callback, lambda exc: None, name="test-bg-first")
    _wait_for_worker("test-bg-first")
    tasks.run(lambda: 2, results.append, lambda exc: None, name="test-bg-second")
    _wait_for_worker("test-bg-second")

    tasks.drain()
    assert reported == [RuntimeError]
    assert results == [2]

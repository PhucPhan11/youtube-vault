"""The main window.

All downloads run in ``DownloadQueue`` (background threads). Those threads only push
item ids into a ``SimpleQueue``; the Tk main thread drains it periodically (``after``)
and updates the widgets, because Tkinter is not safe to call from other threads.
"""

from __future__ import annotations

import sqlite3
import tkinter as tk
from collections.abc import Callable
from queue import Empty, SimpleQueue
from tkinter import ttk

from .. import recorder as recorder_mod
from ..download_queue import DownloadQueue, ItemStatus
from ..downloader import is_ffmpeg_available
from ..history import History
from ..recorder import Recorder
from .background import BackgroundTasks
from .history_tab import HistoryTab
from .input_panel import InputPanel
from .queue_tab import QueueTab
from .record_tab import RecordTab
from .widgets import warn_ffmpeg


class App(ttk.Frame):
    """Connects the input panel and the tabs, and polls for work from other threads."""

    POLL_MS = 100

    def __init__(
        self,
        master: tk.Tk,
        *,
        history: History | None = None,
        download_queue: DownloadQueue | None = None,
        check_ffmpeg: bool = True,
        recorder_factory: Callable[..., Recorder] | None = None,
        list_devices: Callable[[], list[str]] | None = None,
    ) -> None:
        super().__init__(master, padding=10)
        self.root = master
        self.history = history if history is not None else self._open_history()
        self._updates: SimpleQueue[int] = SimpleQueue()
        self.queue = download_queue or DownloadQueue(history=self.history)
        self.queue.on_update = lambda item: self._updates.put(item.id)
        self.background = BackgroundTasks(
            lambda *exc_info: self.root.report_callback_exception(*exc_info))
        self._history_refresh_needed: set[int] = set()
        self._poll_job: str | None = None
        self._closed = False

        self.input_panel = InputPanel(
            self, queue=self.queue, background=self.background, on_added=self._show_queue_tab)
        self.input_panel.pack(fill="x")
        self._build_notebook(
            recorder_factory or recorder_mod.Recorder,
            list_devices or recorder_mod.list_output_devices,
        )
        self.history_tab.refresh()
        self._poll_job = self.after(self.POLL_MS, self._poll)
        if check_ffmpeg and not is_ffmpeg_available():
            self.after(300, lambda: warn_ffmpeg(self))

    def _build_notebook(
        self,
        recorder_factory: Callable[..., Recorder],
        list_devices: Callable[[], list[str]],
    ) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, pady=(10, 0))
        self.queue_tab = QueueTab(self.notebook, queue=self.queue)
        self.history_tab = HistoryTab(self.notebook, history=self.history)
        self.record_tab = RecordTab(
            self.notebook,
            background=self.background,
            recorder_factory=recorder_factory,
            list_devices=list_devices,
            get_output_dir=self.input_panel.output_dir,
        )
        self.notebook.add(self.queue_tab, text="Hàng đợi")
        self.notebook.add(self.history_tab, text="Lịch sử")
        self.notebook.add(self.record_tab, text="Ghi âm")
        self.notebook.bind("<<NotebookTabChanged>>", lambda e: self._on_tab_changed())

    @staticmethod
    def _open_history() -> History | None:
        try:
            return History()
        except (OSError, sqlite3.Error):
            return None

    def _show_queue_tab(self) -> None:
        self.notebook.select(self.queue_tab)

    def _on_tab_changed(self) -> None:
        if self.notebook.select() == str(self.record_tab):
            self.record_tab.on_shown()

    def _poll(self) -> None:
        self.background.drain()  # results from background threads (e.g. "Xem độ phân giải")
        self._render_changed_items()
        self.record_tab.update_status()
        if not self._closed:
            self._poll_job = self.after(self.POLL_MS, self._poll)

    def _render_changed_items(self) -> None:
        changed: set[int] = set()
        try:
            while True:
                changed.add(self._updates.get_nowait())
        except Empty:
            pass

        refresh_history = False
        for item_id in changed:
            item = self.queue.get(item_id)
            if item is None:
                continue
            self.queue_tab.render_item(item)
            if item.status == ItemStatus.COMPLETED and item_id not in self._history_refresh_needed:
                self._history_refresh_needed.add(item_id)
                refresh_history = True
        if changed:
            self.queue_tab.update_summary()
            self.queue_tab.update_detail()
        if refresh_history:
            self.history_tab.refresh()

    def close(self) -> None:
        """Pause running downloads (keeping .part files to resume later), then close the window."""
        if self._closed:
            return
        self._closed = True
        if self._poll_job is not None:
            try:
                self.after_cancel(self._poll_job)
            except tk.TclError:
                pass
        self.record_tab.save_on_close()
        self.queue.shutdown(timeout=3)
        self.root.destroy()


def _enable_dpi_awareness() -> None:
    try:  # crisp text on scaled Windows displays
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # type: ignore[attr-defined]
    except Exception:
        pass


def main() -> None:
    _enable_dpi_awareness()
    root = tk.Tk()
    root.title("youtube-vault")
    root.geometry("960x640")
    root.minsize(760, 480)
    app = App(root)
    app.pack(fill="both", expand=True)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()

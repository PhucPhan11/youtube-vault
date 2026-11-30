"""The "Hàng đợi" (Queue) tab: table of downloads, actions, details and summary."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from ..config import MAX_WORKERS_LIMIT
from ..download_queue import DownloadItem, DownloadQueue, ItemStatus
from .formatting import format_row, item_percent
from .labels import QUEUE_COLUMNS
from .widgets import make_tree, open_path


class QueueTab(ttk.Frame):
    def __init__(self, master: tk.Misc, *, queue: DownloadQueue) -> None:
        super().__init__(master, padding=6)
        self._queue = queue
        self._build_table()
        self._build_actions()
        self._build_summary()

    # ------------------------------ building ----------------------------- #
    def _build_table(self) -> None:
        self.tree = make_tree(self, QUEUE_COLUMNS)
        self.tree.tag_configure("failed", foreground="#c62828")
        self.tree.tag_configure("completed", foreground="#2e7d32")
        self.tree.tag_configure("muted", foreground="#757575")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.update_detail())
        self.tree.bind("<Double-1>", lambda e: self.open_selected_folder())

        self.detail_var = tk.StringVar()
        ttk.Label(self, textvariable=self.detail_var, foreground="#555",
                  wraplength=820, justify="left").pack(fill="x", pady=(4, 0))

    def _build_actions(self) -> None:
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(6, 0))
        for text, cmd in (
            ("Tạm dừng", self.pause_selected),
            ("Tiếp tục", self.resume_selected),
            ("Hủy", self.cancel_selected),
            ("Thử lại", self.retry_selected),
            ("Xóa mục đã xong", self.remove_finished),
            ("Mở thư mục", self.open_selected_folder),
        ):
            ttk.Button(bar, text=text, command=cmd).pack(side="left", padx=(0, 4))
        self.workers_var = tk.IntVar(value=self._queue.max_workers)
        ttk.Spinbox(bar, from_=1, to=MAX_WORKERS_LIMIT, width=3, state="readonly",
                    textvariable=self.workers_var, command=self._on_workers_change).pack(side="right")
        ttk.Label(bar, text="Số luồng:").pack(side="right", padx=(0, 4))

    def _build_summary(self) -> None:
        bottom = ttk.Frame(self)
        bottom.pack(fill="x", pady=(6, 0))
        self.total_progress = ttk.Progressbar(bottom, mode="determinate", maximum=100)
        self.total_progress.pack(side="left", fill="x", expand=True)
        self.summary_var = tk.StringVar(value="Hàng đợi trống")
        ttk.Label(bottom, textvariable=self.summary_var).pack(side="right", padx=(8, 0))

    # ------------------------------- actions ------------------------------ #
    def _selected_items(self) -> list[DownloadItem]:
        items = []
        for iid in self.tree.selection():
            item = self._queue.get(int(iid))
            if item is not None:
                items.append(item)
        return items

    def pause_selected(self) -> None:
        for item in self._selected_items():
            self._queue.pause(item.id)

    def resume_selected(self) -> None:
        for item in self._selected_items():
            if item.status == ItemStatus.PAUSED:
                self._queue.resume(item.id)

    def retry_selected(self) -> None:
        for item in self._selected_items():
            if item.status in (ItemStatus.FAILED, ItemStatus.CANCELLED):
                self._queue.retry(item.id)

    def cancel_selected(self) -> None:
        for item in self._selected_items():
            self._queue.cancel(item.id)

    def remove_finished(self) -> None:
        for item_id in self._queue.remove_finished():
            if self.tree.exists(str(item_id)):
                self.tree.delete(str(item_id))
        self.update_summary()
        self.update_detail()

    def open_selected_folder(self) -> None:
        items = self._selected_items()
        if items:
            item = items[0]
            open_path(self, item.files[0] if item.files else item.output_dir)

    def _on_workers_change(self) -> None:
        self._queue.set_max_workers(self.workers_var.get())

    # ------------------------------ rendering ----------------------------- #
    def render_item(self, item: DownloadItem) -> None:
        iid = str(item.id)
        values = format_row(item, self._queue.max_retries + 1)
        tags: tuple[str, ...] = ()
        if item.status == ItemStatus.FAILED:
            tags = ("failed",)
        elif item.status == ItemStatus.COMPLETED:
            tags = ("completed",)
        elif item.status in (ItemStatus.SKIPPED, ItemStatus.CANCELLED, ItemStatus.PAUSED):
            tags = ("muted",)
        if self.tree.exists(iid):
            self.tree.item(iid, values=values, tags=tags)
        else:
            self.tree.insert("", "end", iid=iid, values=values, tags=tags)

    def update_summary(self) -> None:
        items = [i for i in self._queue.items() if i.status != ItemStatus.CANCELLED]
        if not items:
            self.total_progress["value"] = 0
            self.summary_var.set("Hàng đợi trống")
            return
        self.total_progress["value"] = sum(item_percent(i) for i in items) / len(items)

        def count(*statuses: ItemStatus) -> int:
            return sum(1 for i in items if i.status in statuses)

        self.summary_var.set(
            f"Đang tải {count(ItemStatus.DOWNLOADING, ItemStatus.RETRYING)} · "
            f"Chờ {count(ItemStatus.QUEUED)} · "
            f"Xong {count(ItemStatus.COMPLETED, ItemStatus.SKIPPED)} · "
            f"Lỗi {count(ItemStatus.FAILED)}"
        )

    def update_detail(self) -> None:
        items = self._selected_items()
        if not items:
            self.detail_var.set("")
            return
        item = items[0]
        parts = [item.url]
        if item.error:
            parts.append(f"Lỗi: {item.error}")
        if item.files:
            parts.append("File: " + ", ".join(str(f) for f in item.files))
        self.detail_var.set("\n".join(parts))

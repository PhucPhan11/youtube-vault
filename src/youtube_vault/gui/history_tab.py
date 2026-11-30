"""The "Lịch sử" (History) tab: search, open and remove past downloads."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from ..history import History
from .labels import HISTORY_COLUMNS
from .widgets import make_tree, open_path


class HistoryTab(ttk.Frame):
    """``history`` is ``None`` when the history file could not be opened."""

    def __init__(self, master: tk.Misc, *, history: History | None) -> None:
        super().__init__(master, padding=6)
        self._history = history

        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Tìm:").pack(side="left")
        self.search_var = tk.StringVar()
        search = ttk.Entry(top, textvariable=self.search_var, width=40)
        search.pack(side="left", padx=(4, 0))
        search.bind("<KeyRelease>", lambda e: self.refresh())

        self.tree = make_tree(self, HISTORY_COLUMNS)
        self.tree.bind("<Double-1>", lambda e: self.open_selected_folder())

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(6, 0))
        ttk.Button(bar, text="Mở thư mục", command=self.open_selected_folder).pack(
            side="left", padx=(0, 4))
        ttk.Button(bar, text="Xóa khỏi lịch sử", command=self.remove_selected).pack(
            side="left", padx=(0, 4))
        ttk.Button(bar, text="Làm mới", command=self.refresh).pack(side="left")
        self.info_var = tk.StringVar()
        ttk.Label(bar, textvariable=self.info_var).pack(side="right")

    def refresh(self) -> None:
        tree = self.tree
        tree.delete(*tree.get_children())
        if self._history is None:
            self.info_var.set("Không mở được file lịch sử.")
            return
        records = self._history.list(limit=500, search=self.search_var.get().strip() or None)
        for r in records:
            tree.insert("", "end", iid=str(r.id), values=(
                r.downloaded_at.replace("T", " "), r.title or "?", r.kind, r.filepath or ""))
        self.info_var.set(f"{len(records)} mục")

    def _selected_ids(self) -> list[int]:
        return [int(iid) for iid in self.tree.selection()]

    def open_selected_folder(self) -> None:
        ids = self._selected_ids()
        if not ids or self._history is None:
            return
        record = self._history.get_by_id(ids[0])
        if record is not None and record.filepath:
            open_path(self, record.filepath)

    def remove_selected(self) -> None:
        ids = self._selected_ids()
        if not ids or self._history is None:
            return
        if not messagebox.askyesno(
            "Xóa khỏi lịch sử",
            f"Xóa {len(ids)} mục khỏi lịch sử?\n(File đã tải vẫn được giữ nguyên.)",
            parent=self.winfo_toplevel(),
        ):
            return
        for record_id in ids:
            self._history.remove(record_id)
        self.refresh()

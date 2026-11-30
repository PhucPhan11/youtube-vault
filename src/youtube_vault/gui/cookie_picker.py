"""The "Cookie đăng nhập" (Login cookies) row of the input panel."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from .. import config
from ..downloader import Cookies
from .labels import COOKIES_BROWSER_LABELS, COOKIES_FILE_LABEL, COOKIES_NONE_LABEL


class CookiePicker:
    """Places its widgets in row ``row`` of ``box``, so they line up with the other rows.

    Login cookies are needed for private/group Facebook videos, etc.
    """

    def __init__(self, box: ttk.LabelFrame, row: int) -> None:
        self._box = box
        ttk.Label(box, text="Cookie đăng nhập:").grid(row=row, column=0, sticky="w", pady=(6, 0))
        cookie_row = ttk.Frame(box)
        cookie_row.grid(row=row, column=1, sticky="ew", pady=(6, 0))
        cookie_row.columnconfigure(1, weight=1)
        default_file = Path(config.DEFAULT_COOKIES_FILE)
        has_default = default_file.is_file()
        self.cookies_mode_var = tk.StringVar(
            value=COOKIES_FILE_LABEL if has_default else COOKIES_NONE_LABEL)
        mode_combo = ttk.Combobox(
            cookie_row, width=22, state="readonly", textvariable=self.cookies_mode_var,
            values=[COOKIES_NONE_LABEL, COOKIES_FILE_LABEL, *COOKIES_BROWSER_LABELS])
        mode_combo.grid(row=0, column=0, sticky="w")
        mode_combo.bind("<<ComboboxSelected>>", lambda e: self.on_mode_change())
        self.cookies_file_var = tk.StringVar(value=str(default_file) if has_default else "")
        self.cookies_entry = ttk.Entry(cookie_row, textvariable=self.cookies_file_var)
        self.cookies_entry.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ttk.Button(box, text="Chọn…", command=self._choose_file).grid(
            row=row, column=2, padx=(6, 0), pady=(6, 0))
        self.on_mode_change()

    def _choose_file(self) -> None:
        chosen = filedialog.askopenfilename(
            parent=self._box.winfo_toplevel(),
            title="Chọn file cookies.txt",
            filetypes=[("cookies.txt", "*.txt"), ("Tất cả", "*.*")],
        )
        if chosen:
            self.cookies_file_var.set(chosen)
            self.cookies_mode_var.set(COOKIES_FILE_LABEL)
            self.on_mode_change()

    def on_mode_change(self) -> None:
        state = "normal" if self.cookies_mode_var.get() == COOKIES_FILE_LABEL else "disabled"
        self.cookies_entry.configure(state=state)

    def selected_cookies(self) -> Cookies | None:
        """Selected cookie source. Raises ``ValueError`` if the file does not exist."""
        mode = self.cookies_mode_var.get()
        if mode == COOKIES_FILE_LABEL:
            path = self.cookies_file_var.get().strip()
            if not path:
                raise ValueError("Hãy chọn file cookies.txt.")
            return Cookies.resolve(file=path)
        if mode in COOKIES_BROWSER_LABELS:
            return Cookies.resolve(browser=COOKIES_BROWSER_LABELS[mode])
        return None

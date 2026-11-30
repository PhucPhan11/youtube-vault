"""Small Tk helpers shared by the panels and tabs."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from ..downloader import ffmpeg_install_instructions
from ..platform_utils import open_folder


def make_tree(parent: ttk.Frame, columns: tuple[tuple[str, str, int], ...]) -> ttk.Treeview:
    """A table with a vertical scrollbar; ``columns`` holds ``(key, label, width)``."""
    frame = ttk.Frame(parent)
    frame.pack(fill="both", expand=True)
    tree = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings",
                        selectmode="extended")
    for key, label, width in columns:
        tree.heading(key, text=label)
        tree.column(key, width=width, stretch=key in ("title", "file"))
    scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return tree


def open_path(widget: tk.Misc, path: Path | str) -> None:
    """Open the folder of ``path``; show an error dialog if that fails."""
    try:
        open_folder(path)
    except (FileNotFoundError, OSError) as exc:
        messagebox.showerror("Không mở được thư mục", str(exc), parent=widget.winfo_toplevel())


def warn_ffmpeg(widget: tk.Misc) -> None:
    messagebox.showwarning("Chưa cài ffmpeg", ffmpeg_install_instructions(),
                           parent=widget.winfo_toplevel())

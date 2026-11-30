"""The top panel: URLs, download options, output folder and the "add" buttons."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import filedialog, messagebox, ttk

from .. import downloader
from ..config import DEFAULT_OUTPUT_DIR, DEFAULT_QUALITY, QUALITY_PRESETS
from ..download_queue import DownloadItem, DownloadQueue
from ..downloader import MediaInfo, ResolutionOption
from .background import BackgroundTasks
from .cookie_picker import CookiePicker
from .format_options import FormatOptions
from .formatting import parse_urls, quality_choices, shorten


class InputPanel(ttk.LabelFrame):
    """Collects what to download and adds it to the queue, then calls ``on_added``."""

    def __init__(
        self,
        master: tk.Misc,
        *,
        queue: DownloadQueue,
        background: BackgroundTasks,
        on_added: Callable[[], None],
    ) -> None:
        super().__init__(master, text="Thêm tải xuống", padding=8)
        self._queue = queue
        self._background = background
        self._on_added = on_added
        self.columnconfigure(1, weight=1)

        # Creation order is also the Tab-key order.
        self._build_url_row()
        self.format_options = FormatOptions(
            self, row=1, on_fetch_resolutions=self.fetch_resolutions)  # rows 1-2
        self.res_status_var = tk.StringVar()
        ttk.Label(self, textvariable=self.res_status_var, foreground="#555").grid(
            row=3, column=1, columnspan=4, sticky="w", pady=(2, 0))
        self._build_output_row()
        self.cookie_picker = CookiePicker(self, row=5)

    # ------------------------------ building ----------------------------- #
    def _build_url_row(self) -> None:
        ttk.Label(
            self,
            text="URL YouTube, Facebook,\nInstagram, X…\n(mỗi dòng một link,\ncó thể là playlist):",
        ).grid(
            row=0, column=0, sticky="nw", padx=(0, 8)
        )
        self.url_text = tk.Text(self, height=4, wrap="none", undo=True)
        self.url_text.grid(row=0, column=1, columnspan=4, sticky="ew")

    def _build_output_row(self) -> None:
        ttk.Label(self, text="Lưu vào:").grid(row=4, column=0, sticky="w", pady=(6, 0))
        self.out_var = tk.StringVar(value=str(DEFAULT_OUTPUT_DIR))
        ttk.Entry(self, textvariable=self.out_var).grid(row=4, column=1, sticky="ew", pady=(6, 0))
        ttk.Button(self, text="Chọn…", command=self._choose_dir).grid(
            row=4, column=2, padx=(6, 0), pady=(6, 0))
        self.add_button = ttk.Button(self, text="Thêm vào hàng đợi", command=self.add_from_input)
        self.add_button.grid(row=4, column=3, padx=(6, 0), pady=(6, 0))
        self.mp3_button = ttk.Button(self, text="Tải MP3", command=self.add_mp3_from_input)
        self.mp3_button.grid(row=4, column=4, padx=(6, 0), pady=(6, 0))

    # ---------------------------- output folder --------------------------- #
    def _choose_dir(self) -> None:
        chosen = filedialog.askdirectory(
            parent=self.winfo_toplevel(), initialdir=self.out_var.get() or None)
        if chosen:
            self.out_var.set(chosen)

    def output_dir(self) -> str:
        return self.out_var.get().strip() or str(DEFAULT_OUTPUT_DIR)

    # ----------------------------- resolutions ---------------------------- #
    def fetch_resolutions(self) -> None:
        """Fetch the real resolutions of the first video in the URL box (on a background thread)."""
        urls, _ = parse_urls(self.url_text.get("1.0", "end"))
        if not urls:
            messagebox.showinfo("Chưa có URL", "Hãy dán link video cần xem độ phân giải.",
                                parent=self.winfo_toplevel())
            return
        try:
            cookies = self.cookie_picker.selected_cookies()
        except ValueError as exc:
            messagebox.showwarning("Cookie đăng nhập", str(exc), parent=self.winfo_toplevel())
            return
        url = urls[0]
        note = " (video đầu tiên)" if len(urls) > 1 else ""
        self.format_options.res_button.configure(state="disabled")
        self.res_status_var.set("Đang lấy độ phân giải…")

        def work() -> tuple[MediaInfo, list[ResolutionOption]]:  # background thread: no widgets
            media = downloader.get_info(url, cookies=cookies)
            return media, downloader.list_resolutions(media)

        self._background.run(
            work,
            lambda result: self._on_resolutions_loaded(url, *result, note),
            self._on_resolutions_failed,
            name="yv-resolutions",
        )

    def _on_resolutions_loaded(
        self, url: str, media: MediaInfo, options: list[ResolutionOption], note: str
    ) -> None:
        fmt = self.format_options
        fmt.on_kind_change()  # re-enable the button (if in video mode)
        if not options:
            reason = "Playlist" if media.is_playlist else "Không có thông tin độ phân giải"
            fmt.set_quality_choices(quality_choices(), select=fmt.selected_quality())
            self.res_status_var.set(f"{reason} — dùng danh sách chuẩn")
            return
        fmt.set_quality_choices(quality_choices(options), select=options[0].quality)
        self.res_status_var.set(f"Độ phân giải theo: {shorten(media.title or url)}{note}")

    def _on_resolutions_failed(self, exc: Exception) -> None:
        self.format_options.on_kind_change()
        self.res_status_var.set("")
        messagebox.showerror("Không lấy được độ phân giải", str(exc),
                             parent=self.winfo_toplevel())

    # --------------------------- adding to queue -------------------------- #
    def add_from_input(self) -> list[DownloadItem]:
        """The "Thêm vào hàng đợi" (Add to queue) button: uses the selected kind/format."""
        fmt = self.format_options
        return self._add_urls(fmt.kind_var.get(), fmt.audio_var.get())

    def add_mp3_from_input(self) -> list[DownloadItem]:
        """The "Tải MP3" (Download MP3) button: always mp3 audio, whatever kind is selected."""
        return self._add_urls("audio", "mp3")

    def _add_urls(self, kind: str, audio_format: str) -> list[DownloadItem]:
        urls = self._read_urls()
        if not urls:
            return []
        try:
            cookies = self.cookie_picker.selected_cookies()
        except ValueError as exc:
            messagebox.showwarning("Cookie đăng nhập", str(exc), parent=self.winfo_toplevel())
            return []
        fmt = self.format_options
        out = self.output_dir()
        quality = fmt.selected_quality()
        items = [
            self._queue.add(
                url,
                kind=kind,
                quality=quality,
                audio_format=audio_format,
                output_dir=out,
                force=fmt.force_var.get(),
                audio_quality=fmt.selected_bitrate(),
                embed_metadata=fmt.embed_var.get(),
                cookies=cookies,
            )
            for url in urls
        ]
        self.url_text.delete("1.0", "end")
        # The real resolution list only applied to the video just added -> back to the standard list.
        keep = quality if quality in QUALITY_PRESETS else DEFAULT_QUALITY
        fmt.set_quality_choices(quality_choices(), select=keep)
        self.res_status_var.set("")
        self._on_added()
        return items

    def _read_urls(self) -> list[str]:
        """Valid URLs from the URL box; tells the user about invalid or missing ones."""
        urls, invalid = parse_urls(self.url_text.get("1.0", "end"))
        if invalid:
            messagebox.showwarning(
                "URL không hợp lệ",
                "Bỏ qua các dòng không phải link http(s):\n" + "\n".join(invalid[:10]),
                parent=self.winfo_toplevel(),
            )
        elif not urls:
            messagebox.showinfo("Chưa có URL", "Hãy dán ít nhất một link video.",
                                parent=self.winfo_toplevel())
        return urls

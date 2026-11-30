"""The "Ghi âm" (Record) tab: record the sound playing on the computer."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import messagebox, ttk

from ..config import AUDIO_FORMATS, DEFAULT_AUDIO_FORMAT, DEFAULT_AUDIO_QUALITY
from ..downloader import FFmpegNotFoundError, YoutubeVaultError
from ..recorder import Recorder
from .background import BackgroundTasks
from .formatting import bitrate_choices, default_bitrate_label, format_elapsed
from .labels import DEFAULT_DEVICE_LABEL, RECORD_START_TEXT, RECORD_STOP_TEXT
from .widgets import open_path, warn_ffmpeg


class RecordTab(ttk.Frame):
    """``recorder_factory`` and ``list_devices`` can be swapped in tests (no real speaker)."""

    def __init__(
        self,
        master: tk.Misc,
        *,
        background: BackgroundTasks,
        recorder_factory: Callable[..., Recorder],
        list_devices: Callable[[], list[str]],
        get_output_dir: Callable[[], str],
    ) -> None:
        super().__init__(master, padding=10)
        self._background = background
        self._recorder_factory = recorder_factory
        self._list_devices = list_devices
        self._get_output_dir = get_output_dir
        self.recorder: Recorder | None = None
        self.last_record_path: Path | None = None
        self._stopping = False
        self._devices_loaded = False

        self.columnconfigure(1, weight=1)
        self._build_device_rows()
        self._build_format_row()
        self._build_controls()

    # ------------------------------ building ----------------------------- #
    def _build_device_rows(self) -> None:
        ttk.Label(
            self,
            text=("Ghi lại âm thanh đang phát ra loa (trình duyệt, livestream, trình phát web…).\n"
                  "Lưu ý: ghi TOÀN BỘ âm thanh của máy, kể cả thông báo của ứng dụng khác."),
            foreground="#555", justify="left",
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        ttk.Label(self, text="Loa:").grid(row=1, column=0, sticky="w")
        self.device_var = tk.StringVar(value=DEFAULT_DEVICE_LABEL)
        self.device_combo = ttk.Combobox(self, state="readonly", textvariable=self.device_var,
                                         values=[DEFAULT_DEVICE_LABEL])
        self.device_combo.grid(row=1, column=1, sticky="ew", padx=(4, 4))
        ttk.Button(self, text="Làm mới", command=self.refresh_devices).grid(row=1, column=2)
        self.device_status_var = tk.StringVar()
        ttk.Label(self, textvariable=self.device_status_var, foreground="#c62828").grid(
            row=2, column=1, columnspan=3, sticky="w")

    def _build_format_row(self) -> None:
        fmt_row = ttk.Frame(self)
        fmt_row.grid(row=3, column=1, columnspan=3, sticky="w", pady=(6, 0))
        ttk.Label(self, text="Định dạng:").grid(row=3, column=0, sticky="w", pady=(6, 0))
        self.format_var = tk.StringVar(value=DEFAULT_AUDIO_FORMAT)
        ttk.Combobox(fmt_row, width=8, state="readonly", values=list(AUDIO_FORMATS),
                     textvariable=self.format_var).pack(side="left", padx=(4, 16))
        ttk.Label(fmt_row, text="Bitrate:").pack(side="left")
        self._bitrate_map = dict(bitrate_choices())
        self.bitrate_var = tk.StringVar(value=default_bitrate_label())
        ttk.Combobox(fmt_row, width=16, state="readonly", values=list(self._bitrate_map),
                     textvariable=self.bitrate_var).pack(side="left", padx=(4, 16))
        ttk.Label(fmt_row, text="Lưu vào thư mục ở ô \"Lưu vào\" phía trên.",
                  foreground="#555").pack(side="left")

    def _build_controls(self) -> None:
        ctrl = ttk.Frame(self)
        ctrl.grid(row=4, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        self.record_button = ttk.Button(ctrl, text=RECORD_START_TEXT, width=16,
                                        command=self.toggle_recording)
        self.record_button.pack(side="left")
        self.time_var = tk.StringVar(value=format_elapsed(0))
        ttk.Label(ctrl, textvariable=self.time_var, font=("TkDefaultFont", 16)).pack(
            side="left", padx=(12, 12))
        self.level_bar = ttk.Progressbar(ctrl, mode="determinate", maximum=100, length=220)
        self.level_bar.pack(side="left")

        self.status_var = tk.StringVar()
        ttk.Label(self, textvariable=self.status_var, wraplength=760, justify="left").grid(
            row=5, column=0, columnspan=4, sticky="w", pady=(10, 0))
        self.open_button = ttk.Button(self, text="Mở thư mục", state="disabled",
                                      command=self.open_last_record)
        self.open_button.grid(row=6, column=0, sticky="w", pady=(6, 0))

    # ------------------------------ speakers ------------------------------ #
    def on_shown(self) -> None:
        """Load the speaker list the first time the tab is opened."""
        if not self._devices_loaded:
            self.refresh_devices()

    def refresh_devices(self) -> None:
        """Load the speaker list on a background thread (loading the audio library can be slow)."""
        self._devices_loaded = True
        self.device_status_var.set("")
        self._background.run(
            self._list_devices,
            self._on_devices_loaded,
            lambda exc: self.device_status_var.set(str(exc)),
            name="yv-devices",
        )

    def _on_devices_loaded(self, names: list[str]) -> None:
        values = [DEFAULT_DEVICE_LABEL, *names]
        self.device_combo.configure(values=values)
        if self.device_var.get() not in values:
            self.device_var.set(DEFAULT_DEVICE_LABEL)

    def selected_device(self) -> str | None:
        name = self.device_var.get()
        return None if name in ("", DEFAULT_DEVICE_LABEL) else name

    # ------------------------------ recording ----------------------------- #
    @property
    def is_recording(self) -> bool:
        return self.recorder is not None and not self._stopping

    def toggle_recording(self) -> None:
        if self._stopping:
            return
        if self.recorder is None:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self) -> None:
        out = self._get_output_dir()
        quality = self._bitrate_map.get(self.bitrate_var.get(), DEFAULT_AUDIO_QUALITY)
        try:
            rec = self._recorder_factory(out, self.format_var.get(), quality,
                                         self.selected_device())
            path = rec.start()
        except FFmpegNotFoundError:
            warn_ffmpeg(self)
            return
        except (YoutubeVaultError, ValueError, OSError) as exc:
            messagebox.showerror("Không ghi âm được", str(exc), parent=self.winfo_toplevel())
            return
        self.recorder = rec
        self.record_button.configure(text=RECORD_STOP_TEXT)
        self.status_var.set(f"Đang ghi vào: {path}")

    def stop_recording(self) -> None:
        """Stop recording; ffmpeg saves the file on a background thread."""
        rec = self.recorder
        if rec is None or self._stopping:
            return
        self._stopping = True
        self.record_button.configure(text="Đang lưu…", state="disabled")
        self._background.run(
            rec.stop,
            lambda path: self._on_finished(path, None),
            lambda exc: self._on_finished(None, exc),
            name="yv-record-stop",
        )

    def _on_finished(self, path: Path | None, error: Exception | None) -> None:
        elapsed = self.recorder.elapsed if self.recorder is not None else 0.0
        self.recorder = None
        self._stopping = False
        self.record_button.configure(text=RECORD_START_TEXT, state="normal")
        self.level_bar["value"] = 0
        if error is not None:
            self.status_var.set(f"Lỗi khi ghi âm: {error}")
            messagebox.showerror("Ghi âm thất bại", str(error), parent=self.winfo_toplevel())
            return
        self.last_record_path = path
        self.status_var.set(f"Đã lưu ({format_elapsed(elapsed)}): {path}")
        self.open_button.configure(state="normal")

    def update_status(self) -> None:
        """Show the elapsed time and level (called regularly by ``App``)."""
        rec = self.recorder
        if rec is None or self._stopping:
            return
        self.time_var.set(format_elapsed(rec.elapsed))
        self.level_bar["value"] = rec.level * 100
        if rec.error is not None:  # device failed midway -> stop; stop() reports the error
            self.stop_recording()

    def open_last_record(self) -> None:
        if self.last_record_path is not None:
            open_path(self, self.last_record_path)

    def save_on_close(self) -> None:
        """Save an active recording before the window closes."""
        if self.recorder is not None and not self._stopping:
            try:
                self.recorder.stop()
            except Exception:
                pass

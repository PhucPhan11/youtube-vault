"""The format rows of the input panel: video/audio, quality, bitrate, metadata, force."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ..config import (
    AUDIO_FORMATS,
    DEFAULT_AUDIO_FORMAT,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_EMBED_METADATA,
    DEFAULT_QUALITY,
)
from .formatting import bitrate_choices, default_bitrate_label, quality_choices


class FormatOptions:
    """Places its widgets in rows ``row`` and ``row + 1`` of ``box``.

    ``on_fetch_resolutions`` runs when the "Xem độ phân giải" (Show resolutions) button
    is clicked.
    """

    def __init__(
        self, box: ttk.LabelFrame, row: int, on_fetch_resolutions: Callable[[], None]
    ) -> None:
        self._quality_map: dict[str, str] = {}
        self._build_format_row(box, row, on_fetch_resolutions)
        self._build_audio_row(box, row + 1)

    def _build_format_row(
        self, box: ttk.LabelFrame, row: int, on_fetch_resolutions: Callable[[], None]
    ) -> None:
        opts = ttk.Frame(box)
        opts.grid(row=row, column=1, columnspan=4, sticky="w", pady=(6, 0))
        self.kind_var = tk.StringVar(value="video")
        ttk.Radiobutton(opts, text="Video (mp4)", value="video", variable=self.kind_var,
                        command=self.on_kind_change).pack(side="left")
        ttk.Radiobutton(opts, text="Chỉ audio", value="audio", variable=self.kind_var,
                        command=self.on_kind_change).pack(side="left", padx=(8, 16))
        self.option_label = ttk.Label(opts, text="Chất lượng:")
        self.option_label.pack(side="left")
        self.quality_var = tk.StringVar()  # holds the selected LABEL; value via _quality_map
        self.audio_var = tk.StringVar(value=DEFAULT_AUDIO_FORMAT)
        self.option_combo = ttk.Combobox(opts, width=20, state="readonly",
                                         textvariable=self.quality_var)
        self.option_combo.pack(side="left", padx=(4, 4))
        self.option_combo.bind("<<ComboboxSelected>>", lambda e: self.update_audio_options())
        self.set_quality_choices(quality_choices(), select=DEFAULT_QUALITY)
        self.res_button = ttk.Button(opts, text="Xem độ phân giải", command=on_fetch_resolutions)
        self.res_button.pack(side="left", padx=(0, 16))
        self.force_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts, text="Tải lại kể cả đã có trong lịch sử",
                        variable=self.force_var).pack(side="left")

    def _build_audio_row(self, box: ttk.LabelFrame, row: int) -> None:
        # Audio-only options (bitrate, metadata/cover art): used by "Chỉ audio" (Audio only)
        # and the "Tải MP3" button; always shown because "Tải MP3" also works in video mode.
        audio_opts = ttk.Frame(box)
        audio_opts.grid(row=row, column=1, columnspan=4, sticky="w", pady=(6, 0))
        ttk.Label(audio_opts, text="Bitrate audio:").pack(side="left")
        self._bitrate_map = dict(bitrate_choices())
        self.bitrate_var = tk.StringVar(value=default_bitrate_label())
        self.bitrate_combo = ttk.Combobox(audio_opts, width=16, state="readonly",
                                          values=list(self._bitrate_map),
                                          textvariable=self.bitrate_var)
        self.bitrate_combo.pack(side="left", padx=(4, 16))
        self.embed_var = tk.BooleanVar(value=DEFAULT_EMBED_METADATA)
        ttk.Checkbutton(audio_opts, text="Gắn thông tin + ảnh bìa",
                        variable=self.embed_var).pack(side="left")

    def on_kind_change(self) -> None:
        if self.kind_var.get() == "audio":
            self.option_label.configure(text="Định dạng:")
            self.option_combo.configure(values=list(AUDIO_FORMATS), textvariable=self.audio_var)
            self.res_button.configure(state="disabled")
        else:
            self.option_label.configure(text="Chất lượng:")
            self.option_combo.configure(values=list(self._quality_map),
                                        textvariable=self.quality_var)
            self.res_button.configure(state="normal")
        self.update_audio_options()

    def update_audio_options(self) -> None:
        """wav has no bitrate -> disable the "Bitrate" box while audio wav is selected."""
        is_wav = self.kind_var.get() == "audio" and self.audio_var.get() == "wav"
        self.bitrate_combo.configure(state="disabled" if is_wav else "readonly")

    def selected_bitrate(self) -> str:
        """Bitrate value ("best", "320"...) for the selected label."""
        return self._bitrate_map.get(self.bitrate_var.get(), DEFAULT_AUDIO_QUALITY)

    def selected_quality(self) -> str:
        """Quality value ("best", "1080"...) for the selected label."""
        return self._quality_map.get(self.quality_var.get(), DEFAULT_QUALITY)

    def set_quality_choices(self, choices: list[tuple[str, str]], select: str) -> None:
        """Replace the "Chất lượng" (Quality) list and select the entry whose value is ``select``."""
        self._quality_map = dict(choices)
        label = next((lbl for lbl, value in choices if value == select), choices[0][0])
        self.quality_var.set(label)
        if self.kind_var.get() == "video":
            self.option_combo.configure(values=list(self._quality_map))

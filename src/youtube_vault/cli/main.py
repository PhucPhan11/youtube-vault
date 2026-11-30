"""The Typer app: puts all the commands together."""

from __future__ import annotations

import typer

from .download_commands import audio, video
from .history_commands import history_app
from .info_commands import info, sites
from .record_command import record


app = typer.Typer(
    help="youtube-vault — tải video/audio từ YouTube, Facebook, Instagram, X và nhiều trang khác (dùng yt-dlp).",
    no_args_is_help=True,
    add_completion=False,
)


def gui() -> None:
    """Mở giao diện desktop (hàng đợi tải + lịch sử)."""
    from ..gui import main as gui_main  # lazy import: the CLI does not need tkinter

    gui_main()


# Registration order is the order shown in ``--help``.
for _command in (video, audio, record, sites, gui, info):
    app.command()(_command)
app.add_typer(history_app, name="history")

"""The shared Rich consoles, and helpers that print an error and exit."""

from __future__ import annotations

from typing import NoReturn

import typer
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

from ..downloader import FFmpegNotFoundError, YoutubeVaultError


console = Console()
err_console = Console(stderr=True)


def exit_ffmpeg_missing(instructions: str) -> NoReturn:
    err_console.print(Panel(instructions, title="[bold red]Chưa cài ffmpeg", border_style="red"))
    raise typer.Exit(1)


def fail(exc: YoutubeVaultError) -> NoReturn:
    if isinstance(exc, FFmpegNotFoundError):
        exit_ffmpeg_missing(exc.instructions)
    err_console.print(f"[bold red]Lỗi:[/] {escape(str(exc))}")
    raise typer.Exit(1)

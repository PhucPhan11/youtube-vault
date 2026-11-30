"""Show download progress, results and errors in the terminal."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import typer
from rich.markup import escape
from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    TaskID,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)

from ..downloader import FFmpegNotFoundError, ProgressEvent, YoutubeVaultError
from .console import console, err_console, exit_ffmpeg_missing


def _make_progress() -> Progress:
    return Progress(
        TextColumn("[bold blue]{task.description}", justify="left"),
        BarColumn(),
        TextColumn("{task.percentage:>5.1f}%"),
        DownloadColumn(),
        TransferSpeedColumn(),
        TimeRemainingColumn(),
        console=console,
        transient=False,
    )


def _progress_callback(progress: Progress) -> Callable[[ProgressEvent], None]:
    tasks: dict[str, TaskID] = {}

    def callback(event: ProgressEvent) -> None:
        if event.status == "skipped":
            progress.console.print(
                f"[yellow]⏭ Đã có trong lịch sử, bỏ qua:[/] {escape(event.title or event.filename)}"
                " [dim](dùng --force để tải lại)[/]"
            )
            return
        key = event.filename
        if key not in tasks:
            name = Path(key).name or "đang tải"
            if event.playlist_index and event.playlist_count:
                name = f"[{event.playlist_index}/{event.playlist_count}] {name}"
            if len(name) > 50:
                name = name[:47] + "..."
            tasks[key] = progress.add_task(escape(name), total=event.total_bytes)
        task_id = tasks[key]
        if event.status == "finished":
            done = event.total_bytes or event.downloaded_bytes
            progress.update(task_id, total=done, completed=done)
        else:
            progress.update(
                task_id, total=event.total_bytes, completed=event.downloaded_bytes
            )

    return callback


def run_download(action: Callable[[Callable[[ProgressEvent], None]], list[Path]]) -> None:
    try:
        with _make_progress() as progress:
            files = action(_progress_callback(progress))
    except FFmpegNotFoundError as exc:
        exit_ffmpeg_missing(exc.instructions)
    except YoutubeVaultError as exc:
        err_console.print(f"[bold red]Lỗi:[/] {escape(str(exc))}")
        raise typer.Exit(1) from None

    if not files:
        console.print("[yellow]Không có file mới nào được tải.[/]")
        return
    console.print(f"[bold green]Đã lưu {len(files)} file:[/]")
    for f in files:
        console.print(f"  • {escape(str(f))}")

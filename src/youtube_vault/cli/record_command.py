"""The ``record`` command (its docstring is the CLI help, keep it Vietnamese)."""

from __future__ import annotations

import time
from typing import Annotated

import typer
from rich.live import Live
from rich.markup import escape

from .. import recorder
from ..config import DEFAULT_AUDIO_QUALITY, DEFAULT_OUTPUT_DIR
from ..downloader import YoutubeVaultError
from .console import console, fail
from .formatting import format_duration, level_bar
from .options import AudioFormat, AudioQuality, OutOption


def record(
    out: OutOption = DEFAULT_OUTPUT_DIR,
    fmt: Annotated[
        AudioFormat, typer.Option("--format", "-f", help="Định dạng file ghi âm.")
    ] = AudioFormat.mp3,
    bitrate: Annotated[
        AudioQuality,
        typer.Option(
            "--bitrate",
            "-b",
            help="Bitrate (kbps); 'best' = chất lượng cao nhất. Không áp dụng cho wav.",
        ),
    ] = AudioQuality(DEFAULT_AUDIO_QUALITY),
    device: Annotated[
        str | None,
        typer.Option(
            "--device", "-d", help="Tên loa cần ghi (xem --list-devices). Mặc định: loa hệ thống."
        ),
    ] = None,
    duration: Annotated[
        float | None,
        typer.Option(
            "--duration",
            "-t",
            min=0.1,
            help="Tự dừng sau số giây này. Không đặt thì ghi tới khi bấm Ctrl+C.",
        ),
    ] = None,
    list_devices: Annotated[
        bool, typer.Option("--list-devices", help="Liệt kê các loa ghi được rồi thoát.")
    ] = False,
) -> None:
    """Ghi âm âm thanh đang phát trên máy (vd. trình duyệt). Bấm Ctrl+C để dừng và lưu."""
    if list_devices:
        try:
            names = recorder.list_output_devices()
        except YoutubeVaultError as exc:
            fail(exc)
        for i, name in enumerate(names):
            console.print(f"  • {escape(name)}" + (" [dim](mặc định)[/]" if i == 0 else ""))
        return

    rec = recorder.Recorder(out, fmt.value, bitrate.value, device)
    try:
        rec.start()
    except YoutubeVaultError as exc:
        fail(exc)
    console.print(f"Đang ghi vào [bold]{escape(str(rec.path))}[/] — bấm Ctrl+C để dừng.")
    try:
        with Live(console=console, refresh_per_second=8, transient=True) as live:
            while rec.is_recording and (duration is None or rec.elapsed < duration):
                live.update(
                    f"[red]●[/] Đang ghi {format_duration(rec.elapsed)} {level_bar(rec.level)}"
                )
                time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    with console.status("Đang lưu file..."):
        try:
            path = rec.stop()
        except YoutubeVaultError as exc:
            fail(exc)
    console.print(f"[bold green]Đã lưu ({format_duration(rec.elapsed)}):[/] {escape(str(path))}")

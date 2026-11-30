"""The ``video`` and ``audio`` commands (their docstrings are the CLI help, keep them Vietnamese)."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.markup import escape
from rich.prompt import IntPrompt
from rich.table import Table

from .. import downloader
from ..config import (
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_EMBED_METADATA,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_QUALITY,
)
from ..downloader import Cookies, YoutubeVaultError
from .console import console, err_console, exit_ffmpeg_missing
from .formatting import format_size
from .history_commands import open_history
from .options import (
    AudioFormat,
    AudioQuality,
    BrowserCookiesOption,
    ChooseOption,
    CookiesOption,
    ForceOption,
    OutOption,
    QualityOption,
    UrlArgument,
    resolve_cookies,
)
from .progress import run_download


def _choose_quality(url: str, cookies: Cookies | None = None) -> str:
    """Fetch the resolutions the video really has, let the user pick one; return the quality value."""
    try:
        with console.status("Đang lấy danh sách độ phân giải..."):
            media = downloader.get_info(url, cookies=cookies)
    except YoutubeVaultError as exc:
        err_console.print(f"[bold red]Lỗi:[/] {escape(str(exc))}")
        raise typer.Exit(1) from None
    if media.is_playlist:
        err_console.print(
            "[bold red]Lỗi:[/] --choose chỉ dùng cho một video, không dùng cho playlist. "
            "Hãy dùng --quality."
        )
        raise typer.Exit(1)

    options = downloader.list_resolutions(media)
    if not options:
        console.print("[yellow]Không tìm thấy danh sách độ phân giải, dùng chất lượng tốt nhất.[/]")
        return DEFAULT_QUALITY

    console.print(f"[bold]{escape(media.title or url)}[/]")
    table = Table("#", "Độ phân giải", "FPS", "Dung lượng (ước tính)")
    for i, opt in enumerate(options, start=1):
        table.add_row(
            str(i), opt.label, f"{opt.fps:g}" if opt.fps else "", format_size(opt.filesize)
        )
    console.print(table)
    choice = IntPrompt.ask(
        "Chọn số",
        choices=[str(i) for i in range(1, len(options) + 1)],
        default=1,
        console=console,
    )
    return options[choice - 1].quality


def video(
    url: UrlArgument,
    quality: QualityOption = DEFAULT_QUALITY,
    choose: ChooseOption = False,
    out: OutOption = DEFAULT_OUTPUT_DIR,
    force: ForceOption = False,
    cookies_file: CookiesOption = None,
    cookies_browser: BrowserCookiesOption = None,
) -> None:
    """Tải video mp4 (ghép video + audio)."""
    cookies = resolve_cookies(cookies_file, cookies_browser)
    if choose:
        if not downloader.is_ffmpeg_available():
            exit_ffmpeg_missing(downloader.ffmpeg_install_instructions())
        quality = _choose_quality(url, cookies)
    hist = open_history()
    run_download(
        lambda cb: downloader.download_video(
            url,
            quality=quality,
            output_dir=out,
            progress_callback=cb,
            history=hist,
            force=force,
            cookies=cookies,
        )
    )


def audio(
    url: UrlArgument,
    fmt: Annotated[
        AudioFormat, typer.Option("--format", "-f", help="Định dạng audio.")
    ] = AudioFormat.mp3,
    bitrate: Annotated[
        AudioQuality,
        typer.Option(
            "--bitrate",
            "-b",
            help="Bitrate audio (kbps); 'best' = chất lượng VBR cao nhất. Không áp dụng cho wav.",
        ),
    ] = AudioQuality(DEFAULT_AUDIO_QUALITY),
    embed: Annotated[
        bool,
        typer.Option(
            "--embed/--no-embed",
            help="Gắn tiêu đề, nghệ sĩ và ảnh bìa (thumbnail, chỉ mp3/m4a) vào file.",
        ),
    ] = DEFAULT_EMBED_METADATA,
    out: OutOption = DEFAULT_OUTPUT_DIR,
    force: ForceOption = False,
    cookies_file: CookiesOption = None,
    cookies_browser: BrowserCookiesOption = None,
) -> None:
    """Chỉ tải audio (mặc định mp3)."""
    cookies = resolve_cookies(cookies_file, cookies_browser)
    hist = open_history()
    run_download(
        lambda cb: downloader.download_audio(
            url,
            fmt=fmt.value,
            output_dir=out,
            progress_callback=cb,
            history=hist,
            force=force,
            audio_quality=bitrate.value,
            embed_metadata=embed,
            cookies=cookies,
        )
    )

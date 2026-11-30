"""The ``info`` and ``sites`` commands (their docstrings are the CLI help, keep them Vietnamese)."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.columns import Columns
from rich.markup import escape
from rich.table import Table

from .. import downloader
from ..downloader import MediaInfo, YoutubeVaultError
from .console import console, err_console
from .formatting import format_duration, format_size
from .options import BrowserCookiesOption, CookiesOption, UrlArgument, resolve_cookies


def sites(
    search: Annotated[
        str | None,
        typer.Option("--search", "-s", help="Lọc theo tên trang, vd. insta, twitter, tiktok."),
    ] = None,
) -> None:
    """Xem các trang tải được (không cần mạng)."""
    names = downloader.list_supported_sites(search)
    if not names:
        console.print(
            f"[yellow]Không tìm thấy trang nào khớp với '{search}'.[/] Bạn vẫn có thể thử dán link: "
            "nhiều trang có link video trực tiếp (.mp4, .m3u8) vẫn tải được. "
            "Nếu không tải được, hãy dùng lệnh [bold]record[/] để ghi âm thanh đang phát."
        )
        return
    console.print(Columns(names, equal=True, expand=False))
    label = f"khớp với '{search}'" if search else "được hỗ trợ"
    console.print(f"[dim]{len(names)} trang {label}.[/]")


def info(
    url: UrlArgument,
    cookies_file: CookiesOption = None,
    cookies_browser: BrowserCookiesOption = None,
) -> None:
    """Xem thông tin video/playlist (không tải)."""
    cookies = resolve_cookies(cookies_file, cookies_browser)
    try:
        with console.status("Đang lấy thông tin..."):
            media = downloader.get_info(url, cookies=cookies)
    except YoutubeVaultError as exc:
        err_console.print(f"[bold red]Lỗi:[/] {escape(str(exc))}")
        raise typer.Exit(1) from None
    _print_info(media)


def _print_info(media: MediaInfo) -> None:
    console.print(f"[bold]Tiêu đề:[/] {escape(media.title or '?')}")
    if media.uploader:
        console.print(f"[bold]Kênh:[/] {escape(media.uploader)}")

    if media.is_playlist:
        console.print(f"[bold]Playlist:[/] {len(media.entries)} video")
        table = Table("#", "Tiêu đề", "Thời lượng", "ID")
        for i, entry in enumerate(media.entries, start=1):
            table.add_row(str(i), escape(entry.title or "?"), format_duration(entry.duration), entry.id or "")
        console.print(table)
        return

    console.print(f"[bold]Thời lượng:[/] {format_duration(media.duration)}")
    if media.formats:
        table = Table("ID", "Ext", "Độ phân giải", "FPS", "Video", "Audio", "Dung lượng")
        for f in media.formats:
            table.add_row(
                f.format_id,
                f.ext or "",
                f.resolution or "",
                f"{f.fps:g}" if f.fps else "",
                f.vcodec or "",
                f.acodec or "",
                format_size(f.filesize),
            )
        console.print(table)

    resolutions = downloader.list_resolutions(media)
    if resolutions:
        labels = ", ".join(r.label for r in resolutions)
        console.print(f"[bold]Độ phân giải có sẵn:[/] {labels}")

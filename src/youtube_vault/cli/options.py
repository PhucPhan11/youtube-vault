"""Arguments and options shared by several commands (help text is Vietnamese)."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Annotated

import typer
from rich.markup import escape

from .. import downloader
from ..config import AUDIO_QUALITIES, COOKIES_BROWSERS, QUALITY_PRESETS
from ..downloader import Cookies
from .console import console


class AudioFormat(str, Enum):
    mp3 = "mp3"
    m4a = "m4a"
    opus = "opus"
    wav = "wav"


# Audio bitrates from config ("best", "320", ...). Member names cannot start with a digit.
AudioQuality = Enum(  # type: ignore[misc]
    "AudioQuality",
    {(q if q == "best" else f"k{q}"): q for q in AUDIO_QUALITIES},
    type=str,
)


OutOption = Annotated[
    Path,
    typer.Option("--out", "-o", help="Thư mục lưu file.", file_okay=False),
]
ForceOption = Annotated[
    bool,
    typer.Option("--force", help="Tải lại kể cả khi đã có trong lịch sử."),
]
UrlArgument = Annotated[
    str,
    typer.Argument(
        help="URL video hoặc playlist (YouTube, Facebook, Instagram, X, TikTok…; xem lệnh sites)."
    ),
]


# Browsers to read cookies from, taken from config.
CookieBrowser = Enum(  # type: ignore[misc]
    "CookieBrowser", {b: b for b in COOKIES_BROWSERS}, type=str
)
CookiesOption = Annotated[
    Path | None,
    typer.Option(
        "--cookies",
        exists=True,
        dir_okay=False,
        help=(
            "File cookies.txt để đăng nhập (Facebook, Instagram, X…: video riêng tư, nhóm…). "
            "Mặc định dùng ~/.youtube-vault/cookies.txt nếu có."
        ),
    ),
]
BrowserCookiesOption = Annotated[
    CookieBrowser | None,
    typer.Option(
        "--cookies-from-browser",
        help="Lấy cookie đăng nhập trực tiếp từ trình duyệt (ổn định nhất với firefox).",
    ),
]


def resolve_cookies(file: Path | None, browser: Enum | None) -> Cookies | None:
    try:
        cookies = Cookies.resolve(file, browser.value if browser is not None else None)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from None
    if cookies is not None and file is None and browser is None:
        console.print(f"[dim]Dùng cookie đăng nhập từ {escape(str(cookies.file))}[/]")
    return cookies


def _validate_quality(value: str) -> str:
    try:
        return downloader.normalize_quality(value)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from None


QualityOption = Annotated[
    str,
    typer.Option(
        "--quality",
        "-q",
        callback=_validate_quality,
        help=(
            f"Độ phân giải: {', '.join(QUALITY_PRESETS)} hoặc số bất kỳ (vd. 720p). "
            "Video không có mức này thì lấy mức gần nhất bên dưới."
        ),
    ),
]
ChooseOption = Annotated[
    bool,
    typer.Option(
        "--choose",
        "-c",
        help="Xem các độ phân giải video thực sự có rồi chọn (chỉ dùng cho một video).",
    ),
]

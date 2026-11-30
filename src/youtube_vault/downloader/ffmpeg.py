"""Find ffmpeg, or explain how to install it."""

from __future__ import annotations

import platform
import shutil

from .errors import YoutubeVaultError


class FFmpegNotFoundError(YoutubeVaultError):
    """ffmpeg is not installed (needed to merge video+audio or convert audio)."""

    def __init__(self) -> None:
        super().__init__("Không tìm thấy ffmpeg trên máy.")
        self.instructions = ffmpeg_install_instructions()


def is_ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def ffmpeg_install_instructions() -> str:
    """ffmpeg installation instructions for the current OS (user-visible, Vietnamese)."""
    system = platform.system()
    if system == "Windows":
        steps = (
            "Windows:\n"
            "  • winget install Gyan.FFmpeg\n"
            "  • hoặc: choco install ffmpeg   (Chocolatey)\n"
            "  • hoặc: scoop install ffmpeg   (Scoop)\n"
            "  Sau khi cài, mở lại terminal để PATH được cập nhật."
        )
    elif system == "Darwin":
        steps = "macOS:\n  • brew install ffmpeg"
    elif system == "Linux":
        steps = (
            "Linux:\n"
            "  • Ubuntu/Debian: sudo apt install ffmpeg\n"
            "  • Fedora:        sudo dnf install ffmpeg\n"
            "  • Arch:          sudo pacman -S ffmpeg"
        )
    else:
        steps = f"Hệ điều hành {system or 'không xác định'}: cài ffmpeg bằng trình quản lý gói của bạn."
    return (
        "youtube-vault cần ffmpeg để ghép video + audio và chuyển đổi định dạng audio.\n\n"
        f"{steps}\n\n"
        "Tải thủ công: https://ffmpeg.org/download.html"
    )


def require_ffmpeg() -> None:
    if not is_ffmpeg_available():
        raise FFmpegNotFoundError()

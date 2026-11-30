"""Encode raw PCM into mp3/m4a/opus/wav with ffmpeg."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..config import (
    AUDIO_FORMATS,
    AUDIO_QUALITIES,
    RECORD_BEST_BITRATE,
    RECORD_CHANNELS,
    RECORD_SAMPLE_RATE,
)
from .errors import RecordingFailedError


def validate_options(fmt: str, audio_quality: str) -> None:
    if fmt not in AUDIO_FORMATS:
        raise ValueError(
            f"Định dạng audio không hợp lệ: {fmt!r}. Chọn một trong: {', '.join(AUDIO_FORMATS)}"
        )
    if audio_quality not in AUDIO_QUALITIES:
        raise ValueError(
            f"Bitrate không hợp lệ: {audio_quality!r}. "
            f"Chọn một trong: {', '.join(AUDIO_QUALITIES)}"
        )


def encoder_command(out: Path, fmt: str, audio_quality: str) -> list[str]:
    """ffmpeg command that reads raw float32 PCM from stdin and writes ``out`` in the given format/bitrate."""
    validate_options(fmt, audio_quality)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "f32le", "-ar", str(RECORD_SAMPLE_RATE), "-ac", str(RECORD_CHANNELS),
        "-i", "pipe:0",
    ]
    if fmt == "wav":
        cmd += ["-c:a", "pcm_s16le"]
    elif fmt == "mp3":
        cmd += ["-c:a", "libmp3lame"]
        cmd += ["-q:a", "0"] if audio_quality == "best" else ["-b:a", f"{audio_quality}k"]
    else:
        codec = {"m4a": "aac", "opus": "libopus"}[fmt]
        kbps = RECORD_BEST_BITRATE[fmt] if audio_quality == "best" else audio_quality
        cmd += ["-c:a", codec, "-b:a", f"{kbps}k"]
    cmd.append(str(out))
    return cmd


class FFmpegEncoder:
    """An ffmpeg process that encodes raw PCM from its stdin into a file."""

    def __init__(self, popen: Callable[..., Any] = subprocess.Popen) -> None:
        self._popen = popen
        self._proc: Any = None

    def start(self, out: Path, fmt: str, audio_quality: str) -> None:
        self._proc = self._popen(
            encoder_command(out, fmt, audio_quality),
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )

    def write(self, pcm: bytes) -> None:
        self._proc.stdin.write(pcm)

    def finish(self, timeout: float) -> str | None:
        """Close stdin and wait for ffmpeg to save the file.

        Returns ffmpeg's error output if it failed (possibly ``""``), or ``None`` on success.
        Raises ``RecordingFailedError`` if ffmpeg does not finish in time.
        """
        proc = self._proc
        try:
            proc.stdin.close()
        except Exception:
            pass
        try:
            _, stderr = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            raise RecordingFailedError("ffmpeg không kết thúc kịp khi lưu file ghi âm") from None
        if proc.returncode == 0:
            return None
        lines = (stderr or b"").decode("utf-8", "replace").strip().splitlines()
        return "\n".join(lines[-5:])

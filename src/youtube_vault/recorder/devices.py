"""Speakers and their "loopback" audio, through the ``soundcard`` library.

``soundcard`` is imported lazily (only when actually recording) so other commands and
tests don't need it.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from typing import Any, Protocol

from ..config import RECORD_CHANNELS, RECORD_SAMPLE_RATE
from .errors import RecorderUnavailableError


class AudioSource(Protocol):
    """Audio source: each call returns a ``float32`` block shaped (frames, channels)."""

    def record(self, numframes: int) -> Any: ...


# Opens an audio source: takes a speaker name (None = default), returns a context manager -> AudioSource.
SourceFactory = Callable[[str | None], Any]


def load_soundcard() -> Any:
    try:
        import soundcard  # noqa: PLC0415 - deliberately lazy import
    except Exception as exc:  # ImportError, or the OS audio library failed to initialise
        hint = ""
        if sys.platform == "darwin":
            hint = (
                "\nmacOS không hỗ trợ ghi âm thanh hệ thống sẵn; hãy cài thiết bị ảo như "
                "BlackHole (https://github.com/ExistentialAudio/BlackHole)."
            )
        raise RecorderUnavailableError(
            f"Không dùng được thư viện ghi âm 'soundcard': {exc}{hint}"
        ) from exc
    return soundcard


def list_output_devices() -> list[str]:
    """Names of the speakers that can be recorded (default speaker first)."""
    sc = load_soundcard()
    try:
        default = sc.default_speaker().name
        names = [s.name for s in sc.all_speakers()]
    except Exception as exc:
        raise RecorderUnavailableError(f"Không đọc được danh sách loa: {exc}") from exc
    return [default] + [n for n in names if n != default]


def init_thread_com() -> None:
    """soundcard uses COM on Windows; initialise COM for the current thread to be safe."""
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.ole32.CoInitializeEx(None, 0)  # type: ignore[attr-defined]
        except Exception:
            pass


def soundcard_source(device: str | None) -> Any:
    """Open the loopback of speaker ``device`` (None = default speaker) with soundcard."""
    sc = load_soundcard()
    try:
        speaker = sc.default_speaker() if device is None else sc.get_speaker(device)
        mic = sc.get_microphone(str(speaker.name), include_loopback=True)
        return mic.recorder(samplerate=RECORD_SAMPLE_RATE, channels=RECORD_CHANNELS)
    except Exception as exc:
        name = device or "loa mặc định"
        raise RecorderUnavailableError(f"Không ghi được từ '{name}': {exc}") from exc

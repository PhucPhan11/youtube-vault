"""Capture the computer's sound on a background thread and save it to a file."""

from __future__ import annotations

import subprocess
import threading
import warnings
from collections.abc import Callable, Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

from ..config import (
    DEFAULT_AUDIO_FORMAT,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_OUTPUT_DIR,
    RECORD_BLOCK_SECONDS,
    RECORD_FILENAME,
    RECORD_SAMPLE_RATE,
)
from ..downloader import YoutubeVaultError
from ..downloader.ffmpeg import require_ffmpeg
from .devices import (
    AudioSource,
    SourceFactory,
    init_thread_com,
    load_soundcard,
    soundcard_source,
)
from .encoder import FFmpegEncoder, validate_options
from .errors import RecordingFailedError


def output_path(out_dir: Path | str, fmt: str, now: datetime | None = None) -> Path:
    """File name from the start time; adds `` (2)``, `` (3)``… if it already exists."""
    out = Path(out_dir).expanduser()
    stem = (now or datetime.now()).strftime(RECORD_FILENAME)
    path = out / f"{stem}.{fmt}"
    n = 2
    while path.exists():
        path = out / f"{stem} ({n}).{fmt}"
        n += 1
    return path


class Recorder:
    """Records the sound going to the speakers into a file, on a background thread.

    Usage: ``r = Recorder(...); r.start(); ...; path = r.stop()``.
    A UI only reads ``elapsed``/``level``/``error`` (safe across threads);
    the Recorder never calls back into the UI.
    """

    def __init__(
        self,
        output_dir: Path | str = DEFAULT_OUTPUT_DIR,
        fmt: str = DEFAULT_AUDIO_FORMAT,
        audio_quality: str = DEFAULT_AUDIO_QUALITY,
        device: str | None = None,
        *,
        source_factory: SourceFactory | None = None,
        popen: Callable[..., Any] = subprocess.Popen,
    ) -> None:
        validate_options(fmt, audio_quality)
        self.output_dir = Path(output_dir).expanduser()
        self.fmt = fmt
        self.audio_quality = audio_quality
        self.device = device
        self._source_factory = source_factory or soundcard_source
        self._encoder = FFmpegEncoder(popen)
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._frames = 0
        self.level = 0.0  # peak level of the latest block, 0..1
        self.error: Exception | None = None
        self.path: Path | None = None

    @property
    def elapsed(self) -> float:
        """Seconds of audio recorded so far."""
        return self._frames / RECORD_SAMPLE_RATE

    @property
    def is_recording(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> Path:
        """Start recording; return the path of the file that will be created."""
        if self._thread is not None:
            raise RuntimeError("Recorder đã được bắt đầu")
        require_ffmpeg()
        if self._source_factory is soundcard_source:
            load_soundcard()  # report a missing library now, not later on the worker thread
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.path = output_path(self.output_dir, self.fmt)
        self._encoder.start(self.path, self.fmt, self.audio_quality)
        self._thread = threading.Thread(target=self._worker, daemon=True, name="yv-recorder")
        self._thread.start()
        return self.path

    def _blocks(self, source: AudioSource) -> Iterator[Any]:
        block = max(1, int(RECORD_SAMPLE_RATE * RECORD_BLOCK_SECONDS))
        while not self._stop_event.is_set():
            yield source.record(numframes=block)

    def _worker(self) -> None:
        init_thread_com()
        try:
            with warnings.catch_warnings():
                # soundcard warns about "data discontinuity" when the machine is busy; the file is fine.
                warnings.simplefilter("ignore")
                with self._source_factory(self.device) as source:
                    for data in self._blocks(source):
                        if len(data) == 0:
                            continue
                        self._encoder.write(data.astype("float32", copy=False).tobytes())
                        self._frames += len(data)
                        self.level = min(1.0, float(abs(data).max()))
        except Exception as exc:
            self.error = exc
            self._stop_event.set()

    def stop(self, timeout: float = 15.0) -> Path:
        """Stop recording, wait for ffmpeg to finish the file; return its path."""
        if self._thread is None or self.path is None:
            raise RuntimeError("Recorder chưa được bắt đầu")
        self._stop_event.set()
        self._thread.join(timeout)
        self.level = 0.0
        ffmpeg_error = self._encoder.finish(timeout)
        if isinstance(self.error, YoutubeVaultError):
            raise self.error
        if self.error is not None:
            raise RecordingFailedError(f"Lỗi khi ghi âm: {self.error}") from self.error
        if ffmpeg_error is not None:
            raise RecordingFailedError("ffmpeg báo lỗi khi mã hóa:\n" + ffmpeg_error)
        return self.path

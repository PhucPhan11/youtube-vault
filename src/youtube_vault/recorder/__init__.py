"""Record the audio playing on the computer (e.g. a browser playing a video/livestream).

Uses the speaker "loopback" (WASAPI on Windows, the PulseAudio monitor on Linux)
through the ``soundcard`` library, and pipes raw PCM into ffmpeg to encode it as
mp3/m4a/opus/wav. Records ALL of the computer's sound, not a single tab.

This package is part of the core: no typer/rich/tkinter imports.
"""

from __future__ import annotations

from .devices import list_output_devices
from .encoder import encoder_command
from .errors import RecorderUnavailableError, RecordingFailedError
from .recorder import Recorder, output_path

__all__ = [
    "Recorder",
    "RecorderUnavailableError",
    "RecordingFailedError",
    "encoder_command",
    "list_output_devices",
    "output_path",
]

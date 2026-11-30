---
paths:
  - "src/youtube_vault/recorder/**/*.py"
  - "src/youtube_vault/gui/record_tab.py"
  - "src/youtube_vault/cli/record_command.py"
---

# Recording system audio

- `Recorder.start()` has `FFmpegEncoder` open `ffmpeg` with stdin as a pipe and a `yv-recorder`
  thread that reads 100 ms loopback blocks via `soundcard` and writes them to it. `stop()` closes
  stdin and waits for ffmpeg.
- `soundcard` is imported lazily (`load_soundcard()`), so nothing else needs it.
- `RecordTab.update_status` (called by `App._poll`) reads `elapsed`/`level`/`error`. `stop()` runs
  off the Tk thread through `BackgroundTasks`.
- Recordings are not added to history.
- Tests inject `source_factory`/`popen` (`Recorder`) and `recorder_factory`/`list_devices` (`App`),
  so they never open a real sound device or ffmpeg.

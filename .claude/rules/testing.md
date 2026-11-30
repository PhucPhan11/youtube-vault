---
paths:
  - "tests/**/*.py"
---

# Writing tests

The offline, user-data and coverage rules are in `CLAUDE.md`.

## Fixtures (`tests/conftest.py`)

- `fake_ydl`: replaces `yt_dlp.YoutubeDL` with `FakeYoutubeDL`. Set `.result`, `.error` and
  `.hook_events`, and inspect `.instances[i].opts`. It simulates `download_archive` skipping,
  progress hooks and `after_move` postprocessors.
- `ffmpeg_present` / `ffmpeg_missing`: patch `shutil.which`.
- `history`: a `History` on a temp DB.
- Autouse `_isolated_history_db` redirects `config.HISTORY_DB` and `config.DEFAULT_COOKIES_FILE`
  to `tmp_path`, so tests never touch `~/.youtube-vault` (history or the user's login cookies).
  Keep it that way. Don't read either at import time.
- `tk_root`: a hidden Tk window; skips the test when Tk has no display. Keep the `gc.collect()` in
  its teardown. It frees Tk variables on the main thread; if a worker thread collects them, Tk can
  stall it (`main thread is not in main loop`).

## Patterns

- **Patching:** patch a function in the module that looks it up, e.g.
  `cli.history_commands.open_folder`. For libraries, patch the library itself (`yt_dlp.YoutubeDL`,
  `shutil.which`, `tkinter.messagebox.…`).
- **CLI:** use `typer.testing.CliRunner` and monkeypatch `downloader.*` functions.
- **Queue:** monkeypatch `downloader.download_video/download_audio` and poll with `wait_for(cond)`
  (`tests/test_download_queue.py`). Build queues with that file's `make_queue()` helper, which
  defaults `retry_delays=(0,)` so retries don't sleep.
- **GUI:** test pure helpers (`parse_urls`, `format_row`, `item_percent`, `quality_choices`)
  directly. For live widgets, use `tk_root` and `_pump(root, cond)`, which drives the event loop
  until a condition holds. Reach widgets through their panel or tab, e.g.
  `app.input_panel.url_text`, `app.queue_tab.tree`.
  - `tests/test_gui_tabs.py` tests the queue and history tabs on their own, without threads.
  - `tests/test_gui_background.py` tests `BackgroundTasks` without a display.
- **Format selection:** tested offline with the **real** `YoutubeDL.process_ie_result(...,
  download=False)` on synthetic format lists (`_select` in `tests/test_downloader.py`). Extend it
  whenever `VIDEO_FORMAT` or `QUALITY_PRESETS` change.

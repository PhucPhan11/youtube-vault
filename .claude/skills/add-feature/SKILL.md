---
name: add-feature
description: End-to-end checklist for adding or changing a youtube-vault feature across config, core (downloader/history/download_queue), CLI, GUI, tests and the English README. Use when implementing a new option, command, download behaviour, or GUI capability.
---

# Add a feature to youtube-vault

Work through the layers in order. Skip a layer only when the feature truly doesn't touch it, and
say so in your summary. Read `CLAUDE.md` first if it isn't in context.

## 0. Orient with the knowledge graph
- Before opening source files, ask the graph about the symbols you will touch:
  `PYTHONIOENCODING=utf-8 graphify explain "<Symbol>"` (neighbours, callers, tests) and
  `graphify affected "<Symbol>"` (what breaks if it changes). Then read only the lines it points to.

## 1. Config: `src/youtube_vault/config.py`
- New presets, defaults, limits or delays go here as typed module constants (`NAME: type = value`).
- Never read user-data paths (e.g. `HISTORY_DB`) at import time elsewhere. Tests monkeypatch them.

## 2. Core: `downloader/` / `history.py` / `download_queue/` / `recorder/`
- No imports of `cli`, `gui`, `typer`, `rich` or `tkinter`.
- yt-dlp options are assembled in `downloader/session.py` (`base_opts`), `video.py` and `audio.py`.
  Export new public names from the package's `__init__.py`.
  Thread new options through as keyword arguments with defaults from `config`.
- Signal failures with a `YoutubeVaultError` subclass. Don't let raw yt-dlp exceptions escape `session.run`.
- If the feature affects queue items: add fields to `DownloadItem` (`item.py`) and pass download
  options on in `ItemRunner._download` (`runner.py`). Scheduling changes go in `queue.py`: keep state
  changes there under `self._lock`, and call `self._notify(item)` after each change. `on_update` runs on worker threads.
- If it affects history: change the schema in `_SCHEMA` (`history.py`) in a backward-compatible
  way. Existing users already have a `history.db`.

## 3. CLI: `src/youtube_vault/cli/`
- Put commands in the matching `*_command(s).py` and shared options in `options.py`. Register new
  top-level commands in `main.py`. Import every name used in a command's annotations: Typer needs
  them at runtime.
- Use the `Annotated[..., typer.Option("--long", "-s", help="<Vietnamese>")]` style. Use `Enum`s
  for fixed choices (see `AudioFormat`, `AudioQuality`).
- Downloads go through `run_download(lambda cb: downloader.<fn>(..., progress_callback=cb))` so
  progress and error rendering stay consistent.
- Output goes to `console` / `err_console` (Rich). Errors end with `raise typer.Exit(1)`.

## 4. GUI: `src/youtube_vault/gui/`
- Add widgets to the matching class: `FormatOptions` (download options), `CookiePicker`,
  `InputPanel`, `QueueTab`, `HistoryTab` or `RecordTab`. Download options are read in
  `InputPanel._add_urls`. `App` only connects the parts. User-visible constants go in `labels.py`.
- UI updates from download activity go only through `App._poll`. Never touch widgets from a queue
  callback. Run slow work with `BackgroundTasks.run`.
- Put formatting logic in a pure function in `formatting.py` (like `format_row`) so it can be tested
  without Tk.

## 5. Tests: `tests/`
- Core: `fake_ydl` (assert on `fake_ydl.instances[-1].opts`), `ffmpeg_present`/`ffmpeg_missing`,
  `history`.
- CLI: `CliRunner().invoke(app, [...])`, monkeypatching `downloader.*`.
- Queue: monkeypatch `downloader.download_video/download_audio` and use `wait_for(...)`.
- GUI: test the pure helpers.
- Cover the happy path, the main error path, and any skip/force or pause/cancel interaction.
- No network, no real ffmpeg, no real `~/.youtube-vault`.

## 6. Docs: `README.md` (English)
- Add a usage example and update the options table and/or the GUI section. Quote GUI labels in
  Vietnamese with an English gloss. Comments and docstrings in code are English; UI strings stay
  Vietnamese (see CLAUDE.md "Language rule"). Update the `Project structure`
  tree if you add a module.

## 7. Verify
```bash
uv run pytest --cov   # tests pass and combined coverage stays above 90%
```
Then use `/launch-app` for a real-app smoke check of the touched front-end(s). The Stop hook will
re-run this check. Fix failures and add tests for missing coverage; don't bypass the check. A second Stop hook refreshes
`graphify-out/graph.json`; commit it together with the code change.

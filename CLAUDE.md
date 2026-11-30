# youtube-vault

Download YouTube / Facebook (any yt-dlp site) video/audio to disk. Thin wrapper around **yt-dlp** with two front-ends:
a **Typer + Rich CLI** and a **Tkinter desktop GUI** (multi-threaded queue, pause/resume/cancel,
auto-retry, SQLite download history). Python ≥ 3.11, managed with **uv**, built with hatchling,
`src/` layout. The README is the user manual (in English).

## Language rule

- **English:** all docs (`README.md`, `CLAUDE.md`, skills), code comments, docstrings, identifiers,
  test comments/docstrings, package metadata.
- **Vietnamese (the app's UI):** everything the end user sees: CLI `help=` text, **Typer command
  docstrings** (Typer shows them as CLI help), Rich console messages, GUI labels/messages, exception
  messages and hints (`friendly_error`), and the recording filename template (`RECORD_FILENAME`).
  Tests that assert those strings keep the Vietnamese text.
- When the README mentions a GUI label, quote the Vietnamese label and gloss it in English the first
  time, e.g. *Tải MP3* (Download MP3).

## Commands

```bash
uv sync                                   # create/refresh .venv (incl. dev group: pytest, pytest-cov)
uv run pytest                             # full suite (~15-30 s, fully offline)
uv run pytest --cov                       # full suite + coverage; fails at 90% or below
uv run pytest tests/test_download_queue.py -k pause -q
uv run youtube-vault --help               # commands: video, audio, record, info, sites, history, gui
uv run youtube-vault sites -s insta       # offline: is a site supported by yt-dlp?
uv run youtube-vault record -t 3 -o <dir> # records real system audio (needs a sound device)
uv run youtube-vault info <url>           # metadata only, no ffmpeg needed (hits network)
uv run youtube-vault video <url> -q 720 -o <dir>
uv run youtube-vault audio <url> -f m4a -o <dir>
uv run youtube-vault history list -n 50 -s <text>
uv run youtube-vault gui                  # blocks until the window is closed
```

- **Windows console encoding:** Rich output contains Vietnamese characters. Without
  `PYTHONIOENCODING=utf-8` a cp1252 console crashes with `UnicodeEncodeError`. Always prefix
  manual CLI runs: `PYTHONIOENCODING=utf-8 uv run youtube-vault --help`.
- `python` on PATH may be the Windows Store stub; always go through `uv run`.
- `video`/`audio` need **ffmpeg** on PATH. Without it they print install instructions and exit 1
  (`FFmpegNotFoundError`), they do not crash.

## Architecture

```
src/youtube_vault/
  config.py          constants: output dir, filename template, quality presets, queue tunables
  history.py         SQLite History + yt-dlp glue (HistoryArchive, HistoryRecorder)
  platform_utils.py  open_folder() per OS
  downloader/        yt-dlp wrapper
    session.py         base_opts + run: shared by video.py (download_video) and audio.py (download_audio)
    media_info.py      get_info, MediaInfo, FormatInfo; resolutions.py: quality + real resolutions
    errors.py, ffmpeg.py, messages.py (friendly_error), cookies.py, progress.py, sites.py
  download_queue/    queue.py (DownloadQueue: threads, lock, pause/resume/cancel),
                     runner.py (ItemRunner: one download + retries), item.py (DownloadItem, ItemStatus)
  recorder/          recorder.py (Recorder: capture thread), encoder.py (FFmpegEncoder),
                     devices.py (soundcard loopback), errors.py
  cli/               Typer app (entry point `youtube-vault`)
    main.py            creates `app` and registers every command (this order = `--help` order)
    *_command(s).py    the commands; options.py, console.py, progress.py, formatting.py: shared code
  gui/               Tkinter GUI (entry point `youtube-vault-gui`, also `youtube-vault gui`)
    app.py             App: connects the parts, `_poll`, `close`; main()
    input_panel.py     InputPanel, which owns FormatOptions and CookiePicker (own files)
    queue_tab.py, history_tab.py, record_tab.py   one class per tab
    background.py      BackgroundTasks; widgets.py, labels.py, formatting.py (pure helpers)
```

Each package's `__init__.py` only re-exports its public names. Outside a package, import public names
from the package (`from youtube_vault.downloader import get_info`). Inside a package, import from the
sibling module, never from its own `__init__.py` (that causes circular imports). Call the download
functions from outside as `downloader.<fn>(...)`: tests monkeypatch them on the package.

**Layering rule:** the core (`config`, `downloader`, `history`, `download_queue`, `recorder`,
`platform_utils`) never imports `cli`, `gui`, `typer`, `rich` or `tkinter`. Both front-ends depend
only on the core. The `gui` command (`cli/main.py`) imports `gui` lazily so the CLI doesn't need Tk.

Key flows:
- **Download:** `download_video`/`download_audio` build yt-dlp opts (`session.base_opts`), then
  `session.run` opens `yt_dlp.YoutubeDL`, maps yt-dlp exceptions to our own and returns the list of
  produced file paths.
- **History / skip-already-downloaded:** `HistoryArchive` is passed as yt-dlp's
  `download_archive` (membership check means "skip"; it must stay truthy, see `__bool__`).
  `HistoryRecorder` is an `after_move` postprocessor that writes the record. Video and audio are
  tracked separately (`kind`). `force=True` bypasses the archive.
- **Pause/cancel:** the progress hook from `progress.make_hook` raises yt-dlp `DownloadCancelled` when
  `cancel_event` is set, which surfaces as `DownloadCancelledError`. Pause keeps `.part` files so
  yt-dlp resumes; cancel removes them (`item.cleanup_partials`). The ffmpeg merge/convert
  step cannot be interrupted, so a stop takes effect after it.
- **Threading:** `DownloadQueue` runs one daemon thread per active item (≤ `max_workers`, 1–5),
  guards state with `_lock`, and calls `on_update(item)` **from worker threads**. Each thread runs an
  `ItemRunner`, which retries network failures with `RETRY_DELAYS` (never `FFmpegNotFoundError`) and
  *returns* the final status; `DownloadQueue._worker` sets it and drops the thread under one lock.
  On cancel, `_worker` deletes the partial files **before** that: once the item can be retried,
  its `.part` files may belong to the new download.
  The GUI only pushes item ids into a `SimpleQueue` in `on_update` and renders in `App._poll` (Tk
  `after`, 100 ms). Other background work (e.g. "Xem độ phân giải") goes through
  `BackgroundTasks.run(work, on_success, on_error, name=...)`; the callbacks run on the Tk thread
  when `_poll` calls `drain()`. Read widget values before calling `run`, not inside `work`.
  **Never touch Tk widgets from a worker thread.**
- **GUI structure:** panels and tabs never import `App` or each other (except `InputPanel`, which
  owns `FormatOptions` and `CookiePicker`). `App` passes in the queue, history, `BackgroundTasks`
  and small callbacks (`on_added`, `get_output_dir`). Widget creation order is the Tab-key order.
  Don't name methods or attributes after Tk ones (`update`, `state`, `configure`…).
- **Resolution choice:** `quality` is `"best"` or any height (`normalize_quality`). Selection uses
  yt-dlp `format_sort` (`res:N` = largest ≤ N, else smallest above; `res` is the short side, so
  Shorts/21:9 work), not `[height<=N]` filters. See `config.QUALITY_PRESETS` and
  `downloader.format_sort_for`. `list_resolutions(media)` gives the real per-video list.
- **Recording:** `Recorder.start()` has `FFmpegEncoder` open `ffmpeg` with stdin as a pipe
  and a `yv-recorder` thread that reads 100 ms loopback blocks via `soundcard` and writes them to it;
  `stop()` closes stdin and waits for ffmpeg. `soundcard` is imported lazily (`load_soundcard()`), so
  nothing else needs it. `RecordTab.update_status` (called by `_poll`) reads `elapsed`/`level`/`error`;
  `stop()` runs off the Tk thread through `BackgroundTasks`. Recordings are not added to history.
  Tests inject `source_factory`/`popen` (`Recorder`) and `recorder_factory`/`list_devices` (`App`),
  so they never open a real sound device or ffmpeg.
- **Sites & login cookies:** nothing is YouTube-specific; URLs go straight to yt-dlp (Facebook,
  Instagram, X verified for real). Never add per-site download code; `list_supported_sites()` (the
  `sites` command) reads yt-dlp's extractor list offline. `friendly_error` names the site from the
  `[extractor]` tag via `config.SITE_NAMES` / `site_name()`.
  `downloader.Cookies` (file or browser) is resolved by the front-ends via `Cookies.resolve`
  (explicit > `config.DEFAULT_COOKIES_FILE` if it exists) and passed as `cookies=` to `get_info`,
  `download_video`, `download_audio` and `DownloadQueue.add`; `Cookies.apply` sets `cookiefile` /
  `cookiesfrombrowser`. yt-dlp errors (incl. `CookieLoadError`, which is not a `DownloadError`) are
  caught as `YoutubeDLError` and passed through `friendly_error` for Vietnamese login hints.
- **Console output:** all yt-dlp opts carry `logger=SilentLogger()` so yt-dlp never prints its own
  `ERROR:` lines; errors reach the user once, via our exceptions. In the CLI, always wrap titles,
  file names, paths and error text in `rich.markup.escape()` — otherwise Rich swallows `[jNQX…]`
  ids and `[twitter]` tags as markup.
- **Audio from a silent video** raises `NoAudioStreamError` (a `YoutubeVaultError`, so the queue
  doesn't retry it) and `_remove_audio_sources` deletes that download's `.yv-audio.*` leftovers
  (never `.part` files).
- **Filenames:** `OUTPUT_TEMPLATE` caps the title (`%(title).150B`) — don't use yt-dlp
  `trim_file_name`, it trims the whole path. Audio downloads use `AUDIO_SOURCE_TEMPLATE`
  (`….yv-audio.%(ext)s`) so yt-dlp never reuses and then deletes a same-named video mp4 (sites with
  only muxed formats, e.g. Facebook); `StripAudioSourceMarker` renames the result back to `… [id].mp3`.
- **Errors:** the core raises `YoutubeVaultError` subclasses (`FFmpegNotFoundError`,
  `DownloadFailedError`, `DownloadCancelledError`). The CLI turns them into Rich messages and
  `typer.Exit(1)` (`cli.progress.run_download`). The GUI shows them per item.

## Testing rules

- Tests are **fully offline**. Never let a test reach YouTube or ffmpeg. Use the fixtures in
  `tests/conftest.py`:
  - `fake_ydl`: replaces `yt_dlp.YoutubeDL` with `FakeYoutubeDL`. Set `.result`, `.error` and
    `.hook_events`, and inspect `.instances[i].opts`. It simulates `download_archive` skipping,
    progress hooks and `after_move` postprocessors.
  - `ffmpeg_present` / `ffmpeg_missing`: patch `shutil.which`.
  - `history`: a `History` on a temp DB.
  - Autouse `_isolated_history_db` redirects `config.HISTORY_DB` and `config.DEFAULT_COOKIES_FILE`
    to `tmp_path`, so tests never touch `~/.youtube-vault` (history or the user's login cookies).
    Keep it that way. Don't read either at import time.
- CLI tests use `typer.testing.CliRunner` and monkeypatch `downloader.*` functions.
- Queue tests monkeypatch `downloader.download_video/download_audio` and poll with
  `wait_for(cond)` (`tests/test_download_queue.py`). Build queues with that file's `make_queue()`
  helper, which defaults `retry_delays=(0,)` so retries don't sleep.
- Patch a function in the module that looks it up, e.g. `cli.history_commands.open_folder`. For
  libraries, patch the library itself (`yt_dlp.YoutubeDL`, `shutil.which`, `tkinter.messagebox.…`).
- GUI tests reach widgets through their panel or tab, e.g. `app.input_panel.url_text`,
  `app.queue_tab.tree`. `BackgroundTasks` is tested without a display (`tests/test_gui_background.py`).
- GUI tests cover pure helpers (`parse_urls`, `format_row`, `item_percent`, `quality_choices`),
  plus live-widget tests that use the `tk_root` fixture (`tests/conftest.py`; it skips when Tk has
  no display) and `_pump(root, cond)` to drive the event loop until a condition holds.
  `tests/test_gui_tabs.py` tests the queue and history tabs on their own, without threads.
- Keep the `gc.collect()` in the `tk_root` teardown. It frees Tk variables on the main thread; if a
  worker thread collects them, Tk can stall it (`main thread is not in main loop`).
- yt-dlp format selection is tested offline with the **real** `YoutubeDL.process_ie_result(...,
  download=False)` on synthetic format lists (`_select` in `tests/test_downloader.py`). Extend it
  whenever `VIDEO_FORMAT` or `QUALITY_PRESETS` change.
- Every behaviour change ships with a test. `uv run pytest --cov` must be green before finishing
  (the Stop hook checks it, see below).
- **Combined line + branch coverage must stay above 90%.** The limit is `fail_under` in
  `pyproject.toml`. If it fails, add tests that check behaviour. Don't lower the limit, exclude
  code or add `# pragma: no cover`. Keep `--cov` out of pytest's `addopts`, or partial runs (`-k`,
  single files) will fail the limit. GUI tests need a display to count towards coverage.

## Conventions

- `from __future__ import annotations` at the top of every module. Full type hints, `@dataclass`
  for value objects, `str`-valued `Enum`s for choices.
- Tunables and presets live in `config.py`, not inline.
- New CLI options use the `Annotated[..., typer.Option(...)]` style already in `cli/options.py`.
- Keep code easy to read: classes ≤ 200 lines, source files ≤ 250. When one grows past that, move a
  separate responsibility into its own class or module (composition, not mixins).
- Every user-visible feature gets a section or row in `README.md` (English; quote Vietnamese UI labels).
- Commits so far are phase-sized: `Phase N: <summary>`.

## Environment & gotchas

- Real (non-test) runs write to the user's data: history in `~/.youtube-vault/history.db`,
  downloads in `~/Downloads/youtube-vault/`. For manual checks pass `-o <scratch dir>`. Never run
  `history clear` or `history remove` against the real DB unless asked.
- The IDE is IntelliJ IDEA (Python plugin). The `idea` MCP server (`.mcp.json`) exposes
  inspections, symbol search and run configs. The run configs in `.idea/runConfigurations/`
  are `youtube-vault GUI`, `youtube-vault CLI` (prompts for args) and `pytest`. They are committed
  (the rest of `.idea/` is ignored), so keep secrets and user-specific paths out of them. They are
  Windows-only: they need PowerShell 7 at its default path and the `.venv` created by `uv sync`.

## Agent harness

- `.claude/settings.json`: allowlist for safe commands (pytest, `--help`, `info`, `history list`,
  read-only git and `idea` tools), plus the Stop hook.
- **Stop hook** `.claude/hooks/run_tests.py`: when `src/`, `tests/`, `pyproject.toml`, `uv.lock` or
  the hook itself have uncommitted changes, it runs pytest with coverage before you finish. If a
  test fails or coverage is too low, it blocks with the tail of the output (a test failure hides
  the coverage table). Fix the cause and don't work around the hook. After a block it skips the
  next check (`stop_hook_active`), so re-run `uv run pytest --cov` yourself after a fix. The hook
  needs `uv` on PATH; without it, the check doesn't run and nothing is blocked.
- Skills: `/launch-app` (run the CLI or GUI and smoke-check it), `/add-feature` (end-to-end
  checklist: config → core → CLI → GUI → tests → README).
- **Knowledge graph** (`graphify-out/`, see the `## graphify` section below): `graph.json`,
  `GRAPH_REPORT.md` and `.graphify_labels.json` are committed; the rest is ignored. PreToolUse
  hooks (`graphify hook-guard`) add a soft reminder before Grep/Read/Glob, never a block. The Stop
  hook `.claude/hooks/update_graph.py` runs `graphify update .` (AST-only, no LLM) when `src/`,
  `tests/` or `.claude/hooks` changed, so commit `graph.json` with the code. `update` doesn't
  re-read docs; after big README/CLAUDE.md changes run `/graphify . --update`.
  - On Windows prefix `PYTHONIOENCODING=utf-8` (labels contain Vietnamese) and cap output with
    `--budget N`. Good entry points: `graphify explain "DownloadQueue"`,
    `graphify affected "Cookies"`, `graphify path "App" "History"`.
  - Caveats: the graph is undirected, so `source -> target` order in output is not call
    direction; doc nodes (README/CLAUDE.md) are not linked to code symbols.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

# youtube-vault

Download YouTube / Facebook (any yt-dlp site) video/audio to disk. Thin wrapper around **yt-dlp** with two front-ends:
a **Typer + Rich CLI** and a **Tkinter desktop GUI** (multi-threaded queue, pause/resume/cancel,
auto-retry, SQLite download history). It can also record system audio. Python ≥ 3.11, managed with
**uv**, built with hatchling, `src/` layout. The README is the user manual (in English).

## Language rule

- **English:** all docs (`README.md`, `CLAUDE.md`, `.claude/rules`, skills), code comments,
  docstrings, identifiers, test comments/docstrings, package metadata.
- **Vietnamese (the app's UI):** everything the end user sees: CLI `help=` text, **Typer command
  docstrings** (Typer shows them as CLI help), Rich console messages, GUI labels/messages, exception
  messages and hints (`friendly_error`), the recording filename template (`RECORD_FILENAME`), and
  the messages in `youtube-vault.cmd`.
  Tests that assert those strings keep the Vietnamese text.
- When the README mentions a GUI label, quote the Vietnamese label and gloss it in English the first
  time, e.g. *Tải MP3* (Download MP3).

## Commands

```bash
uv sync                                   # create/refresh .venv (incl. dev group: pytest, pytest-cov)
uv run pytest                             # full suite (~15-30 s, fully offline)
uv run pytest --cov                       # full suite + coverage; fails at 90% or below
uv run pytest tests/test_download_queue.py -k pause -q
uv run youtube-vault --help               # lists the commands; `<command> --help` for options
uv run youtube-vault gui                  # blocks until the window is closed
```

- `/launch-app` has safe commands for checking the real app. `info` uses the network, `record`
  captures real system audio, and `video`/`audio`/`record` need **ffmpeg** on PATH.
- **Windows console encoding:** Rich output contains Vietnamese characters. Without
  `PYTHONIOENCODING=utf-8` a cp1252 console crashes with `UnicodeEncodeError`. Always prefix
  manual CLI runs: `PYTHONIOENCODING=utf-8 uv run youtube-vault --help`.
- `python` on PATH may be the Windows Store stub; always go through `uv run`.
- `youtube-vault.cmd` opens the GUI on double-click. Keep it UTF-8 without a BOM, CRLF, no labels.

## Architecture

Packages and main modules in `src/youtube_vault/` (the README has the full tree):
- `config.py`, `history.py`, `platform_utils.py`: settings, SQLite history, opening folders
- `downloader/`: yt-dlp wrapper; `download_queue/`: download threads, retries, pause/cancel
- `recorder/`: system audio → ffmpeg
- `cli/`: Typer app (`youtube-vault`); `gui/`: Tkinter app (`youtube-vault-gui`)

Rules for all code:
- **Layering:** the core (`config`, `downloader`, `history`, `download_queue`, `recorder`,
  `platform_utils`) never imports `cli`, `gui`, `typer`, `rich` or `tkinter`. Both front-ends depend
  only on the core. `cli/main.py` imports `gui` lazily so the CLI doesn't need Tk.
- **Imports:** each package's `__init__.py` only re-exports its public names. Outside a package,
  import public names from the package (`from youtube_vault.downloader import get_info`). Inside a
  package, import from the sibling module, never from its own `__init__.py` (circular imports).
- Call the download functions from outside as `downloader.<fn>(...)`: tests monkeypatch them on the
  package.
- **Errors:** the core raises `YoutubeVaultError` subclasses (`FFmpegNotFoundError`,
  `DownloadFailedError`, `DownloadCancelledError`…); the front-ends show them to the user.
- **Never touch Tk widgets from a worker thread.**
- **Never add per-site download code:** URLs go straight to yt-dlp.

Details are in `.claude/rules/`. Each file loads when you read or edit matching code. **Before
planning or designing a change, read the files for the areas it touches**:
- `downloads.md`: yt-dlp options, history, resolutions, sites and cookies, filenames
- `queue-and-gui.md`: pause/cancel, threading, GUI structure
- `cli.md`: options, output and errors
- `recording.md`: audio capture and ffmpeg
- `testing.md`: fixtures, patching and test patterns

## Testing rules

- Tests are **fully offline**: no network, real ffmpeg, sound device, dialog or file manager. They
  never touch `~/.youtube-vault` (history or the user's login cookies).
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
- Keep code easy to read: classes ≤ 200 lines, source files ≤ 250. When one grows past that, move a
  separate responsibility into its own class or module (composition, not mixins).
- Every user-visible feature gets a section or row in `README.md`.
- Commit messages: `feat: <summary>` or `chore: <summary>`.
- **User data:** real (non-test) runs write history to `~/.youtube-vault/history.db` and downloads to
  `~/Downloads/youtube-vault/`. For manual checks pass `-o <scratch dir>` (history is still
  written). Never run `history clear` or `history remove` against the real DB unless asked.
- **IntelliJ IDEA:** the `idea` MCP server offers inspections, symbol search and run configs.
  `.idea/runConfigurations/` is committed, so keep secrets and user-specific paths out of it.

## Agent harness

- **Test hook** (Stop, `.claude/hooks/run_tests.py`): when `src/`, `tests/`, `pyproject.toml`,
  `uv.lock` or the hook itself have uncommitted changes, it runs pytest with coverage and blocks on
  a failure. Fix the cause and don't work around the hook. After a block it skips the next check, so
  re-run `uv run pytest --cov` yourself. Without `uv` on PATH, nothing is checked or blocked.
- **Graph hooks:** PreToolUse reminders never block. A Stop hook (`update_graph.py`) updates the
  graph after changes in `src/`, `tests/` or `.claude/hooks`. Commit `graph.json`, `GRAPH_REPORT.md`
  and `.graphify_labels.json` with the code. After big doc changes, run `/graphify . --update`.
- **Graph commands:** on Windows prefix `PYTHONIOENCODING=utf-8`, and cap output with `--budget N`.
  Edges are undirected (`source -> target` is not call direction), and docs aren't linked to code.
- **Skills:** `/launch-app` (real-app smoke check), `/add-feature` (end-to-end checklist).
- **Keep this file under 150 lines.** Put guidance for one area in a path-scoped rule, and multi-step
  procedures in a skill. Link to details instead of repeating them.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

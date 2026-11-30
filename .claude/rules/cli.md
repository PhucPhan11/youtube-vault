---
paths:
  - "src/youtube_vault/cli/**/*.py"
---

# CLI

- `main.py` creates `app` and registers every command; that order is the `--help` order. It imports
  `gui` lazily, inside the `gui` command, so the CLI doesn't need Tk.
- New options use the `Annotated[..., typer.Option(...)]` style already in `options.py`.
- Always wrap titles, file names, paths and error text in `rich.markup.escape()` — otherwise Rich
  swallows `[jNQX…]` ids and `[twitter]` tags as markup.
- Turn `YoutubeVaultError`s into Rich messages and `typer.Exit(1)` (`progress.run_download`).
- `video`/`audio` without ffmpeg (`FFmpegNotFoundError`) print install instructions and exit 1; they
  do not crash.

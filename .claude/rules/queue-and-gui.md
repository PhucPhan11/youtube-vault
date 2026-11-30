---
paths:
  - "src/youtube_vault/download_queue/**/*.py"
  - "src/youtube_vault/gui/**/*.py"
  - "src/youtube_vault/downloader/progress.py"
---

# Download queue, threading and GUI

- **Pause/cancel:** the progress hook from `progress.make_hook` raises yt-dlp `DownloadCancelled` when
  `cancel_event` is set, which surfaces as `DownloadCancelledError`. Pause keeps `.part` files so
  yt-dlp resumes; cancel removes them (`item.cleanup_partials`). The ffmpeg merge/convert
  step cannot be interrupted, so a stop takes effect after it.
- **Queue threads:** `DownloadQueue` runs one daemon thread per active item (≤ `max_workers`, 1–5),
  guards state with `_lock`, and calls `on_update(item)` **from worker threads**. Each thread runs an
  `ItemRunner`, which retries network failures with `RETRY_DELAYS` (never `FFmpegNotFoundError`) and
  *returns* the final status; `DownloadQueue._worker` sets it and drops the thread under one lock.
  On cancel, `_worker` deletes the partial files **before** that: once the item can be retried,
  its `.part` files may belong to the new download.
- **GUI updates:** in `on_update`, the GUI only pushes item ids into a `SimpleQueue`. It renders them
  in `App._poll` (Tk `after`, 100 ms). **Never touch Tk widgets from a worker thread.**
- **Background work:** other slow work (e.g. "Xem độ phân giải") goes through
  `BackgroundTasks.run(work, on_success, on_error, name=...)`; the callbacks run on the Tk thread
  when `_poll` calls `drain()`. Read widget values before calling `run`, not inside `work`.
- **GUI structure:** panels and tabs never import `App` or each other (except `InputPanel`, which
  owns `FormatOptions` and `CookiePicker`). `App` passes in the queue, history, `BackgroundTasks`
  and small callbacks (`on_added`, `get_output_dir`). Widget creation order is the Tab-key order.
  Don't name methods or attributes after Tk ones (`update`, `state`, `configure`…).
- **Errors:** the GUI shows download errors per item.

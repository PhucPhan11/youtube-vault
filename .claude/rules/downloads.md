---
paths:
  - "src/youtube_vault/downloader/**/*.py"
  - "src/youtube_vault/history.py"
  - "src/youtube_vault/config.py"
  - "src/youtube_vault/cli/{options,download_commands,info_commands}.py"
  - "src/youtube_vault/gui/{cookie_picker,format_options,formatting,input_panel}.py"
---

# Downloads, history and cookies

- **Download:** `download_video`/`download_audio` build yt-dlp opts (`session.base_opts`), then
  `session.run` opens `yt_dlp.YoutubeDL`, maps yt-dlp exceptions to our own and returns the list of
  produced file paths.
- **History / skip-already-downloaded:** `HistoryArchive` is passed as yt-dlp's
  `download_archive` (membership check means "skip"; it must stay truthy, see `__bool__`).
  `HistoryRecorder` is an `after_move` postprocessor that writes the record. Video and audio are
  tracked separately (`kind`). `force=True` bypasses the archive.
- **Resolution choice:** `quality` is `"best"` or any height (`normalize_quality`). Selection uses
  yt-dlp `format_sort` (`res:N` = largest ≤ N, else smallest above; `res` is the short side, so
  Shorts/21:9 work), not `[height<=N]` filters. See `config.QUALITY_PRESETS` and
  `downloader.format_sort_for`. `list_resolutions(media)` gives the real per-video list.
- **Sites:** URLs go straight to yt-dlp (Facebook, Instagram, X verified for real), with no per-site
  download code. `list_supported_sites()` (the `sites` command) reads yt-dlp's extractor list
  offline. `friendly_error` names the site from the `[extractor]` tag via `config.SITE_NAMES` /
  `site_name()`.
- **Login cookies:** `downloader.Cookies` (file or browser) is resolved by the front-ends via
  `Cookies.resolve` (explicit > `config.DEFAULT_COOKIES_FILE` if it exists) and passed as `cookies=`
  to `get_info`, `download_video`, `download_audio` and `DownloadQueue.add`. `Cookies.apply` sets
  `cookiefile` / `cookiesfrombrowser`.
- **yt-dlp errors** (incl. `CookieLoadError`, which is not a `DownloadError`) are caught as
  `YoutubeDLError` and passed through `friendly_error` for Vietnamese login hints.
- **Console output:** all yt-dlp opts carry `logger=SilentLogger()` so yt-dlp never prints its own
  `ERROR:` lines; errors reach the user once, via our exceptions.
- **Audio from a silent video** raises `NoAudioStreamError` (a `YoutubeVaultError`, so the queue
  doesn't retry it) and `_remove_audio_sources` deletes that download's `.yv-audio.*` leftovers
  (never `.part` files).
- **Filenames:** `OUTPUT_TEMPLATE` caps the title (`%(title).150B`) — don't use yt-dlp
  `trim_file_name`, it trims the whole path. Audio downloads use `AUDIO_SOURCE_TEMPLATE`
  (`….yv-audio.%(ext)s`) so yt-dlp never reuses and then deletes a same-named video mp4 (sites with
  only muxed formats, e.g. Facebook); `StripAudioSourceMarker` renames the result back to `… [id].mp3`.

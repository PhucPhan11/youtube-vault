# Graph Report - youtube-vault  (2026-11-30)

## Corpus Check
- 65 files · ~28,583 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 1, .lock 1, .iml 1)

## Summary
- 925 nodes · 2136 edges · 53 communities (37 shown, 16 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 337 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `544b0ecf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_recorder.py
- download_commands.py
- SQLite Download History
- Project Docs & Design Rules
- Queue Tests & Row Formatting
- ffmpeg.py
- app.py
- Video Download Tests
- downloader/__init__.py
- DownloadQueue
- CLI Tests
- InputPanel
- download_audio
- parametrize
- conftest.py
- QueueTab
- session.py
- resolutions.py
- test_error_keeps_site_tag
- Audio CLI Option Tests
- Cookies
- format_sort_for
- _media_with_resolutions
- RecordTab
- info_commands.py
- Fake Recorder (CLI tests)
- friendly_error
- gui/formatting.py
- Claude Settings
- DownloadItem
- fake_recorder
- Recorder
- history_commands.py
- test_saved_file_names_keep_bracketed_ids
- Package Metadata
- audio
- record_command.py
- recorder.py
- FormatOptions
- devices.py
- format_row
- FFmpegEncoder
- ItemRunner
- _capture
- encoder_command
- FakeGuiRecorder
- sites.py
- test_long_title_is_truncated_by_real_ytdlp
- test_no_audio_error_is_not_retried_by_queue
- tk_root

## God Nodes (most connected - your core abstractions)
1. `DownloadQueue` - 43 edges
2. `History` - 39 edges
3. `download_video()` - 35 edges
4. `App` - 31 edges
5. `download_audio()` - 30 edges
6. `Cookies` - 29 edges
7. `DownloadItem` - 27 edges
8. `make_queue()` - 25 edges
9. `Recorder` - 24 edges
10. `RecordTab` - 22 edges

## Surprising Connections (you probably didn't know these)
- `factory()` --calls--> `DownloadQueue`  [INFERRED]
  tests/test_download_queue.py → src/youtube_vault/download_queue/queue.py
- `boom()` --calls--> `DownloadFailedError`  [INFERRED]
  tests/test_cli.py → src/youtube_vault/downloader/errors.py
- `boom()` --calls--> `DownloadFailedError`  [INFERRED]
  tests/test_gui.py → src/youtube_vault/downloader/errors.py
- `fake_download()` --calls--> `ProgressEvent`  [INFERRED]
  tests/test_cli.py → src/youtube_vault/downloader/progress.py
- `fake_download()` --calls--> `ProgressEvent`  [INFERRED]
  tests/test_cli.py → src/youtube_vault/downloader/progress.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **add-feature layer checklist enforcing project rules** — _claude_skills_add_feature_skill_layered_feature_workflow, claude_layering_rule, claude_offline_testing_rules, claude_language_rule, claude_stop_hook [INFERRED 0.85]
- **Download pipeline mechanisms** — claude_download_flow, claude_history_skip_mechanism, claude_pause_cancel_mechanism, claude_resolution_choice, claude_filename_templates, claude_silent_logger_console_output [INFERRED 0.85]
- **Login cookie support across sites** — claude_sites_and_cookies, readme_facebook_downloads, readme_other_sites, readme_cookies_security_note [INFERRED 0.85]

## Communities (53 total, 16 thin omitted)

### Community 0 - "test_recorder.py"
Cohesion: 0.12
Nodes (13): _fake_popen(), popen(), FakeProc, FakeSource, test_missing_soundcard_is_unavailable(), test_output_path_uses_timestamp_and_avoids_collisions(), test_recorder_device_error_is_reported(), test_recorder_ffmpeg_failure_raises() (+5 more)

### Community 1 - "download_commands.py"
Cohesion: 0.14
Nodes (7): exit_ffmpeg_missing(), fail(), _make_progress(), _progress_callback(), run_download(), YoutubeVaultError, FFmpegNotFoundError

### Community 2 - "SQLite Download History"
Cohesion: 0.09
Nodes (18): HistoryTab, History, HistoryArchive, HistoryRecord, make_archive_id(), test_audio_not_skipped_when_only_video_in_history(), test_facebook_history_key(), hist() (+10 more)

### Community 3 - "Project Docs & Design Rules"
Cohesion: 0.06
Nodes (32): add-feature skill (end-to-end feature checklist), _run_download progress/error rendering pattern, Background GUI launch and user-verified check, Canonical tiny test video jNQXAC9IVRw (Me at the zoo), launch-app skill (real-app smoke check), Download flow (_run, _base_opts, exception mapping), YoutubeVaultError hierarchy and front-end error handling, Filename templates (OUTPUT_TEMPLATE, AUDIO_SOURCE_TEMPLATE) (+24 more)

### Community 4 - "Queue Tests & Row Formatting"
Cohesion: 0.15
Nodes (27): fake(), FakeDownload, make_queue(), factory(), test_audio_options_passed_to_downloader(), test_audio_passes_format_and_options(), test_cancel_queued_item(), test_cancel_running_removes_part_files() (+19 more)

### Community 5 - "ffmpeg.py"
Cohesion: 0.13
Nodes (7): main(), main(), ffmpeg_install_instructions(), is_ffmpeg_available(), require_ffmpeg(), open_folder(), test_ffmpeg_install_instructions_per_os()

### Community 6 - "app.py"
Cohesion: 0.11
Nodes (6): gui(), _enable_dpi_awareness(), main(), make_tree(), open_path(), warn_ffmpeg()

### Community 7 - "Video Download Tests"
Cohesion: 0.11
Nodes (17): download_video(), test_already_downloaded_is_skipped(), test_cancel_during_download_raises(), test_cancel_event_already_set(), test_cancel_hook_installed_without_callback(), test_download_error_is_wrapped(), test_download_video_creates_output_dir(), test_download_video_playlist_returns_all_files() (+9 more)

### Community 9 - "DownloadQueue"
Cohesion: 0.16
Nodes (17): DownloadQueue, App, _pump(), test_app_adds_facebook_url_with_cookies(), test_app_bitrate_disabled_for_wav(), test_app_cookie_modes(), test_app_default_device_is_none(), test_app_device_list_error_shown() (+9 more)

### Community 10 - "CLI Tests"
Cohesion: 0.09
Nodes (5): _seed_history(), test_history_clear_requires_confirmation(), test_history_list_and_search(), test_history_open_calls_open_folder(), test_history_remove()

### Community 11 - "InputPanel"
Cohesion: 0.06
Nodes (13): BackgroundTasks, target(), CookiePicker, parse_urls(), InputPanel, work(), test_callbacks_run_only_in_drain_on_the_calling_thread(), on_error() (+5 more)

### Community 12 - "download_audio"
Cohesion: 0.11
Nodes (10): download_audio(), StripAudioSourceMarker, _audio_source(), test_audio_passes_cookies_from_browser(), test_audio_without_sound_raises_no_audio_and_cleans_up(), test_download_audio_no_embed(), test_download_audio_rejects_invalid_bitrate(), test_download_audio_rejects_invalid_format() (+2 more)

### Community 13 - "parametrize"
Cohesion: 0.22
Nodes (8): test_download_audio_bitrate(), test_download_audio_embed_without_cover_for_other_formats(), test_download_audio_embeds_metadata_and_cover(), test_download_audio_uses_extract_audio_postprocessor(), test_download_video_accepts_any_height(), test_download_video_rejects_invalid_quality(), test_download_video_uses_quality_preset(), test_strip_audio_source_marker_renames()

### Community 14 - "conftest.py"
Cohesion: 0.18
Nodes (6): fake_ydl(), FakeYoutubeDL, ffmpeg_missing(), ffmpeg_present(), history(), _isolated_history_db()

### Community 16 - "session.py"
Cohesion: 0.05
Nodes (21): callback(), _remove_audio_sources(), DownloadCancelledError, DownloadFailedError, NoAudioStreamError, error_message(), SilentLogger, _site_from_message() (+13 more)

### Community 17 - "resolutions.py"
Cohesion: 0.16
Nodes (14): FormatInfo, MediaInfo, _parse_format(), _parse_info(), _audio_size_estimate(), list_resolutions(), _nominal_height(), _media() (+6 more)

### Community 18 - "test_error_keeps_site_tag"
Cohesion: 0.50
Nodes (4): test_error_keeps_site_tag(), boom(), test_info_error_exits_cleanly(), boom()

### Community 19 - "Audio CLI Option Tests"
Cohesion: 0.13
Nodes (10): test_audio_defaults_best_bitrate_and_embed(), test_audio_passes_bitrate_and_no_embed(), test_audio_passes_format(), test_force_flag_is_passed(), test_video_accepts_any_height(), fake_download(), test_video_passes_options_and_reports_files(), fake_download() (+2 more)

### Community 20 - "Cookies"
Cohesion: 0.10
Nodes (17): Cookies, get_info(), _cookie_file(), test_cookie_load_error_in_get_info(), test_cookie_load_error_is_wrapped_with_cause(), test_cookies_resolve_explicit(), test_cookies_resolve_none_without_default(), test_cookies_resolve_rejects_invalid() (+9 more)

### Community 21 - "format_sort_for"
Cohesion: 0.20
Nodes (7): format_sort_for(), normalize_quality(), _select(), test_format_sort_returns_copy(), test_normalize_quality(), test_real_ytdlp_picks_requested_resolution(), test_real_ytdlp_prefers_mp4_at_same_resolution()

### Community 22 - "_media_with_resolutions"
Cohesion: 0.29
Nodes (5): _media_with_resolutions(), test_info_lists_resolutions(), test_video_choose_default_is_highest(), test_video_choose_prompts_and_uses_selection(), test_video_choose_without_formats_uses_best()

### Community 23 - "RecordTab"
Cohesion: 0.11
Nodes (3): format_elapsed(), RecordTab, test_format_elapsed()

### Community 24 - "info_commands.py"
Cohesion: 0.11
Nodes (5): _choose_quality(), format_size(), info(), _print_info(), sites()

### Community 25 - "Fake Recorder (CLI tests)"
Cohesion: 0.22
Nodes (5): FakeRecorder, test_record_unavailable_exits_1(), broken(), test_record_without_ffmpeg_shows_instructions(), broken()

### Community 26 - "friendly_error"
Cohesion: 0.33
Nodes (5): friendly_error(), test_friendly_error_chrome_cookie_decrypt(), test_friendly_error_facebook_login(), test_friendly_error_leaves_other_messages(), test_friendly_error_login_hint_names_site()

### Community 27 - "gui/formatting.py"
Cohesion: 0.13
Nodes (11): ResolutionOption, bitrate_choices(), default_bitrate_label(), _format_size(), item_percent(), quality_choices(), shorten(), test_resolution_label() (+3 more)

### Community 28 - "Claude Settings"
Cohesion: 0.29
Nodes (6): hooks, PreToolUse, Stop, permissions, allow, $schema

### Community 29 - "DownloadItem"
Cohesion: 0.14
Nodes (3): cleanup_partials(), DownloadItem, _clamp_workers()

### Community 32 - "history_commands.py"
Cohesion: 0.20
Nodes (7): history_clear(), history_list(), history_open(), history_remove(), open_history(), _require_history(), _validate_quality()

### Community 35 - "audio"
Cohesion: 0.16
Nodes (4): audio(), video(), resolve_cookies(), cb()

### Community 36 - "record_command.py"
Cohesion: 0.15
Nodes (4): format_duration(), level_bar(), AudioFormat, record()

### Community 37 - "recorder.py"
Cohesion: 0.21
Nodes (3): validate_options(), RecordingFailedError, output_path()

### Community 39 - "devices.py"
Cohesion: 0.23
Nodes (6): init_thread_com(), list_output_devices(), load_soundcard(), soundcard_source(), RecorderUnavailableError, broken()

### Community 40 - "format_row"
Cohesion: 0.24
Nodes (10): _format_eta(), format_row(), _item(), test_format_row_audio_shows_bitrate(), test_format_row_completed(), test_format_row_downloading(), test_format_row_failed_shows_first_error_line(), test_format_row_queued_uses_url_and_audio_label() (+2 more)

### Community 41 - "FFmpegEncoder"
Cohesion: 0.25
Nodes (3): FFmpegEncoder, test_encoder_finish_timeout_kills_ffmpeg(), test_failed_exit_without_stderr_is_still_an_error()

### Community 43 - "_capture"
Cohesion: 0.22
Nodes (8): _capture(), test_audio_cookies_from_browser(), test_both_cookie_sources_rejected(), test_default_cookie_file_is_used_and_announced(), test_info_passes_cookies(), test_missing_cookie_file_is_rejected(), test_no_cookies_by_default(), test_video_facebook_with_cookie_file()

### Community 44 - "encoder_command"
Cohesion: 0.29
Nodes (5): encoder_command(), _codec_args(), test_encoder_command_codec_and_bitrate(), test_encoder_command_reads_raw_pcm_from_stdin(), test_encoder_command_rejects_invalid()

## Knowledge Gaps
- **11 isolated node(s):** `youtube-vault`, `_run_download progress/error rendering pattern`, `Canonical tiny test video jNQXAC9IVRw (Me at the zoo)`, `History skip-already-downloaded via download_archive`, `IntelliJ IDEA MCP server and run configs` (+6 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 320 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `History` connect `SQLite Download History` to `history_commands.py`, `app.py`, `Video Download Tests`, `downloader/__init__.py`, `DownloadQueue`, `ItemRunner`, `CLI Tests`, `download_audio`, `conftest.py`, `session.py`, `DownloadItem`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `DownloadQueue` (e.g. with `DownloadItem` and `ItemStatus`) actually correct?**
  _`DownloadQueue` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `youtube-vault`, `_run_download progress/error rendering pattern`, `Canonical tiny test video jNQXAC9IVRw (Me at the zoo)` to the rest of the system?**
  _11 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_recorder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12169312169312169 - nodes in this community are weakly interconnected._
- **Why does `DownloadQueue` connect `DownloadQueue` to `SQLite Download History`, `Queue Tests & Row Formatting`, `app.py`, `downloader/__init__.py`, `ItemRunner`, `InputPanel`, `QueueTab`, `.shutdown`, `test_no_audio_error_is_not_retried_by_queue`, `DownloadItem`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `History` (e.g. with `_require_history()` and `DownloadQueue`) actually correct?**
  _`History` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `download_commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._
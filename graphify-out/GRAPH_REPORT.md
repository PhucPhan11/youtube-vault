# Graph Report - youtube-vault  (2026-11-30)

## Corpus Check
- 73 files · ~31,243 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .lock 1, .cmd 1)

## Summary
- 1060 nodes · 2459 edges · 67 communities (42 shown, 25 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 450 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0c97637e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Project Docs & Design Rules
- Download History & History Tab
- RecordTab
- info_commands.py
- pathlib
- DownloadQueue
- Download Queue Tests
- GUI Modules & Background Tasks
- session.py
- downloader/__init__.py
- FFmpeg Checks & System Tools
- test_recorder.py
- DownloadItem
- CLI Command Tests
- ProgressEvent
- FFmpeg Recording Encoder
- InputPanel
- CLI History & Quality Choice
- GUI Queue Tab
- Video Download Tests
- Recording Devices & Errors
- CLI Progress & Error Output
- Audio Download & Cleanup
- test_gui_tabs.py
- .add
- BackgroundTasks
- Cookies
- Media Formats & Resolution List
- CLI Video & Audio Commands
- CLI Download Option Tests
- conftest.py
- Audio Capture Thread
- yt-dlp Message Handling
- Queue Item Runner
- get_info
- Fake Recorder (CLI Tests)
- Recorder Start, Stop & Paths
- download_commands.py
- CLI Cookie Option Tests
- Claude Code Settings
- CLI Resolution Choice Tests
- test_gui.py
- Fake Recorder (GUI Tests)
- Downloads, history and cookies
- record_command.py
- CLI Error Message Tests
- CLI Recorder Fixture
- test_saved_file_names_keep_bracketed_ids
- FakeSoundcard
- Package Metadata
- format_elapsed
- RecorderUnavailableError
- test_callbacks_run_only_in_drain_on_the_calling_thread
- friendly_error
- _select
- test_no_audio_error_is_not_retried_by_queue
- test_app_device_list_error_shown
- main.py
- encoder_command
- FakeSource
- Recording system audio
- make_hook
- test_gui_background.py
- make_tree

## God Nodes (most connected - your core abstractions)
1. `DownloadQueue` - 51 edges
2. `App` - 41 edges
3. `History` - 41 edges
4. `download_video()` - 36 edges
5. `make_queue()` - 34 edges
6. `download_audio()` - 31 edges
7. `DownloadItem` - 30 edges
8. `Cookies` - 30 edges
9. `wait_for()` - 27 edges
10. `Recorder` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Downloads, history and cookies` --references--> `sites()`  [INFERRED]
  .claude/rules/downloads.md → src/youtube_vault/cli/info_commands.py
- `CLI` --references--> `gui()`  [INFERRED]
  .claude/rules/cli.md → src/youtube_vault/cli/main.py
- `CLI` --references--> `run_download()`  [INFERRED]
  .claude/rules/cli.md → src/youtube_vault/cli/progress.py
- `Download queue, threading and GUI` --references--> `cleanup_partials()`  [INFERRED]
  .claude/rules/queue-and-gui.md → src/youtube_vault/download_queue/item.py
- `Download queue, threading and GUI` --references--> `DownloadQueue`  [INFERRED]
  .claude/rules/queue-and-gui.md → src/youtube_vault/download_queue/queue.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Feature checklist and the rules it applies** — _claude_skills_add_feature_skill_layered_feature_workflow, claude_layering_rule, claude_offline_testing_rules, claude_language_rule, claude_stop_hook [INFERRED 0.85]
- **Download pipeline mechanisms** — claude_download_flow, claude_history_skip_mechanism, claude_pause_cancel_mechanism, claude_resolution_choice, claude_filename_templates, claude_silent_logger_console_output [INFERRED 0.85]
- **Login cookie support** — claude_sites_and_cookies, readme_facebook_downloads, readme_other_sites, readme_browser_cookie_limits, readme_cookies_security_note [INFERRED 0.85]

## Communities (67 total, 25 thin omitted)

### Community 0 - "Project Docs & Design Rules"
Cohesion: 0.06
Nodes (44): add-feature skill (end-to-end feature checklist), CLI command registration and runtime Typer annotations, Put GUI widgets in the matching panel or tab class, Queue item changes (DownloadItem, ItemRunner._download, lock and notify), run_download progress/error rendering pattern, Background GUI launch and user-verified check, Canonical tiny test video jNQXAC9IVRw (Me at the zoo), Prefer headless checks (queue and gui/formatting.py helpers) (+36 more)

### Community 1 - "Download History & History Tab"
Cohesion: 0.08
Nodes (18): HistoryTab, History, HistoryRecord, HistoryRecorder, make_archive_id(), test_audio_not_skipped_when_only_video_in_history(), test_facebook_history_key(), hist() (+10 more)

### Community 3 - "info_commands.py"
Cohesion: 0.18
Nodes (5): _choose_quality(), format_duration(), format_size(), info(), _print_info()

### Community 5 - "DownloadQueue"
Cohesion: 0.17
Nodes (25): DownloadQueue, App, _pump(), test_app_adds_facebook_url_with_cookies(), test_app_bitrate_disabled_for_wav(), test_app_choose_cookie_file(), test_app_choose_output_dir(), test_app_cookie_modes() (+17 more)

### Community 6 - "Download Queue Tests"
Cohesion: 0.11
Nodes (36): fake(), FakeDownload, make_queue(), factory(), test_audio_options_passed_to_downloader(), test_audio_passes_format_and_options(), test_cancel_cleans_up_before_item_becomes_retryable(), spy() (+28 more)

### Community 7 - "GUI Modules & Background Tasks"
Cohesion: 0.11
Nodes (6): _enable_dpi_awareness(), main(), bitrate_choices(), default_bitrate_label(), open_path(), warn_ffmpeg()

### Community 8 - "session.py"
Cohesion: 0.13
Nodes (4): DownloadCancelledError, DownloadFailedError, NoAudioStreamError, YoutubeVaultError

### Community 9 - "downloader/__init__.py"
Cohesion: 0.24
Nodes (5): ffmpeg_install_instructions(), FFmpegNotFoundError, is_ffmpeg_available(), require_ffmpeg(), test_ffmpeg_install_instructions_per_os()

### Community 10 - "FFmpeg Checks & System Tools"
Cohesion: 0.08
Nodes (18): main(), main(), open_folder(), _fake_uv(), project(), _run(), test_failed_setup_is_reported(), test_missing_app_after_setup_is_reported() (+10 more)

### Community 11 - "test_recorder.py"
Cohesion: 0.17
Nodes (8): _fake_popen(), test_missing_soundcard_is_unavailable(), test_recorder_ffmpeg_failure_raises(), test_recorder_rejects_invalid_options(), test_recorder_requires_ffmpeg(), test_recorder_streams_pcm_to_ffmpeg(), test_stop_before_start_raises(), _wait()

### Community 12 - "DownloadItem"
Cohesion: 0.19
Nodes (4): DownloadItem, ItemStatus, item_percent(), shorten()

### Community 13 - "CLI Command Tests"
Cohesion: 0.09
Nodes (6): _seed_history(), test_history_clear_requires_confirmation(), test_history_list_and_search(), test_history_open_calls_open_folder(), test_history_open_missing_folder(), test_history_remove()

### Community 14 - "ProgressEvent"
Cohesion: 0.13
Nodes (9): ProgressEvent, base_opts(), _iter_filepaths(), run(), on_skip(), fail_midway(), test_progress_event_percent_unknown_total(), test_ytdlp_does_not_print_errors_itself() (+1 more)

### Community 15 - "FFmpeg Recording Encoder"
Cohesion: 0.19
Nodes (4): FFmpegEncoder, RecordingFailedError, test_encoder_finish_timeout_kills_ffmpeg(), test_failed_exit_without_stderr_is_still_an_error()

### Community 16 - "InputPanel"
Cohesion: 0.05
Nodes (12): ResolutionOption, CookiePicker, FormatOptions, _format_size(), parse_urls(), quality_choices(), InputPanel, test_resolution_label() (+4 more)

### Community 17 - "CLI History & Quality Choice"
Cohesion: 0.22
Nodes (6): history_clear(), history_list(), history_open(), history_remove(), open_history(), _require_history()

### Community 19 - "Video Download Tests"
Cohesion: 0.09
Nodes (28): download_video(), _cookie_file(), test_already_downloaded_is_skipped(), test_cancel_during_download_raises(), test_cancel_event_already_set(), test_cancel_hook_installed_without_callback(), test_cookies_resolve_explicit(), test_download_audio_bitrate() (+20 more)

### Community 21 - "CLI Progress & Error Output"
Cohesion: 0.19
Nodes (5): exit_ffmpeg_missing(), fail(), _make_progress(), _progress_callback(), run_download()

### Community 22 - "Audio Download & Cleanup"
Cohesion: 0.12
Nodes (9): download_audio(), StripAudioSourceMarker, _audio_source(), test_audio_without_sound_raises_no_audio_and_cleans_up(), test_download_audio_no_embed(), test_download_audio_rejects_invalid_bitrate(), test_download_audio_rejects_invalid_format(), test_download_audio_without_ffmpeg_raises() (+1 more)

### Community 23 - "test_gui_tabs.py"
Cohesion: 0.08
Nodes (22): _answer(), FakeQueue, history_tab(), _ids_by_title(), make_queue_tab(), factory(), opened(), test_history_accepting_removes_only_selected() (+14 more)

### Community 26 - "Cookies"
Cohesion: 0.18
Nodes (7): Cookies, test_audio_passes_cookies_from_browser(), test_cookie_load_error_in_get_info(), test_cookie_load_error_is_wrapped_with_cause(), test_cookies_resolve_none_without_default(), test_cookies_resolve_rejects_invalid(), test_cookies_resolve_uses_default_file_when_present()

### Community 27 - "Media Formats & Resolution List"
Cohesion: 0.18
Nodes (14): FormatInfo, MediaInfo, _parse_format(), _parse_info(), _audio_size_estimate(), list_resolutions(), _nominal_height(), _media() (+6 more)

### Community 28 - "CLI Video & Audio Commands"
Cohesion: 0.16
Nodes (4): CLI, audio(), video(), cb()

### Community 29 - "CLI Download Option Tests"
Cohesion: 0.13
Nodes (10): test_audio_defaults_best_bitrate_and_embed(), test_audio_passes_bitrate_and_no_embed(), test_audio_passes_format(), test_force_flag_is_passed(), test_video_accepts_any_height(), fake_download(), test_video_passes_options_and_reports_files(), fake_download() (+2 more)

### Community 30 - "conftest.py"
Cohesion: 0.14
Nodes (10): Fixtures (`tests/conftest.py`), Patterns, Writing tests, fake_ydl(), FakeYoutubeDL, ffmpeg_missing(), ffmpeg_present(), history() (+2 more)

### Community 32 - "yt-dlp Message Handling"
Cohesion: 0.25
Nodes (3): SilentLogger, _site_from_message(), site_name()

### Community 34 - "get_info"
Cohesion: 0.13
Nodes (8): get_info(), list_supported_sites(), test_get_info_empty_result(), test_get_info_error_is_wrapped(), test_get_info_playlist(), test_get_info_single_video(), test_no_cookies_by_default(), test_silent_logger_in_all_opts()

### Community 35 - "Fake Recorder (CLI Tests)"
Cohesion: 0.18
Nodes (7): FakeRecorder, test_history_unavailable_exits_with_message(), broken(), test_record_unavailable_exits_1(), broken(), test_record_without_ffmpeg_shows_instructions(), broken()

### Community 37 - "download_commands.py"
Cohesion: 0.22
Nodes (3): AudioFormat, resolve_cookies(), _validate_quality()

### Community 38 - "CLI Cookie Option Tests"
Cohesion: 0.22
Nodes (8): _capture(), test_audio_cookies_from_browser(), test_both_cookie_sources_rejected(), test_default_cookie_file_is_used_and_announced(), test_info_passes_cookies(), test_missing_cookie_file_is_rejected(), test_no_cookies_by_default(), test_video_facebook_with_cookie_file()

### Community 39 - "Claude Code Settings"
Cohesion: 0.29
Nodes (6): hooks, PreToolUse, Stop, permissions, allow, $schema

### Community 40 - "CLI Resolution Choice Tests"
Cohesion: 0.29
Nodes (5): _media_with_resolutions(), test_info_lists_resolutions(), test_video_choose_default_is_highest(), test_video_choose_prompts_and_uses_selection(), test_video_choose_without_formats_uses_best()

### Community 41 - "test_gui.py"
Cohesion: 0.24
Nodes (10): _format_eta(), format_row(), _item(), test_format_row_audio_shows_bitrate(), test_format_row_completed(), test_format_row_downloading(), test_format_row_failed_shows_first_error_line(), test_format_row_queued_uses_url_and_audio_label() (+2 more)

### Community 43 - "Downloads, history and cookies"
Cohesion: 0.16
Nodes (7): Downloads, history and cookies, format_sort_for(), normalize_quality(), HistoryArchive, test_format_sort_returns_copy(), test_history_wires_archive_and_recorder(), test_normalize_quality()

### Community 45 - "CLI Error Message Tests"
Cohesion: 0.50
Nodes (4): test_error_keeps_site_tag(), boom(), test_info_error_exits_cleanly(), boom()

### Community 52 - "RecorderUnavailableError"
Cohesion: 0.24
Nodes (6): list_output_devices(), load_soundcard(), soundcard_source(), RecorderUnavailableError, test_recorder_device_error_is_reported(), test_soundcard_source_opens_speaker_loopback()

### Community 53 - "test_callbacks_run_only_in_drain_on_the_calling_thread"
Cohesion: 0.24
Nodes (5): target(), work(), test_callbacks_run_only_in_drain_on_the_calling_thread(), on_error(), on_success()

### Community 54 - "friendly_error"
Cohesion: 0.22
Nodes (6): error_message(), friendly_error(), test_friendly_error_chrome_cookie_decrypt(), test_friendly_error_facebook_login(), test_friendly_error_leaves_other_messages(), test_friendly_error_login_hint_names_site()

### Community 55 - "_select"
Cohesion: 0.27
Nodes (4): _select(), test_long_title_is_truncated_by_real_ytdlp(), test_real_ytdlp_picks_requested_resolution(), test_real_ytdlp_prefers_mp4_at_same_resolution()

### Community 60 - "encoder_command"
Cohesion: 0.25
Nodes (6): encoder_command(), _codec_args(), test_encoder_command_codec_and_bitrate(), test_encoder_command_reads_raw_pcm_from_stdin(), test_encoder_command_rejects_invalid(), test_soundcard_source_error_names_the_device()

### Community 62 - "Recording system audio"
Cohesion: 0.29
Nodes (3): Recording system audio, popen(), FakeProc

### Community 63 - "make_hook"
Cohesion: 0.33
Nodes (4): callback(), make_hook(), hook(), _to_progress_event()

## Knowledge Gaps
- **6 isolated node(s):** `youtube-vault`, `Canonical tiny test video jNQXAC9IVRw (Me at the zoo)`, `History skip-already-downloaded via download_archive`, `Resolution choice via yt-dlp format_sort res:N`, `SilentLogger and Rich markup escaping` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 350 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `History` connect `Download History & History Tab` to `Queue Item Runner`, `pathlib`, `DownloadQueue`, `GUI Modules & Background Tasks`, `session.py`, `CLI Command Tests`, `ProgressEvent`, `CLI History & Quality Choice`, `Video Download Tests`, `Audio Download & Cleanup`, `.add`, `conftest.py`?**
  _High betweenness centrality (0.112) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `DownloadQueue` (e.g. with `Download queue, threading and GUI` and `DownloadItem`) actually correct?**
  _`DownloadQueue` has 27 INFERRED edges - model-reasoned connections that need verification._
- **What connects `youtube-vault`, `Canonical tiny test video jNQXAC9IVRw (Me at the zoo)`, `History skip-already-downloaded via download_archive` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Project Docs & Design Rules` be split into smaller, more focused modules?**
  _Cohesion score 0.056107539450613676 - nodes in this community are weakly interconnected._
- **Why does `App` connect `DownloadQueue` to `Download History & History Tab`, `RecordTab`, `.close`, `GUI Modules & Background Tasks`, `DownloadItem`, `InputPanel`, `GUI Queue Tab`, `format_elapsed`, `BackgroundTasks`, `Recording system audio`, `test_app_device_list_error_shown`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `App` (e.g. with `Download queue, threading and GUI` and `Recording system audio`) actually correct?**
  _`App` has 29 INFERRED edges - model-reasoned connections that need verification._
- **Should `Download History & History Tab` be split into smaller, more focused modules?**
  _Cohesion score 0.08489795918367347 - nodes in this community are weakly interconnected._
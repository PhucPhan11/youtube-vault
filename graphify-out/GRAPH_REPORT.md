# Graph Report - youtube-vault  (2026-11-30)

## Corpus Check
- 65 files · ~28,583 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 1, .lock 1, .iml 1)

## Summary
- 941 nodes · 2180 edges · 51 communities (38 shown, 13 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 348 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c909905b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Project Docs & Design Rules
- Download History & History Tab
- Record Tab & Background Work
- CLI App, Options & Commands
- Core Download Modules & Config
- GUI App & Row Tests
- Download Queue Tests
- GUI Modules & Background Tasks
- Downloader API & Errors
- Format Selection & Error Tests
- FFmpeg Checks & System Tools
- Audio Recorder Tests
- Queue Items & GUI Formatting
- CLI Command Tests
- yt-dlp Session & Progress
- FFmpeg Recording Encoder
- GUI Format Options
- CLI History & Quality Choice
- GUI Queue Tab
- Video Download Tests
- Recording Devices & Errors
- CLI Progress & Error Output
- Audio Download & Cleanup
- Shared Test Fixtures
- Download Queue Scheduling
- GUI Input Panel
- Login Cookies
- Media Formats & Resolution List
- CLI Video & Audio Commands
- CLI Download Option Tests
- Cookie Picker & URL Parsing
- Audio Capture Thread
- yt-dlp Message Handling
- Queue Item Runner
- Media Info Fetching
- Fake Recorder (CLI Tests)
- Recorder Start, Stop & Paths
- GUI Resolution Choices
- CLI Cookie Option Tests
- Claude Code Settings
- CLI Resolution Choice Tests
- Quality Parsing & Format Sorting
- Fake Recorder (GUI Tests)
- Fake FFmpeg Process
- GUI Table Widget
- CLI Error Message Tests
- CLI Recorder Fixture
- Bracketed Filename Output Test
- Tk Window Fixture
- Package Metadata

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
- **Download pipeline mechanisms** — claude_download_flow, claude_history_skip_mechanism, claude_pause_cancel_mechanism, claude_resolution_choice, claude_filename_templates, claude_silent_logger_console_output [INFERRED 0.85]
- **Login cookie support** — claude_sites_and_cookies, readme_facebook_downloads, readme_other_sites, readme_browser_cookie_limits, readme_cookies_security_note [INFERRED 0.85]
- **Feature checklist and the rules it applies** — _claude_skills_add_feature_skill_layered_feature_workflow, claude_layering_rule, claude_offline_testing_rules, claude_language_rule, claude_stop_hook [INFERRED 0.85]

## Communities (51 total, 13 thin omitted)

### Community 0 - "Project Docs & Design Rules"
Cohesion: 0.06
Nodes (44): add-feature skill (end-to-end feature checklist), CLI command registration and runtime Typer annotations, Put GUI widgets in the matching panel or tab class, Queue item changes (DownloadItem, ItemRunner._download, lock and notify), run_download progress/error rendering pattern, Background GUI launch and user-verified check, Canonical tiny test video jNQXAC9IVRw (Me at the zoo), Prefer headless checks (queue and gui/formatting.py helpers) (+36 more)

### Community 1 - "Download History & History Tab"
Cohesion: 0.07
Nodes (20): HistoryTab, History, HistoryArchive, HistoryRecord, HistoryRecorder, make_archive_id(), test_audio_not_skipped_when_only_video_in_history(), test_facebook_history_key() (+12 more)

### Community 2 - "Record Tab & Background Work"
Cohesion: 0.06
Nodes (8): target(), work(), RecordTab, test_callbacks_run_only_in_drain_on_the_calling_thread(), on_error(), on_success(), test_failed_callback_is_reported_and_does_not_block_the_next(), _wait_for_worker()

### Community 3 - "CLI App, Options & Commands"
Cohesion: 0.07
Nodes (10): format_duration(), format_size(), level_bar(), info(), _print_info(), sites(), AudioFormat, resolve_cookies() (+2 more)

### Community 5 - "GUI App & Row Tests"
Cohesion: 0.11
Nodes (28): App, _item(), _media_1440_720(), _pump(), test_app_adds_facebook_url_with_cookies(), test_app_bitrate_disabled_for_wav(), test_app_cookie_modes(), test_app_device_list_error_shown() (+20 more)

### Community 6 - "Download Queue Tests"
Cohesion: 0.15
Nodes (27): fake(), FakeDownload, make_queue(), factory(), test_audio_options_passed_to_downloader(), test_audio_passes_format_and_options(), test_cancel_queued_item(), test_cancel_running_removes_part_files() (+19 more)

### Community 7 - "GUI Modules & Background Tasks"
Cohesion: 0.11
Nodes (6): gui(), _enable_dpi_awareness(), main(), BackgroundTasks, open_path(), warn_ffmpeg()

### Community 8 - "Downloader API & Errors"
Cohesion: 0.12
Nodes (6): DownloadCancelledError, DownloadFailedError, NoAudioStreamError, YoutubeVaultError, MediaInfo, list_supported_sites()

### Community 9 - "Format Selection & Error Tests"
Cohesion: 0.11
Nodes (17): friendly_error(), _select(), test_download_audio_bitrate(), test_download_audio_embed_without_cover_for_other_formats(), test_download_audio_embeds_metadata_and_cover(), test_download_audio_uses_extract_audio_postprocessor(), test_download_video_accepts_any_height(), test_download_video_rejects_invalid_quality() (+9 more)

### Community 10 - "FFmpeg Checks & System Tools"
Cohesion: 0.13
Nodes (8): main(), main(), ffmpeg_install_instructions(), FFmpegNotFoundError, is_ffmpeg_available(), require_ffmpeg(), open_folder(), test_ffmpeg_install_instructions_per_os()

### Community 11 - "Audio Recorder Tests"
Cohesion: 0.14
Nodes (13): _codec_args(), _fake_popen(), FakeSource, test_encoder_command_codec_and_bitrate(), test_encoder_command_rejects_invalid(), test_missing_soundcard_is_unavailable(), test_recorder_device_error_is_reported(), test_recorder_ffmpeg_failure_raises() (+5 more)

### Community 12 - "Queue Items & GUI Formatting"
Cohesion: 0.15
Nodes (7): DownloadItem, ItemStatus, format_elapsed(), _format_eta(), format_row(), _format_size(), item_percent()

### Community 13 - "CLI Command Tests"
Cohesion: 0.09
Nodes (5): _seed_history(), test_history_clear_requires_confirmation(), test_history_list_and_search(), test_history_open_calls_open_folder(), test_history_remove()

### Community 14 - "yt-dlp Session & Progress"
Cohesion: 0.12
Nodes (12): callback(), make_hook(), hook(), ProgressEvent, _to_progress_event(), base_opts(), _iter_filepaths(), run() (+4 more)

### Community 15 - "FFmpeg Recording Encoder"
Cohesion: 0.13
Nodes (7): encoder_command(), FFmpegEncoder, validate_options(), RecordingFailedError, test_encoder_command_reads_raw_pcm_from_stdin(), test_encoder_finish_timeout_kills_ffmpeg(), test_failed_exit_without_stderr_is_still_an_error()

### Community 16 - "GUI Format Options"
Cohesion: 0.14
Nodes (3): FormatOptions, bitrate_choices(), default_bitrate_label()

### Community 17 - "CLI History & Quality Choice"
Cohesion: 0.18
Nodes (7): _choose_quality(), history_clear(), history_list(), history_open(), history_remove(), open_history(), _require_history()

### Community 19 - "Video Download Tests"
Cohesion: 0.10
Nodes (16): download_video(), test_already_downloaded_is_skipped(), test_cancel_during_download_raises(), test_cancel_event_already_set(), test_cancel_hook_installed_without_callback(), test_download_error_is_wrapped(), test_download_video_creates_output_dir(), test_download_video_playlist_returns_all_files() (+8 more)

### Community 20 - "Recording Devices & Errors"
Cohesion: 0.18
Nodes (6): init_thread_com(), list_output_devices(), load_soundcard(), soundcard_source(), RecorderUnavailableError, broken()

### Community 21 - "CLI Progress & Error Output"
Cohesion: 0.18
Nodes (5): exit_ffmpeg_missing(), fail(), _make_progress(), _progress_callback(), run_download()

### Community 22 - "Audio Download & Cleanup"
Cohesion: 0.12
Nodes (9): download_audio(), StripAudioSourceMarker, _audio_source(), test_audio_without_sound_raises_no_audio_and_cleans_up(), test_download_audio_no_embed(), test_download_audio_rejects_invalid_bitrate(), test_download_audio_rejects_invalid_format(), test_download_audio_without_ffmpeg_raises() (+1 more)

### Community 23 - "Shared Test Fixtures"
Cohesion: 0.18
Nodes (6): fake_ydl(), FakeYoutubeDL, ffmpeg_missing(), ffmpeg_present(), history(), _isolated_history_db()

### Community 24 - "Download Queue Scheduling"
Cohesion: 0.19
Nodes (3): _clamp_workers(), DownloadQueue, test_no_audio_error_is_not_retried_by_queue()

### Community 26 - "Login Cookies"
Cohesion: 0.16
Nodes (11): Cookies, _cookie_file(), test_audio_passes_cookies_from_browser(), test_cookie_load_error_in_get_info(), test_cookie_load_error_is_wrapped_with_cause(), test_cookies_resolve_explicit(), test_cookies_resolve_none_without_default(), test_cookies_resolve_rejects_invalid() (+3 more)

### Community 27 - "Media Formats & Resolution List"
Cohesion: 0.21
Nodes (11): FormatInfo, _parse_format(), _parse_info(), _audio_size_estimate(), list_resolutions(), _nominal_height(), _media(), test_list_resolutions_empty_for_playlist_and_audio_only() (+3 more)

### Community 28 - "CLI Video & Audio Commands"
Cohesion: 0.18
Nodes (3): audio(), video(), cb()

### Community 29 - "CLI Download Option Tests"
Cohesion: 0.13
Nodes (10): test_audio_defaults_best_bitrate_and_embed(), test_audio_passes_bitrate_and_no_embed(), test_audio_passes_format(), test_force_flag_is_passed(), test_video_accepts_any_height(), fake_download(), test_video_passes_options_and_reports_files(), fake_download() (+2 more)

### Community 30 - "Cookie Picker & URL Parsing"
Cohesion: 0.16
Nodes (4): CookiePicker, parse_urls(), test_parse_urls(), test_parse_urls_empty()

### Community 32 - "yt-dlp Message Handling"
Cohesion: 0.18
Nodes (4): error_message(), SilentLogger, _site_from_message(), site_name()

### Community 34 - "Media Info Fetching"
Cohesion: 0.20
Nodes (7): get_info(), test_get_info_empty_result(), test_get_info_error_is_wrapped(), test_get_info_playlist(), test_get_info_single_video(), test_no_cookies_by_default(), test_silent_logger_in_all_opts()

### Community 35 - "Fake Recorder (CLI Tests)"
Cohesion: 0.22
Nodes (5): FakeRecorder, test_record_unavailable_exits_1(), broken(), test_record_without_ffmpeg_shows_instructions(), broken()

### Community 37 - "GUI Resolution Choices"
Cohesion: 0.28
Nodes (5): ResolutionOption, quality_choices(), shorten(), test_resolution_label(), test_quality_choices_real_list_with_size()

### Community 38 - "CLI Cookie Option Tests"
Cohesion: 0.22
Nodes (8): _capture(), test_audio_cookies_from_browser(), test_both_cookie_sources_rejected(), test_default_cookie_file_is_used_and_announced(), test_info_passes_cookies(), test_missing_cookie_file_is_rejected(), test_no_cookies_by_default(), test_video_facebook_with_cookie_file()

### Community 39 - "Claude Code Settings"
Cohesion: 0.29
Nodes (6): hooks, PreToolUse, Stop, permissions, allow, $schema

### Community 40 - "CLI Resolution Choice Tests"
Cohesion: 0.29
Nodes (5): _media_with_resolutions(), test_info_lists_resolutions(), test_video_choose_default_is_highest(), test_video_choose_prompts_and_uses_selection(), test_video_choose_without_formats_uses_best()

### Community 41 - "Quality Parsing & Format Sorting"
Cohesion: 0.33
Nodes (4): format_sort_for(), normalize_quality(), test_format_sort_returns_copy(), test_normalize_quality()

### Community 42 - "Fake Recorder (GUI Tests)"
Cohesion: 0.33
Nodes (3): FakeGuiRecorder, test_app_default_device_is_none(), factory()

### Community 45 - "CLI Error Message Tests"
Cohesion: 0.50
Nodes (4): test_error_keeps_site_tag(), boom(), test_info_error_exits_cleanly(), boom()

## Knowledge Gaps
- **6 isolated node(s):** `youtube-vault`, `History skip-already-downloaded via download_archive`, `Resolution choice via yt-dlp format_sort res:N`, `SilentLogger and Rich markup escaping`, `Chrome/Edge cookie encryption vs Firefox cookie reading` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 311 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `History` connect `Download History & History Tab` to `Queue Item Runner`, `Core Download Modules & Config`, `GUI App & Row Tests`, `GUI Modules & Background Tasks`, `Downloader API & Errors`, `CLI Command Tests`, `yt-dlp Session & Progress`, `CLI History & Quality Choice`, `Video Download Tests`, `Audio Download & Cleanup`, `Shared Test Fixtures`, `Download Queue Scheduling`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `DownloadQueue` (e.g. with `DownloadItem` and `ItemStatus`) actually correct?**
  _`DownloadQueue` has 19 INFERRED edges - model-reasoned connections that need verification._
- **What connects `youtube-vault`, `History skip-already-downloaded via download_archive`, `Resolution choice via yt-dlp format_sort res:N` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Project Docs & Design Rules` be split into smaller, more focused modules?**
  _Cohesion score 0.056107539450613676 - nodes in this community are weakly interconnected._
- **Why does `DownloadQueue` connect `Download Queue Scheduling` to `Queue Item Runner`, `Download History & History Tab`, `Core Download Modules & Config`, `GUI App & Row Tests`, `Download Queue Tests`, `GUI Modules & Background Tasks`, `Fake Recorder (GUI Tests)`, `Queue Items & GUI Formatting`, `GUI Queue Tab`, `GUI Input Panel`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `History` (e.g. with `_require_history()` and `DownloadQueue`) actually correct?**
  _`History` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `Download History & History Tab` be split into smaller, more focused modules?**
  _Cohesion score 0.07467532467532467 - nodes in this community are weakly interconnected._
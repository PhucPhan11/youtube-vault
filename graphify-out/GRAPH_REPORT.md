# Graph Report - youtube-vault  (2026-11-30)

## Corpus Check
- 67 files · ~30,903 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 1, .lock 1, .iml 1)

## Summary
- 1033 nodes · 2356 edges · 60 communities (42 shown, 18 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 383 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `83b671d6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Project Docs & Design Rules
- Download History & History Tab
- Record Tab & Background Work
- info_commands.py
- Core Download Modules & Config
- DownloadQueue
- Download Queue Tests
- GUI Modules & Background Tasks
- Downloader API & Errors
- parametrize
- FFmpeg Checks & System Tools
- Audio Recorder Tests
- gui/formatting.py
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
- test_gui_tabs.py
- .add
- GUI Input Panel
- Login Cookies
- Media Formats & Resolution List
- CLI Video & Audio Commands
- CLI Download Option Tests
- Cookie Picker & URL Parsing
- Audio Capture Thread
- yt-dlp Message Handling
- Queue Item Runner
- Cookies
- Fake Recorder (CLI Tests)
- Recorder Start, Stop & Paths
- download_commands.py
- CLI Cookie Option Tests
- Claude Code Settings
- CLI Resolution Choice Tests
- test_gui.py
- Fake Recorder (GUI Tests)
- DownloadItem
- record_command.py
- CLI Error Message Tests
- CLI Recorder Fixture
- test_saved_file_names_keep_bracketed_ids
- FakeSoundcard
- Package Metadata
- run
- format_options.py
- parse_urls
- friendly_error
- _select
- test_no_audio_error_is_not_retried_by_queue
- test_app_device_list_error_shown
- test_ytdlp_does_not_print_errors_itself

## God Nodes (most connected - your core abstractions)
1. `DownloadQueue` - 50 edges
2. `History` - 40 edges
3. `App` - 39 edges
4. `download_video()` - 35 edges
5. `make_queue()` - 33 edges
6. `DownloadItem` - 30 edges
7. `download_audio()` - 30 edges
8. `Cookies` - 29 edges
9. `wait_for()` - 27 edges
10. `Recorder` - 24 edges

## Surprising Connections (you probably didn't know these)
- `factory()` --calls--> `DownloadQueue`  [INFERRED]
  tests/test_download_queue.py → src/youtube_vault/download_queue/queue.py
- `boom()` --calls--> `DownloadFailedError`  [INFERRED]
  tests/test_cli.py → src/youtube_vault/downloader/errors.py
- `boom()` --calls--> `DownloadFailedError`  [INFERRED]
  tests/test_gui.py → src/youtube_vault/downloader/errors.py
- `test_get_info_empty_result()` --calls--> `get_info()`  [INFERRED]
  tests/test_downloader.py → src/youtube_vault/downloader/media_info.py
- `test_get_info_error_is_wrapped()` --calls--> `get_info()`  [INFERRED]
  tests/test_downloader.py → src/youtube_vault/downloader/media_info.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Feature checklist and the rules it applies** — _claude_skills_add_feature_skill_layered_feature_workflow, claude_layering_rule, claude_offline_testing_rules, claude_language_rule, claude_stop_hook [INFERRED 0.85]
- **Download pipeline mechanisms** — claude_download_flow, claude_history_skip_mechanism, claude_pause_cancel_mechanism, claude_resolution_choice, claude_filename_templates, claude_silent_logger_console_output [INFERRED 0.85]
- **Login cookie support** — claude_sites_and_cookies, readme_facebook_downloads, readme_other_sites, readme_browser_cookie_limits, readme_cookies_security_note [INFERRED 0.85]

## Communities (60 total, 18 thin omitted)

### Community 0 - "Project Docs & Design Rules"
Cohesion: 0.06
Nodes (44): add-feature skill (end-to-end feature checklist), CLI command registration and runtime Typer annotations, Put GUI widgets in the matching panel or tab class, Queue item changes (DownloadItem, ItemRunner._download, lock and notify), run_download progress/error rendering pattern, Background GUI launch and user-verified check, Canonical tiny test video jNQXAC9IVRw (Me at the zoo), Prefer headless checks (queue and gui/formatting.py helpers) (+36 more)

### Community 1 - "Download History & History Tab"
Cohesion: 0.08
Nodes (19): HistoryTab, History, HistoryArchive, HistoryRecord, HistoryRecorder, make_archive_id(), test_audio_not_skipped_when_only_video_in_history(), test_facebook_history_key() (+11 more)

### Community 2 - "Record Tab & Background Work"
Cohesion: 0.06
Nodes (9): target(), format_elapsed(), RecordTab, test_callbacks_run_only_in_drain_on_the_calling_thread(), on_error(), on_success(), test_failed_callback_is_reported_and_does_not_block_the_next(), _wait_for_worker() (+1 more)

### Community 3 - "info_commands.py"
Cohesion: 0.11
Nodes (5): format_duration(), info(), _print_info(), sites(), gui()

### Community 4 - "Core Download Modules & Config"
Cohesion: 0.11
Nodes (3): cleanup_partials(), _remove_audio_sources(), spy()

### Community 5 - "DownloadQueue"
Cohesion: 0.15
Nodes (20): DownloadQueue, App, _pump(), test_app_adds_facebook_url_with_cookies(), test_app_bitrate_disabled_for_wav(), test_app_choose_cookie_file(), test_app_choose_output_dir(), test_app_cookie_modes() (+12 more)

### Community 6 - "Download Queue Tests"
Cohesion: 0.11
Nodes (35): fake(), FakeDownload, make_queue(), factory(), test_audio_options_passed_to_downloader(), test_audio_passes_format_and_options(), test_cancel_cleans_up_before_item_becomes_retryable(), test_cancel_cleanup_error_still_frees_the_worker() (+27 more)

### Community 7 - "GUI Modules & Background Tasks"
Cohesion: 0.11
Nodes (6): _enable_dpi_awareness(), main(), make_tree(), open_path(), warn_ffmpeg(), test_open_path_error_shows_dialog()

### Community 8 - "Downloader API & Errors"
Cohesion: 0.14
Nodes (9): DownloadCancelledError, DownloadFailedError, NoAudioStreamError, YoutubeVaultError, FFmpegNotFoundError, is_ffmpeg_available(), require_ffmpeg(), list_supported_sites() (+1 more)

### Community 9 - "parametrize"
Cohesion: 0.14
Nodes (11): ffmpeg_install_instructions(), test_download_audio_bitrate(), test_download_audio_embed_without_cover_for_other_formats(), test_download_audio_embeds_metadata_and_cover(), test_download_audio_uses_extract_audio_postprocessor(), test_download_video_accepts_any_height(), test_download_video_rejects_invalid_quality(), test_download_video_uses_quality_preset() (+3 more)

### Community 10 - "FFmpeg Checks & System Tools"
Cohesion: 0.12
Nodes (12): main(), main(), open_folder(), clip(), opened(), test_deleted_file_opens_its_parent_folder(), test_linux_always_opens_the_folder(), test_macos_selects_the_file_or_opens_the_folder() (+4 more)

### Community 11 - "Audio Recorder Tests"
Cohesion: 0.08
Nodes (17): _codec_args(), _fake_popen(), popen(), FakeProc, FakeSource, test_encoder_command_codec_and_bitrate(), test_encoder_command_rejects_invalid(), test_missing_soundcard_is_unavailable() (+9 more)

### Community 12 - "gui/formatting.py"
Cohesion: 0.17
Nodes (7): ResolutionOption, _format_size(), item_percent(), quality_choices(), shorten(), test_quality_choices_fixed_list(), test_quality_choices_real_list_with_size()

### Community 13 - "CLI Command Tests"
Cohesion: 0.09
Nodes (6): _seed_history(), test_history_clear_requires_confirmation(), test_history_list_and_search(), test_history_open_calls_open_folder(), test_history_open_missing_folder(), test_history_remove()

### Community 14 - "yt-dlp Session & Progress"
Cohesion: 0.12
Nodes (8): callback(), make_hook(), hook(), ProgressEvent, _to_progress_event(), on_skip(), test_progress_event_percent_unknown_total(), fake_download()

### Community 15 - "FFmpeg Recording Encoder"
Cohesion: 0.13
Nodes (7): encoder_command(), FFmpegEncoder, validate_options(), RecordingFailedError, test_encoder_command_reads_raw_pcm_from_stdin(), test_encoder_finish_timeout_kills_ffmpeg(), test_failed_exit_without_stderr_is_still_an_error()

### Community 17 - "CLI History & Quality Choice"
Cohesion: 0.22
Nodes (6): history_clear(), history_list(), history_open(), history_remove(), open_history(), _require_history()

### Community 19 - "Video Download Tests"
Cohesion: 0.08
Nodes (25): download_video(), test_already_downloaded_is_skipped(), test_cancel_during_download_raises(), test_cancel_event_already_set(), test_cancel_hook_installed_without_callback(), test_cookie_load_error_is_wrapped_with_cause(), test_download_error_is_wrapped(), test_download_video_creates_output_dir() (+17 more)

### Community 20 - "Recording Devices & Errors"
Cohesion: 0.19
Nodes (5): init_thread_com(), list_output_devices(), load_soundcard(), soundcard_source(), RecorderUnavailableError

### Community 21 - "CLI Progress & Error Output"
Cohesion: 0.19
Nodes (5): exit_ffmpeg_missing(), fail(), _make_progress(), _progress_callback(), run_download()

### Community 22 - "Audio Download & Cleanup"
Cohesion: 0.11
Nodes (11): download_audio(), StripAudioSourceMarker, _audio_source(), test_audio_passes_cookies_from_browser(), test_audio_without_sound_raises_no_audio_and_cleans_up(), test_download_audio_no_embed(), test_download_audio_rejects_invalid_bitrate(), test_download_audio_rejects_invalid_format() (+3 more)

### Community 23 - "test_gui_tabs.py"
Cohesion: 0.07
Nodes (27): fake_ydl(), FakeYoutubeDL, ffmpeg_missing(), ffmpeg_present(), history(), _isolated_history_db(), tk_root(), _answer() (+19 more)

### Community 26 - "Login Cookies"
Cohesion: 0.20
Nodes (6): _cookie_file(), test_cookies_resolve_explicit(), test_cookies_resolve_none_without_default(), test_cookies_resolve_rejects_invalid(), test_cookies_resolve_uses_default_file_when_present(), test_video_passes_cookie_file()

### Community 27 - "Media Formats & Resolution List"
Cohesion: 0.18
Nodes (11): FormatInfo, _audio_size_estimate(), format_sort_for(), list_resolutions(), _nominal_height(), normalize_quality(), _media(), test_list_resolutions_empty_for_playlist_and_audio_only() (+3 more)

### Community 28 - "CLI Video & Audio Commands"
Cohesion: 0.18
Nodes (3): audio(), video(), cb()

### Community 29 - "CLI Download Option Tests"
Cohesion: 0.13
Nodes (10): test_audio_defaults_best_bitrate_and_embed(), test_audio_passes_bitrate_and_no_embed(), test_audio_passes_format(), test_force_flag_is_passed(), test_video_accepts_any_height(), fake_download(), test_video_passes_options_and_reports_files(), fake_download() (+2 more)

### Community 32 - "yt-dlp Message Handling"
Cohesion: 0.25
Nodes (3): error_message(), _site_from_message(), site_name()

### Community 34 - "Cookies"
Cohesion: 0.17
Nodes (8): Cookies, get_info(), MediaInfo, _parse_format(), _parse_info(), SilentLogger, test_cookie_load_error_in_get_info(), test_get_info_passes_cookies()

### Community 35 - "Fake Recorder (CLI Tests)"
Cohesion: 0.18
Nodes (7): FakeRecorder, test_history_unavailable_exits_with_message(), broken(), test_record_unavailable_exits_1(), broken(), test_record_without_ffmpeg_shows_instructions(), broken()

### Community 37 - "download_commands.py"
Cohesion: 0.17
Nodes (5): _choose_quality(), format_size(), AudioFormat, resolve_cookies(), _validate_quality()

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
Cohesion: 0.23
Nodes (13): _format_eta(), format_row(), _item(), _media_1440_720(), test_app_fetch_resolutions_fills_real_list(), fake_get_info(), test_format_row_audio_shows_bitrate(), test_format_row_completed() (+5 more)

### Community 42 - "Fake Recorder (GUI Tests)"
Cohesion: 0.29
Nodes (4): FakeGuiRecorder, test_app_default_device_is_none(), test_app_record_tab_start_poll_stop(), factory()

### Community 45 - "CLI Error Message Tests"
Cohesion: 0.50
Nodes (4): test_error_keeps_site_tag(), boom(), test_info_error_exits_cleanly(), boom()

### Community 51 - "run"
Cohesion: 0.43
Nodes (3): base_opts(), _iter_filepaths(), run()

### Community 52 - "format_options.py"
Cohesion: 0.32
Nodes (3): bitrate_choices(), default_bitrate_label(), test_bitrate_choices()

### Community 53 - "parse_urls"
Cohesion: 0.29
Nodes (4): parse_urls(), work(), test_parse_urls(), test_parse_urls_empty()

### Community 54 - "friendly_error"
Cohesion: 0.33
Nodes (5): friendly_error(), test_friendly_error_chrome_cookie_decrypt(), test_friendly_error_facebook_login(), test_friendly_error_leaves_other_messages(), test_friendly_error_login_hint_names_site()

### Community 55 - "_select"
Cohesion: 0.50
Nodes (3): _select(), test_real_ytdlp_picks_requested_resolution(), test_real_ytdlp_prefers_mp4_at_same_resolution()

### Community 57 - "test_app_device_list_error_shown"
Cohesion: 0.50
Nodes (3): test_app_device_list_error_shown(), broken(), test_app_works_when_history_cannot_be_opened()

## Knowledge Gaps
- **6 isolated node(s):** `youtube-vault`, `Canonical tiny test video jNQXAC9IVRw (Me at the zoo)`, `History skip-already-downloaded via download_archive`, `Resolution choice via yt-dlp format_sort res:N`, `SilentLogger and Rich markup escaping` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 339 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `History` connect `Download History & History Tab` to `Queue Item Runner`, `Core Download Modules & Config`, `DownloadQueue`, `GUI Modules & Background Tasks`, `Downloader API & Errors`, `CLI Command Tests`, `CLI History & Quality Choice`, `run`, `Video Download Tests`, `Audio Download & Cleanup`, `test_gui_tabs.py`, `.add`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `DownloadQueue` (e.g. with `DownloadItem` and `ItemStatus`) actually correct?**
  _`DownloadQueue` has 26 INFERRED edges - model-reasoned connections that need verification._
- **What connects `youtube-vault`, `Canonical tiny test video jNQXAC9IVRw (Me at the zoo)`, `History skip-already-downloaded via download_archive` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Project Docs & Design Rules` be split into smaller, more focused modules?**
  _Cohesion score 0.056107539450613676 - nodes in this community are weakly interconnected._
- **Why does `App` connect `DownloadQueue` to `Download History & History Tab`, `Record Tab & Background Work`, `GUI Modules & Background Tasks`, `test_gui.py`, `Fake Recorder (GUI Tests)`, `gui/formatting.py`, `GUI Queue Tab`, `GUI Input Panel`, `test_app_device_list_error_shown`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `History` (e.g. with `_require_history()` and `DownloadQueue`) actually correct?**
  _`History` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `Download History & History Tab` be split into smaller, more focused modules?**
  _Cohesion score 0.07609427609427609 - nodes in this community are weakly interconnected._
from __future__ import annotations

import time
from pathlib import Path

import pytest

from youtube_vault import downloader
from youtube_vault.download_queue import DownloadItem, DownloadQueue, ItemStatus
from youtube_vault.downloader import (
    DownloadFailedError,
    FormatInfo,
    MediaInfo,
    ProgressEvent,
    ResolutionOption,
)
from youtube_vault.gui import (
    bitrate_choices,
    format_elapsed,
    format_row,
    item_percent,
    parse_urls,
    quality_choices,
)


# ------------------------------ pure helpers -------------------------------- #
def test_parse_urls():
    text = """
    https://youtu.be/a
    # ghi chú
    https://youtu.be/b   https://youtu.be/a
    not-a-url
    http://example.com/v
    """
    valid, invalid = parse_urls(text)
    assert valid == ["https://youtu.be/a", "https://youtu.be/b", "http://example.com/v"]
    assert invalid == ["not-a-url"]


def test_parse_urls_empty():
    assert parse_urls("  \n\n") == ([], [])


def _item(**kw) -> DownloadItem:
    defaults = dict(id=1, url="https://youtu.be/x", output_dir=Path("."))
    defaults.update(kw)
    return DownloadItem(**defaults)


def test_format_row_downloading():
    item = _item(status=ItemStatus.DOWNLOADING, title="Clip", quality="720")
    item.progress = ProgressEvent("downloading", "f", 512, 1024, speed=2048, eta=75)
    assert format_row(item) == ("Clip", "Video 720", "Đang tải", "50.0%", "2.0 KB/s", "01:15")


def test_format_row_queued_uses_url_and_audio_label():
    item = _item(kind="audio", audio_format="m4a")
    assert format_row(item) == ("https://youtu.be/x", "Audio m4a", "Đang chờ", "", "", "")


def test_format_row_audio_shows_bitrate():
    assert format_row(_item(kind="audio", audio_quality="320"))[1] == "Audio mp3 320k"
    assert format_row(_item(kind="audio", audio_quality="best"))[1] == "Audio mp3"
    # wav has no bitrate
    assert format_row(_item(kind="audio", audio_format="wav", audio_quality="192"))[1] == "Audio wav"


def test_bitrate_choices():
    choices = bitrate_choices()
    assert choices[0] == ("Tốt nhất (VBR)", "best")
    assert ("320 kbps", "320") in choices
    assert choices[-1] == ("128 kbps", "128")


def test_format_row_failed_shows_first_error_line():
    item = _item(status=ItemStatus.FAILED, error="ERROR: Video unavailable\nchi tiết")
    assert format_row(item)[2] == "Lỗi: ERROR: Video unavailable"


def test_format_row_retrying_and_playlist():
    item = _item(status=ItemStatus.RETRYING, attempts=2)
    item.progress = ProgressEvent("downloading", "f", 1, 4, playlist_index=2, playlist_count=5)
    row = format_row(item, max_retries=3)
    assert row[2] == "Đang thử lại (2/3)"
    assert row[3] == "[2/5] 25.0%"
    assert row[4] == "" and row[5] == ""  # speed is only shown while downloading


def test_format_row_completed():
    assert format_row(_item(status=ItemStatus.COMPLETED))[3] == "100%"


def test_item_percent():
    assert item_percent(_item(status=ItemStatus.SKIPPED)) == 100.0
    assert item_percent(_item()) == 0.0


def test_quality_choices_fixed_list():
    choices = quality_choices()
    assert choices[0] == ("Tốt nhất", "best")
    assert choices[1:4] == [("4320p (8K)", "4320"), ("2160p (4K)", "2160"), ("1440p", "1440")]
    assert choices[-1] == ("144p", "144")


def test_quality_choices_real_list_with_size():
    choices = quality_choices([
        ResolutionOption(1080, fps=60, filesize=85 * 1024 * 1024),
        ResolutionOption(804),
    ])
    assert choices == [("1080p60 · ~85.0 MB", "1080"), ("804p", "804")]


# ------------------------------ smoke test --------------------------------- #
def _pump(root, cond, timeout=10.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        root.update()
        if cond():
            return
        time.sleep(0.01)
    raise AssertionError("Hết thời gian chờ GUI")


def test_app_end_to_end_with_fake_download(tk_root, monkeypatch, tmp_path, history):
    from youtube_vault.gui import App

    def fake_download(url, **kwargs):
        final = Path(kwargs["output_dir"]) / "Clip [abc].mp4"
        kwargs["progress_callback"](ProgressEvent("downloading", str(final), 5, 10, title="Clip"))
        kwargs["history"].add("youtube abc", "video", title="Clip", filepath=str(final))
        kwargs["progress_callback"](ProgressEvent("finished", str(final), 10, 10, title="Clip"))
        return [final]

    monkeypatch.setattr(downloader, "download_video", fake_download)
    queue = DownloadQueue(history=history, retry_delays=(0,))
    app = App(tk_root, history=history, download_queue=queue, check_ffmpeg=False)
    app.pack()

    app.input_panel.url_text.insert("1.0", "https://youtu.be/abc\n")
    app.input_panel.out_var.set(str(tmp_path))
    items = app.input_panel.add_from_input()
    assert len(items) == 1
    assert app.input_panel.url_text.get("1.0", "end").strip() == ""

    _pump(tk_root, lambda: app.queue_tab.tree.exists(str(items[0].id))
          and app.queue_tab.tree.set(str(items[0].id), "status") == "Hoàn tất")
    assert app.queue_tab.tree.set(str(items[0].id), "title") == "Clip"
    assert "Xong 1" in app.queue_tab.summary_var.get()
    # the history tab refreshes after a download finishes
    _pump(tk_root, lambda: len(app.history_tab.tree.get_children()) == 1)

    app.history_tab.search_var.set("không-khớp")
    app.history_tab.refresh()
    assert app.history_tab.tree.get_children() == ()

    app.queue_tab.remove_finished()
    assert app.queue_tab.tree.get_children() == ()

    app.close()


def test_app_kind_switch_changes_options(tk_root, history):
    from youtube_vault.gui import App

    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.format_options.kind_var.set("audio")
    app.input_panel.format_options.on_kind_change()
    assert "mp3" in app.input_panel.format_options.option_combo.cget("values")
    assert str(app.input_panel.format_options.res_button.cget("state")) == "disabled"  # not applicable to audio
    app.input_panel.format_options.kind_var.set("video")
    app.input_panel.format_options.on_kind_change()
    assert "1080p" in app.input_panel.format_options.option_combo.cget("values")
    assert str(app.input_panel.format_options.res_button.cget("state")) == "normal"
    app.close()


def test_app_mp3_button_adds_audio_mp3_even_in_video_mode(tk_root, monkeypatch, tmp_path, history):
    from youtube_vault.gui import App

    calls: list[dict] = []

    def fake_audio(url, **kwargs):
        calls.append({"url": url, **kwargs})
        return []

    def fail_video(url, **kwargs):  # must not be called
        raise AssertionError("không được tải video")

    monkeypatch.setattr(downloader, "download_audio", fake_audio)
    monkeypatch.setattr(downloader, "download_video", fail_video)
    queue = DownloadQueue(history=history, retry_delays=(0,))
    app = App(tk_root, history=history, download_queue=queue, check_ffmpeg=False)
    assert app.input_panel.format_options.kind_var.get() == "video"
    app.input_panel.format_options.audio_var.set("m4a")  # the "Tải MP3" button ignores the selected format
    app.input_panel.format_options.bitrate_var.set("192 kbps")
    app.input_panel.format_options.embed_var.set(False)
    app.input_panel.url_text.insert("1.0", "https://youtu.be/abc\n")
    app.input_panel.out_var.set(str(tmp_path))

    items = app.input_panel.add_mp3_from_input()
    assert len(items) == 1
    item = items[0]
    assert (item.kind, item.audio_format, item.audio_quality) == ("audio", "mp3", "192")
    assert item.embed_metadata is False
    _pump(tk_root, lambda: len(calls) == 1)
    assert calls[0]["fmt"] == "mp3"
    assert calls[0]["audio_quality"] == "192"
    assert calls[0]["embed_metadata"] is False
    app.close()


def test_app_bitrate_disabled_for_wav(tk_root, history):
    from youtube_vault.gui import App

    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.format_options.kind_var.set("audio")
    app.input_panel.format_options.on_kind_change()
    assert str(app.input_panel.format_options.bitrate_combo.cget("state")) == "readonly"
    app.input_panel.format_options.audio_var.set("wav")
    app.input_panel.format_options.update_audio_options()
    assert str(app.input_panel.format_options.bitrate_combo.cget("state")) == "disabled"
    app.input_panel.format_options.audio_var.set("mp3")
    app.input_panel.format_options.update_audio_options()
    assert str(app.input_panel.format_options.bitrate_combo.cget("state")) == "readonly"
    app.close()


def _media_1440_720() -> MediaInfo:
    return MediaInfo(
        id="x",
        title="Clip thật",
        formats=[
            FormatInfo("271", vcodec="vp9", width=2560, height=1440, format_note="1440p"),
            FormatInfo("136", vcodec="avc1", width=1280, height=720, format_note="720p",
                       filesize=10 * 1024 * 1024),
        ],
    )


def test_app_fetch_resolutions_fills_real_list(tk_root, monkeypatch, tmp_path, history):
    from youtube_vault.gui import App

    fetched = []

    def fake_get_info(url, **kw):
        fetched.append(url)
        return _media_1440_720()

    calls = []
    monkeypatch.setattr(downloader, "get_info", fake_get_info)
    monkeypatch.setattr(downloader, "download_video",
                        lambda url, **kw: calls.append(kw["quality"]) or [])
    queue = DownloadQueue(history=history, retry_delays=(0,))
    app = App(tk_root, history=history, download_queue=queue, check_ffmpeg=False)
    app.input_panel.url_text.insert("1.0", "https://youtu.be/a\nhttps://youtu.be/b\n")
    app.input_panel.out_var.set(str(tmp_path))

    app.input_panel.fetch_resolutions()
    assert str(app.input_panel.format_options.res_button.cget("state")) == "disabled"  # fetching
    _pump(tk_root, lambda: "Clip thật" in app.input_panel.res_status_var.get())

    assert fetched == ["https://youtu.be/a"]  # only the first video
    assert app.input_panel.format_options.option_combo.cget("values") == ("1440p", "720p · ~10.0 MB")
    assert app.input_panel.format_options.selected_quality() == "1440"
    assert "(video đầu tiên)" in app.input_panel.res_status_var.get()
    assert str(app.input_panel.format_options.res_button.cget("state")) == "normal"

    app.input_panel.format_options.quality_var.set("720p · ~10.0 MB")
    items = app.input_panel.add_from_input()
    _pump(tk_root, lambda: calls)
    assert [i.quality for i in items] == ["720", "720"]
    assert calls[0] == "720"
    # after adding: back to the standard list, 720 stays selected
    assert "4320p (8K)" in app.input_panel.format_options.option_combo.cget("values")
    assert app.input_panel.format_options.quality_var.get() == "720p"
    app.close()


def test_app_fetch_resolutions_error_reenables_button(tk_root, monkeypatch, history):
    from youtube_vault.gui import App

    def boom(url, **kw):
        raise DownloadFailedError("Video unavailable")

    errors = []
    monkeypatch.setattr(downloader, "get_info", boom)
    monkeypatch.setattr("tkinter.messagebox.showerror", lambda title, msg, **kw: errors.append(msg))
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.url_text.insert("1.0", "https://youtu.be/bad")

    app.input_panel.fetch_resolutions()
    _pump(tk_root, lambda: errors)
    assert "Video unavailable" in errors[0]
    assert str(app.input_panel.format_options.res_button.cget("state")) == "normal"
    assert app.input_panel.format_options.selected_quality() == "best"
    app.close()


# ------------------------------- recording --------------------------------- #
def test_format_elapsed():
    assert format_elapsed(0) == "00:00"
    assert format_elapsed(83.9) == "01:23"
    assert format_elapsed(3725) == "1:02:05"


class FakeGuiRecorder:
    def __init__(self, output_dir, fmt, audio_quality, device):
        self.args = (Path(output_dir), fmt, audio_quality, device)
        self.path = Path(output_dir) / f"Ghi âm test.{fmt}"
        self.elapsed = 0.0
        self.level = 0.0
        self.error = None
        self.stopped = False

    def start(self):
        return self.path

    def stop(self):
        self.stopped = True
        return self.path


def test_app_record_tab_start_poll_stop(tk_root, history, tmp_path):
    from youtube_vault.gui import RECORD_START_TEXT, RECORD_STOP_TEXT, App

    made: list[FakeGuiRecorder] = []

    def factory(*args):
        made.append(FakeGuiRecorder(*args))
        return made[-1]

    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False,
              recorder_factory=factory, list_devices=lambda: ["Loa A", "Tai nghe B"])
    app.input_panel.out_var.set(str(tmp_path))

    # the speaker list loads lazily when the "Ghi âm" (Record) tab opens
    app.notebook.select(app.record_tab)
    _pump(tk_root, lambda: "Tai nghe B" in app.record_tab.device_combo.cget("values"))
    app.record_tab.device_var.set("Tai nghe B")
    app.record_tab.format_var.set("m4a")
    app.record_tab.bitrate_var.set("192 kbps")

    app.record_tab.toggle_recording()
    rec = made[0]
    assert rec.args == (tmp_path, "m4a", "192", "Tai nghe B")
    assert app.record_tab.record_button.cget("text") == RECORD_STOP_TEXT
    assert app.record_tab.is_recording

    rec.elapsed, rec.level = 83.0, 0.4
    _pump(tk_root, lambda: app.record_tab.time_var.get() == "01:23")
    assert app.record_tab.level_bar["value"] == pytest.approx(40)

    app.record_tab.toggle_recording()
    _pump(tk_root, lambda: app.record_tab.recorder is None)
    assert rec.stopped
    assert app.record_tab.record_button.cget("text") == RECORD_START_TEXT
    assert app.record_tab.last_record_path == rec.path
    assert "Đã lưu (01:23)" in app.record_tab.status_var.get()
    assert str(app.record_tab.open_button.cget("state")) == "normal"
    app.close()


def test_app_default_device_is_none(tk_root, history, tmp_path):
    from youtube_vault.gui import App

    made: list[FakeGuiRecorder] = []
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False,
              recorder_factory=lambda *a: made.append(FakeGuiRecorder(*a)) or made[-1],
              list_devices=lambda: [])
    app.input_panel.out_var.set(str(tmp_path))
    app.record_tab.start_recording()
    assert made[0].args == (tmp_path, "mp3", "best", None)
    app.close()  # close() saves an active recording
    assert made[0].stopped


def test_app_device_list_error_shown(tk_root, history):
    from youtube_vault.gui import App
    from youtube_vault.recorder import RecorderUnavailableError

    def broken():
        raise RecorderUnavailableError("Không dùng được thư viện ghi âm")

    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False,
              list_devices=broken)
    app.record_tab.refresh_devices()
    _pump(tk_root, lambda: "thư viện ghi âm" in app.record_tab.device_status_var.get())
    app.close()


# ------------------------------- cookie ------------------------------------ #
def test_app_cookie_modes(tk_root, history, tmp_path):
    from youtube_vault.downloader import Cookies
    from youtube_vault.gui import COOKIES_FILE_LABEL, COOKIES_NONE_LABEL, App

    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    assert app.input_panel.cookie_picker.cookies_mode_var.get() == COOKIES_NONE_LABEL  # no default file yet
    assert app.input_panel.cookie_picker.selected_cookies() is None
    assert str(app.input_panel.cookie_picker.cookies_entry.cget("state")) == "disabled"

    cookie = tmp_path / "c.txt"
    cookie.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    app.input_panel.cookie_picker.cookies_mode_var.set(COOKIES_FILE_LABEL)
    app.input_panel.cookie_picker.on_mode_change()
    assert str(app.input_panel.cookie_picker.cookies_entry.cget("state")) == "normal"
    app.input_panel.cookie_picker.cookies_file_var.set(str(cookie))
    assert app.input_panel.cookie_picker.selected_cookies() == Cookies(file=cookie)

    app.input_panel.cookie_picker.cookies_file_var.set(str(tmp_path / "nope.txt"))
    with pytest.raises(ValueError):
        app.input_panel.cookie_picker.selected_cookies()

    app.input_panel.cookie_picker.cookies_mode_var.set("Trình duyệt: firefox")
    assert app.input_panel.cookie_picker.selected_cookies() == Cookies(browser="firefox")
    app.close()


def test_app_prefills_default_cookie_file(tk_root, history, monkeypatch, tmp_path):
    from youtube_vault import config
    from youtube_vault.downloader import Cookies
    from youtube_vault.gui import COOKIES_FILE_LABEL, App

    default = tmp_path / "default-cookies.txt"
    default.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    monkeypatch.setattr(config, "DEFAULT_COOKIES_FILE", default)
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    assert app.input_panel.cookie_picker.cookies_mode_var.get() == COOKIES_FILE_LABEL
    assert app.input_panel.cookie_picker.selected_cookies() == Cookies(file=default)
    app.close()


def test_app_adds_facebook_url_with_cookies(tk_root, history, monkeypatch, tmp_path):
    from youtube_vault.downloader import Cookies
    from youtube_vault.gui import App

    calls: list[dict] = []
    monkeypatch.setattr(downloader, "download_video",
                        lambda url, **kw: calls.append({"url": url, **kw}) or [])
    queue = DownloadQueue(history=history, retry_delays=(0,))
    app = App(tk_root, history=history, download_queue=queue, check_ffmpeg=False)
    app.input_panel.cookie_picker.cookies_mode_var.set("Trình duyệt: firefox")
    app.input_panel.url_text.insert("1.0", "https://www.facebook.com/watch/?v=123\n")
    app.input_panel.out_var.set(str(tmp_path))
    items = app.input_panel.add_from_input()
    assert items[0].cookies == Cookies(browser="firefox")
    _pump(tk_root, lambda: len(calls) == 1)
    assert calls[0]["url"] == "https://www.facebook.com/watch/?v=123"
    assert calls[0]["cookies"] == Cookies(browser="firefox")
    app.close()


def test_app_invalid_cookie_file_adds_nothing(tk_root, history, monkeypatch, tmp_path):
    from youtube_vault.gui import COOKIES_FILE_LABEL, App

    warnings: list[str] = []
    monkeypatch.setattr("tkinter.messagebox.showwarning", lambda title, msg, **kw: warnings.append(msg))
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.cookie_picker.cookies_mode_var.set(COOKIES_FILE_LABEL)
    app.input_panel.cookie_picker.cookies_file_var.set(str(tmp_path / "nope.txt"))
    app.input_panel.url_text.insert("1.0", "https://www.facebook.com/watch/?v=123\n")
    assert app.input_panel.add_from_input() == []
    assert app.queue.items() == []
    assert "Không tìm thấy file cookie" in warnings[0]
    assert "facebook.com" in app.input_panel.url_text.get("1.0", "end")  # URL kept so it can be fixed
    app.close()


def test_app_choose_cookie_file(tk_root, history, monkeypatch, tmp_path):
    from youtube_vault.gui import COOKIES_FILE_LABEL, COOKIES_NONE_LABEL, App

    chosen = [""]  # "" = the user cancelled the dialog
    monkeypatch.setattr("tkinter.filedialog.askopenfilename", lambda **kw: chosen[0])
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    picker = app.input_panel.cookie_picker
    picker._choose_file()
    assert picker.cookies_mode_var.get() == COOKIES_NONE_LABEL
    assert picker.cookies_file_var.get() == ""

    chosen[0] = str(tmp_path / "c.txt")
    picker._choose_file()
    assert picker.cookies_mode_var.get() == COOKIES_FILE_LABEL
    assert picker.cookies_file_var.get() == chosen[0]
    assert str(picker.cookies_entry.cget("state")) == "normal"
    app.close()


# ------------------------------ input panel --------------------------------- #
def test_app_choose_output_dir(tk_root, history, monkeypatch, tmp_path):
    from youtube_vault.gui import App

    chosen = [""]  # "" = the user cancelled the dialog
    monkeypatch.setattr("tkinter.filedialog.askdirectory", lambda **kw: chosen[0])
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    before = app.input_panel.output_dir()
    app.input_panel._choose_dir()
    assert app.input_panel.output_dir() == before

    chosen[0] = str(tmp_path)
    app.input_panel._choose_dir()
    assert app.input_panel.output_dir() == str(tmp_path)
    app.close()


def test_app_without_url_shows_info(tk_root, history, monkeypatch):
    from youtube_vault.gui import App

    infos: list[str] = []
    monkeypatch.setattr("tkinter.messagebox.showinfo", lambda title, msg, **kw: infos.append(msg))
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.fetch_resolutions()
    assert app.input_panel.add_from_input() == []
    assert len(infos) == 2
    assert "độ phân giải" in infos[0]
    assert "ít nhất một link" in infos[1]
    assert app.queue.items() == []
    app.close()


def test_app_invalid_lines_are_reported(tk_root, history, monkeypatch):
    from youtube_vault.gui import App

    warnings: list[str] = []
    monkeypatch.setattr("tkinter.messagebox.showwarning", lambda title, msg, **kw: warnings.append(msg))
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.url_text.insert("1.0", "not-a-url\n")
    assert app.input_panel.add_from_input() == []
    assert "not-a-url" in warnings[0]
    app.close()


def test_app_fetch_resolutions_invalid_cookie_file(tk_root, history, monkeypatch, tmp_path):
    from youtube_vault.gui import COOKIES_FILE_LABEL, App

    fetched: list[str] = []
    warnings: list[str] = []
    monkeypatch.setattr(downloader, "get_info", lambda url, **kw: fetched.append(url))
    monkeypatch.setattr("tkinter.messagebox.showwarning", lambda title, msg, **kw: warnings.append(msg))
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.cookie_picker.cookies_mode_var.set(COOKIES_FILE_LABEL)
    app.input_panel.cookie_picker.cookies_file_var.set(str(tmp_path / "nope.txt"))
    app.input_panel.url_text.insert("1.0", "https://youtu.be/a")
    app.input_panel.fetch_resolutions()
    assert "Không tìm thấy file cookie" in warnings[0]
    assert fetched == []
    assert str(app.input_panel.format_options.res_button.cget("state")) == "normal"
    app.close()


def test_app_fetch_resolutions_none_found_keeps_standard_list(tk_root, history, monkeypatch):
    from youtube_vault.gui import App

    monkeypatch.setattr(downloader, "get_info", lambda url, **kw: MediaInfo(id="x", title="Clip"))
    app = App(tk_root, history=history, download_queue=DownloadQueue(), check_ffmpeg=False)
    app.input_panel.url_text.insert("1.0", "https://youtu.be/a")
    app.input_panel.fetch_resolutions()
    _pump(tk_root, lambda: "dùng danh sách chuẩn" in app.input_panel.res_status_var.get())
    assert "4320p (8K)" in app.input_panel.format_options.option_combo.cget("values")
    assert app.input_panel.format_options.selected_quality() == "best"
    assert str(app.input_panel.format_options.res_button.cget("state")) == "normal"
    app.close()


# --------------------------------- startup ---------------------------------- #
def test_app_warns_when_ffmpeg_is_missing(tk_root, history, monkeypatch, ffmpeg_missing):
    from youtube_vault.gui import App

    warnings: list[str] = []
    monkeypatch.setattr("tkinter.messagebox.showwarning", lambda title, msg, **kw: warnings.append(msg))
    app = App(tk_root, history=history, download_queue=DownloadQueue())
    _pump(tk_root, lambda: warnings)
    assert "ffmpeg" in warnings[0]
    app.close()


def test_app_works_when_history_cannot_be_opened(tk_root, monkeypatch):
    from youtube_vault.gui import App

    def broken():
        raise OSError("ổ đĩa lỗi")

    monkeypatch.setattr("youtube_vault.gui.app.History", broken)
    app = App(tk_root, check_ffmpeg=False)
    assert app.history is None
    assert app.queue.history is None
    assert app.history_tab.info_var.get() == "Không mở được file lịch sử."
    app.close()
    app.close()  # closing twice is harmless

"""Shared fixtures: a fake yt-dlp; tests never touch the network."""

from __future__ import annotations

import gc
import shutil
from typing import Any

import pytest
import yt_dlp

from youtube_vault import config
from youtube_vault.history import History, make_archive_id


class FakeYoutubeDL:
    """Stand-in for yt_dlp.YoutubeDL: records opts, returns fake info."""

    instances: list[FakeYoutubeDL] = []
    result: dict[str, Any] | None = None
    error: Exception | None = None
    hook_events: list[dict[str, Any]] = []
    # Error raised AFTER the progress hooks ran (simulates a postprocessing failure).
    postprocess_error: Exception | None = None

    def __init__(self, opts: dict[str, Any]) -> None:
        self.opts = opts
        self.calls: list[tuple[str, bool]] = []
        self.post_processors: list[tuple[Any, str]] = []
        FakeYoutubeDL.instances.append(self)

    def __enter__(self) -> FakeYoutubeDL:
        return self

    def __exit__(self, *exc: object) -> None:
        return None

    def add_post_processor(self, pp: Any, when: str = "post_process") -> None:
        self.post_processors.append((pp, when))

    def extract_info(self, url: str, download: bool = True) -> dict[str, Any] | None:
        self.calls.append((url, download))
        if FakeYoutubeDL.error is not None:
            raise FakeYoutubeDL.error
        result = FakeYoutubeDL.result

        # Simulate download_archive: skip videos that are already in it.
        archive = self.opts.get("download_archive")
        if download and archive is not None and result:
            archive_id = make_archive_id(result)
            if archive and archive_id and archive_id in archive:
                return {**result, "requested_downloads": []}

        for event in FakeYoutubeDL.hook_events:
            for hook in self.opts.get("progress_hooks", []):
                hook(event)
        if FakeYoutubeDL.postprocess_error is not None:
            raise FakeYoutubeDL.postprocess_error

        # Simulate "after_move" postprocessors running for each downloaded file.
        if download and result:
            for req in result.get("requested_downloads") or []:
                for pp, when in self.post_processors:
                    if when == "after_move":
                        pp.run({**result, "filepath": req.get("filepath")})
        return result


@pytest.fixture(autouse=True)
def _isolated_history_db(tmp_path, monkeypatch: pytest.MonkeyPatch):
    """Tests never touch the real ~/.youtube-vault."""
    monkeypatch.setattr(config, "HISTORY_DB", tmp_path / "default-history.db")
    # Never read the user's real login cookies.
    monkeypatch.setattr(config, "DEFAULT_COOKIES_FILE", tmp_path / "default-cookies.txt")


@pytest.fixture
def history(tmp_path) -> History:
    return History(tmp_path / "history.db")


@pytest.fixture
def fake_ydl(monkeypatch: pytest.MonkeyPatch) -> type[FakeYoutubeDL]:
    FakeYoutubeDL.instances = []
    FakeYoutubeDL.result = {"id": "abc", "title": "Video", "requested_downloads": []}
    FakeYoutubeDL.error = None
    FakeYoutubeDL.hook_events = []
    FakeYoutubeDL.postprocess_error = None
    monkeypatch.setattr(yt_dlp, "YoutubeDL", FakeYoutubeDL)
    return FakeYoutubeDL


@pytest.fixture
def ffmpeg_present(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda name: f"/usr/bin/{name}")


@pytest.fixture
def ffmpeg_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda name: None)


@pytest.fixture
def tk_root():
    """A hidden Tk window; skips the test when there is no display."""
    tk = pytest.importorskip("tkinter")
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"Không có màn hình cho Tk: {exc}")
    root.withdraw()
    yield root
    try:
        root.destroy()
    except tk.TclError:
        pass
    # Free this test's Tk variables here, on the main thread. If a later test's worker thread
    # collects them instead, Tk can stall that thread ("main thread is not in main loop").
    gc.collect()

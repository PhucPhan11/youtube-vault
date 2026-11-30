"""open_folder tests: no real file manager is ever started."""

from __future__ import annotations

import os
import platform
import subprocess
from pathlib import Path

import pytest

from youtube_vault.platform_utils import open_folder


@pytest.fixture
def opened(monkeypatch) -> list:
    """Records what would be opened: a command list (Popen) or a folder (os.startfile)."""
    calls: list = []
    monkeypatch.setattr(subprocess, "Popen", calls.append)
    monkeypatch.setattr(os, "startfile", calls.append, raising=False)  # Windows only
    return calls


@pytest.fixture
def clip(tmp_path) -> Path:
    path = tmp_path / "Clip [v1].mp4"
    path.write_bytes(b"x")
    return path


def _use_system(monkeypatch, name: str) -> None:
    monkeypatch.setattr(platform, "system", lambda: name)


def test_windows_selects_the_file(monkeypatch, opened, clip):
    _use_system(monkeypatch, "Windows")
    open_folder(clip)
    assert opened == [["explorer", f"/select,{clip}"]]


def test_windows_opens_the_folder(monkeypatch, opened, clip):
    _use_system(monkeypatch, "Windows")
    open_folder(clip.parent)
    open_folder(clip, select=False)
    assert opened == [clip.parent, clip.parent]


def test_macos_selects_the_file_or_opens_the_folder(monkeypatch, opened, clip):
    _use_system(monkeypatch, "Darwin")
    open_folder(str(clip))
    open_folder(clip.parent)
    assert opened == [["open", "-R", str(clip)], ["open", str(clip.parent)]]


def test_linux_always_opens_the_folder(monkeypatch, opened, clip):
    _use_system(monkeypatch, "Linux")
    open_folder(clip)
    assert opened == [["xdg-open", str(clip.parent)]]


def test_deleted_file_opens_its_parent_folder(monkeypatch, opened, clip):
    _use_system(monkeypatch, "Windows")
    clip.unlink()
    open_folder(clip)
    assert opened == [clip.parent]


def test_missing_folder_raises(opened, tmp_path):
    with pytest.raises(FileNotFoundError, match="Không tìm thấy thư mục"):
        open_folder(tmp_path / "gone" / "clip.mp4")
    assert opened == []

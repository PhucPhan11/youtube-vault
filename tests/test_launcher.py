"""youtube-vault.cmd tests: a copy of the launcher with a fake uv; the GUI is never opened."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

LAUNCHER = Path(__file__).resolve().parents[1] / "youtube-vault.cmd"

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows launcher")


@pytest.fixture
def project(tmp_path) -> Path:
    """A folder (with a space in its name) that only contains the launcher."""
    folder = tmp_path / "my project"
    folder.mkdir()
    shutil.copy(LAUNCHER, folder)
    return folder


def _fake_uv(tmp_path: Path, exit_code: int) -> Path:
    """A uv.cmd that writes its arguments and working folder to uv.log next to it."""
    folder = tmp_path / "fake-uv"
    folder.mkdir()
    (folder / "uv.cmd").write_bytes(
        b'@echo off\r\n>"%~dp0uv.log" echo %*\r\n>>"%~dp0uv.log" echo %CD%\r\n'
        + f"exit /b {exit_code}\r\n".encode()
    )
    return folder


def _run(project: Path, *path_dirs: Path) -> subprocess.CompletedProcess[str]:
    """Run the launcher from another folder; PATH is only System32 plus ``path_dirs``."""
    system32 = Path(os.environ["SystemRoot"]) / "System32"
    env = {**os.environ, "PATH": os.pathsep.join(map(str, [*path_dirs, system32]))}
    return subprocess.run(
        # /s strips only the outer quotes, so the quoted path may contain spaces.
        f'"{system32 / "cmd.exe"}" /d /s /c ""{project / LAUNCHER.name}""',
        cwd=project.parent,
        env=env,
        stdin=subprocess.DEVNULL,  # `pause` returns immediately
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


def test_without_uv_shows_how_to_install_it(project):
    result = _run(project)
    assert result.returncode == 1
    assert "Không tìm thấy uv" in result.stdout
    assert "winget install astral-sh.uv" in result.stdout


def test_failed_setup_is_reported(project, tmp_path):
    uv = _fake_uv(tmp_path, exit_code=2)
    result = _run(project, uv)
    assert result.returncode == 1
    assert "Cài đặt thất bại" in result.stdout
    args, folder = (uv / "uv.log").read_text(encoding="utf-8").splitlines()
    assert args.strip() == "sync --frozen"
    assert Path(folder.strip()) == project


def test_missing_app_after_setup_is_reported(project, tmp_path):
    result = _run(project, _fake_uv(tmp_path, exit_code=0))
    assert result.returncode == 1
    assert "không tìm thấy .venv\\Scripts\\youtube-vault-gui.exe" in result.stdout
    assert "Cài đặt thất bại" not in result.stdout


def test_file_format_is_safe_for_cmd():
    data = LAUNCHER.read_bytes()
    assert data.startswith(b"@echo off\r\n")  # no BOM
    assert data.count(b"\n") == data.count(b"\r\n")

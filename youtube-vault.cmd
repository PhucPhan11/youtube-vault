@echo off
rem Double-click to open the GUI. If the app is not set up yet, runs "uv sync" first.
rem Keep this file UTF-8 without a BOM, with CRLF line endings, and without labels:
rem cmd.exe can misread the Vietnamese messages otherwise.
setlocal
cd /d "%~dp0"
set "APP=.venv\Scripts\youtube-vault-gui.exe"

if exist "%APP%" (
    start "" "%APP%"
    exit /b 0
)

chcp 65001 >nul
where uv >nul 2>&1
if errorlevel 1 (
    echo Không tìm thấy uv. Hãy cài uv bằng lệnh sau:
    echo.
    echo     winget install astral-sh.uv
    echo.
    echo Sau khi cài, đóng cửa sổ này rồi mở lại youtube-vault.cmd.
    pause
    exit /b 1
)

echo Đang cài đặt youtube-vault lần đầu, vui lòng chờ...
call uv sync --frozen
if errorlevel 1 (
    echo.
    echo Cài đặt thất bại. Hãy xem lỗi ở trên rồi thử lại.
    pause
    exit /b 1
)
if not exist "%APP%" (
    echo.
    echo Đã cài đặt nhưng không tìm thấy %APP%.
    pause
    exit /b 1
)

start "" "%APP%"
exit /b 0

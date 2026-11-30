"""Labels and table columns shown in the GUI (Vietnamese)."""

from __future__ import annotations

from ..config import COOKIES_BROWSERS
from ..download_queue import ItemStatus


BEST_QUALITY_LABEL = "Tốt nhất"
BEST_BITRATE_LABEL = "Tốt nhất (VBR)"
DEFAULT_DEVICE_LABEL = "Loa mặc định"
RECORD_START_TEXT = "● Bắt đầu ghi"
RECORD_STOP_TEXT = "■ Dừng & lưu"
COOKIES_NONE_LABEL = "Không dùng"
COOKIES_FILE_LABEL = "File cookies.txt"
# Label -> browser name for yt-dlp, e.g. "Trình duyệt: firefox" -> "firefox".
COOKIES_BROWSER_LABELS: dict[str, str] = {f"Trình duyệt: {b}": b for b in COOKIES_BROWSERS}


STATUS_LABELS: dict[ItemStatus, str] = {
    ItemStatus.QUEUED: "Đang chờ",
    ItemStatus.DOWNLOADING: "Đang tải",
    ItemStatus.RETRYING: "Đang thử lại",
    ItemStatus.PAUSED: "Tạm dừng",
    ItemStatus.COMPLETED: "Hoàn tất",
    ItemStatus.SKIPPED: "Đã có (bỏ qua)",
    ItemStatus.FAILED: "Lỗi",
    ItemStatus.CANCELLED: "Đã hủy",
}


QUEUE_COLUMNS = (
    ("title", "Tiêu đề", 330),
    ("kind", "Loại", 90),
    ("status", "Trạng thái", 150),
    ("progress", "Tiến độ", 80),
    ("speed", "Tốc độ", 90),
    ("eta", "Còn lại", 70),
)
HISTORY_COLUMNS = (
    ("time", "Thời gian", 140),
    ("title", "Tiêu đề", 300),
    ("kind", "Loại", 60),
    ("file", "File", 320),
)

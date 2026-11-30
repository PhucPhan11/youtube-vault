"""Turn yt-dlp error messages into readable ones with Vietnamese hints."""

from __future__ import annotations

import re

from yt_dlp.utils import DownloadCancelled, YoutubeDLError

from .. import config


_LOGIN_HINT = (
    "Gợi ý: video này có thể cần đăng nhập {site}. Xuất cookie của trình duyệt đang đăng nhập ra "
    "file cookies.txt rồi lưu vào ~/.youtube-vault/cookies.txt hoặc dùng --cookies <file> "
    "(xem README)."
)
_BROWSER_COOKIE_HINT = (
    "Gợi ý: không đọc được cookie trực tiếp từ trình duyệt (Chrome/Edge mới mã hóa cookie và khóa "
    "file khi đang mở). Hãy xuất cookie ra file cookies.txt và dùng --cookies <file>, "
    "hoặc dùng --cookies-from-browser firefox."
)
# "Login needed" signals that yt-dlp reports on many sites (Instagram, X, YouTube, Facebook...).
_LOGIN_PATTERNS = (
    "login", "log in", "logged in", "sign in", "registered users", "use --cookies",
    "cookies-from-browser", "requires authentication", "authentication required",
    "rate-limit", "rate limit", "nsfw", "age-restricted", "age restricted",
    "private video", "protected",
)
# Facebook reports missing login with vaguer messages.
_FACEBOOK_LOGIN_PATTERNS = ("cannot parse data", "not available")
_BROWSER_COOKIE_PATTERNS = (
    "dpapi", "could not copy chrome cookie database", "app-bound", "app bound",
    "failed to decrypt", "could not find", "cookie database",
)
_SITE_TAG_RE = re.compile(r"\[([a-z0-9]+)(?::[^\]]*)?\]", re.IGNORECASE)


def site_name(extractor: str) -> str:
    """Readable site name from a yt-dlp extractor name (``"twitter:amplify"`` -> ``"X (Twitter)"``)."""
    key = extractor.split(":", 1)[0].strip().lower()
    return config.SITE_NAMES.get(key, key.capitalize())


def _site_from_message(message: str) -> str | None:
    for match in _SITE_TAG_RE.finditer(message):
        key = match.group(1).lower()
        if key not in ("download", "info", "error", "generic"):
            return site_name(key)
    return None


def friendly_error(message: str) -> str:
    """Append a Vietnamese hint to common login/cookie errors (Instagram, X, Facebook, Chrome...)."""
    low = message.lower()
    if "cookie" in low and any(p in low for p in _BROWSER_COOKIE_PATTERNS):
        return f"{message}\n{_BROWSER_COOKIE_HINT}"
    site = _site_from_message(message)
    needs_login = any(p in low for p in _LOGIN_PATTERNS) or (
        "facebook" in low and any(p in low for p in _FACEBOOK_LOGIN_PATTERNS)
    )
    if needs_login and (site is not None or "facebook" in low):
        return f"{message}\n{_LOGIN_HINT.format(site=site or 'Facebook')}"
    return message


class SilentLogger:
    """Logger for yt-dlp that prints nothing. Errors still travel as exceptions and are
    shown once, in Vietnamese, by the CLI/GUI."""

    def debug(self, msg: str) -> None:
        pass

    info = warning = error = debug


def error_message(exc: YoutubeDLError) -> str:
    """yt-dlp's error message; cookie-loading errors hide the real cause in ``__context__``."""
    msg = str(exc)
    cause = exc.__context__
    if cause is not None and not isinstance(exc, DownloadCancelled) and str(cause) not in msg:
        msg = f"{msg}: {cause}" if msg else str(cause)
    return friendly_error(msg)

"""Login cookies passed to yt-dlp."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .. import config
from ..config import COOKIES_BROWSERS


@dataclass(frozen=True)
class Cookies:
    """Source of login cookies: a cookies.txt file OR a browser name."""

    file: Path | None = None
    browser: str | None = None

    @classmethod
    def resolve(
        cls, file: Path | str | None = None, browser: str | None = None
    ) -> Cookies | None:
        """Pick the cookie source: ``file``/``browser`` if given, else the default file if it exists.

        Raises ``ValueError`` if the file does not exist or the browser is not supported.
        """
        if file and browser:
            raise ValueError("Chỉ chọn một nguồn cookie: file cookies.txt hoặc trình duyệt.")
        if browser:
            name = browser.strip().lower()
            if name not in COOKIES_BROWSERS:
                raise ValueError(
                    f"Trình duyệt không được hỗ trợ: {browser!r}. "
                    f"Chọn một trong: {', '.join(COOKIES_BROWSERS)}"
                )
            return cls(browser=name)
        if file:
            path = Path(file).expanduser()
            if not path.is_file():
                raise ValueError(f"Không tìm thấy file cookie: {path}")
            return cls(file=path)
        default = Path(config.DEFAULT_COOKIES_FILE)  # read at call time so tests can redirect it
        return cls(file=default) if default.is_file() else None

    def apply(self, opts: dict[str, Any]) -> None:
        if self.file is not None:
            opts["cookiefile"] = str(self.file)
        elif self.browser is not None:
            opts["cookiesfrombrowser"] = (self.browser,)

    def describe(self) -> str:
        return f"file {self.file}" if self.file is not None else f"trình duyệt {self.browser}"

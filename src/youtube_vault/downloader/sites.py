"""List the sites yt-dlp supports (offline)."""

from __future__ import annotations

import yt_dlp


def list_supported_sites(search: str | None = None) -> list[str]:
    """Names of the sites yt-dlp supports (deduplicated by the part before ``:``), filtered by ``search``."""
    names: dict[str, str] = {}  # lower case -> display name (prefer the capitalised one: "Instagram")
    for ie in yt_dlp.extractor.gen_extractor_classes():
        name = ie.IE_NAME.split(":", 1)[0]
        key = name.lower()
        if not ie.working() or key == "generic":  # "generic" is the fallback extractor, not a site
            continue
        if key not in names or names[key] == key:
            names[key] = name
    term = (search or "").strip().lower()
    return sorted((n for k, n in names.items() if term in k), key=str.lower)

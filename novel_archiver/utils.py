from __future__ import annotations

import re
import urllib.parse
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup

from .config import SourceConfig


WINDOWS_RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def safe_filename(value: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value).strip()
    cleaned = re.sub(r"\s+", " ", cleaned).rstrip(".")
    if not cleaned:
        cleaned = "未命名"
    if cleaned.upper() in WINDOWS_RESERVED:
        cleaned = f"_{cleaned}"
    return cleaned[:180]


def normalize_key(value: str) -> str:
    return "".join(str(value).lower().split())


def absolute_url(href: str, base_url: str) -> str:
    return urllib.parse.urljoin(base_url, href)


def text_or_empty(soup: BeautifulSoup, selector: str | None) -> str:
    """Return an element's text, or an attribute when the selector ends with ::attr(name).

    Meta-driven catalogs (og:novel:status and friends) carry their value in an attribute
    rather than in text, so a status selector such as
    'meta[property="og:novel:status"]::attr(content)' must read that attribute.
    """
    if not selector:
        return ""
    attr_name = ""
    css = selector
    marker = "::attr("
    if marker in selector and selector.rstrip().endswith(")"):
        css, _, rest = selector.rpartition(marker)
        attr_name = rest[:-1].strip()
        css = css.strip()
    if not css:
        return ""
    try:
        element = soup.select_one(css)
    except Exception:
        # A malformed selector must not abort a whole source crawl.
        return ""
    if element is None:
        return ""
    if attr_name:
        return str(element.get(attr_name) or "").strip()
    return element.get_text(" ", strip=True)


def require_authorized_source(config: SourceConfig) -> None:
    if not config.authorized or not config.license_note:
        raise PermissionError(
            f"来源 {config.name} 未声明授权信息。请设置 authorized=true 并填写 license_note。"
        )

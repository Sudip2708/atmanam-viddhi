
from __future__ import annotations

import csv
import json
import re
import time
from collections import deque
from pathlib import Path
from typing import Any
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from requests import Response


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path("source_a_inventory")

REQUEST_DELAY = 0.3
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3

MAX_PAGES = 3000
MAX_DEPTH = 3

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

SOURCES = (
    {
        "author": "Sri Aurobindo",
        "root": "https://motherandsriaurobindo.in/Sri-Aurobindo/books/",
        "prefix": "/Sri-Aurobindo/books/",
    },
    {
        "author": "The Mother",
        "root": "https://motherandsriaurobindo.in/The-Mother/books/",
        "prefix": "/The-Mother/books/",
    },
)

FOREIGN_LANGUAGES = {
    "bengali",
    "french",
    "german",
    "hindi",
    "gujarati",
    "russian",
    "oriya",
    "marathi",
    "kannada",
    "sanskrit",
    "spanish",
    "tamil",
    "telugu",
    "turkish",
    "arabic",
    "portuguese",
    "greek",
}

FILE_EXTENSIONS = {
    ".pdf",
    ".epub",
    ".mobi",
    ".azw",
    ".azw3",
    ".djvu",
    ".doc",
    ".docx",
    ".rtf",
    ".txt",
    ".zip",
    ".rar",
    ".7z",
}

DOWNLOAD_WORDS = {
    "download",
    "download book",
    "download pdf",
    "pdf",
    "epub",
    "ebook",
    "e-book",
    "full book",
    "complete book",
}

SKIP_PATH_PARTS = {
    "chapter",
    "chapters",
    "reader",
    "read",
    "page",
    "pages",
    "search",
    "index",
}


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": USER_AGENT})


def request(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    stream: bool = False,
) -> Response:
    """Perform an HTTP request with a small retry policy."""

    last_error: Exception | None = None

    for attempt in range(MAX_RETRIES):
        try:
            response = SESSION.request(
                method,
                url,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
                stream=stream,
                allow_redirects=True,
            )

            response.raise_for_status()
            return response

        except requests.RequestException as exc:
            last_error = exc

            if attempt + 1 < MAX_RETRIES:
                time.sleep(1.5 * (attempt + 1))

    assert last_error is not None
    raise last_error


def get_page(url: str) -> str:
    """Download an HTML page."""

    response = request(url)

    try:
        return response.text
    finally:
        response.close()


# ---------------------------------------------------------------------------
# URL helpers
# ---------------------------------------------------------------------------

def normalize_url(url: str) -> str:
    """Remove fragments and normalize a URL."""

    url, _ = urldefrag(url)
    return url.strip()


def is_internal_book_url(url: str, prefix: str) -> bool:
    """Check whether a URL belongs to the requested book catalogue."""

    parsed = urlparse(url)

    if parsed.netloc.lower() != "motherandsriaurobindo.in":
        return False

    path = parsed.path.lower()

    if not path.startswith(prefix.lower()):
        return False

    if any(part in path.split("/") for part in FOREIGN_LANGUAGES):
        return False

    return True


def is_probably_content_page(url: str) -> bool:
    """Exclude obvious reader and chapter URLs from catalogue crawling."""

    path_parts = [
        part.lower()
        for part in urlparse(url).path.split("/")
        if part
    ]

    if any(part in SKIP_PATH_PARTS for part in path_parts):
        return False

    # Reader pages often end with a numeric chapter or page identifier.
    if path_parts and path_parts[-1].isdigit():
        return False

    return True


# ---------------------------------------------------------------------------
# HTML extraction
# ---------------------------------------------------------------------------

def extract_title(soup: BeautifulSoup, fallback: str) -> str:
    """Extract a useful page title."""

    for selector in ("h1", "main h2", "article h2"):
        element = soup.select_one(selector)

        if element:
            title = element.get_text(" ", strip=True)

            if title:
                return title

    if soup.title:
        title = soup.title.get_text(" ", strip=True)

        if title:
            return title

    return fallback


def extract_author(soup: BeautifulSoup, fallback: str) -> str:
    """Extract author metadata when available."""

    for element in soup.select(
        '[rel="author"], [itemprop="author"], .author'
    ):
        value = element.get_text(" ", strip=True)

        if value:
            return value

    return fallback


def get_anchor_text(anchor: Any) -> str:
    """Return readable anchor text."""

    return anchor.get_text(" ", strip=True)


def get_candidate_url(anchor: Any, page_url: str) -> str | None:
    """Return an absolute URL from an anchor."""

    href = anchor.get("href")

    if not href:
        return None

    href = href.strip()

    if not href or href.startswith(("javascript:", "mailto:", "tel:")):
        return None

    return normalize_url(urljoin(page_url, href))


def looks_like_download(anchor: Any, url: str) -> bool:
    """Check whether an anchor is a plausible download link."""

    parsed = urlparse(url)
    suffix = Path(parsed.path.lower()).suffix

    if suffix in FILE_EXTENSIONS:
        return True

    text = get_anchor_text(anchor).lower()
    title = str(anchor.get("title", "")).lower()
    download_attr = anchor.has_attr("download")

    combined = f"{text} {title} {parsed.path.lower()}"

    if download_attr:
        return True

    if any(word in combined for word in DOWNLOAD_WORDS):
        return True

    # Some PHP download endpoints have no file extension.
    if parsed.path.lower().endswith(".php") and parsed.query:
        return True

    return False


# ---------------------------------------------------------------------------
# Download verification
# ---------------------------------------------------------------------------

def detect_format(
    content_type: str,
    content_disposition: str,
    first_bytes: bytes,
    url: str,
) -> str | None:
    """Determine the actual file format from response metadata and bytes."""

    content_type = content_type.lower()
    content_disposition = content_disposition.lower()
    path = urlparse(url).path.lower()

    if first_bytes.startswith(b"%PDF-"):
        return "pdf"

    if first_bytes.startswith(b"PK\x03\x04"):
        if ".epub" in content_disposition or path.endswith(".epub"):
            return "epub"

        return "zip"

    if first_bytes.startswith(b"Rar!"):
        return "rar"

    if first_bytes.startswith(b"7z\xbc\xaf\x27\x1c"):
        return "7z"

    if "application/pdf" in content_type:
        return "pdf"

    if "epub" in content_type:
        return "epub"

    if "msword" in content_type:
        return "doc"

    if "wordprocessingml" in content_type:
        return "docx"

    if "djvu" in content_type:
        return "djvu"

    if "text/plain" in content_type:
        return "txt"

    if "application/rtf" in content_type:
        return "rtf"

    return None


def verify_download(url: str) -> dict[str, Any] | None:
    """Verify that a URL really returns a downloadable file."""

    response = request(
        url,
        headers={"Range": "bytes=0-1023"},
        stream=True,
    )

    try:
        first_bytes = next(response.iter_content(chunk_size=1024), b"")

        content_type = response.headers.get("Content-Type", "")
        content_disposition = response.headers.get(
            "Content-Disposition", ""
        )

        file_format = detect_format(
            content_type,
            content_disposition,
            first_bytes,
            response.url,
        )

        if file_format is None:
            return None

        return {
            "download_url": response.url,
            "format": file_format,
            "content_type": content_type,
            "content_disposition": content_disposition,
            "status_code": response.status_code,
        }

    finally:
        response.close()


# ---------------------------------------------------------------------------
# Persistent output
# ---------------------------------------------------------------------------

def save_json(path: Path, data: list[dict[str, Any]]) -> None:
    """Save JSON atomically."""

    temporary_path = path.with_suffix(path.suffix + ".tmp")

    temporary_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    temporary_path.replace(path)


def save_csv(
    path: Path,
    data: list[dict[str, Any]],
    fields: tuple[str, ...],
) -> None:
    """Save CSV atomically."""

    temporary_path = path.with_suffix(path.suffix + ".tmp")

    with temporary_path.open(
        "w",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore",
        )

        writer.writeheader()
        writer.writerows(data)

    temporary_path.replace(path)


def save_results(
    book_pages: list[dict[str, Any]],
    downloads: list[dict[str, Any]],
    errors: list[dict[str, Any]],
) -> None:
    """Persist all current results."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    save_csv(
        OUTPUT_DIR / "book_pages.csv",
        book_pages,
        (
            "author",
            "title",
            "page_url",
        ),
    )

    save_csv(
        OUTPUT_DIR / "downloads.csv",
        downloads,
        (
            "author",
            "book_title",
            "book_page",
            "link_text",
            "download_url",
            "format",
            "content_type",
            "content_disposition",
            "status_code",
        ),
    )

    save_json(OUTPUT_DIR / "downloads.json", downloads)
    save_json(OUTPUT_DIR / "errors.json", errors)


# ---------------------------------------------------------------------------
# Crawler
# ---------------------------------------------------------------------------

def crawl_source(
    source: dict[str, str],
    book_pages: list[dict[str, Any]],
    downloads: list[dict[str, Any]],
    errors: list[dict[str, Any]],
    seen_pages: set[str],
    seen_downloads: set[str],
) -> None:
    """Crawl one book catalogue and inspect its book pages."""

    author = source["author"]
    root = source["root"]
    prefix = source["prefix"]

    queue = deque([(root, 0)])

    while queue and len(seen_pages) < MAX_PAGES:
        page_url, depth = queue.popleft()
        page_url = normalize_url(page_url)

        if page_url in seen_pages:
            continue

        if not is_internal_book_url(page_url, prefix):
            continue

        seen_pages.add(page_url)

        print(
            f"[{len(seen_pages):4}] "
            f"{author}: {page_url}",
            flush=True,
        )

        try:
            html = get_page(page_url)

        except requests.RequestException as exc:
            errors.append({
                "stage": "page",
                "author": author,
                "url": page_url,
                "error": str(exc),
            })

            save_results(book_pages, downloads, errors)
            continue

        soup = BeautifulSoup(html, "html.parser")

        title = extract_title(soup, page_url)
        page_author = extract_author(soup, author)

        book_pages.append({
            "author": page_author,
            "title": title,
            "page_url": page_url,
        })

        for anchor in soup.find_all("a", href=True):
            target_url = get_candidate_url(anchor, page_url)

            if not target_url:
                continue

            if looks_like_download(anchor, target_url):
                if target_url in seen_downloads:
                    continue

                seen_downloads.add(target_url)

                link_text = get_anchor_text(anchor)

                print(
                    f"    Checking file: {link_text or target_url}",
                    flush=True,
                )

                try:
                    verified = verify_download(target_url)

                    if verified is not None:
                        downloads.append({
                            "author": page_author,
                            "book_title": title,
                            "book_page": page_url,
                            "link_text": link_text,
                            **verified,
                        })

                        print(
                            f"    FOUND: {verified['format']} "
                            f"{verified['download_url']}",
                            flush=True,
                        )

                except requests.RequestException as exc:
                    errors.append({
                        "stage": "download",
                        "author": author,
                        "book_title": title,
                        "book_page": page_url,
                        "url": target_url,
                        "error": str(exc),
                    })

                save_results(book_pages, downloads, errors)
                time.sleep(REQUEST_DELAY)
                continue

            # Follow only catalogue/book pages, not chapter readers.
            if depth < MAX_DEPTH and is_probably_content_page(target_url):
                if is_internal_book_url(target_url, prefix):
                    if target_url not in seen_pages:
                        queue.append((target_url, depth + 1))

        save_results(book_pages, downloads, errors)
        time.sleep(REQUEST_DELAY)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    book_pages: list[dict[str, Any]] = []
    downloads: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    seen_pages: set[str] = set()
    seen_downloads: set[str] = set()

    print("Starting Source A download-link inventory")
    print(f"Output directory: {OUTPUT_DIR.resolve()}")
    print()

    for source in SOURCES:
        print("=" * 80)
        print(f"Collection: {source['author']}")
        print("=" * 80)

        crawl_source(
            source,
            book_pages,
            downloads,
            errors,
            seen_pages,
            seen_downloads,
        )

        save_results(book_pages, downloads, errors)

    print()
    print("=" * 80)
    print("FINISHED")
    print("=" * 80)
    print(f"Pages checked: {len(seen_pages)}")
    print(f"Book pages found: {len(book_pages)}")
    print(f"Verified download links: {len(downloads)}")
    print(f"Errors: {len(errors)}")
    print(f"Output: {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()

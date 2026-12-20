
from __future__ import annotations

import csv
import json
import re
import time
from collections import deque
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path("source_a_inventory")

MAX_PAGES = 2000
REQUEST_DELAY = 0.25
TIMEOUT = 25

START_URLS = (
    (
        "Sri Aurobindo",
        "https://motherandsriaurobindo.in/Sri-Aurobindo/books/",
    ),
    (
        "The Mother",
        "https://motherandsriaurobindo.in/The-Mother/books/",
    ),
)

ALLOWED_HOST = "motherandsriaurobindo.in"

# Explicit language folders that should not enter the English catalogue.
EXCLUDED_LANGUAGE_SEGMENTS = {
    "bengali",
    "french",
    "german",
    "gujarati",
    "hindi",
    "italian",
    "russian",
    "spanish",
    "tamil",
    "telugu",
}

DOWNLOAD_EXTENSIONS = {
    ".pdf",
    ".epub",
    ".mobi",
    ".azw",
    ".azw3",
    ".doc",
    ".docx",
    ".rtf",
    ".txt",
    ".zip",
}

DOWNLOAD_WORDS = (
    "download",
    "pdf",
    "epub",
    "mobi",
    "ebook",
    "e-book",
)

HTML_CONTENT_TYPES = (
    "text/html",
    "application/xhtml+xml",
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def normalize_url(url: str) -> str:
    """Remove fragments and normalize a URL."""
    parsed = urlparse(url)

    return urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        parsed.query,
        "",
    ))


def page_key(url: str) -> str:
    """Create a page identity without query parameters."""
    parsed = urlparse(url)

    return urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path.rstrip("/"),
        "",
        "",
        "",
    ))


def is_internal_url(url: str) -> bool:
    parsed = urlparse(url)

    return (
        parsed.scheme in {"http", "https"}
        and parsed.netloc.lower() == ALLOWED_HOST
    )


def is_english_path(url: str) -> bool:
    """Exclude URLs explicitly located in known foreign-language folders."""
    segments = {
        segment.lower()
        for segment in urlparse(url).path.split("/")
        if segment
    }

    return not bool(segments & EXCLUDED_LANGUAGE_SEGMENTS)


def is_download_candidate(url: str, link_text: str) -> bool:
    """Identify links that might point directly to downloadable files."""
    path = urlparse(url).path.lower()
    suffix = Path(path).suffix.lower()

    if suffix in DOWNLOAD_EXTENSIONS:
        return True

    text = link_text.lower()

    return (
        any(word in text for word in DOWNLOAD_WORDS)
        or any(word in path for word in DOWNLOAD_WORDS)
    )


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def get_page_title(soup: BeautifulSoup) -> str:
    """Extract the most useful title available on a page."""
    for selector in ("main h1", "article h1", "h1", "main h2", "h2"):
        element = soup.select_one(selector)

        if element:
            title = clean_text(element.get_text(" ", strip=True))

            if title:
                return title

    if soup.title:
        return clean_text(soup.title.get_text(" ", strip=True))

    return ""


def get_format(url: str, content_type: str, link_text: str) -> str:
    """Determine the download format."""
    suffix = Path(urlparse(url).path).suffix.lower()

    if suffix:
        return suffix.lstrip(".")

    content_type = content_type.lower()

    if "pdf" in content_type:
        return "pdf"

    if "epub" in content_type:
        return "epub"

    if "zip" in content_type:
        return "zip"

    if "msword" in content_type:
        return "doc"

    if "wordprocessingml" in content_type:
        return "docx"

    text = link_text.lower()

    for file_format in DOWNLOAD_EXTENSIONS:
        if file_format.lstrip(".") in text:
            return file_format.lstrip(".")

    return "unknown"


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------

session = requests.Session()

session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (compatible; PersonalBookCatalog/1.0)"
    ),
})


def get_page(url: str) -> requests.Response | None:
    try:
        response = session.get(url, timeout=TIMEOUT)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "").lower()

        if not any(value in content_type for value in HTML_CONTENT_TYPES):
            return None

        return response

    except requests.RequestException as exc:
        print(f"  ERROR: {url}")
        print(f"         {exc}")
        return None


def inspect_download(
    url: str,
) -> tuple[bool, str, str]:
    """
    Verify a candidate link using a small ranged GET request.

    Returns:
        (is_download, final_url, content_type)
    """
    try:
        response = session.get(
            url,
            headers={"Range": "bytes=0-0"},
            stream=True,
            timeout=TIMEOUT,
            allow_redirects=True,
        )

        content_type = response.headers.get("Content-Type", "").lower()
        final_url = response.url

        is_download = (
            response.status_code in {200, 206}
            and not any(
                value in content_type
                for value in HTML_CONTENT_TYPES
            )
        )

        response.close()

        return is_download, final_url, content_type

    except requests.RequestException as exc:
        print(f"  DOWNLOAD CHECK ERROR: {url}")
        print(f"                       {exc}")

        return False, url, ""


# ---------------------------------------------------------------------------
# Collection
# ---------------------------------------------------------------------------

def collect_source(
    author: str,
    start_url: str,
    records: dict[str, dict],
    errors: list[dict],
) -> None:
    queue = deque([start_url])
    visited: set[str] = set()

    pages_checked = 0
    downloads_found = 0

    print()
    print("=" * 72)
    print(f"AUTHOR: {author}")
    print(f"START:  {start_url}")
    print("=" * 72)

    while queue and pages_checked < MAX_PAGES:
        current_url = queue.popleft()
        current_url = normalize_url(current_url)

        key = page_key(current_url)

        if key in visited:
            continue

        if not is_internal_url(current_url):
            continue

        if not is_english_path(current_url):
            continue

        visited.add(key)

        response = get_page(current_url)
        pages_checked += 1

        if response is None:
            errors.append({
                "author": author,
                "url": current_url,
                "error": "Page could not be retrieved as HTML.",
            })
            continue

        final_page_url = normalize_url(response.url)
        soup = BeautifulSoup(response.text, "html.parser")
        page_title = get_page_title(soup)

        print(f"[{pages_checked:04}] {page_title or final_page_url}")

        for anchor in soup.find_all("a", href=True):
            href = anchor["href"].strip()

            if not href or href.startswith(("#", "mailto:", "javascript:")):
                continue

            target_url = normalize_url(urljoin(final_page_url, href))

            if not is_internal_url(target_url):
                continue

            if not is_english_path(target_url):
                continue

            link_text = clean_text(anchor.get_text(" ", strip=True))

            # A possible direct download.
            if is_download_candidate(target_url, link_text):
                is_download, final_url, content_type = inspect_download(
                    target_url
                )

                if is_download:
                    download_format = get_format(
                        final_url,
                        content_type,
                        link_text,
                    )

                    # Use the actual download URL as the unique key.
                    record_key = normalize_url(final_url)

                    if record_key not in records:
                        records[record_key] = {
                            "author": author,
                            "title": page_title or link_text or "Unknown",
                            "link_text": link_text,
                            "format": download_format,
                            "url": final_url,
                            "source_page": final_page_url,
                            "content_type": content_type,
                        }

                        downloads_found += 1

                        print(
                            f"       + {download_format.upper():8} "
                            f"{page_title or link_text or final_url}"
                        )

            # Continue exploring internal HTML pages.
            else:
                target_key = page_key(target_url)

                if target_key not in visited:
                    queue.append(target_url)

        time.sleep(REQUEST_DELAY)

    print()
    print(f"Pages checked:    {pages_checked}")
    print(f"Downloads found:  {downloads_found}")

    if queue:
        print(
            f"WARNING: page limit reached ({MAX_PAGES}). "
            f"Some pages may remain unexplored."
        )


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def save_results(records: dict[str, dict], errors: list[dict]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    books = sorted(
        records.values(),
        key=lambda item: (
            item["author"].lower(),
            item["title"].lower(),
            item["format"],
        ),
    )

    json_path = OUTPUT_DIR / "books.json"
    csv_path = OUTPUT_DIR / "books.csv"
    errors_path = OUTPUT_DIR / "errors.json"

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(
            books,
            file,
            ensure_ascii=False,
            indent=2,
        )

    fieldnames = (
        "author",
        "title",
        "link_text",
        "format",
        "url",
        "source_page",
        "content_type",
    )

    with csv_path.open(
        "w",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books)

    with errors_path.open("w", encoding="utf-8") as file:
        json.dump(
            errors,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print()
    print("=" * 72)
    print("RESULT")
    print("=" * 72)
    print(f"Unique downloads: {len(books)}")
    print(f"Errors:           {len(errors)}")
    print()
    print(f"JSON:   {json_path}")
    print(f"CSV:    {csv_path}")
    print(f"Errors: {errors_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    records: dict[str, dict] = {}
    errors: list[dict] = []

    for author, start_url in START_URLS:
        collect_source(
            author=author,
            start_url=start_url,
            records=records,
            errors=errors,
        )

    save_results(records, errors)


if __name__ == "__main__":
    main()

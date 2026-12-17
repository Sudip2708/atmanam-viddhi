import json
import re
import time
import traceback
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CATALOG_URL = "https://motherandsriaurobindo.in/e-library/books/english/"

# The output folder is created next to this script.
OUTPUT_DIR = Path(__file__).resolve().parent / "books"

REQUEST_TIMEOUT = 45
REQUEST_DELAY = 0.8
MAX_RETRIES = 3

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

LOG_FILE = OUTPUT_DIR / "_collection_log.jsonl"
SUMMARY_FILE = OUTPUT_DIR / "_collection_summary.json"


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": USER_AGENT})


def get_soup(url: str) -> BeautifulSoup:
    last_error: Exception | None = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = SESSION.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()

            # Most pages are UTF-8. requests' guessed encoding is not always
            # reliable for this site, so use the page declaration when present.
            if response.encoding is None or response.encoding.lower() == "iso-8859-1":
                response.encoding = response.apparent_encoding or "utf-8"

            return BeautifulSoup(response.text, "html.parser")

        except Exception as error:
            last_error = error
            if attempt < MAX_RETRIES:
                time.sleep(attempt * 2)

    raise RuntimeError(f"Could not download {url}: {last_error}") from last_error


# ---------------------------------------------------------------------------
# Catalogue
# ---------------------------------------------------------------------------

def clean_author_heading(text: str) -> str:
    text = " ".join(text.split())
    # Catalogue headings commonly end with a book count, e.g. "Sri Aurobindo 87".
    return re.sub(r"\s+\(\d+\)\s*$", "", re.sub(r"\s+\d+\s*$", "", text)).strip()


def is_book_url(url: str) -> bool:
    path = urlparse(url).path.lower()
    return "/books/" in path and path.rstrip("/") != "/books"


def collect_catalogue() -> list[dict[str, str]]:
    print(f"Downloading catalogue: {CATALOG_URL}")
    soup = get_soup(CATALOG_URL)

    # Work with the document order: an author heading establishes the author
    # for the book links that follow it, until the next author heading.
    root = soup.find("main") or soup.body or soup
    books: list[dict[str, str]] = []
    current_author: str | None = None
    seen: set[tuple[str, str]] = set()

    for element in root.find_all(["h2", "h3", "h4", "a"]):
        if element.name in {"h2", "h3", "h4"}:
            heading = clean_author_heading(element.get_text(" ", strip=True))
            if heading:
                current_author = heading
            continue

        href = element.get("href")
        title = " ".join(element.get_text(" ", strip=True).split())

        if not href or not title:
            continue

        absolute_url = urljoin(CATALOG_URL, href)
        if not is_book_url(absolute_url):
            continue

        # Avoid links that are not actual book titles.
        if title.lower() in {"books", "book", "read online", "book-view", "reader-view"}:
            continue

        author = current_author or "No Person"
        key = (author.casefold(), absolute_url.rstrip("/").casefold())
        if key in seen:
            continue

        seen.add(key)
        books.append({
            "author": author,
            "catalogue_title": title,
            "url": absolute_url,
        })

    if not books:
        raise RuntimeError(
            "No book links were found in the catalogue. "
            "The website structure may have changed."
        )

    print(f"Found {len(books)} book links.")
    author_counts = Counter(book["author"] for book in books)
    print(f"Found {len(author_counts)} author groups.")

    return books


# ---------------------------------------------------------------------------
# Book page extraction
# ---------------------------------------------------------------------------

def remove_site_chrome(soup: BeautifulSoup) -> None:
    for element in list(soup.find_all([
        "script", "style", "noscript", "iframe", "svg", "form", "footer", "nav"
    ])):
        if element.parent is not None:
            element.decompose()

    unwanted_words = (
        "navbar", "navigation", "breadcrumb", "sidebar",
        "social-share", "share-buttons", "cookie",
    )

    for element in list(soup.find_all(True)):
        # Descendants of an already decomposed parent can remain in this list.
        if element.attrs is None:
            continue

        identity = " ".join([
            str(element.get("id", "")),
            " ".join(element.get("class", [])),
        ]).lower()

        if any(word in identity for word in unwanted_words):
            element.decompose()


def choose_content_element(soup: BeautifulSoup):
    candidates = []

    for selector in ("main", "article", '[role="main"]', "#content", ".content"):
        for element in soup.select(selector):
            text_length = len(element.get_text(" ", strip=True))
            if text_length > 500:
                candidates.append((text_length, element))

    if candidates:
        return max(candidates, key=lambda item: item[0])[1]

    # Fallback for pages that do not use semantic main/article elements.
    return soup.body or soup


def extract_metadata(soup: BeautifulSoup, fallback_title: str, author: str) -> dict:
    text = soup.get_text("\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    title = fallback_title
    h1 = soup.find("h1")
    if h1:
        candidate = " ".join(h1.get_text(" ", strip=True).split())
        if candidate:
            title = candidate

    subtitle = None
    if h1:
        following = h1.find_next(["p", "div", "h2", "h3"])
        if following:
            candidate = " ".join(following.get_text(" ", strip=True).split())
            if candidate and candidate.casefold() != title.casefold():
                if len(candidate) < 300:
                    subtitle = candidate

    # Metadata lines vary slightly between books. Keep only fields that can
    # be identified without guessing.
    edition = None
    publication_year = None
    pages = None
    volumes = None
    language = None

    for line in lines:
        if not publication_year:
            match = re.search(r"\b(18|19|20)\d{2}\s+Edition\b", line, re.I)
            if match:
                publication_year = int(match.group(0)[:4])

        if not pages:
            match = re.search(r"\b(\d{1,5})\s+pages?\b", line, re.I)
            if match:
                pages = int(match.group(1))

        if not volumes:
            match = re.search(r"\bVols?\.?\s*([\d,\s&-]+)", line, re.I)
            if match:
                volumes = match.group(1).strip(" ,&")

        if not edition:
            # The collection/edition name is often shown on its own line.
            if line in {"CWSA", "SABCL", "CWM", "CWTVKS"}:
                edition = line

        if not language and line.lower() in {
            "english", "english translation", "french", "hindi",
            "bengali", "sanskrit",
        }:
            language = line

    description = None
    for index, line in enumerate(lines):
        if line.casefold() in {"about", "### about"}:
            if index + 1 < len(lines):
                description = lines[index + 1]
                break
        if line.casefold() == "about":
            if index + 1 < len(lines):
                description = lines[index + 1]
                break

    return {
        "title": title,
        "author": author,
        "subtitle": subtitle,
        "description": description,
        "language": language,
        "edition": edition,
        "volumes": volumes,
        "pages": pages,
        "publication_year": publication_year,
    }


def safe_filename(name: str) -> str:
    name = re.sub(r'[<>:"/\\\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name).strip(" .")
    name = name.rstrip(".")
    return name or "Untitled"


def unique_output_stem(author_dir: Path, title: str, url: str) -> str:
    base = safe_filename(title)
    md_path = author_dir / f"{base}.md"
    json_path = author_dir / f"{base}.json"

    if not md_path.exists() and not json_path.exists():
        return base

    # If this exact source URL was already collected under this title, reuse it.
    if json_path.exists():
        try:
            old_data = json.loads(json_path.read_text(encoding="utf-8"))
            if old_data.get("source_url") == url:
                return base
        except Exception:
            pass

    slug = urlparse(url).path.rstrip("/").split("/")[-1]
    candidate = f"{base}__{safe_filename(slug)}"
    suffix = 2

    while (author_dir / f"{candidate}.md").exists() or (
        author_dir / f"{candidate}.json"
    ).exists():
        candidate = f"{base}__{safe_filename(slug)}_{suffix}"
        suffix += 1

    return candidate


def extract_book(book: dict[str, str]) -> tuple[str, dict]:
    url = book["url"]
    soup = get_soup(url)

    metadata = extract_metadata(
        soup=soup,
        fallback_title=book["catalogue_title"],
        author=book["author"],
    )

    # Remove site-wide elements but retain the book's own information,
    # contents, publisher notes, and complete text.
    remove_site_chrome(soup)
    content = choose_content_element(soup)

    markdown = markdownify(
        str(content),
        heading_style="ATX",
        bullets="-",
        strip=["img"],
    )
    markdown = markdown.replace("\r\n", "\n").replace("\r", "\n")
    markdown = re.sub(r"\n{3,}", "\n\n", markdown).strip()

    if len(markdown) < 300:
        raise RuntimeError(
            f"Extracted content is suspiciously short ({len(markdown)} characters)."
        )

    metadata.update({
        "source_url": url,
        "catalogue_title": book["catalogue_title"],
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "format": "Markdown",
        "content_characters": len(markdown),
        "content_words": len(markdown.split()),
    })

    return markdown, metadata


# ---------------------------------------------------------------------------
# Saving, logging, and restart behavior
# ---------------------------------------------------------------------------

def append_log(record: dict) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def collect_one(book: dict[str, str]) -> str:
    author_dir = OUTPUT_DIR / safe_filename(book["author"])
    author_dir.mkdir(parents=True, exist_ok=True)

    # First use the normal title. If a collision exists, the source slug is
    # appended to keep different editions/pages separate.
    stem = unique_output_stem(author_dir, book["catalogue_title"], book["url"])
    md_path = author_dir / f"{stem}.md"
    json_path = author_dir / f"{stem}.json"

    if md_path.exists() and json_path.exists():
        try:
            old_data = json.loads(json_path.read_text(encoding="utf-8"))
            if old_data.get("source_url") == book["url"]:
                return "skipped_existing"
        except Exception:
            # Incomplete or invalid metadata: try to collect this item again.
            pass

    markdown, metadata = extract_book(book)
    metadata["markdown_file"] = md_path.name
    metadata["metadata_file"] = json_path.name

    md_path.write_text(markdown + "\n", encoding="utf-8")
    json_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    return "downloaded"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    try:
        books = collect_catalogue()
    except Exception as error:
        append_log({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "catalogue_error",
            "error": str(error),
            "traceback": traceback.format_exc(),
        })
        raise

    counts = Counter()
    total = len(books)

    for index, book in enumerate(books, start=1):
        label = f'{book["author"]} / {book["catalogue_title"]}'
        print(f"[{index}/{total}] {label}")

        try:
            status = collect_one(book)
            counts[status] += 1
            print(f"    {status}")

            append_log({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": status,
                **book,
            })

        except Exception as error:
            counts["failed"] += 1
            print(f"    FAILED: {error}")

            append_log({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "failed",
                **book,
                "error": str(error),
                "traceback": traceback.format_exc(),
            })

        time.sleep(REQUEST_DELAY)

    summary = {
        "catalogue_url": CATALOG_URL,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "catalogue_books": total,
        "downloaded": counts["downloaded"],
        "skipped_existing": counts["skipped_existing"],
        "failed": counts["failed"],
        "output_directory": str(OUTPUT_DIR),
        "log_file": LOG_FILE.name,
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print("\nCollection finished.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()


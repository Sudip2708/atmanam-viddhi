
from __future__ import annotations

import csv
import json
import re
import time
from collections import deque
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup


OUTPUT_DIR = Path("source_inventory")
MAX_DEPTH = 3
MAX_PAGES_PER_SOURCE = 250
REQUEST_DELAY = 0.35
TIMEOUT = 25

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; PersonalResearchInventory/1.0)"
    )
}

# Each prefix limits crawling to the relevant catalogue.
SOURCES = (
    {
        "source": "A",
        "collection": "Sri Aurobindo",
        "url": "https://motherandsriaurobindo.in/Sri-Aurobindo/books/",
        "prefix": "https://motherandsriaurobindo.in/Sri-Aurobindo/books/",
    },
    {
        "source": "A",
        "collection": "The Mother",
        "url": "https://motherandsriaurobindo.in/The-Mother/books/",
        "prefix": "https://motherandsriaurobindo.in/The-Mother/books/",
    },
    {
        "source": "B",
        "collection": "Sri Aurobindo",
        "url": "https://www.sriaurobindoashram.org/sriaurobindo/writings.php",
        "prefix": "https://www.sriaurobindoashram.org/sriaurobindo/",
    },
    {
        "source": "B",
        "collection": "The Mother",
        "url": "https://library.sriaurobindoashram.org/mother",
        "prefix": "https://library.sriaurobindoashram.org/mother",
    },
    {
        "source": "B",
        "collection": "Sri Aurobindo online library",
        "url": "https://library.sriaurobindoashram.org/sriaurobindo",
        "prefix": "https://library.sriaurobindoashram.org/sriaurobindo",
    },
    {
        "source": "C",
        "collection": "CWSA",
        "url": "https://incarnateword.in/cwsa",
        "prefix": "https://incarnateword.in/cwsa",
    },
    {
        "source": "C",
        "collection": "SABCL",
        "url": "https://incarnateword.in/sabcl",
        "prefix": "https://incarnateword.in/sabcl",
    },
    {
        "source": "C",
        "collection": "CWM",
        "url": "https://incarnateword.in/cwm",
        "prefix": "https://incarnateword.in/cwm",
    },
    {
        "source": "C",
        "collection": "Mother's Agenda",
        "url": "https://incarnateword.in/agenda",
        "prefix": "https://incarnateword.in/agenda",
    },
)


@dataclass
class InventoryItem:
    source: str
    collection: str
    kind: str
    title: str
    url: str
    status: str
    content_type: str
    words: int
    depth: int
    language_hint: str
    note: str = ""


def normalize_url(url: str) -> str:
    """Remove fragments and normalize a URL for duplicate detection."""
    url, _ = urldefrag(url)
    return url.rstrip("/") if not urlparse(url).query else url


def is_in_scope(url: str, prefix: str) -> bool:
    """Check whether a URL belongs to the selected catalogue."""
    parsed_url = urlparse(url)
    parsed_prefix = urlparse(prefix)

    if parsed_url.netloc.lower() != parsed_prefix.netloc.lower():
        return False

    prefix_path = parsed_prefix.path.rstrip("/")
    url_path = parsed_url.path.rstrip("/")

    return url_path == prefix_path or url_path.startswith(prefix_path + "/")


def get_language_hint(text: str) -> str:
    """Detect obvious non-Latin scripts; Latin text needs manual review."""
    scripts = {
        "Bengali": r"[\u0980-\u09FF]",
        "Devanagari": r"[\u0900-\u097F]",
        "Tamil": r"[\u0B80-\u0BFF]",
        "Gujarati": r"[\u0A80-\u0AFF]",
        "Oriya": r"[\u0B00-\u0B7F]",
        "Telugu": r"[\u0C00-\u0C7F]",
        "Kannada": r"[\u0C80-\u0CFF]",
        "Arabic": r"[\u0600-\u06FF]",
        "Greek": r"[\u0370-\u03FF]",
        "Cyrillic": r"[\u0400-\u04FF]",
    }

    for name, pattern in scripts.items():
        if re.search(pattern, text):
            return f"non-English script detected: {name}"

    return "Latin script; language not verified"


def extract_title(soup: BeautifulSoup, fallback: str) -> str:
    """Get a useful page title."""
    for selector in ("h1", "main h2", "title"):
        element = soup.select_one(selector)
        if element:
            title = element.get_text(" ", strip=True)
            if title:
                return title

    return fallback


def get_page_text(soup: BeautifulSoup) -> str:
    """Extract readable text while ignoring navigation and scripts."""
    for element in soup.select(
        "script, style, nav, footer, header, noscript"
    ):
        element.decompose()

    main = soup.select_one("main, article, #content, .content")
    element = main if main else soup.body

    return element.get_text(" ", strip=True) if element else ""


def probe_file(
    session: requests.Session,
    url: str,
) -> tuple[str, str, str]:
    """Check a PDF/archive endpoint without downloading its full body."""
    try:
        response = session.get(
            url,
            headers=HEADERS,
            timeout=TIMEOUT,
            stream=True,
            allow_redirects=True,
        )

        status = str(response.status_code)
        content_type = response.headers.get("Content-Type", "")
        disposition = response.headers.get("Content-Disposition", "")
        final_url = response.url

        response.close()

        note = f"final URL: {final_url}; disposition: {disposition}"
        return status, content_type, note

    except requests.RequestException as error:
        return "ERROR", "", str(error)


def is_file_url(url: str) -> bool:
    """Recognize ordinary files and known download endpoints."""
    path = urlparse(url).path.lower()

    return (
        path.endswith((".pdf", ".zip", ".epub", ".doc", ".docx"))
        or "downloadpdf.php" in path
    )


def is_probable_content_page(url: str, prefix: str) -> bool:
    """Ignore the catalogue root itself."""
    path = urlparse(url).path.rstrip("/")
    root = urlparse(prefix).path.rstrip("/")

    return path != root


def crawl_source(
    session: requests.Session,
    config: dict[str, str],
) -> tuple[list[InventoryItem], dict]:
    """Inventory one catalogue and its linked content pages."""
    queue = deque([(config["url"], 0)])
    visited: set[str] = set()
    items: list[InventoryItem] = []

    diagnostics = {
        "source": config["source"],
        "collection": config["collection"],
        "start_url": config["url"],
        "pages_checked": 0,
        "pages_with_content": 0,
        "files_found": 0,
        "errors": [],
        "possible_javascript_catalogue": False,
    }

    while queue and diagnostics["pages_checked"] < MAX_PAGES_PER_SOURCE:
        url, depth = queue.popleft()
        url = normalize_url(url)

        if url in visited or depth > MAX_DEPTH:
            continue

        if not is_in_scope(url, config["prefix"]):
            continue

        visited.add(url)
        diagnostics["pages_checked"] += 1

        print(f"[{config['source']}] {url}")

        try:
            response = session.get(
                url,
                headers=HEADERS,
                timeout=TIMEOUT,
                allow_redirects=True,
            )
            response.raise_for_status()

        except requests.RequestException as error:
            diagnostics["errors"].append({
                "url": url,
                "error": str(error),
            })
            continue

        final_url = normalize_url(response.url)

        if not is_in_scope(final_url, config["prefix"]):
            continue

        content_type = response.headers.get("Content-Type", "")
        if "html" not in content_type.lower():
            continue

        soup = BeautifulSoup(response.content, "html.parser")
        title = extract_title(soup, final_url)
        page_text = get_page_text(soup)
        word_count = len(page_text.split())

        if depth > 0 and is_probable_content_page(
            final_url, config["prefix"]
        ):
            if word_count >= 80:
                diagnostics["pages_with_content"] += 1
                items.append(InventoryItem(
                    source=config["source"],
                    collection=config["collection"],
                    kind="online text page",
                    title=title,
                    url=final_url,
                    status=str(response.status_code),
                    content_type=content_type,
                    words=word_count,
                    depth=depth,
                    language_hint=get_language_hint(page_text),
                ))

        links = soup.find_all("a", href=True)

        for anchor in links:
            link_url = normalize_url(urljoin(final_url, anchor["href"]))
            link_title = anchor.get_text(" ", strip=True)

            if not link_title:
                link_title = anchor.get("title", "").strip()

            if not link_url.startswith(("http://", "https://")):
                continue

            if is_file_url(link_url):
                status, file_type, note = probe_file(session, link_url)

                items.append(InventoryItem(
                    source=config["source"],
                    collection=config["collection"],
                    kind="download",
                    title=link_title or link_url,
                    url=link_url,
                    status=status,
                    content_type=file_type,
                    words=0,
                    depth=depth,
                    language_hint="not applicable",
                    note=note,
                ))

                diagnostics["files_found"] += 1
                time.sleep(REQUEST_DELAY)
                continue

            if (
                depth < MAX_DEPTH
                and is_in_scope(link_url, config["prefix"])
                and link_url not in visited
            ):
                queue.append((link_url, depth + 1))

        # A page with very little readable content and few useful links
        # may be rendering its catalogue through JavaScript.
        if depth == 0 and word_count < 150 and len(links) < 15:
            diagnostics["possible_javascript_catalogue"] = True

        time.sleep(REQUEST_DELAY)

    return items, diagnostics


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)

    session = requests.Session()
    all_items: list[InventoryItem] = []
    all_diagnostics: list[dict] = []

    for config in SOURCES:
        print()
        print("=" * 75)
        print(f"Checking {config['source']} / {config['collection']}")
        print("=" * 75)

        items, diagnostics = crawl_source(session, config)
        all_items.extend(items)
        all_diagnostics.append(diagnostics)

        print(
            f"Pages: {diagnostics['pages_checked']} | "
            f"Text pages: {diagnostics['pages_with_content']} | "
            f"Files: {diagnostics['files_found']}"
        )

    # Remove duplicate entries while preserving different source records.
    unique_items = {
        (
            item.source,
            item.collection,
            item.kind,
            item.url,
        ): item
        for item in all_items
    }

    rows = [asdict(item) for item in unique_items.values()]

    csv_path = OUTPUT_DIR / "inventory.csv"
    json_path = OUTPUT_DIR / "inventory.json"
    diagnostics_path = OUTPUT_DIR / "diagnostics.json"

    if rows:
        with csv_path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    json_path.write_text(
        json.dumps(rows, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    diagnostics_path.write_text(
        json.dumps(all_diagnostics, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print()
    print("=" * 75)
    print("INVENTORY FINISHED")
    print("=" * 75)
    print(f"Unique entries: {len(rows)}")
    print(f"CSV:         {csv_path}")
    print(f"JSON:        {json_path}")
    print(f"Diagnostics: {diagnostics_path}")


if __name__ == "__main__":
    main()

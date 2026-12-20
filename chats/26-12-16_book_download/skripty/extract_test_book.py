
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup, Tag
from markdownify import markdownify


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path("test_books")

BOOK = {
    "title": "Savitri",
    "author": "Sri Aurobindo",
    "url": (
        "https://motherandsriaurobindo.in/"
        "Sri-Aurobindo/books/cwsa/savitri/"
    ),
    "language": "English",
    "edition": "CWSA",
    "volumes": [33, 34],
    "pages": 737,
    "publication_year": 1997,
    "description": "A Legend and a Symbol",
}

REQUEST_TIMEOUT = 40

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------

def download_page(url: str) -> str:
    """Download the HTML page."""

    response = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=REQUEST_TIMEOUT,
    )

    response.raise_for_status()
    response.encoding = response.apparent_encoding

    return response.text


# ---------------------------------------------------------------------------
# HTML preparation
# ---------------------------------------------------------------------------

def prepare_soup(html: str) -> BeautifulSoup:
    """Remove elements that do not belong to the book text."""

    soup = BeautifulSoup(html, "html.parser")

    for element in soup.find_all(
        [
            "script",
            "style",
            "noscript",
            "iframe",
            "svg",
            "form",
            "button",
            "input",
            "select",
            "textarea",
            "nav",
            "footer",
            "aside",
        ]
    ):
        element.decompose()

    unwanted_words = (
        "navbar",
        "navigation",
        "sidebar",
        "toolbar",
        "breadcrumb",
        "feedback",
        "search",
        "site-header",
        "site-footer",
    )

    for element in list(soup.find_all(True)):
        # An ancestor may already have decomposed this element.
        if element.attrs is None:
            continue

        attributes = [
            str(element.get("id", "")),
            " ".join(element.get("class", [])),
        ]

        identity = " ".join(attributes).lower()

        if any(word in identity for word in unwanted_words):
            element.decompose()

    return soup


# ---------------------------------------------------------------------------
# Content detection
# ---------------------------------------------------------------------------

def get_text_length(element: Tag) -> int:
    """Return the number of characters in an HTML element."""

    return len(element.get_text(" ", strip=True))


def find_content_element(soup: BeautifulSoup) -> Tag:
    """Find the most likely element containing the book text."""

    selectors = (
        "main",
        "article",
        "[itemprop='articleBody']",
        "#book-content",
        ".book-content",
        "#reader",
        ".reader",
        "#content",
        ".content",
    )

    candidates: list[tuple[int, str, Tag]] = []
    seen: set[int] = set()

    for selector in selectors:
        for element in soup.select(selector):
            identity = id(element)

            if identity in seen:
                continue

            seen.add(identity)

            length = get_text_length(element)

            if length >= 1000:
                candidates.append((length, selector, element))

    print("\nContent candidates:")

    for length, selector, _ in sorted(
        candidates,
        reverse=True,
        key=lambda item: item[0],
    ):
        print(f"  {length:>10,} characters  {selector}")

    if candidates:
        length, selector, element = max(
            candidates,
            key=lambda item: item[0],
        )

        print(f"\nSelected element: {selector}")
        print(f"Selected length:  {length:,} characters")

        return element

    # Fallback: use the largest sufficiently large DIV.
    divs = [
        element
        for element in soup.find_all("div")
        if get_text_length(element) >= 1000
    ]

    if divs:
        element = max(divs, key=get_text_length)

        print("\nSelected element: largest DIV (fallback)")
        print(f"Selected length:  {get_text_length(element):,} characters")

        return element

    raise RuntimeError(
        "Could not identify the book content in the downloaded HTML."
    )


# ---------------------------------------------------------------------------
# Markdown
# ---------------------------------------------------------------------------

def convert_to_markdown(element: Tag) -> str:
    """Convert the selected HTML content into Markdown."""

    result = markdownify(
        str(element),
        heading_style="ATX",
        bullets="-",
        strip=["img"],
    )

    result = result.replace("\r\n", "\n").replace("\r", "\n")
    result = re.sub(r"\n{3,}", "\n\n", result)

    return result.strip() + "\n"


# ---------------------------------------------------------------------------
# Metadata
# ---------------------------------------------------------------------------

def create_metadata(markdown_text: str) -> dict[str, Any]:
    """Create metadata for the extracted book."""

    return {
        **BOOK,
        "source_url": BOOK["url"],
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "format": "Markdown",
        "markdown_file": f"{BOOK['title']}.md",
        "metadata_file": f"{BOOK['title']}.json",
        "content_characters": len(markdown_text),
        "content_words": len(markdown_text.split()),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Downloading: {BOOK['title']}")
    print(f"URL: {BOOK['url']}")

    html = download_page(BOOK["url"])

    print(f"Downloaded HTML: {len(html):,} characters")

    soup = prepare_soup(html)
    content_element = find_content_element(soup)

    markdown_text = convert_to_markdown(content_element)

    if len(markdown_text) < 1000:
        raise RuntimeError(
            "Extracted text is suspiciously short. "
            "No output files were created."
        )

    metadata = create_metadata(markdown_text)

    markdown_path = OUTPUT_DIR / f"{BOOK['title']}.md"
    metadata_path = OUTPUT_DIR / f"{BOOK['title']}.json"

    markdown_path.write_text(
        markdown_text,
        encoding="utf-8",
    )

    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("FINISHED")
    print("=" * 60)

    print(f"Markdown: {markdown_path.resolve()}")
    print(f"Metadata: {metadata_path.resolve()}")
    print(f"Characters: {metadata['content_characters']:,}")
    print(f"Words: {metadata['content_words']:,}")

    print("\nMarkdown preview:")
    print("-" * 60)
    print(markdown_text[:1500])
    print("-" * 60)

    print("\nMarkdown ending:")
    print("-" * 60)
    print(markdown_text[-500:])
    print("-" * 60)


if __name__ == "__main__":
    main()

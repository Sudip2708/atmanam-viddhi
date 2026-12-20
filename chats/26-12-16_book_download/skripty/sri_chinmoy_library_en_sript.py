
from pathlib import Path
from time import sleep
from urllib.parse import urljoin, urlparse
import re

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

BASE_URL = "https://www.srichinmoylibrary.com"
BOOKS_URL = f"{BASE_URL}/allbooks"

OUTPUT_DIR = Path("../../../knihy/sri_chinmoy_library_en")
ERROR_FILE = Path("download_errors_en.txt")

REQUEST_DELAY = 0.3
TIMEOUT = 30

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; BookDownloader/1.0)"
}


# ---------------------------------------------------------------------------
# Download
# ---------------------------------------------------------------------------

def download_page(
    url: str,
    session: requests.Session,
) -> BeautifulSoup:
    """Download a page and parse its HTML as UTF-8."""

    response = session.get(
        url,
        headers=HEADERS,
        timeout=TIMEOUT,
    )
    response.raise_for_status()

    return BeautifulSoup(
        response.content,
        "html.parser",
        from_encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Book discovery
# ---------------------------------------------------------------------------

def get_books(
    session: requests.Session,
) -> list[tuple[str, str]]:
    """Get all book titles and their URLs from the English listing."""

    soup = download_page(BOOKS_URL, session)

    content = soup.find("main")

    if content is None:
        content = soup

    books = []
    seen_urls = set()

    excluded_paths = {
        "allbooks",
        "about",
        "about-the-author",
        "covers",
    }

    for link in content.find_all("a", href=True):
        title = link.get_text(" ", strip=True)
        url = urljoin(BASE_URL, link["href"])

        parsed_url = urlparse(url)
        path = parsed_url.path.strip("/")

        # Book URLs contain exactly one path segment.
        if not path or "/" in path:
            continue

        if path.lower() in excluded_paths:
            continue

        if parsed_url.netloc != urlparse(BASE_URL).netloc:
            continue

        if not title or url in seen_urls:
            continue

        seen_urls.add(url)
        books.append((title, url))

    return books


def get_print_url(
    book_url: str,
    session: requests.Session,
) -> str:
    """Find the print version URL on a book page."""

    soup = download_page(book_url, session)

    link = soup.find(
        "a",
        href=lambda href: href and "/print/" in href,
    )

    if link is None:
        raise ValueError("Print version link was not found.")

    return urljoin(BASE_URL, link["href"])


# ---------------------------------------------------------------------------
# Content extraction
# ---------------------------------------------------------------------------

def extract_book_text(
    print_url: str,
    session: requests.Session,
) -> tuple[str, str]:
    """Extract a book title and convert its content to Markdown."""

    soup = download_page(print_url, session)

    heading = soup.find("h1")

    if heading is None:
        raise ValueError("Book title was not found.")

    title = heading.get_text(" ", strip=True)

    content = soup.find("main")

    if content is None:
        content = soup.find("article")

    if content is None:
        content = soup.body

    if content is None:
        raise ValueError("Book content was not found.")

    # Remove elements that do not belong in the book text.
    for element in content.select(
        "script, style, nav, header, footer, form"
    ):
        element.decompose()

    # The title is added separately when saving the file.
    for heading in content.find_all("h1"):
        heading.decompose()

    markdown = markdownify(
        str(content),
        heading_style="ATX",
        bullets="-",
        strip=["script", "style"],
    )

    # Remove excessive empty lines.
    markdown = re.sub(r"\n{3,}", "\n\n", markdown)

    return title, markdown.strip()


# ---------------------------------------------------------------------------
# File handling
# ---------------------------------------------------------------------------

def create_filename(title: str) -> str:
    """Create a safe Markdown filename from a book title."""

    filename = re.sub(
        r'[<>:"/\\|?*\x00-\x1f]',
        "_",
        title,
    )

    filename = filename.strip(" .")

    return f"{filename}.md"


def save_book(
    title: str,
    text: str,
    url: str,
) -> Path:
    """Save a book as a UTF-8 Markdown file."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    filename = create_filename(title)
    path = OUTPUT_DIR / filename

    content = (
        f"# {title}\n\n"
        f"> Source: {url}\n\n"
        f"{text}\n"
    )

    path.write_text(
        content,
        encoding="utf-8",
    )

    return path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    """Download all available English books."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    errors = []

    with requests.Session() as session:
        books = get_books(session)

        print(f"Found {len(books)} books.")
        print()

        for index, (book_title, book_url) in enumerate(
            books,
            start=1,
        ):
            filename = create_filename(book_title)
            target = OUTPUT_DIR / filename

            if target.exists():
                print(
                    f"[{index}/{len(books)}] SKIP: {book_title}"
                )
                continue

            try:
                print(
                    f"[{index}/{len(books)}] DOWNLOAD: {book_title}"
                )

                print_url = get_print_url(
                    book_url,
                    session,
                )

                sleep(REQUEST_DELAY)

                title, text = extract_book_text(
                    print_url,
                    session,
                )

                save_book(
                    title,
                    text,
                    print_url,
                )

                print(f"    Saved: {filename}")

            except Exception as exception:
                message = (
                    f"{book_title}\n"
                    f"URL: {book_url}\n"
                    f"Error: {exception}\n"
                )

                errors.append(message)

                print(f"    ERROR: {exception}")

            sleep(REQUEST_DELAY)

    # Save errors, or remove an old error file if everything succeeded.
    if errors:
        ERROR_FILE.write_text(
            "\n".join(errors),
            encoding="utf-8",
        )

        print()
        print(f"Errors: {len(errors)}")
        print(f"Error log: {ERROR_FILE}")

    elif ERROR_FILE.exists():
        ERROR_FILE.unlink()

    print()
    print("Download finished.")


if __name__ == "__main__":
    main()

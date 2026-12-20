
from dataclasses import dataclass
from pathlib import Path
from time import sleep
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

OUTPUT_FILE = Path("source_inventory.txt")

TIMEOUT = 30
REQUEST_DELAY = 0.3
MAX_LINKS_PER_PAGE = 80

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; LibraryInventory/1.0)"
}


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class Source:
    name: str
    url: str
    description: str


SOURCES = (
    # A: Mother & Sri Aurobindo e-Library
    Source(
        "A / Sri Aurobindo / CWSA",
        "https://motherandsriaurobindo.in/Sri-Aurobindo/books/cwsa/",
        "Complete Works of Sri Aurobindo",
    ),
    Source(
        "A / Sri Aurobindo / SABCL",
        "https://motherandsriaurobindo.in/Sri-Aurobindo/books/sabcl/",
        "Sri Aurobindo Birth Centenary Library",
    ),
    Source(
        "A / Sri Aurobindo / English",
        "https://motherandsriaurobindo.in/Sri-Aurobindo/books/english/",
        "Other English works by Sri Aurobindo",
    ),
    Source(
        "A / The Mother",
        "https://motherandsriaurobindo.in/The-Mother/books/",
        "Works of The Mother",
    ),

    # B: Official Sri Aurobindo Ashram
    Source(
        "B / Sri Aurobindo",
        "https://www.sriaurobindoashram.org/sriaurobindo/writings.php",
        "Official writings and downloadable PDFs",
    ),
    Source(
        "B / The Mother",
        "https://www.sriaurobindoashram.org/mother/writings.php",
        "Official Collected Works of The Mother",
    ),

    # C: The Incarnate Word
    Source(
        "C / CWSA",
        "https://incarnateword.in/cwsa",
        "Complete Works of Sri Aurobindo",
    ),
    Source(
        "C / CWM",
        "https://incarnateword.in/cwm",
        "Collected Works of The Mother",
    ),
    Source(
        "C / Agenda",
        "https://incarnateword.in/agenda",
        "Mother's Agenda",
    ),
)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class PageResult:
    source: Source
    status: str
    title: str
    links: tuple[tuple[str, str], ...]
    pdf_links: tuple[tuple[str, str], ...]
    archive_links: tuple[tuple[str, str], ...]
    internal_count: int
    external_count: int


# ---------------------------------------------------------------------------
# Download and parsing
# ---------------------------------------------------------------------------

def download_page(
    url: str,
    session: requests.Session,
) -> tuple[BeautifulSoup, str]:
    """Download a page and return its parsed HTML and final URL."""

    response = session.get(
        url,
        headers=HEADERS,
        timeout=TIMEOUT,
    )
    response.raise_for_status()

    soup = BeautifulSoup(
        response.content,
        "html.parser",
        from_encoding="utf-8",
    )

    return soup, response.url


def get_page_title(soup: BeautifulSoup) -> str:
    """Get the page title."""

    heading = soup.find("h1")

    if heading is not None:
        return heading.get_text(" ", strip=True)

    if soup.title is not None:
        return soup.title.get_text(" ", strip=True)

    return "(No title found)"


def is_internal_url(url: str, domain: str) -> bool:
    """Check whether a URL belongs to the source domain."""

    return urlparse(url).netloc.lower() == domain.lower()


def get_page_links(
    soup: BeautifulSoup,
    base_url: str,
) -> tuple[
    list[tuple[str, str]],
    list[tuple[str, str]],
    list[tuple[str, str]],
]:
    """Collect internal, PDF and archive links."""

    domain = urlparse(base_url).netloc

    internal_links = []
    pdf_links = []
    archive_links = []

    seen = set()

    for link in soup.find_all("a", href=True):
        href = link["href"].strip()

        if not href or href.startswith(("mailto:", "javascript:")):
            continue

        url = urljoin(base_url, href)
        parsed = urlparse(url)

        if parsed.scheme not in {"http", "https"}:
            continue

        title = link.get_text(" ", strip=True)

        if not title:
            title = "(No link title)"

        if url in seen:
            continue

        seen.add(url)

        suffix = Path(parsed.path).suffix.lower()
        item = (title, url)

        if suffix == ".pdf":
            pdf_links.append(item)

        elif suffix in {".zip", ".7z", ".rar"}:
            archive_links.append(item)

        elif is_internal_url(url, domain):
            internal_links.append(item)

    return internal_links, pdf_links, archive_links


# ---------------------------------------------------------------------------
# Inspection
# ---------------------------------------------------------------------------

def inspect_source(
    source: Source,
    session: requests.Session,
) -> PageResult:
    """Inspect one source without downloading any books."""

    print(f"\nChecking: {source.name}")
    print(f"URL: {source.url}")

    try:
        soup, final_url = download_page(
            source.url,
            session,
        )

        title = get_page_title(soup)

        internal, pdf, archives = get_page_links(
            soup,
            final_url,
        )

        domain = urlparse(final_url).netloc

        external_count = sum(
            1
            for link in soup.find_all("a", href=True)
            if not is_internal_url(
                urljoin(final_url, link["href"]),
                domain,
            )
        )

        print(f"Page: {title}")
        print(f"Internal links: {len(internal)}")
        print(f"External links: {external_count}")
        print(f"PDF links: {len(pdf)}")
        print(f"Archive links: {len(archives)}")

        return PageResult(
            source=source,
            status="OK",
            title=title,
            links=tuple(internal),
            pdf_links=tuple(pdf),
            archive_links=tuple(archives),
            internal_count=len(internal),
            external_count=external_count,
        )

    except requests.RequestException as exception:
        print(f"REQUEST ERROR: {exception}")

    except Exception as exception:
        print(f"ERROR: {exception}")

    return PageResult(
        source=source,
        status="ERROR",
        title="",
        links=(),
        pdf_links=(),
        archive_links=(),
        internal_count=0,
        external_count=0,
    )


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def format_result(result: PageResult) -> list[str]:
    """Format one source result."""

    lines = [
        "",
        "=" * 78,
        result.source.name,
        "=" * 78,
        f"Description: {result.source.description}",
        f"URL: {result.source.url}",
        f"Status: {result.status}",
    ]

    if result.status != "OK":
        return lines

    lines.extend([
        f"Page title: {result.title}",
        f"Internal links: {result.internal_count}",
        f"External links: {result.external_count}",
        f"PDF links: {len(result.pdf_links)}",
        f"Archive links: {len(result.archive_links)}",
    ])

    if result.pdf_links:
        lines.extend(["", "PDF FILES:"])

        for title, url in result.pdf_links:
            lines.append(f"  {title}")
            lines.append(f"    {url}")

    if result.archive_links:
        lines.extend(["", "ARCHIVES:"])

        for title, url in result.archive_links:
            lines.append(f"  {title}")
            lines.append(f"    {url}")

    if result.links:
        lines.extend([
            "",
            f"INTERNAL LINKS (first {MAX_LINKS_PER_PAGE}):",
        ])

        for title, url in result.links[:MAX_LINKS_PER_PAGE]:
            lines.append(f"  {title}")
            lines.append(f"    {url}")

        remaining = len(result.links) - MAX_LINKS_PER_PAGE

        if remaining > 0:
            lines.append(f"  ... and {remaining} more links")

    return lines


def create_report(results: list[PageResult]) -> str:
    """Create the complete inventory report."""

    lines = [
        "SRI AUROBINDO AND THE MOTHER - SOURCE INVENTORY",
        "",
        "This report was generated by a dry-run inspection.",
        "No books or PDF files were downloaded.",
        "",
    ]

    for result in results:
        lines.extend(format_result(result))

    successful = sum(
        result.status == "OK"
        for result in results
    )

    lines.extend([
        "",
        "=" * 78,
        "SUMMARY",
        "=" * 78,
        f"Sources checked: {len(results)}",
        f"Successful: {successful}",
        f"Failed: {len(results) - successful}",
        f"PDF links found: {sum(len(r.pdf_links) for r in results)}",
        f"Archive links found: {sum(len(r.archive_links) for r in results)}",
    ])

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    """Inspect all configured sources and create a report."""

    results = []

    with requests.Session() as session:
        for index, source in enumerate(SOURCES):
            if index:
                sleep(REQUEST_DELAY)

            results.append(
                inspect_source(source, session)
            )

    report = create_report(results)

    OUTPUT_FILE.write_text(
        report,
        encoding="utf-8",
    )

    print()
    print("=" * 78)
    print("INVENTORY FINISHED")
    print("=" * 78)
    print(f"Report saved to: {OUTPUT_FILE.resolve()}")
    print()
    print(report.split("SUMMARY", maxsplit=1)[-1])


if __name__ == "__main__":
    main()

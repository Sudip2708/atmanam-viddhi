from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "test_books"
OUTPUT_DIR = BASE_DIR / "clean_books"

MARKDOWN_NAME = "Savitri.md"
METADATA_NAME = "Savitri.json"

# These values describe the specific CWSA edition being processed.
BOOK_DETAILS = {
    "title": "Savitri",
    "author": "Sri Aurobindo",
    "subtitle": "A Legend and a Symbol",
    "description": (
        "Sri Aurobindo's major poetic work - "
        "the supreme revelation of His vision"
    ),
    "language": "English",
    "edition": "CWSA",
    "volumes": [33, 34],
    "pages": 737,
    "edition_year": 1997,
    "text_revision_year": 1993,
}


def read_metadata(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in: {path}")

    return data


def find_line(lines: list[str], pattern: str) -> int:
    regex = re.compile(pattern, re.IGNORECASE)

    for index, line in enumerate(lines):
        if regex.fullmatch(line.strip()):
            return index

    raise ValueError(f"Could not find required section: {pattern}")


def extract_toc(lines: list[str]) -> list[str]:
    start = find_line(lines, r"Contents")
    end = find_line(lines, r"\[Feedback\]\([^)]+\)")

    if end <= start:
        raise ValueError("The table of contents has an invalid range.")

    toc = lines[start + 1:end]

    while toc and not toc[0].strip():
        toc.pop(0)

    while toc and not toc[-1].strip():
        toc.pop()

    if not toc:
        raise ValueError("The table of contents is empty.")

    return toc


def extract_book_body(lines: list[str]) -> list[str]:
    start = find_line(lines, r"\*\*VOLUMES 33 and 34\*\*")
    body = lines[start:]

    if len(body) < 20:
        raise ValueError("The extracted book body looks unexpectedly short.")

    return body


def remove_page_headers(lines: list[str]) -> tuple[list[str], int]:
    """Remove only recognizable running page headers, not ordinary text."""

    patterns = (
        re.compile(r"^\d+\s*Savitri$", re.IGNORECASE),
        re.compile(r"^Savitri\s*\d+$", re.IGNORECASE),
        re.compile(r"^Note on the Text\s*\d+$", re.IGNORECASE),
    )

    cleaned: list[str] = []
    removed = 0

    for line in lines:
        if any(pattern.fullmatch(line.strip()) for pattern in patterns):
            removed += 1
            continue

        cleaned.append(line)

    return cleaned, removed


def normalize_blank_lines(lines: list[str]) -> list[str]:
    """Collapse excessive blank lines while preserving Markdown hard breaks."""

    result: list[str] = []
    blank_count = 0

    for line in lines:
        if not line.strip():
            blank_count += 1
            if blank_count <= 2:
                result.append("")
            continue

        blank_count = 0
        # Two trailing spaces are Markdown's explicit line break.
        if line.endswith("  "):
            result.append(line.rstrip() + "  ")
        else:
            result.append(line.rstrip())

    while result and not result[0]:
        result.pop(0)

    while result and not result[-1]:
        result.pop()

    return result


def build_markdown(
    source_lines: list[str],
    metadata: dict[str, Any],
) -> tuple[str, int, int]:
    toc = extract_toc(source_lines)
    body = extract_book_body(source_lines)

    body, removed_headers = remove_page_headers(body)

    toc = normalize_blank_lines(toc)
    body = normalize_blank_lines(body)

    title = BOOK_DETAILS["title"]
    author = BOOK_DETAILS["author"]
    subtitle = BOOK_DETAILS["subtitle"]
    source_url = metadata.get("source_url") or metadata.get("url")

    header = [
        f"# {title}",
        "",
        f"*{subtitle}*",
        "",
        f"**{author}**",
        "",
        (
            f"{BOOK_DETAILS['edition']} · "
            f"Vols. {', '.join(map(str, BOOK_DETAILS['volumes']))} · "
            f"{BOOK_DETAILS['pages']} pages · "
            f"{BOOK_DETAILS['edition_year']} edition"
        ),
        "",
    ]

    if source_url:
        header.extend([f"Source: [{source_url}]({source_url})", ""])

    header.extend(["## Contents", "", *toc, "", "---", "", *body])

    markdown = "\n".join(header).rstrip() + "\n"

    return markdown, removed_headers, len(toc)


def build_metadata(
    old_metadata: dict[str, Any],
    markdown: str,
    removed_headers: int,
    toc_lines: int,
) -> dict[str, Any]:
    source_url = old_metadata.get("source_url") or old_metadata.get("url")

    word_count = len(re.findall(r"\b[\w’'-]+\b", markdown, flags=re.UNICODE))

    return {
        "title": BOOK_DETAILS["title"],
        "subtitle": BOOK_DETAILS["subtitle"],
        "author": BOOK_DETAILS["author"],
        "description": BOOK_DETAILS["description"],
        "language": BOOK_DETAILS["language"],
        "edition": BOOK_DETAILS["edition"],
        "volumes": BOOK_DETAILS["volumes"],
        "pages": BOOK_DETAILS["pages"],
        "edition_year": BOOK_DETAILS["edition_year"],
        "text_revision_year": BOOK_DETAILS["text_revision_year"],
        "source_url": source_url,
        "extracted_at": old_metadata.get("extracted_at"),
        "processed_at": datetime.now(timezone.utc).isoformat(),
        "format": "Markdown",
        "markdown_file": MARKDOWN_NAME,
        "metadata_file": METADATA_NAME,
        "content_characters": len(markdown),
        "content_words": word_count,
        "processing": {
            "removed_running_page_headers": removed_headers,
            "table_of_contents_lines": toc_lines,
        },
    }


def main() -> None:
    source_markdown = INPUT_DIR / MARKDOWN_NAME
    source_metadata = INPUT_DIR / METADATA_NAME

    if not source_markdown.is_file():
        raise FileNotFoundError(f"Markdown input not found: {source_markdown}")

    if not source_metadata.is_file():
        raise FileNotFoundError(f"Metadata input not found: {source_metadata}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    old_metadata = read_metadata(source_metadata)
    source_text = source_markdown.read_text(encoding="utf-8")
    source_lines = source_text.splitlines()

    markdown, removed_headers, toc_lines = build_markdown(
        source_lines,
        old_metadata,
    )

    metadata = build_metadata(
        old_metadata,
        markdown,
        removed_headers,
        toc_lines,
    )

    output_markdown = OUTPUT_DIR / MARKDOWN_NAME
    output_metadata = OUTPUT_DIR / METADATA_NAME

    output_markdown.write_text(markdown, encoding="utf-8")
    output_metadata.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print("Savitri cleanup completed.")
    print(f"Input:  {INPUT_DIR}")
    print(f"Output: {OUTPUT_DIR}")
    print()
    print(f"Markdown characters: {metadata['content_characters']:,}")
    print(f"Markdown words:      {metadata['content_words']:,}")
    print(f"TOC lines:           {toc_lines:,}")
    print(f"Page headers removed:{removed_headers:>4}")
    print()
    print(f"Markdown: {output_markdown}")
    print(f"Metadata: {output_metadata}")


if __name__ == "__main__":
    main()

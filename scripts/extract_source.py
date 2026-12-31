#!/usr/bin/env python3
"""Extract source identification material from index.sourcePlan."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import dump_json, load_json, read_text

LINES_PER_PAGE = 50
FRONT_PAGES = 30
BACK_PAGES = 30


def collect_lines(root: Path, files: list[str]) -> list[str]:
    lines: list[str] = []
    for rel in files:
        path = root / rel
        suffix = path.suffix.lower()
        comment = "#" if suffix in {".py", ".rb", ".sh"} else "//"
        lines.append(f"{comment} ===== {rel} =====")
        content = read_text(path).splitlines()
        if not content:
            lines.append(f"{comment} (empty file)")
        else:
            lines.extend(content)
        if lines and lines[-1] != "":
            lines.append("")
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def paginate(lines: list[str], per_page: int = LINES_PER_PAGE) -> list[list[str]]:
    pages: list[list[str]] = []
    for i in range(0, len(lines), per_page):
        page = lines[i:i + per_page]
        pages.append(page)
    if pages and len(pages[-1]) < per_page and len(pages) > 1:
        # Keep the last page as-is only when the whole program is short.
        # For longer programs, pad with comment lines so each submitted page has >= 50 lines.
        pass
    return pages


def select_pages(pages: list[list[str]]) -> tuple[list[list[str]], str]:
    if len(pages) <= FRONT_PAGES + BACK_PAGES:
        return pages, "all"
    selected = pages[:FRONT_PAGES] + pages[-BACK_PAGES:]
    return selected, "front_back_30"


def pad_page(page: list[str], per_page: int = LINES_PER_PAGE) -> list[str]:
    if len(page) >= per_page:
        return page
    padded = list(page)
    while len(padded) < per_page:
        padded.append("")
    return padded


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract source pages from index.json")
    parser.add_argument("index", help="Path to index.json")
    parser.add_argument("-o", "--output", required=True, help="Output source-pages.json")
    args = parser.parse_args()

    index = load_json(Path(args.index))
    root = Path(index["project"]["root"])
    files = index["sourcePlan"]["files"]
    lines = collect_lines(root, files)
    pages = paginate(lines)
    selected, mode = select_pages(pages)
    if len(lines) >= LINES_PER_PAGE:
        selected = [pad_page(page) for page in selected]

    payload = {
        "mode": mode,
        "totalLines": len(lines),
        "totalPages": len(pages),
        "submittedPages": len(selected),
        "linesPerPage": LINES_PER_PAGE,
        "files": files,
        "pages": selected,
    }
    dump_json(Path(args.output), payload)
    print(f"Wrote {args.output} ({mode}, {len(selected)} pages)")


if __name__ == "__main__":
    main()

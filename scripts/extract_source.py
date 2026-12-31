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
        nonempty = [line.rstrip() for line in content if line.strip()]
        if not nonempty:
            lines.append(f"{comment} (empty file)")
        else:
            lines.extend(nonempty)
    return lines


def visual_rows(line: str, width: int = 86) -> int:
    rows = 1
    used = 0
    for ch in line.expandtabs(4):
        used += 2 if ord(ch) > 127 else 1
        if used > width:
            rows += 1
            used = 2 if ord(ch) > 127 else 1
    return rows


def page_rows(page: list[str]) -> int:
    return sum(visual_rows(line) for line in page)


def paginate(lines: list[str], per_page: int = LINES_PER_PAGE) -> list[list[str]]:
    pages: list[list[str]] = []
    current: list[str] = []
    used = 0
    for line in lines:
        need = visual_rows(line)
        if current and used + need > per_page:
            pages.append(current)
            current = []
            used = 0
        current.append(line)
        used += need
    if current:
        pages.append(current)
    return pages


def take_tail(lines: list[str], per_page: int = LINES_PER_PAGE) -> list[str]:
    tail: list[str] = []
    used = 0
    for line in reversed(lines):
        need = visual_rows(line)
        if tail and used + need > per_page:
            break
        tail.append(line)
        used += need
        if used >= per_page:
            break
    tail.reverse()
    return tail


def select_pages(pages: list[list[str]], lines: list[str]) -> tuple[list[list[str]], str]:
    if len(pages) <= FRONT_PAGES + BACK_PAGES:
        selected = [list(page) for page in pages]
        mode = "all"
    else:
        selected = [list(page) for page in pages[:FRONT_PAGES] + pages[-BACK_PAGES:]]
        mode = "front_back_30"
    if selected and page_rows(selected[-1]) < LINES_PER_PAGE and page_rows(lines) >= LINES_PER_PAGE:
        selected[-1] = take_tail(lines)
    return selected, mode


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract source pages from index.json")
    parser.add_argument("index", help="Path to index.json")
    parser.add_argument("-o", "--output", required=True, help="Output source-pages.json")
    args = parser.parse_args()

    index = load_json(Path(args.index))
    root = Path(index["project"]["root"])
    files = index["sourcePlan"]["files"]
    lines = collect_lines(root, files)
    if any(not line.strip() for line in lines):
        raise SystemExit("源程序抽取结果含空行")
    pages = paginate(lines)
    selected, mode = select_pages(pages, lines)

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
    print(f"Wrote {args.output} ({mode}, {len(selected)} pages, {len(lines)} lines)")


if __name__ == "__main__":
    main()

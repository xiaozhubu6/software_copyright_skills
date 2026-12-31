#!/usr/bin/env python3
"""Render source identification Word document from extracted pages."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx.enum.text import WD_LINE_SPACING
from docx.shared import Pt, Twips

from common import load_json
from docx_style import configure_header, new_document, set_run_font


def render(index: dict, pages_payload: dict, output: Path) -> None:
    software = index["software"]
    doc = new_document()
    section = doc.sections[0]
    configure_header(section, software["fullName"], software["version"])

    # Fit at least 50 code lines on an A4 page with the template margins.
    for page_index, page in enumerate(pages_payload["pages"]):
        for line in page:
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            paragraph.paragraph_format.line_spacing = Pt(12)
            run = paragraph.add_run(line if line else " ")
            set_run_font(run, "宋体", "Courier New", 9)
        if page_index != len(pages_payload["pages"]) - 1:
            doc.add_page_break()

    # Keep template page size if needed.
    section.page_width = Twips(11906)
    section.page_height = Twips(16838)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output))


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 源程序 Word")
    parser.add_argument("index")
    parser.add_argument("pages")
    parser.add_argument("-o", "--output", required=True)
    args = parser.parse_args()
    render(load_json(Path(args.index)), load_json(Path(args.pages)), Path(args.output))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()

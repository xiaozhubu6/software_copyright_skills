#!/usr/bin/env python3
"""Fill the user's source template.docx with extracted source pages."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Twips

from common import load_json, software_header
from docx_style import set_run_font, source_template_path


def replace_header_name(doc: Document, header_text: str) -> None:
    replaced = False
    for section in doc.sections:
        header = section.header
        for node in header._element.iter(qn("w:t")):
            if node.text and "【软件名】" in node.text:
                node.text = header_text
                replaced = True
    if not replaced:
        raise SystemExit("源程序模板页眉中未找到【软件名】V1.0")


def clear_body(doc: Document) -> None:
    body = doc.element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def add_code_line(doc: Document, line: str, page_break: bool = False):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Twips(274)
    run = paragraph.add_run(line)
    set_run_font(run, "宋体", "Times New Roman", 9)
    if page_break:
        break_run = paragraph.add_run()
        br = OxmlElement("w:br")
        br.set(qn("w:type"), "page")
        break_run._r.append(br)
    return paragraph


def render(index: dict, pages_payload: dict, output: Path) -> None:
    template = source_template_path()
    software = index["software"]
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(template, output)

    doc = Document(str(output))
    replace_header_name(doc, software_header(software["fullName"], software["version"]))
    clear_body(doc)

    pages = pages_payload["pages"]
    for page_index, page in enumerate(pages):
        if not page:
            raise SystemExit("源程序页不能为空")
        for line_index, line in enumerate(page):
            if not str(line).strip():
                raise SystemExit("源程序页中不允许出现空行")
            is_last_line = line_index == len(page) - 1
            add_code_line(doc, line, page_break=is_last_line and page_index != len(pages) - 1)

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

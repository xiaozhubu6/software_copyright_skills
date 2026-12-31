#!/usr/bin/env python3
"""Word formatting helpers that follow the user's 软著 templates."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, Twips

from common import SKILL_ROOT, software_header


def set_run_font(run, east_asia: str, ascii_font: str, size_pt: float, bold: bool = False) -> None:
    run.bold = bold
    run.font.size = Pt(size_pt)
    run.font.name = ascii_font
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), east_asia)
    rfonts.set(qn("w:cs"), ascii_font)


def set_paragraph_bottom_border(paragraph) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    existing = ppr.find(qn("w:pBdr"))
    if existing is not None:
        ppr.remove(existing)
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    borders.append(bottom)
    ppr.append(borders)


def add_page_number(paragraph) -> None:
    run1 = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run1._r.append(fld_begin)

    run2 = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE  \\* MERGEFORMAT "
    run2._r.append(instr)

    run3 = paragraph.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run3._r.append(fld_sep)

    run4 = paragraph.add_run("1")
    set_run_font(run4, "宋体", "Times New Roman", 9)

    run5 = paragraph.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run5._r.append(fld_end)


def configure_header(section, full_name: str, version: str) -> None:
    header = section.header
    header.is_linked_to_previous = False
    paragraph = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
    paragraph.clear()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title = paragraph.add_run(software_header(full_name, version))
    set_run_font(title, "宋体", "Times New Roman", 9)
    paragraph.add_run("          ")
    add_page_number(paragraph)
    for extra in header.paragraphs[1:]:
        extra.clear()


def apply_a4(section) -> None:
    section.page_width = Twips(11906)
    section.page_height = Twips(16838)
    section.top_margin = Twips(1440)
    section.bottom_margin = Twips(1440)
    section.left_margin = Twips(1800)
    section.right_margin = Twips(1800)
    section.header_distance = Twips(851)


def new_document() -> Document:
    doc = Document()
    apply_a4(doc.sections[0])
    return doc


def add_paragraph(doc, text: str, *, size=12, bold=False, align="left", first_line=False, space_after=6, east_asia="宋体"):
    paragraph = doc.add_paragraph()
    if align == "center":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "both":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == "right":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    else:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fmt = paragraph.paragraph_format
    fmt.space_after = Pt(space_after)
    fmt.space_before = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(20 if size <= 12 else 24)
    if first_line:
        fmt.first_line_indent = Cm(0.74)
    run = paragraph.add_run(text)
    set_run_font(run, east_asia, "Times New Roman", size, bold=bold)
    return paragraph


def add_heading_cn(doc, text: str, level: int = 1):
    size = 16 if level == 1 else 14 if level == 2 else 12
    return add_paragraph(doc, text, size=size, bold=True, space_after=8)


def add_picture_or_placeholder(doc, image_path: Path | None, caption: str) -> None:
    if image_path and image_path.exists():
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run()
        run.add_picture(str(image_path), width=Cm(14.5))
    else:
        add_paragraph(doc, f"【待补截图：{caption}】", size=12, align="center", space_after=4)
    add_paragraph(doc, caption, size=10.5, align="center", space_after=10)


def source_template_path() -> Path:
    candidates = [
        SKILL_ROOT / "template.docx",
        SKILL_ROOT / "templates" / "original" / "source.docx",
        SKILL_ROOT / "templates" / "source.docx",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("缺少源程序模板 template.docx")


def manual_template_doc_path() -> Path:
    candidates = [
        SKILL_ROOT / "说明书-模板.doc",
        SKILL_ROOT / "templates" / "original" / "manual.doc",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("缺少说明书模板 说明书-模板.doc")

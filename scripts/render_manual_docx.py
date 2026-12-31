#!/usr/bin/env python3
"""Render the 说明书 to match 说明书-模板.doc, including cover, TOC, numbering and header."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips

from common import load_json, software_header
from docx_style import (
    add_page_number,
    manual_template_doc_path,
    set_paragraph_bottom_border,
    set_run_font,
)

CHAPTER6_TITLE = "6 应用系统操作（文字、软件操作界面截图、数据图表相结合进行说明，提供完整的界面截图）"
CONTENT_WIDTH = 8640


def set_run(paragraph, text: str, *, east_asia: str, ascii_font: str, size: float, bold: bool = False):
    run = paragraph.add_run(text)
    set_run_font(run, east_asia, ascii_font, size, bold=bold)
    run.font.color.rgb = RGBColor(0, 0, 0)
    return run


def add_p(
    doc: Document,
    text: str = "",
    *,
    size: float = 12,
    bold: bool = False,
    align: str = "left",
    first_line: bool = False,
    east_asia: str = "Times New Roman",
    ascii_font: str = "Times New Roman",
    line_pt: float = 17,
    style: str | None = None,
):
    paragraph = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    if align == "center":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "both":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == "right":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    fmt.line_spacing = Pt(line_pt)
    if first_line:
        fmt.first_line_indent = Pt(24)
    if text:
        set_run(paragraph, text, east_asia=east_asia, ascii_font=ascii_font, size=size, bold=bold)
    return paragraph


def set_style_font(style, east_asia: str, ascii_font: str, size: float, bold: bool) -> None:
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = False
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.name = ascii_font
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), east_asia)
    rfonts.set(qn("w:cs"), ascii_font)


def configure_heading_styles(doc: Document) -> None:
    specs = {
        1: ("Times", "Times", 16, True),
        2: ("Times", "Times", 15, True),
        3: ("Times", "Times", 14, False),
    }
    for level, (east, ascii_font, size, bold) in specs.items():
        style = doc.styles[f"Heading {level}"]
        set_style_font(style, east, ascii_font, size, bold)
        style.paragraph_format.space_before = Pt(0)
        style.paragraph_format.space_after = Pt(0)
        style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        style.paragraph_format.line_spacing = Pt(17 if level < 3 else 14)
        style.paragraph_format.first_line_indent = Pt(0)


def apply_manual_page(section) -> None:
    section.page_width = Twips(12240)
    section.page_height = Twips(15840)
    section.top_margin = Twips(1440)
    section.bottom_margin = Twips(1440)
    section.left_margin = Twips(1800)
    section.right_margin = Twips(1800)
    section.header_distance = Twips(720)
    section.different_first_page_header_footer = False


def restart_page_number(section, start: int = 1) -> None:
    sect_pr = section._sectPr
    existing = sect_pr.find(qn("w:pgNumType"))
    if existing is not None:
        sect_pr.remove(existing)
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), str(start))
    sect_pr.append(pg_num)


def fill_header(paragraph, full_name: str | None, version: str | None, *, show_title: bool, show_page: bool) -> None:
    paragraph.clear()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    tabs = paragraph.paragraph_format.tab_stops
    tabs.add_tab_stop(Twips(CONTENT_WIDTH // 2), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Twips(CONTENT_WIDTH), WD_TAB_ALIGNMENT.RIGHT)
    if show_title and full_name:
        paragraph.add_run("\t")
        title = paragraph.add_run(software_header(full_name, version or ""))
        set_run_font(title, "Times New Roman", "Times New Roman", 10.5)
    if show_page:
        paragraph.add_run("\t")
        add_page_number(paragraph)
    set_paragraph_bottom_border(paragraph)


def configure_section_header(section, full_name: str, version: str, *, show_title: bool, show_page: bool) -> None:
    header = section.header
    header.is_linked_to_previous = False
    paragraph = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
    fill_header(paragraph, full_name, version, show_title=show_title, show_page=show_page)
    for extra in header.paragraphs[1:]:
        extra.clear()


def add_cover(doc: Document, full_name: str) -> None:
    for _ in range(3):
        add_p(doc, "", align="both", size=10.5, line_pt=19)
    add_p(doc, full_name, size=15, bold=True, align="center", east_asia="Times", ascii_font="Times", line_pt=19)
    add_p(doc, "", align="center", size=15, bold=True, line_pt=19)
    add_p(doc, "", align="center", size=15, bold=True, line_pt=19)
    add_p(doc, "", align="both", size=15, bold=True, line_pt=19)
    add_p(doc, "说", size=15, bold=True, align="center", line_pt=19)
    add_p(doc, "", align="center", size=15, bold=True, line_pt=19)
    add_p(doc, "", align="center", size=15, bold=True, line_pt=19)
    add_p(doc, "明", size=15, bold=True, align="center", line_pt=19)
    add_p(doc, "", align="center", size=15, bold=True, line_pt=19)
    add_p(doc, "", align="center", size=15, bold=True, line_pt=19)
    add_p(doc, "书", size=15, bold=True, align="center", line_pt=17)


def add_field_run(paragraph, kind: str) -> None:
    run = paragraph.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), kind)
    run._r.append(fld)


def add_toc(doc: Document, entries: list[tuple[int, str]]) -> None:
    add_p(doc, "目录", size=16, bold=True, align="center", east_asia="Times", ascii_font="Times", line_pt=19)
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    add_field_run(paragraph, "begin")
    instr_run = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r' TOC \o "1-3" \h \z \u '
    instr_run._r.append(instr)
    add_field_run(paragraph, "separate")

    for level, title in entries:
        item = doc.add_paragraph()
        item.paragraph_format.space_before = Pt(0)
        item.paragraph_format.space_after = Pt(0)
        item.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        item.paragraph_format.line_spacing = Pt(17)
        item.paragraph_format.left_indent = Cm(0.74 * (level - 1))
        item.paragraph_format.tab_stops.add_tab_stop(Twips(CONTENT_WIDTH), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        set_run(item, title, east_asia="Times New Roman", ascii_font="Times New Roman", size=12, bold=level == 1)
        item.add_run("\t")
    end_p = doc.add_paragraph()
    add_field_run(end_p, "end")


def enable_update_fields(doc: Document) -> None:
    settings = doc.settings.element
    existing = settings.find(qn("w:updateFields"))
    if existing is not None:
        settings.remove(existing)
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)


def h1(doc: Document, text: str) -> None:
    add_p(doc, text, size=16, bold=True, east_asia="Times", ascii_font="Times", line_pt=17, style="Heading 1")


def h2(doc: Document, text: str) -> None:
    add_p(doc, text, size=15, bold=True, east_asia="Times", ascii_font="Times", line_pt=17, style="Heading 2")


def h1_as_level2(doc: Document, text: str) -> None:
    add_p(doc, text, size=16, bold=True, east_asia="Times", ascii_font="Times", line_pt=17, style="Heading 2")


def op_title(doc: Document, text: str) -> None:
    add_p(doc, text, size=16, bold=False, east_asia="Times New Roman", ascii_font="Times New Roman", line_pt=17, style="Heading 2")


def step_title(doc: Document, text: str) -> None:
    add_p(doc, text, size=14, bold=False, east_asia="Times", ascii_font="Times", line_pt=14, style="Heading 3")


def body(doc: Document, text: str) -> None:
    add_p(doc, text, size=12, align="both", first_line=True, line_pt=17)


def caption(doc: Document, text: str) -> None:
    add_p(doc, text, size=10.5, align="center", line_pt=19)


def add_picture_or_placeholder(doc: Document, image_path: Path | None, caption_text: str) -> None:
    add_p(doc, "", align="center", size=10.5, line_pt=19)
    if image_path and image_path.exists():
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run()
        run.add_picture(str(image_path), width=Cm(14.2))
    else:
        add_p(doc, f"【待补截图：{caption_text}】", size=12, align="center", line_pt=17)
    caption(doc, caption_text)


def feature_map(index: dict) -> dict:
    return {item["id"]: item for item in index.get("features") or []}


def screen_map(index: dict) -> dict:
    return {item["id"]: item for item in index.get("screens") or []}


def collect_toc_entries(index: dict, manual: dict) -> list[tuple[int, str]]:
    features = feature_map(index)
    entries = [
        (1, "1 简介"),
        (2, "1.1 系统介绍（软件开发的背景技术）"),
        (1, "2 安装环境要求"),
        (2, "2.1 网络环境要求"),
        (2, "2.2 硬件环境要求"),
        (2, "2.3 软件环境要求"),
        (1, "3 功能及技术特点"),
        (2, "3.1 主要功能"),
        (2, "3.2 技术特点"),
        (1, "4.安装过程"),
        (1, "5 常用操作"),
        (1, CHAPTER6_TITLE),
    ]
    for op_index, operation in enumerate(manual.get("operations") or [], 1):
        feature = features.get(operation.get("featureId") or "")
        title = operation.get("title") or (feature["name"] if feature else f"功能{op_index}")
        entries.append((2, f"6.{op_index} {title}"))
        for step_index, step in enumerate(operation.get("steps") or [], 1):
            entries.append((3, f"6.{op_index}.{step_index} {step.get('title') or '操作步骤'}"))
    return entries


def new_manual_document() -> Document:
    doc = Document()
    configure_heading_styles(doc)
    apply_manual_page(doc.sections[0])
    return doc


def add_body(doc: Document, index: dict, manual: dict, screenshot_root: Path) -> None:
    runtime = index["runtime"]
    features = feature_map(index)
    screens = screen_map(index)

    h1(doc, "1 简介")
    h2(doc, "1.1 系统介绍（软件开发的背景技术）")
    body(doc, manual.get("intro") or "")

    h1(doc, "2 安装环境要求")
    h2(doc, "2.1 网络环境要求")
    body(doc, manual.get("network") or "")
    h2(doc, "2.2 硬件环境要求")
    body(doc, runtime.get("runHardware") or "")
    h2(doc, "2.3 软件环境要求")
    body(doc, f"操作系统：{runtime.get('runOs') or ''}；支持软件：{runtime.get('supportSoftware') or ''}。")

    h1(doc, "3 功能及技术特点")
    h1_as_level2(doc, "3.1 主要功能")
    body(doc, manual.get("functions") or "")
    h1_as_level2(doc, "3.2 技术特点")
    tech_items = manual.get("techFeatures") or []
    if isinstance(tech_items, str):
        body(doc, tech_items)
    else:
        for i, item in enumerate(tech_items, 1):
            body(doc, f"（{i}）{item}")

    h1(doc, "4.安装过程")
    body(doc, manual.get("install") or "")

    h1(doc, "5 常用操作")
    body(doc, manual.get("commonOps") or "")

    h1(doc, CHAPTER6_TITLE)

    figure_no = 1
    for op_index, operation in enumerate(manual.get("operations") or [], 1):
        feature = features.get(operation.get("featureId") or "")
        title = operation.get("title") or (feature["name"] if feature else f"功能{op_index}")
        op_title(doc, f"6.{op_index} {title}")
        last_figure_key = None
        for step_index, step in enumerate(operation.get("steps") or [], 1):
            step_title(doc, f"6.{op_index}.{step_index} {step.get('title') or '操作步骤'}")
            body(doc, step.get("text") or "")
            screen_id = step.get("screenId")
            screen = screens.get(screen_id) if screen_id else None
            caption_name = step.get("caption") or (screen["name"] if screen else title)
            image = None
            shot = ""
            if screen and screen.get("screenshot"):
                shot = screen["screenshot"]
                candidate = Path(shot)
                image = candidate if candidate.is_absolute() else screenshot_root / candidate
            elif step.get("screenshot"):
                shot = step["screenshot"]
                candidate = Path(shot)
                image = candidate if candidate.is_absolute() else screenshot_root / candidate
            figure_key = (screen_id or "", caption_name, shot)
            if figure_key != last_figure_key:
                add_picture_or_placeholder(doc, image, f"图 {figure_no} {caption_name}")
                figure_no += 1
                last_figure_key = figure_key


def render(index: dict, manual: dict, output: Path, screenshot_root: Path) -> None:
    manual_template_doc_path()

    software = index["software"]
    full_name = software["fullName"]
    version = software["version"]
    toc_entries = collect_toc_entries(index, manual)

    doc = new_manual_document()
    cover = doc.sections[0]
    configure_section_header(cover, full_name, version, show_title=False, show_page=False)
    add_cover(doc, full_name)

    toc_section = doc.add_section(WD_SECTION.NEW_PAGE)
    apply_manual_page(toc_section)
    configure_section_header(toc_section, full_name, version, show_title=True, show_page=False)
    add_toc(doc, toc_entries)

    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    apply_manual_page(body_section)
    configure_section_header(body_section, full_name, version, show_title=True, show_page=True)
    restart_page_number(body_section, 1)
    add_body(doc, index, manual, screenshot_root)

    enable_update_fields(doc)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output))


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 说明书 Word")
    parser.add_argument("index")
    parser.add_argument("manual")
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("--screenshots", default="", help="Screenshot root directory")
    args = parser.parse_args()
    output = Path(args.output)
    screenshot_root = Path(args.screenshots) if args.screenshots else output.parent
    render(load_json(Path(args.index)), load_json(Path(args.manual)), output, screenshot_root)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()

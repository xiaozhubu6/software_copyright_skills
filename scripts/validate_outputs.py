#!/usr/bin/env python3
"""Validate generated 软著 outputs against index and naming rules."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

from common import load_json, software_header
from validate_manual import validate as validate_manual_draft


def header_text(doc: Document) -> str:
    texts = []
    for section in doc.sections:
        for paragraph in section.header.paragraphs:
            texts.append(paragraph.text)
        for node in section.header._element.iter(qn("w:t")):
            if node.text:
                texts.append(node.text)
        if section.different_first_page_header_footer:
            for paragraph in section.first_page_header.paragraphs:
                texts.append(paragraph.text)
    return " ".join(texts)


def paragraph_has_page_break(paragraph) -> bool:
    for node in paragraph._p.iter(qn("w:br")):
        if node.get(qn("w:type")) == "page":
            return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate generated outputs")
    parser.add_argument("output_dir")
    args = parser.parse_args()
    out = Path(args.output_dir)
    errors: list[str] = []

    index_path = out / "index.json"
    if not index_path.exists():
        raise SystemExit("缺少 index.json")
    index = load_json(index_path)
    expected = software_header(index["software"]["fullName"], index["software"]["version"])

    manual = out / f"{index['software']['fullName']}说明书.docx"
    source = out / f"{index['software']['fullName']}源程序.docx"
    fields = out / "申请表字段.md"

    for path in (manual, source, fields):
        if not path.exists():
            errors.append(f"缺少文件: {path.name}")

    manual_json = out / "work" / "manual.json"
    if not manual_json.exists():
        errors.append("缺少 work/manual.json，无法核对说明书是否可走通")
    else:
        errors.extend(validate_manual_draft(index, load_json(manual_json)))

    if manual.exists():
        doc = Document(str(manual))
        text = "\n".join(p.text for p in doc.paragraphs)
        if index["software"]["fullName"] not in text:
            errors.append("说明书正文未出现软件全称")
        if expected not in header_text(doc) and index["software"]["fullName"] not in header_text(doc):
            errors.append("说明书页眉未标注软件名称和版本号")
        for token in ("说", "明", "书", "目录", "1 简介", "1.1 系统介绍", "2 安装环境要求", "6 应用系统操作"):
            if token not in text:
                errors.append(f"说明书未按模板写出: {token}")
        for banned in ("软件开发的背景技术", "文字、软件操作界面截图", "数据图表相结合进行说明", "提供完整的界面截图"):
            if banned in text:
                errors.append(f"说明书仍含模板提示语: {banned}")
        if "TOC" not in doc.element.xml:
            errors.append("说明书缺少自动目录域")
        if len(doc.sections) < 3:
            errors.append("说明书未将封面、目录和正文分页")
        else:
            body_header = doc.sections[-1].header._element.xml
            if "PAGE" not in body_header:
                errors.append("说明书正文页眉缺少页码")
            if 'w:start="1"' not in doc.sections[-1]._sectPr.xml and "w:start='1'" not in doc.sections[-1]._sectPr.xml:
                # python-docx may serialize start without quotes consistently
                pg = doc.sections[-1]._sectPr.find(qn("w:pgNumType"))
                if pg is None or pg.get(qn("w:start")) != "1":
                    errors.append("说明书页码未从正文重新起编")
        for feature in index.get("features") or []:
            if feature["name"] not in text:
                errors.append(f"说明书未覆盖索引功能: {feature['name']}")
        step_headings = [p.text for p in doc.paragraphs if p.style and p.style.name == "Heading 3"]
        expected_steps = len(index.get("features") or []) * 3
        if len(step_headings) < expected_steps:
            errors.append("说明书第 6 章步骤不足，外人无法按说明书走通主要功能")
        if manual_json.exists():
            draft = load_json(manual_json)
            for operation in draft.get("operations") or []:
                for step in operation.get("steps") or []:
                    for label in step.get("uiLabels") or []:
                        if label and label not in text:
                            errors.append(f"说明书正文未写出界面文字: {label}")

    if source.exists():
        doc = Document(str(source))
        blank_lines = [
            p.text for p in doc.paragraphs
            if not p.text.strip() and not paragraph_has_page_break(p)
        ]
        if blank_lines:
            errors.append(f"源程序含空行: {len(blank_lines)}")
        nonempty = [p.text for p in doc.paragraphs if p.text.strip()]
        if len(nonempty) < 50 and index.get("sourcePlan", {}).get("totalLines", 0) >= 50:
            errors.append("源程序正文行数不足")
        if expected not in header_text(doc) and index["software"]["fullName"] not in header_text(doc):
            errors.append("源程序页眉未标注软件名称和版本号")
        joined = "\n".join(p.text for p in doc.paragraphs)
        skipped = index.get("sourcePlan", {}).get("skippedSecretFiles") or []
        for rel in skipped:
            if rel in joined:
                errors.append(f"源程序中出现已跳过的密钥文件: {rel}")

    if fields.exists():
        text = fields.read_text(encoding="utf-8")
        if "字数不符" in text:
            errors.append("申请表字段存在字数不符")
        if index["software"]["fullName"] not in text:
            errors.append("申请表字段未出现软件全称")

    if errors:
        print("OUTPUT INVALID")
        for item in errors:
            print(f"- {item}")
        raise SystemExit(1)
    print("OUTPUT OK")


if __name__ == "__main__":
    main()

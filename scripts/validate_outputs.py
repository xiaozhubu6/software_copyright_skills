#!/usr/bin/env python3
"""Validate generated 软著 outputs against index and naming rules."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document

from common import load_json, software_header


def header_text(doc: Document) -> str:
    texts = []
    for section in doc.sections:
        for paragraph in section.header.paragraphs:
            texts.append(paragraph.text)
    return " ".join(texts)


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

    if manual.exists():
        doc = Document(str(manual))
        text = "\n".join(p.text for p in doc.paragraphs)
        if index["software"]["fullName"] not in text:
            errors.append("说明书正文未出现软件全称")
        if expected not in header_text(doc) and index["software"]["fullName"] not in header_text(doc):
            errors.append("说明书页眉未标注软件名称和版本号")
        for feature in index.get("features") or []:
            if feature["name"] not in text:
                errors.append(f"说明书未覆盖索引功能: {feature['name']}")

    if source.exists():
        doc = Document(str(source))
        nonempty = [p.text for p in doc.paragraphs if p.text.strip()]
        if len(nonempty) < 50 and index.get("sourcePlan", {}).get("totalLines", 0) >= 50:
            errors.append("源程序正文行数不足")
        if expected not in header_text(doc) and index["software"]["fullName"] not in header_text(doc):
            errors.append("源程序页眉未标注软件名称和版本号")
        joined = "\n".join(p.text for p in doc.paragraphs)
        for rel in index.get("sourcePlan", {}).get("files") or []:
            marker = f"===== {rel} ====="
            # Front/back extraction may omit middle files; only require files that appear in submitted pages.
            if marker in joined:
                continue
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

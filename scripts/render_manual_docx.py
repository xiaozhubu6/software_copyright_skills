#!/usr/bin/env python3
"""Render the 说明书 Word document from index.json and manual.json."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import load_json
from docx_style import (
    add_heading_cn,
    add_paragraph,
    add_picture_or_placeholder,
    configure_header,
    new_document,
)


def feature_map(index: dict) -> dict:
    return {item["id"]: item for item in index.get("features") or []}


def screen_map(index: dict) -> dict:
    return {item["id"]: item for item in index.get("screens") or []}


def render(index: dict, manual: dict, output: Path, screenshot_root: Path) -> None:
    software = index["software"]
    runtime = index["runtime"]
    features = feature_map(index)
    screens = screen_map(index)

    doc = new_document()
    configure_header(doc.sections[0], software["fullName"], software["version"])

    for _ in range(3):
        add_paragraph(doc, "", size=12, space_after=0)
    add_paragraph(doc, software["fullName"], size=18, bold=True, align="center", space_after=18)
    add_paragraph(doc, "说", size=18, bold=True, align="center", space_after=0)
    add_paragraph(doc, "明", size=18, bold=True, align="center", space_after=0)
    add_paragraph(doc, "书", size=18, bold=True, align="center", space_after=18)
    add_paragraph(doc, software.get("version") or "", size=14, align="center", space_after=24)
    doc.add_page_break()

    add_heading_cn(doc, "简介", 1)
    add_heading_cn(doc, "系统介绍（软件开发的背景技术）", 2)
    add_paragraph(doc, manual.get("intro") or "", align="both", first_line=True)

    add_heading_cn(doc, "安装环境要求", 1)
    add_heading_cn(doc, "网络环境要求", 2)
    add_paragraph(doc, manual.get("network") or "本软件在可访问其服务地址的网络环境中运行。", align="both", first_line=True)
    add_heading_cn(doc, "硬件环境要求", 2)
    add_paragraph(doc, runtime.get("runHardware") or "", align="both", first_line=True)
    add_heading_cn(doc, "软件环境要求", 2)
    add_paragraph(
        doc,
        f"操作系统：{runtime.get('runOs') or ''}；支持软件：{runtime.get('supportSoftware') or ''}。",
        align="both",
        first_line=True,
    )

    add_heading_cn(doc, "3 功能及技术特点", 1)
    add_heading_cn(doc, "3.1 主要功能", 2)
    add_paragraph(doc, manual.get("functions") or "", align="both", first_line=True)
    add_heading_cn(doc, "3.2 技术特点", 2)
    tech_items = manual.get("techFeatures") or []
    if isinstance(tech_items, str):
        add_paragraph(doc, tech_items, align="both", first_line=True)
    else:
        for i, item in enumerate(tech_items, 1):
            add_paragraph(doc, f"（{i}）{item}", align="both")

    add_heading_cn(doc, "4 安装过程", 1)
    add_paragraph(doc, manual.get("install") or "", align="both", first_line=True)

    add_heading_cn(doc, "5 常用操作", 1)
    add_paragraph(doc, manual.get("commonOps") or "", align="both", first_line=True)

    add_heading_cn(doc, "6 应用系统操作", 1)
    add_paragraph(doc, "以下操作说明与源码功能一一对应，并配合界面截图说明。", align="both", first_line=True)

    figure_no = 1
    for op_index, operation in enumerate(manual.get("operations") or [], 1):
        feature = features.get(operation.get("featureId") or "")
        title = operation.get("title") or (feature["name"] if feature else f"功能{op_index}")
        add_heading_cn(doc, f"6.{op_index} {title}", 2)
        if feature:
            files = "、".join(feature.get("files") or [])
            add_paragraph(doc, f"对应源码：{files}", size=10.5, space_after=6)
        for step_index, step in enumerate(operation.get("steps") or [], 1):
            add_heading_cn(doc, f"6.{op_index}.{step_index} {step.get('title') or '操作步骤'}", 3)
            add_paragraph(doc, step.get("text") or "", align="both", first_line=True)
            screen_id = step.get("screenId")
            screen = screens.get(screen_id) if screen_id else None
            caption_name = step.get("caption") or (screen["name"] if screen else title)
            image = None
            if screen and screen.get("screenshot"):
                candidate = Path(screen["screenshot"])
                image = candidate if candidate.is_absolute() else screenshot_root / candidate
            elif step.get("screenshot"):
                candidate = Path(step["screenshot"])
                image = candidate if candidate.is_absolute() else screenshot_root / candidate
            add_picture_or_placeholder(doc, image, f"图{figure_no} {caption_name}")
            figure_no += 1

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
